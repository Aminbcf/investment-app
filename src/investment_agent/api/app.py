"""FastAPI application serving the REST API, Background Scheduler, Advisor Chat & Web UI."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from investment_agent.agent.orchestrator import InvestmentAgentOrchestrator
from investment_agent.api.scheduler import AgentBackgroundScheduler
from investment_agent.chat.advisor import AdvisorChatService
from investment_agent.config import AppSettings, get_settings
from investment_agent.db import StateDatabase
from investment_agent.llm import create_llm
from investment_agent.market.catalog import (
    ASSET_CATEGORIES,
    RISK_PRESET_WEIGHTS,
    STABLE_DIVERSE_CATALOG,
)
from investment_agent.notifications.dispatcher import InvestmentAlertPayload
from investment_agent.rag.vector_store import DocCategory, LocalVectorStore

WEB_DIR = Path(__file__).resolve().parents[1] / "static"


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------
AllowedAssetClass = Literal[
    "safe_cash",
    "bonds_cash",
    "stable_equities",
    "stocks_etfs",
    "real_assets",
    "commodities",
    "forex_macro",
]


class HoldingUpsertRequest(BaseModel):
    symbol: str
    name: str
    asset_class: AllowedAssetClass = "stable_equities"
    wrapper: str = "PEA"
    quantity: float = Field(ge=0.0)
    avg_cost: float = Field(ge=0.0)
    current_price: float | None = None
    currency: str = "EUR"
    sector: str = ""
    notes: str = ""


class BudgetUpdateRequest(BaseModel):
    total_budget: float | None = Field(default=None, ge=0.0)
    monthly_contribution: float | None = Field(default=None, ge=0.0)
    reinvest_gain_pct: float | None = Field(default=None, ge=0.0, le=100.0)
    emergency_reserve_pct: float | None = Field(default=None, ge=0.0, le=90.0)
    max_single_position_pct: float | None = Field(default=None, ge=5.0, le=100.0)
    risk_profile: Literal["conservative", "balanced", "growth", "tactical"] | None = None
    target_weights: dict[str, float] | None = None
    currency: str | None = None
    apply_risk_preset: bool = False


class StartFreshResetRequest(BaseModel):
    monthly_budget_eur: float = Field(default=500.0, ge=0.0)
    risk_profile: Literal["conservative", "balanced", "growth"] = "conservative"
    reinvest_gain_pct: float = Field(default=25.0, ge=0.0, le=100.0)
    clear_news_cache: bool = False


class MonthlyBudgetRequest(BaseModel):
    month_key: str | None = None
    base_budget: float = Field(ge=0.0)
    reinvest_gain_pct: float = Field(default=25.0, ge=0.0, le=100.0)
    realized_monthly_gain: float | None = None
    clear_manual_gain: bool = False
    notes: str = ""


class RSSFeedCreateRequest(BaseModel):
    name: str
    url: str
    category: Literal["stocks_etfs", "bonds_cash", "commodities", "forex_macro"] = "stocks_etfs"
    priority: int = Field(default=7, ge=1, le=10)


class CustomCatalystRequest(BaseModel):
    title: str
    summary: str
    category: Literal["stocks_etfs", "bonds_cash", "commodities", "forex_macro"] = "stocks_etfs"
    feed_name: str = "Test Market Scenario"


class VectorDocCreateRequest(BaseModel):
    title: str
    content: str
    category: DocCategory = "knowledge"
    asset_class: str = "all"
    tags: list[str] = Field(default_factory=list)
    doc_id: str | None = None


class AgentRunRequest(BaseModel):
    poll_rss: bool = True
    search_web_evidence: bool = True
    refresh_market: bool = True
    provider_override: str | None = None
    model_override: str | None = None
    force_notify: bool = False


class ChatAskRequest(BaseModel):
    message: str
    provider_override: str | None = None
    model_override: str | None = None


class LLMTestRequest(BaseModel):
    provider: Literal["gemini", "openrouter"] | None = None
    model: str | None = None
    prompt: str = "Say hello in one friendly sentence as my personal Euro investment coach."


class SchedulerControlRequest(BaseModel):
    action: Literal["pause", "resume", "reschedule"]
    interval_minutes: int | None = Field(default=None, ge=1, le=1440)


def create_app(custom_settings: AppSettings | None = None) -> FastAPI:
    """Create and wire the FastAPI application, Advisor Chat, and Background Scheduler."""
    settings = custom_settings or get_settings()
    db = StateDatabase(settings.sqlite_path)
    vector_store = LocalVectorStore(settings.vector_db_path, auto_seed=True)
    orchestrator = InvestmentAgentOrchestrator(
        settings=settings,
        db=db,
        vector_store=vector_store,
    )
    chat_service = AdvisorChatService(
        settings=settings,
        db=db,
        orchestrator=orchestrator,
    )
    bg_scheduler = AgentBackgroundScheduler(
        orchestrator=orchestrator,
        interval_minutes=settings.rss_poll_interval_minutes,
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if settings.auto_start_scheduler:
            bg_scheduler.start(paused=False)
        else:
            bg_scheduler.start(paused=True)
        try:
            yield
        finally:
            bg_scheduler.shutdown()

    app = FastAPI(
        title="Personal Euro Investment Coach & Agent",
        version="0.2.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.settings = settings
    app.state.db = db
    app.state.vector_store = vector_store
    app.state.orchestrator = orchestrator
    app.state.chat_service = chat_service
    app.state.scheduler = bg_scheduler

    # -----------------------------------------------------------------------
    # Dashboard Overview & Health
    # -----------------------------------------------------------------------
    @app.get("/api/health")
    async def health() -> dict[str, Any]:
        cur_settings: AppSettings = app.state.settings
        llm = create_llm(cur_settings)
        return {
            "status": "ok",
            "currency": cur_settings.base_currency,
            "llm": llm.stats(),
            "gemini_configured": bool(cur_settings.gemini_api_key.strip()),
            "openrouter_configured": bool(cur_settings.openrouter_api_key.strip()),
            "vector_db_chunks": vector_store.count_points(),
            "scheduler": bg_scheduler.status(),
        }

    @app.get("/api/overview")
    async def overview() -> dict[str, Any]:
        cur_settings: AppSettings = app.state.settings
        portfolio = orchestrator.portfolio_manager.get_portfolio_summary()
        runs = orchestrator.list_runs(limit=5)
        latest_run = runs[0] if runs else None
        tactical = latest_run["decisions"] if latest_run else None
        budget_plan = orchestrator.portfolio_manager.divide_budget(
            tactical_candidates=tactical
        ).model_dump()
        priority_rss = [
            i.model_dump() for i in orchestrator.rss_ingestor.get_priority_items(limit=10)
        ]
        unread_alerts = orchestrator.notifier.list_notifications(limit=10, unread_only=True)
        llm = create_llm(cur_settings)

        return {
            "portfolio": portfolio,
            "budget_plan": budget_plan,
            "monthly_history": orchestrator.portfolio_manager.list_monthly_budgets(limit=6),
            "latest_run": latest_run,
            "recent_runs": runs,
            "priority_rss": priority_rss,
            "unread_alerts_count": len(unread_alerts),
            "recent_alerts": orchestrator.notifier.list_notifications(limit=8),
            "vector_docs_count": len(vector_store.list_documents()),
            "vector_chunks_count": vector_store.count_points(),
            "llm_status": {
                **llm.stats(),
                "default_provider": cur_settings.default_llm_provider,
                "gemini_model": cur_settings.gemini_model,
                "openrouter_model": cur_settings.openrouter_model,
                "gemini_configured": bool(cur_settings.gemini_api_key.strip()),
                "openrouter_configured": bool(cur_settings.openrouter_api_key.strip()),
            },
            "scheduler": bg_scheduler.status(),
        }

    # -----------------------------------------------------------------------
    # Portfolio, Catalog, Start Fresh & Monthly EUR Budget Routes
    # -----------------------------------------------------------------------
    @app.get("/api/catalog")
    async def get_investment_catalog() -> dict[str, Any]:
        return {
            "categories": ASSET_CATEGORIES,
            "risk_presets": RISK_PRESET_WEIGHTS,
            "items": STABLE_DIVERSE_CATALOG,
        }

    @app.post("/api/system/reset-fresh")
    async def start_fresh_reset(req: StartFreshResetRequest) -> dict[str, Any]:
        vector_store.delete_by_category("decision_memory")
        if req.clear_news_cache:
            with db.connect() as conn:
                conn.execute("DELETE FROM rss_items")
        out = orchestrator.portfolio_manager.reset_fresh_start(
            monthly_budget_eur=req.monthly_budget_eur,
            risk_profile=req.risk_profile,
            reinvest_gain_pct=req.reinvest_gain_pct,
        )
        return out

    @app.get("/api/portfolio")
    async def get_portfolio() -> dict[str, Any]:
        return orchestrator.portfolio_manager.get_portfolio_summary()

    @app.post("/api/portfolio/holdings")
    async def upsert_holding(req: HoldingUpsertRequest) -> dict[str, Any]:
        holding = orchestrator.portfolio_manager.upsert_holding(**req.model_dump())
        return {
            "holding": holding,
            "portfolio": orchestrator.portfolio_manager.get_portfolio_summary(),
        }

    @app.delete("/api/portfolio/holdings/{symbol}")
    async def delete_holding(symbol: str) -> dict[str, Any]:
        orchestrator.portfolio_manager.delete_holding(symbol)
        return {"portfolio": orchestrator.portfolio_manager.get_portfolio_summary()}

    @app.post("/api/portfolio/refresh-prices")
    async def refresh_portfolio_prices() -> dict[str, Any]:
        snaps = await orchestrator.portfolio_manager.refresh_prices()
        return {
            "snapshots": {k: v.model_dump() for k, v in snaps.items()},
            "portfolio": orchestrator.portfolio_manager.get_portfolio_summary(),
        }

    @app.get("/api/budget/plan")
    async def get_budget_plan(month_key: str | None = None) -> dict[str, Any]:
        runs = orchestrator.list_runs(limit=1)
        tactical = runs[0]["decisions"] if runs else None
        plan = orchestrator.portfolio_manager.divide_budget(
            tactical_candidates=tactical, month_key=month_key
        )
        return plan.model_dump()

    @app.put("/api/budget/config")
    async def update_budget(req: BudgetUpdateRequest) -> dict[str, Any]:
        cfg = orchestrator.portfolio_manager.update_budget_config(**req.model_dump())
        runs = orchestrator.list_runs(limit=1)
        tactical = runs[0]["decisions"] if runs else None
        plan = orchestrator.portfolio_manager.divide_budget(tactical_candidates=tactical)
        return {"config": cfg, "plan": plan.model_dump()}

    @app.post("/api/budget/monthly")
    async def save_monthly_budget(req: MonthlyBudgetRequest) -> dict[str, Any]:
        rec = orchestrator.portfolio_manager.set_monthly_budget(
            base_budget=req.base_budget,
            month_key=req.month_key,
            reinvest_gain_pct=req.reinvest_gain_pct,
            realized_monthly_gain=req.realized_monthly_gain,
            clear_manual_gain=req.clear_manual_gain,
            notes=req.notes,
        )
        runs = orchestrator.list_runs(limit=1)
        tactical = runs[0]["decisions"] if runs else None
        plan = orchestrator.portfolio_manager.divide_budget(
            tactical_candidates=tactical, month_key=rec["month_key"]
        )
        return {"monthly_budget": rec, "plan": plan.model_dump()}

    # -----------------------------------------------------------------------
    # AI Investment Coach Chat Routes
    # -----------------------------------------------------------------------
    @app.get("/api/chat/messages")
    async def get_chat_messages(limit: int = 50) -> dict[str, Any]:
        return {"messages": chat_service.list_messages(limit=limit)}

    @app.post("/api/chat/ask")
    async def ask_advisor_chat(req: ChatAskRequest) -> dict[str, Any]:
        try:
            return await chat_service.ask(
                user_message=req.message,
                provider_override=req.provider_override,
                model_override=req.model_override,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.delete("/api/chat/messages")
    async def clear_chat_messages() -> dict[str, Any]:
        chat_service.clear_history()
        return {"messages": []}

    # -----------------------------------------------------------------------
    # Market News (RSS) Routes
    # -----------------------------------------------------------------------
    @app.get("/api/rss/feeds")
    async def list_rss_feeds() -> dict[str, Any]:
        return {"feeds": orchestrator.rss_ingestor.list_feeds()}

    @app.post("/api/rss/feeds")
    async def add_rss_feed(req: RSSFeedCreateRequest) -> dict[str, Any]:
        feed = orchestrator.rss_ingestor.add_feed(**req.model_dump())
        return {"feed": feed, "feeds": orchestrator.rss_ingestor.list_feeds()}

    @app.delete("/api/rss/feeds/{feed_id}")
    async def remove_rss_feed(feed_id: int) -> dict[str, Any]:
        orchestrator.rss_ingestor.delete_feed(feed_id)
        return {"feeds": orchestrator.rss_ingestor.list_feeds()}

    @app.post("/api/rss/poll")
    async def poll_rss_now() -> dict[str, Any]:
        stats = await orchestrator.rss_ingestor.poll_all_feeds()
        items = [i.model_dump() for i in orchestrator.rss_ingestor.get_priority_items(limit=30)]
        return {"poll_stats": stats, "items": items}

    @app.get("/api/rss/items")
    async def get_rss_items(limit: int = 35, min_impact: float = 0.0) -> dict[str, Any]:
        items = [
            i.model_dump()
            for i in orchestrator.rss_ingestor.get_priority_items(
                limit=limit, min_impact=min_impact
            )
        ]
        return {"items": items}

    @app.post("/api/rss/simulate")
    async def simulate_rss_catalyst(req: CustomCatalystRequest) -> dict[str, Any]:
        record = orchestrator.rss_ingestor.inject_custom_item(**req.model_dump())
        return {"item": record.model_dump()}

    # -----------------------------------------------------------------------
    # Personal Rules & Guides (Local Vector DB) Routes
    # -----------------------------------------------------------------------
    @app.get("/api/vector-db/documents")
    async def list_vector_docs(category: str | None = None) -> dict[str, Any]:
        return {
            "documents": vector_store.list_documents(category=category),
            "total_chunks": vector_store.count_points(),
        }

    @app.post("/api/vector-db/documents")
    async def add_vector_doc(req: VectorDocCreateRequest) -> dict[str, Any]:
        try:
            meta = vector_store.upsert_document(**req.model_dump())
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {
            "stored": meta,
            "documents": vector_store.list_documents(),
        }

    @app.post("/api/vector-db/upload")
    async def upload_vector_file(
        file: UploadFile = File(...),
        category: DocCategory = Form("knowledge"),
        asset_class: str = Form("all"),
        tags: str = Form(""),
    ) -> dict[str, Any]:
        raw_bytes = await file.read()
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            text = raw_bytes.decode("latin-1", errors="ignore")
        if not text.strip():
            raise HTTPException(status_code=400, detail="Uploaded file contains no readable text.")
        tag_list = [t.strip() for t in tags.split(",") if t.strip()]
        meta = vector_store.upsert_document(
            title=file.filename or "Uploaded Guide",
            content=text,
            category=category,
            asset_class=asset_class,
            tags=tag_list,
        )
        return {"stored": meta, "documents": vector_store.list_documents()}

    @app.delete("/api/vector-db/documents/{doc_id}")
    async def delete_vector_doc(doc_id: str) -> dict[str, Any]:
        vector_store.delete_document(doc_id)
        return {"documents": vector_store.list_documents()}

    @app.get("/api/vector-db/search")
    async def search_vector_db(
        q: str,
        top_k: int = 6,
        category: DocCategory | None = None,
    ) -> dict[str, Any]:
        hits = vector_store.search(query=q, top_k=top_k, category=category)
        return {"query": q, "hits": [h.model_dump() for h in hits]}

    # -----------------------------------------------------------------------
    # Past Market Lessons (Google Historical Search) Routes
    # -----------------------------------------------------------------------
    @app.get("/api/search/historical")
    async def search_historical(q: str, max_results: int = 5) -> dict[str, Any]:
        bundle = await orchestrator.search_engine.search_historical_evidence(
            query=q, max_results=max_results
        )
        return bundle.model_dump()

    # -----------------------------------------------------------------------
    # Agent Execution & Scheduler Routes
    # -----------------------------------------------------------------------
    @app.post("/api/agent/run")
    async def trigger_agent_run(req: AgentRunRequest) -> dict[str, Any]:
        result = await orchestrator.run_cycle(
            poll_rss=req.poll_rss,
            search_web_evidence=req.search_web_evidence,
            refresh_market=req.refresh_market,
            provider_override=req.provider_override,
            model_override=req.model_override,
            trigger_source="manual_dashboard",
            force_notify=req.force_notify,
        )
        return result

    @app.get("/api/agent/runs")
    async def get_agent_runs(limit: int = 20) -> dict[str, Any]:
        return {"runs": orchestrator.list_runs(limit=limit)}

    @app.post("/api/scheduler/control")
    async def control_scheduler(req: SchedulerControlRequest) -> dict[str, Any]:
        if req.action == "pause":
            bg_scheduler.pause()
        elif req.action == "resume":
            bg_scheduler.resume()
        elif req.action == "reschedule" and req.interval_minutes:
            bg_scheduler.reschedule(req.interval_minutes)
            app.state.settings = app.state.settings.save_overrides(
                {"rss_poll_interval_minutes": req.interval_minutes}
            )
        return bg_scheduler.status()

    # -----------------------------------------------------------------------
    # Notifications & Settings Routes
    # -----------------------------------------------------------------------
    @app.get("/api/notifications")
    async def list_alerts(limit: int = 40, unread_only: bool = False) -> dict[str, Any]:
        return {
            "notifications": orchestrator.notifier.list_notifications(
                limit=limit, unread_only=unread_only
            )
        }

    @app.post("/api/notifications/mark-read")
    async def mark_alerts_read(notification_id: int | None = None) -> dict[str, Any]:
        orchestrator.notifier.mark_read(notification_id)
        return {"notifications": orchestrator.notifier.list_notifications(limit=40)}

    @app.post("/api/notifications/test")
    async def send_test_alert() -> dict[str, Any]:
        payload = InvestmentAlertPayload(
            title="Monthly Euro Plan Test Alert",
            message=(
                "Your personal investment coach is connected! "
                "When important news creates a good moment to invest or hold, you will be notified here."
            ),
            severity="info",
            action_type="ACCUMULATE_DCA",
            target_asset="CW8.PA (PEA — MSCI World)",
            allocated_amount=450.00,
            currency=app.state.settings.base_currency,
            optimal_timing="Good time to invest gradually in 2 steps",
            impact_score=0.72,
            historical_precedent="Steady monthly investing smooths out market ups and downs.",
        )
        return await orchestrator.notifier.dispatch(payload)

    @app.get("/api/settings")
    async def get_runtime_settings() -> dict[str, Any]:
        cur: AppSettings = app.state.settings
        return cur.masked_dict()

    @app.put("/api/settings")
    async def update_runtime_settings(updates: dict[str, Any]) -> dict[str, Any]:
        cleaned: dict[str, Any] = {}
        for k, v in updates.items():
            if isinstance(v, str) and ("..." in v or v == "****"):
                continue
            cleaned[k] = v
        new_settings = app.state.settings.save_overrides(cleaned)
        app.state.settings = new_settings
        orchestrator.reload_settings(new_settings)
        chat_service.reload_settings(new_settings)
        if "rss_poll_interval_minutes" in cleaned and cleaned["rss_poll_interval_minutes"]:
            bg_scheduler.reschedule(int(cleaned["rss_poll_interval_minutes"]))
        return new_settings.masked_dict()

    @app.post("/api/llm/test")
    async def test_llm_connection(req: LLMTestRequest) -> dict[str, Any]:
        cur: AppSettings = app.state.settings
        llm = create_llm(
            cur,
            provider=req.provider,
            model=req.model,
            with_fallback=False if req.provider else True,
        )
        if not llm.is_configured():
            return {
                "ok": False,
                "provider": llm.provider_name,
                "model": llm.model_name,
                "error": (
                    f"API key for '{llm.provider_name}' is not entered yet. "
                    "Add your key in Settings and click Save."
                ),
            }
        try:
            reply = await llm.aask(req.prompt)
            return {
                "ok": True,
                "provider": llm.provider_name,
                "model": llm.model_name,
                "reply": reply,
                "stats": llm.stats(),
            }
        except Exception as exc:
            return {
                "ok": False,
                "provider": llm.provider_name,
                "model": llm.model_name,
                "error": str(exc),
            }

    index_file = WEB_DIR / "index.html"
    if index_file.exists():
        assets_dir = WEB_DIR / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/")
        async def serve_dashboard() -> FileResponse:
            return FileResponse(str(index_file))
    else:

        @app.get("/")
        async def frontend_missing() -> dict[str, str]:
            return {
                "message": "React frontend not built yet. Run: npm --prefix frontend install && npm --prefix frontend run build"
            }

    return app
