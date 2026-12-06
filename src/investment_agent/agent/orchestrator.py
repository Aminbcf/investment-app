"""Core Personal Investment Agent Context Builder & Decision Orchestrator."""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, Field

from investment_agent.config import AppSettings
from investment_agent.db import StateDatabase, utc_now_iso
from investment_agent.ingestion.rss import RSSIngestor, RSSItemRecord
from investment_agent.llm import BaseLLM, LLMMessage, create_llm
from investment_agent.market.market_data import AssetTechnicalSnapshot, MarketDataService
from investment_agent.notifications.dispatcher import (
    InvestmentAlertPayload,
    NotificationDispatcher,
)
from investment_agent.portfolio.manager import BudgetAllocationPlan, PortfolioManager
from investment_agent.rag.vector_store import LocalVectorStore
from investment_agent.search.google_search import (
    GoogleHistoricalSearch,
    HistoricalSearchBundle,
)


class RSSImpactRefinement(BaseModel):
    """LLM-refined impact evaluation of a priority RSS item on our portfolio."""

    item_id: int
    impact_probability: float = Field(ge=0.0, le=1.0)
    impact_direction: Literal["bullish", "bearish", "mixed", "neutral"] = "neutral"
    affected_symbols: list[str] = Field(default_factory=list)
    urgency: Literal["immediate", "short_term", "monitor"] = "short_term"
    rationale: str


AssetClassType = Literal[
    "safe_cash",
    "bonds_cash",
    "stable_equities",
    "stocks_etfs",
    "real_assets",
    "commodities",
    "forex_macro",
]


class InvestmentDecision(BaseModel):
    """Actionable investment decision advising WHERE and WHEN best to invest."""

    symbol: str
    name: str
    asset_class: AssetClassType
    action: Literal["BUY", "ACCUMULATE_DCA", "HOLD", "TRIM", "HEDGE"]
    conviction: float = Field(default=0.65, ge=0.0, le=1.0)
    impact_probability: float = Field(default=0.60, ge=0.0, le=1.0)
    timing_signal: Literal["BUY_NOW", "DCA_TRANCHES", "WAIT_FOR_PULLBACK", "HOLD"] = (
        "DCA_TRANCHES"
    )
    optimal_window: str
    rss_catalyst: str
    historical_evidence: str
    rag_principle_applied: str
    rationale: str
    allocated_budget: float = 0.0


class AgentLLMSynthesisSchema(BaseModel):
    """Structured output schema returned by `BaseLLM.agenerate_structured`."""

    market_regime_summary: str
    rss_evaluations: list[RSSImpactRefinement] = Field(default_factory=list)
    decisions: list[InvestmentDecision] = Field(default_factory=list)


SYSTEM_PROMPT = """You are a warm, trustworthy Personal Investment Coach helping a private investor in France manage their savings in Euros (€) across PEA, Assurance-Vie, CTO, and Livret A.

CRITICAL COMMUNICATION STYLE:
- Write in plain, friendly, everyday English that someone with NO finance background can understand effortlessly.
- Avoid intimidating Wall Street jargon (avoid terms like 'OAS spreads', 'beta', 'alpha', 'tranches', 'convexity' — instead say 'split in 2 steps', 'safety cushion', 'steady long-term fund', 'price jumped recently').

ANALYTICAL RULES:
1. MARKET NEWS FIRST: Check how today's news affects our current investments (`impact_probability` from 0.0 to 1.0).
2. PAST MARKET LESSONS: Ground your advice in what happened in similar historical moments retrieved from Google Search.
3. PERSONAL RULES & FRENCH GUIDES: Follow the user's personal rules from the Knowledge Base — especially the Monthly Euro Gain Rule:
   - If the portfolio is in profit (> 0 €), reinvest the configured share of gains alongside this month's budget.
   - If the portfolio is down or flat (<= 0 €), switch to HOLD & PROTECT (do NOT reinvest gains; recommend holding existing ETFs calmly and keeping cash safe).
4. CLEAR ACTION: Tell the user WHERE best to put their Euros (`symbol`, e.g. CW8.PA, ESE.PA, MTH.PA, 4GLD.DE, CSH2.PA) and WHEN (`BUY_NOW`, `DCA_TRANCHES`, `WAIT_FOR_PULLBACK`, or `HOLD`).
"""


class InvestmentAgentOrchestrator:
    """End-to-end Investment Agent coordinating RSS, Google Search, Vector DB, LLM, Budget & Alerts."""

    def __init__(
        self,
        settings: AppSettings,
        db: StateDatabase,
        vector_store: LocalVectorStore,
        market_service: MarketDataService | None = None,
    ) -> None:
        self.settings = settings
        self.db = db
        self.vector_store = vector_store
        self.market_service = market_service or MarketDataService()
        self.rss_ingestor = RSSIngestor(db)
        self.portfolio_manager = PortfolioManager(db, self.market_service)
        self.search_engine = GoogleHistoricalSearch(settings)
        self.notifier = NotificationDispatcher(db, settings)

    def reload_settings(self, settings: AppSettings) -> None:
        self.settings = settings
        self.search_engine = GoogleHistoricalSearch(settings)
        self.notifier.update_settings(settings)

    def _build_rule_based_fallback(
        self,
        priority_rss: list[RSSItemRecord],
        portfolio_summary: dict[str, Any],
        snapshots: dict[str, AssetTechnicalSnapshot],
        evidence_bundles: list[HistoricalSearchBundle],
        rag_ctx: dict[str, list[Any]],
    ) -> AgentLLMSynthesisSchema:
        """Deterministic quantitative synthesis used when no LLM API key is configured yet."""
        decisions: list[InvestmentDecision] = []
        rss_evals: list[RSSImpactRefinement] = []

        rag_inst_title = (
            rag_ctx["instructions"][0].title
            if rag_ctx.get("instructions")
            else "Three-Sleeve Budget Division Protocol"
        )
        rag_know_title = (
            rag_ctx["knowledge"][0].title
            if rag_ctx.get("knowledge")
            else "Federal Reserve Interest Rate Cycles & Cross-Asset Rotation"
        )
        first_hist = "Historical multi-cycle cross-asset precedent favors staged rebalancing."
        for bundle in evidence_bundles:
            if bundle.hits:
                h0 = bundle.hits[0]
                first_hist = f"{h0.title} — {h0.snippet[:180]}"
                break

        holdings_by_sym = {h["symbol"]: h for h in portfolio_summary["holdings"]}

        for item in priority_rss[:5]:
            if item.id is not None:
                rss_evals.append(
                    RSSImpactRefinement(
                        item_id=item.id,
                        impact_probability=item.impact_score,
                        impact_direction=item.impact_direction
                        if item.impact_direction in {"bullish", "bearish", "mixed", "neutral"}
                        else "neutral",
                        affected_symbols=item.affected_symbols,
                        urgency=item.urgency
                        if item.urgency in {"immediate", "short_term", "monitor"}
                        else "short_term",
                        rationale=item.impact_rationale,
                    )
                )

        # Map top RSS catalyst + monthly gain/hold stance into clear beginner-friendly decisions
        preliminary_plan = self.portfolio_manager.divide_budget(snapshots=snapshots)
        is_hold_mode = preliminary_plan.stance == "HOLD_PROTECT"
        is_first_start = preliminary_plan.stance == "FIRST_START"
        valid_acs = {
            "safe_cash",
            "bonds_cash",
            "stable_equities",
            "stocks_etfs",
            "real_assets",
            "commodities",
            "forex_macro",
        }

        if is_first_start:
            for line in preliminary_plan.allocations[:4]:
                ac_line: AssetClassType = (
                    line.asset_class  # type: ignore[assignment]
                    if line.asset_class in valid_acs
                    else "stable_equities"
                )
                decisions.append(
                    InvestmentDecision(
                        symbol=line.symbol,
                        name=line.name,
                        asset_class=ac_line,
                        action="ACCUMULATE_DCA" if line.sleeve != "reserve" else "BUY",
                        conviction=0.80,
                        impact_probability=0.55,
                        timing_signal="BUY_NOW" if line.sleeve == "reserve" else "DCA_TRANCHES",
                        optimal_window=line.optimal_window,
                        rss_catalyst="First-time diversified starter plan for calmer markets",
                        historical_evidence=first_hist,
                        rag_principle_applied="First-Time Investor Guide: Building a Calm, Stabler Portfolio in France",
                        rationale=line.rationale,
                    )
                )
        elif is_hold_mode:
            decisions.append(
                InvestmentDecision(
                    symbol="LIVRET-A",
                    name="Livret A / LDDS (Tax-Free Safety Cushion)",
                    asset_class="safe_cash",
                    action="HOLD",
                    conviction=0.85,
                    impact_probability=max((i.impact_score for i in priority_rss), default=0.45),
                    timing_signal="HOLD",
                    optimal_window="Hold steady right now — wait for your portfolio to return to profit before taking new risk",
                    rss_catalyst=priority_rss[0].title if priority_rss else "Cautious market conditions",
                    historical_evidence=first_hist,
                    rag_principle_applied=rag_inst_title,
                    rationale=f"{preliminary_plan.stance_explanation}",
                )
            )
        else:
            seen_symbols: set[str] = set()
            for item in priority_rss[:3]:
                if item.impact_score < 0.35:
                    continue
                target_sym = (item.affected_symbols[0] if item.affected_symbols else "HLT.PA").upper()
                if item.impact_direction == "bearish" and item.category == "stocks_etfs":
                    target_sym = "4GLD.DE" if "inflation" in item.title.lower() else "MTA.PA"
                    action: Literal["BUY", "ACCUMULATE_DCA", "HOLD", "TRIM", "HEDGE"] = "HEDGE"
                else:
                    action = "BUY" if item.impact_score >= 0.70 else "ACCUMULATE_DCA"

                if target_sym in seen_symbols:
                    continue
                seen_symbols.add(target_sym)

                h_info = holdings_by_sym.get(target_sym, {})
                ac_raw = str(h_info.get("asset_class") or item.category or "stable_equities")
                ac: AssetClassType = (
                    ac_raw  # type: ignore[assignment]
                    if ac_raw in valid_acs
                    else "stable_equities"
                )
                snap = snapshots.get(target_sym)
                sig: Literal["BUY_NOW", "DCA_TRANCHES", "WAIT_FOR_PULLBACK", "HOLD"] = (
                    snap.timing_signal  # type: ignore[assignment]
                    if snap and snap.timing_signal in {"BUY_NOW", "DCA_TRANCHES", "WAIT_FOR_PULLBACK", "HOLD"}
                    else "DCA_TRANCHES"
                )
                decisions.append(
                    InvestmentDecision(
                        symbol=target_sym,
                        name=str(h_info.get("name") or target_sym),
                        asset_class=ac,
                        action=action,
                        conviction=round(min(0.90, max(0.45, item.impact_score)), 2),
                        impact_probability=item.impact_score,
                        timing_signal=sig,
                        optimal_window=snap.timing_summary
                        if snap
                        else "Invest in 2 calm steps (half now, half in 2 weeks)",
                        rss_catalyst=item.title,
                        historical_evidence=first_hist,
                        rag_principle_applied=f"{rag_inst_title}",
                        rationale=(
                            f"Important market news ({item.impact_score * 100:.0f}% chance of affecting your money): "
                            f"{item.impact_rationale}."
                        ),
                    )
                )

        if not decisions:
            snap_cw8 = snapshots.get("CW8.PA")
            decisions.append(
                InvestmentDecision(
                    symbol="CW8.PA",
                    name="Amundi MSCI World UCITS ETF (PEA)",
                    asset_class="stocks_etfs",
                    action="ACCUMULATE_DCA",
                    conviction=0.65,
                    impact_probability=0.45,
                    timing_signal="DCA_TRANCHES",
                    optimal_window=snap_cw8.timing_summary
                    if snap_cw8
                    else "Invest gradually in 2 steps over the month",
                    rss_catalyst="Calm market news today — no urgent shock detected",
                    historical_evidence=first_hist,
                    rag_principle_applied=rag_inst_title,
                    rationale="Markets are calm. Continue growing your long-term PEA global stock fund step by step.",
                )
            )

        summary_txt = (
            f"{preliminary_plan.stance_explanation} "
            f"Checked {len(priority_rss)} market news stories and past market history to build your simple step-by-step plan."
        )
        return AgentLLMSynthesisSchema(
            market_regime_summary=summary_txt,
            rss_evaluations=rss_evals,
            decisions=decisions,
        )

    async def run_cycle(
        self,
        *,
        poll_rss: bool = True,
        search_web_evidence: bool = True,
        refresh_market: bool = True,
        llm_override: BaseLLM | None = None,
        provider_override: str | None = None,
        model_override: str | None = None,
        trigger_source: str = "manual",
        force_notify: bool = False,
    ) -> dict[str, Any]:
        """Execute the full 6-stage Personal Investment Agent pipeline."""
        started_at = utc_now_iso()
        llm = llm_override or create_llm(
            self.settings, provider=provider_override, model=model_override
        )
        provider_label = llm.provider_name if llm.is_configured() else "quant_fallback"
        model_label = llm.model_name if llm.is_configured() else "rule-engine-v1"

        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO agent_runs (started_at, status, trigger_source, llm_provider, llm_model)
                VALUES (?, 'running', ?, ?, ?)
                """,
                (started_at, trigger_source, provider_label, model_label),
            )
            run_id = int(cur.lastrowid)

        try:
            # -----------------------------------------------------------------
            # STAGE 1 (Priority #1): RSS Flows Ingestion & Impact Pre-Triage
            # -----------------------------------------------------------------
            if poll_rss:
                await self.rss_ingestor.poll_all_feeds(max_per_feed=12)

            priority_rss = self.rss_ingestor.get_priority_items(limit=12, min_impact=0.0)
            high_impact_rss = [
                item
                for item in priority_rss
                if item.impact_score >= self.settings.min_impact_notify_threshold
            ]

            # -----------------------------------------------------------------
            # STAGE 2: Google Search Historical Evidence
            # -----------------------------------------------------------------
            evidence_bundles: list[HistoricalSearchBundle] = []
            if search_web_evidence and priority_rss:
                top_catalysts = priority_rss[:3]
                for cat in top_catalysts:
                    q = self.search_engine.build_precedent_query(
                        cat.title, cat.affected_symbols
                    )
                    bundle = await self.search_engine.search_historical_evidence(q, max_results=3)
                    evidence_bundles.append(bundle)

            # -----------------------------------------------------------------
            # STAGE 3: Local Vector DB Retrieval (Instructions + Finance Knowledge)
            # -----------------------------------------------------------------
            combined_catalyst_text = " | ".join(i.title for i in priority_rss[:5]) or (
                "balanced multi-asset portfolio stocks bonds gold commodities allocation"
            )
            rag_ctx = self.vector_store.retrieve_agent_context(
                catalyst_query=combined_catalyst_text,
                top_instructions=4,
                top_knowledge=4,
            )

            # -----------------------------------------------------------------
            # STAGE 4: Live Market Quotes & Technical Entry Timing
            # -----------------------------------------------------------------
            if refresh_market:
                snapshots = await self.portfolio_manager.refresh_prices()
            else:
                holdings = self.portfolio_manager.list_holdings()
                snapshots = {
                    h["symbol"]: AssetTechnicalSnapshot(
                        symbol=h["symbol"],
                        current_price=float(h["current_price"] or h["avg_cost"] or 100.0),
                        sma_20=float(h["current_price"] or 100.0),
                        sma_50=float(h["current_price"] or 100.0),
                        rsi_14=50.0,
                        source="cached",
                    )
                    for h in holdings
                }

            portfolio_summary = self.portfolio_manager.get_portfolio_summary()

            # -----------------------------------------------------------------
            # STAGE 5: LLM Synthesis (Gemini / OpenRouter) + Budget Division
            # -----------------------------------------------------------------
            synthesis: AgentLLMSynthesisSchema | None = None
            if llm.is_configured():
                prompt_payload = {
                    "portfolio_summary": {
                        "currency": portfolio_summary["currency"],
                        "total_market_value": portfolio_summary["total_market_value"],
                        "total_unrealized_pnl_pct": portfolio_summary["total_unrealized_pnl_pct"],
                        "holdings": [
                            {
                                "symbol": h["symbol"],
                                "name": h["name"],
                                "asset_class": h["asset_class"],
                                "market_value": h["market_value"],
                                "weight_pct": h["weight_pct"],
                                "pnl_pct": h["unrealized_pnl_pct"],
                            }
                            for h in portfolio_summary["holdings"]
                        ],
                        "asset_class_drift": portfolio_summary["asset_class_breakdown"],
                        "budget_config": portfolio_summary["budget_config"],
                    },
                    "priority_1_rss_catalysts": [
                        {
                            "item_id": i.id,
                            "feed": i.feed_name,
                            "category": i.category,
                            "title": i.title,
                            "summary": i.summary[:300],
                            "initial_impact_score": i.impact_score,
                            "affected_symbols": i.affected_symbols,
                        }
                        for i in priority_rss[:8]
                    ],
                    "google_historical_evidence": [
                        {
                            "query": b.query,
                            "provider": b.provider_used,
                            "results": [
                                {"title": h.title, "snippet": h.snippet[:220]} for h in b.hits[:3]
                            ],
                        }
                        for b in evidence_bundles
                    ],
                    "vector_db_instructions": [
                        {"title": d.title, "content": d.content}
                        for d in rag_ctx["instructions"]
                    ],
                    "vector_db_financial_knowledge": [
                        {"title": d.title, "content": d.content}
                        for d in rag_ctx["knowledge"]
                    ],
                    "technical_timing_snapshots": {
                        sym: {
                            "price": s.current_price,
                            "change_1d_pct": s.change_1d_pct,
                            "rsi_14": s.rsi_14,
                            "sma_20": s.sma_20,
                            "sma_50": s.sma_50,
                            "timing_signal": s.timing_signal,
                            "timing_summary": s.timing_summary,
                        }
                        for sym, s in snapshots.items()
                    },
                }
                user_msg = (
                    "Analyze the Priority #1 RSS catalysts, historical Google search evidence, "
                    "Vector DB rules/knowledge, and technical snapshots below. Refine RSS impact "
                    "probabilities and produce 1 to 4 concrete investment decisions specifying "
                    "WHERE best to invest and WHEN best to invest.\n\n"
                    f"CONTEXT JSON:\n{json.dumps(prompt_payload, indent=2)}"
                )
                try:
                    synthesis = await llm.agenerate_structured(
                        messages=[
                            LLMMessage(role="system", content=SYSTEM_PROMPT),
                            LLMMessage(role="user", content=user_msg),
                        ],
                        schema=AgentLLMSynthesisSchema,
                    )
                    provider_label = getattr(llm, "last_used_provider", llm.provider_name)
                    model_label = llm.model_name
                except Exception:
                    synthesis = None

            if synthesis is None:
                synthesis = self._build_rule_based_fallback(
                    priority_rss=priority_rss,
                    portfolio_summary=portfolio_summary,
                    snapshots=snapshots,
                    evidence_bundles=evidence_bundles,
                    rag_ctx=rag_ctx,
                )
                if not llm.is_configured():
                    provider_label = "quant_fallback"
                    model_label = "rule-engine-v1"

            # Persist refined RSS impact evaluations back to SQLite
            for ev in synthesis.rss_evaluations:
                self.rss_ingestor.update_item_analysis(
                    item_id=ev.item_id,
                    impact_score=ev.impact_probability,
                    impact_direction=ev.impact_direction,
                    affected_symbols=ev.affected_symbols,
                    urgency=ev.urgency,
                    impact_rationale=ev.rationale,
                )

            # Divide budget mathematically across Reserve, Core, and Tactical sleeves
            tactical_cands = [d.model_dump() for d in synthesis.decisions]
            budget_plan: BudgetAllocationPlan = self.portfolio_manager.divide_budget(
                tactical_candidates=tactical_cands,
                snapshots=snapshots,
            )

            # Map allocated dollar amounts back onto each decision
            alloc_by_sym: dict[str, float] = {}
            for line in budget_plan.allocations:
                alloc_by_sym[line.symbol] = round(
                    alloc_by_sym.get(line.symbol, 0.0) + line.allocated_amount, 2
                )
            for dec in synthesis.decisions:
                dec.allocated_budget = alloc_by_sym.get(dec.symbol.upper(), 0.0)

            # -----------------------------------------------------------------
            # STAGE 6: Memory Persistence & Multi-Channel Notifications
            # -----------------------------------------------------------------
            high_impact_final = sum(
                1
                for d in synthesis.decisions
                if d.impact_probability >= self.settings.min_impact_notify_threshold
            ) or len(high_impact_rss)

            notifications_dispatched: list[dict[str, Any]] = []
            for dec in synthesis.decisions:
                should_notify = (
                    force_notify
                    or dec.impact_probability >= self.settings.min_impact_notify_threshold
                )
                if should_notify:
                    sev = "critical" if dec.impact_probability >= 0.80 else "high"
                    alert_payload = InvestmentAlertPayload(
                        title=f"{dec.action} {dec.symbol} — {dec.name}",
                        message=(
                            f"{dec.rationale}\n"
                            f"RSS Catalyst: {dec.rss_catalyst}\n"
                            f"Rule Applied: {dec.rag_principle_applied}"
                        ),
                        severity=sev,
                        action_type=dec.action,
                        target_asset=f"{dec.symbol} ({dec.asset_class})",
                        allocated_amount=dec.allocated_budget,
                        currency=budget_plan.currency,
                        optimal_timing=f"[{dec.timing_signal}] {dec.optimal_window}",
                        impact_score=dec.impact_probability,
                        historical_precedent=dec.historical_evidence,
                        run_id=run_id,
                    )
                    sent_info = await self.notifier.dispatch(alert_payload)
                    notifications_dispatched.append(sent_info)

            # Store concise decision memory in Local Vector DB
            if synthesis.decisions:
                top_d = synthesis.decisions[0]
                self.vector_store.upsert_document(
                    title=f"Agent Run #{run_id}: {top_d.action} {top_d.symbol}",
                    content=(
                        f"Summary: {synthesis.market_regime_summary}\n"
                        f"Top Decision: {top_d.action} {top_d.symbol} (${top_d.allocated_budget:,.2f}) | "
                        f"Timing: {top_d.timing_signal} - {top_d.optimal_window}\n"
                        f"Catalyst: {top_d.rss_catalyst}"
                    ),
                    category="decision_memory",
                    asset_class=top_d.asset_class,
                    tags=["agent-run", top_d.symbol.lower(), top_d.action.lower()],
                    doc_id=f"memory-run-{run_id}",
                )

            completed_at = utc_now_iso()
            decisions_dump = [d.model_dump() for d in synthesis.decisions]
            budget_dump = budget_plan.model_dump()
            evidence_dump = [b.model_dump() for b in evidence_bundles]
            rag_dump = [
                *(d.model_dump() for d in rag_ctx["instructions"]),
                *(d.model_dump() for d in rag_ctx["knowledge"]),
            ]

            with self.db.connect() as conn:
                conn.execute(
                    """
                    UPDATE agent_runs
                    SET completed_at = ?,
                        status = 'completed',
                        llm_provider = ?,
                        llm_model = ?,
                        rss_items_scanned = ?,
                        high_impact_count = ?,
                        summary = ?,
                        decisions_json = ?,
                        budget_plan_json = ?,
                        evidence_json = ?,
                        rag_context_json = ?
                    WHERE id = ?
                    """,
                    (
                        completed_at,
                        provider_label,
                        model_label,
                        len(priority_rss),
                        high_impact_final,
                        synthesis.market_regime_summary,
                        json.dumps(decisions_dump),
                        json.dumps(budget_dump),
                        json.dumps(evidence_dump),
                        json.dumps(rag_dump),
                        run_id,
                    ),
                )

            return {
                "run_id": run_id,
                "status": "completed",
                "started_at": started_at,
                "completed_at": completed_at,
                "llm_provider": provider_label,
                "llm_model": model_label,
                "rss_items_scanned": len(priority_rss),
                "high_impact_count": high_impact_final,
                "summary": synthesis.market_regime_summary,
                "decisions": decisions_dump,
                "budget_plan": budget_dump,
                "evidence": evidence_dump,
                "rag_context": rag_dump,
                "notifications_sent": notifications_dispatched,
            }

        except Exception as exc:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    UPDATE agent_runs
                    SET completed_at = ?, status = 'failed', error_message = ?
                    WHERE id = ?
                    """,
                    (utc_now_iso(), str(exc), run_id),
                )
            raise

    def list_runs(self, limit: int = 20) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM agent_runs ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        runs: list[dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            for field_key, out_key, default in [
                ("decisions_json", "decisions", []),
                ("budget_plan_json", "budget_plan", {}),
                ("evidence_json", "evidence", []),
                ("rag_context_json", "rag_context", []),
            ]:
                try:
                    d[out_key] = json.loads(d.pop(field_key, "") or json.dumps(default))
                except json.JSONDecodeError:
                    d[out_key] = default
            runs.append(d)
        return runs
