"""Comprehensive test suite for the Personal Euro Investment Coach & Agent."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import numpy as np
import pytest
from pydantic import BaseModel

from investment_agent.agent.orchestrator import (
    AgentLLMSynthesisSchema,
    InvestmentAgentOrchestrator,
)
from investment_agent.api.app import create_app
from investment_agent.config import AppSettings
from investment_agent.db import StateDatabase
from investment_agent.ingestion.rss import RSSIngestor
from investment_agent.llm import (
    BaseLLM,
    GeminiLLM,
    LLMConfig,
    LLMMessage,
    LLMResponse,
    LLMUsage,
    OpenRouterLLM,
    ResilientRouterLLM,
)
from investment_agent.market.market_data import classify_timing_signal, compute_rsi
from investment_agent.rag.vector_store import LocalVectorStore


class DummyStructuredOut(BaseModel):
    ticker: str
    conviction: float


class MockCustomLLM(BaseLLM):
    """Concrete test LLM inheriting from BaseLLM."""

    def __init__(self, responses: list[str]) -> None:
        super().__init__(model_name="mock-v1")
        self._responses = list(responses)

    @property
    def provider_name(self) -> str:
        return "mock"

    def is_configured(self) -> bool:
        return True

    async def _agenerate_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> LLMResponse:
        out = self._responses.pop(0) if self._responses else '{"ticker":"CW8.PA","conviction":0.85}'
        return LLMResponse(
            content=out,
            provider=self.provider_name,
            model=self.model_name,
            usage=LLMUsage(prompt_tokens=20, completion_tokens=15, total_tokens=35),
        )


def test_llm_inheritance_hierarchy() -> None:
    assert issubclass(GeminiLLM, BaseLLM)
    assert issubclass(OpenRouterLLM, BaseLLM)
    assert issubclass(ResilientRouterLLM, BaseLLM)

    with pytest.raises(TypeError):
        BaseLLM(model_name="abstract")  # type: ignore[abstract]


def test_gemini_interactions_api_kwargs_and_json_mode() -> None:
    gemini = GeminiLLM(api_key="test-gemini-key", model_name="gemini-4-hydrogen")
    assert gemini.is_configured() is True
    assert gemini.provider_name == "gemini"
    assert gemini.model_name == "gemini-4-hydrogen"

    upgraded = GeminiLLM(api_key="test-gemini-key", model_name="gemini-2.5-flash")
    assert upgraded.model_name == "gemini-4-hydrogen"

    kwargs = gemini._build_interaction_kwargs(
        [
            LLMMessage(role="system", content="Act as a friendly Euro investment coach."),
            LLMMessage(role="user", content="Evaluate CW8.PA."),
        ],
        LLMConfig(temperature=0.1, json_mode=True),
    )
    assert kwargs["model"] == "gemini-4-hydrogen"
    assert kwargs["input"] == "Evaluate CW8.PA."
    assert kwargs["system_instruction"] == "Act as a friendly Euro investment coach."
    assert kwargs["response_format"] == {
        "type": "text",
        "mime_type": "application/json",
    }


async def test_base_llm_structured_self_healing_and_router_failover() -> None:
    mock_llm = MockCustomLLM(
        responses=[
            "not valid json at all",
            '```json\n{"ticker": "CW8.PA", "conviction": 0.88}\n```',
        ]
    )
    parsed = await mock_llm.agenerate_structured(
        [LLMMessage(role="user", content="Pick PEA fund")],
        schema=DummyStructuredOut,
    )
    assert parsed.ticker == "CW8.PA"
    assert parsed.conviction == 0.88

    unconfigured_gemini = GeminiLLM(api_key="", model_name="gemini-4-hydrogen")
    backup = MockCustomLLM(responses=["Failover succeeded!"])
    router = ResilientRouterLLM(primary=unconfigured_gemini, fallback=backup)
    assert router.is_configured() is True
    assert await router.aask("Ping") == "Failover succeeded!"


async def test_openrouter_llm_http_flow() -> None:
    openrouter = OpenRouterLLM(api_key="sk-or-test", model_name="openai/gpt-4o-mini")
    mock_json = {
        "model": "openai/gpt-4o-mini",
        "choices": [{"message": {"content": "Invest gradually in CW8.PA inside your PEA."}}],
        "usage": {"prompt_tokens": 12, "completion_tokens": 8, "total_tokens": 20},
    }
    mock_resp = httpx.Response(
        200,
        json=mock_json,
        request=httpx.Request("POST", openrouter.base_url),
    )
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_resp)):
        res = await openrouter.agenerate([LLMMessage(role="user", content="PEA?")])
        assert res.provider == "openrouter"
        assert "CW8.PA" in res.content


def test_france_vector_db_guides_and_rules(tmp_path: Path) -> None:
    vs = LocalVectorStore(tmp_path / "vdb", auto_seed=True)
    assert vs.count_points() >= 13

    hits = vs.search("How does PEA compare to CTO and Livret A in France?", top_k=4)
    assert any("PEA" in h.title or "France" in h.title for h in hits)


def test_french_and_ecb_rss_impact_scoring(tmp_path: Path) -> None:
    db = StateDatabase(tmp_path / "state.db")
    ingestor = RSSIngestor(db)

    rec = ingestor.inject_custom_item(
        title="La BCE annonce une baisse des taux directeurs face au recul de l'inflation en zone euro",
        summary="Les marchés actions européens (PEA, CW8.PA) et les obligations réagissent positivement.",
        category="bonds_cash",
    )
    assert rec.impact_score >= 0.70
    assert "CW8.PA" in rec.affected_symbols or "MTH.PA" in rec.affected_symbols

    rising = np.linspace(100.0, 130.0, 25)
    assert compute_rsi(rising) > 70.0
    sig_hot, _ = classify_timing_signal(130.0, 4.5, 120.0, 112.0, 76.0)
    assert sig_hot == "WAIT_FOR_PULLBACK"


async def test_monthly_eur_gain_reinvestment_vs_hold_and_chat_api(tmp_path: Path) -> None:
    settings = AppSettings(
        data_dir=tmp_path / "runtime",
        auto_start_scheduler=False,
        enable_desktop_notifications=False,
        discord_webhook_url="https://discord.example/webhook",
    )
    app = create_app(custom_settings=settings)
    mock_webhook_resp = httpx.Response(
        204, request=httpx.Request("POST", "https://discord.example/webhook")
    )

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        # 1. Verify EUR default setup and plain-language UI
        r_home = await client.get("/")
        assert r_home.status_code == 200
        assert '<div id="root">' in r_home.text
        assert "/assets/" in r_home.text

        r_overview = await client.get("/api/overview")
        assert r_overview.status_code == 200
        ov = r_overview.json()
        assert ov["portfolio"]["currency"] == "EUR"
        assert "PEA" in ov["portfolio"]["wrapper_breakdown"]

        # 2. Test GAINING month (+400 € gain with 25% reinvestment -> +100 € added to 1,000 € budget = 1,100 €)
        r_gain = await client.post(
            "/api/budget/monthly",
            json={
                "month_key": "2026-12",
                "base_budget": 1000.0,
                "reinvest_gain_pct": 25.0,
                "realized_monthly_gain": 400.0,
            },
        )
        assert r_gain.status_code == 200
        gain_plan = r_gain.json()["plan"]
        assert gain_plan["stance"] == "REINVESTING_GAINS"
        assert gain_plan["reinvested_gain_amount"] == 100.0
        assert gain_plan["total_budget"] == 1100.0
        assert abs(sum(a["allocated_amount"] for a in gain_plan["allocations"]) - 1100.0) <= 0.05

        # 3. Test LOSING / DOWN month (-150 € loss -> 0 € reinvested, HOLD_PROTECT mode, >= 60% safe reserve)
        r_loss = await client.post(
            "/api/budget/monthly",
            json={
                "month_key": "2026-12",
                "base_budget": 1000.0,
                "reinvest_gain_pct": 25.0,
                "realized_monthly_gain": -150.0,
            },
        )
        assert r_loss.status_code == 200
        hold_plan = r_loss.json()["plan"]
        assert hold_plan["stance"] == "HOLD_PROTECT"
        assert hold_plan["reinvested_gain_amount"] == 0.0
        assert hold_plan["total_budget"] == 1000.0
        assert hold_plan["reserve_pct"] >= 60.0
        assert hold_plan["reserve_amount"] >= 600.0

        # 4. Test Full-Context AI Coach Chat (both Hold guidance & PEA France question)
        r_chat1 = await client.post(
            "/api/chat/ask",
            json={"message": "What is the best way to proceed with my budget this month?"},
        )
        assert r_chat1.status_code == 200
        chat_data1 = r_chat1.json()
        assert chat_data1["context_snapshot"]["stance"] == "HOLD_PROTECT"
        assert "€" in chat_data1["assistant_message"]["content"]

        r_chat2 = await client.post(
            "/api/chat/ask",
            json={"message": "How do PEA and Assurance-Vie work in France?"},
        )
        assert r_chat2.status_code == 200
        assert "PEA" in r_chat2.json()["assistant_message"]["content"]

        r_hist = await client.get("/api/chat/messages")
        assert len(r_hist.json()["messages"]) == 4

        # 5. Run agent cycle while in Hold mode -> produces HOLD recommendation & dispatches alert
        with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_webhook_resp)):
            orch: InvestmentAgentOrchestrator = app.state.orchestrator
            run_hold = await orch.run_cycle(
                poll_rss=False,
                search_web_evidence=False,
                refresh_market=False,
                force_notify=True,
            )
            assert run_hold["status"] == "completed"
            assert run_hold["decisions"][0]["action"] == "HOLD"

        # 6. Also verify live BaseLLM structured run with EUR security
        structured_llm_json = AgentLLMSynthesisSchema(
            market_regime_summary="Steady Eurozone disinflation favors gradual PEA investing in CW8.PA.",
            rss_evaluations=[],
            decisions=[
                {
                    "symbol": "CW8.PA",
                    "name": "Amundi MSCI World UCITS ETF",
                    "asset_class": "stocks_etfs",
                    "action": "ACCUMULATE_DCA",
                    "conviction": 0.82,
                    "impact_probability": 0.75,
                    "timing_signal": "DCA_TRANCHES",
                    "optimal_window": "Half now, half in 2 weeks",
                    "rss_catalyst": "ECB rate cut signal",
                    "historical_evidence": "European & global stocks historically rise after non-recessionary rate cuts",
                    "rag_principle_applied": "Investing in France: PEA, Assurance-Vie, CTO & Livret A",
                    "rationale": "Grow tax-advantaged global stock exposure smoothly inside your PEA.",
                }
            ],
        ).model_dump_json()

        # Switch back to positive gain so Tactical sleeve deploys
        await client.post(
            "/api/budget/monthly",
            json={
                "month_key": "2026-12",
                "base_budget": 1000.0,
                "reinvest_gain_pct": 20.0,
                "realized_monthly_gain": 250.0,
            },
        )
        with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_webhook_resp)):
            llm_run = await app.state.orchestrator.run_cycle(
                poll_rss=False,
                search_web_evidence=False,
                refresh_market=False,
                llm_override=MockCustomLLM([structured_llm_json]),
            )
            assert llm_run["decisions"][0]["symbol"] == "CW8.PA"
            assert llm_run["budget_plan"]["total_budget"] == 1050.0

        # 7. Verify Stable & Diverse Catalog + Start Fresh (0 €) first-time investor reset
        r_cat = await client.get("/api/catalog")
        assert r_cat.status_code == 200
        cat_data = r_cat.json()
        assert len(cat_data["items"]) >= 16
        assert "stable_equities" in cat_data["categories"]
        assert "safe_cash" in cat_data["categories"]

        r_fresh = await client.post(
            "/api/system/reset-fresh",
            json={
                "monthly_budget_eur": 400.0,
                "risk_profile": "conservative",
                "reinvest_gain_pct": 25.0,
            },
        )
        assert r_fresh.status_code == 200
        fresh_out = r_fresh.json()
        assert fresh_out["portfolio"]["total_market_value"] == 0.0
        assert fresh_out["portfolio"]["is_empty"] is True
        assert fresh_out["budget_plan"]["stance"] == "FIRST_START"
        assert fresh_out["budget_plan"]["total_budget"] == 400.0
        # Ensure first-time budget diversifies across multiple calm pillars (>= 4 distinct sleeves/classes)
        distinct_classes = {a["asset_class"] for a in fresh_out["budget_plan"]["allocations"]}
        assert len(distinct_classes) >= 4
        assert abs(
            sum(a["allocated_amount"] for a in fresh_out["budget_plan"]["allocations"]) - 400.0
        ) <= 0.05

        with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_webhook_resp)):
            first_run = await app.state.orchestrator.run_cycle(
                poll_rss=False,
                search_web_evidence=False,
                refresh_market=False,
            )
            assert first_run["status"] == "completed"
            assert len(first_run["decisions"]) >= 2
