"""Full-Context Personal Investment Coach & Chat Service (France / EUR)."""

from __future__ import annotations

import json
from typing import Any

from investment_agent.agent.orchestrator import InvestmentAgentOrchestrator
from investment_agent.config import AppSettings
from investment_agent.db import StateDatabase, utc_now_iso
from investment_agent.llm import LLMMessage, create_llm
from investment_agent.market.catalog import STABLE_DIVERSE_CATALOG


CHAT_COACH_SYSTEM_PROMPT = """You are a friendly, patient, and clear Personal Investment Coach for someone living in France who invests in Euros (€).

YOUR GOLDEN RULES:
1. NO INTIMIDATING FINANCE JARGON: Explain concepts simply, warmly, and clearly — as if talking to a smart friend who does not work in finance. If you ever mention a term like ETF or PEA, explain it in one simple phrase.
2. USE THEIR REAL NUMBERS: You have the complete live context of their app below (their exact Euro holdings, PEA / Assurance-Vie / CTO / Livret A wrappers, current profit/loss, this month's Euro budget, whether Gain Reinvestment or Hold & Protect mode is active, today's market news, and their personal rules). Reference their actual Euro amounts naturally!
3. RESPECT THE MONTHLY GAIN / HOLD RULE:
   - When their portfolio is in profit (> 0 €), remind them how much of their gain is safely reinvested this month alongside their base monthly budget.
   - When their portfolio is down or flat (<= 0 €), reassure them calmly not to panic-sell, explain why gain reinvestment is paused, and recommend holding steady / keeping cash safe until conditions improve.
4. FRANCE CONTEXT: Keep French accounts in mind (Livret A / LDDS for tax-free emergency savings, PEA for 5-year tax-advantaged stock ETFs like CW8.PA or ESE.PA, Assurance-Vie for bonds/fonds euros, CTO for Gold like 4GLD.DE).
5. STRUCTURE FOR EASY READING: Keep answers concise (short paragraphs or 3-5 clear bullet points) with a clear "Next Step" takeaway at the end.
"""


class AdvisorChatService:
    """Conversational assistant with complete live access to portfolio, budget, news & Vector DB."""

    def __init__(
        self,
        settings: AppSettings,
        db: StateDatabase,
        orchestrator: InvestmentAgentOrchestrator,
    ) -> None:
        self.settings = settings
        self.db = db
        self.orchestrator = orchestrator

    def reload_settings(self, settings: AppSettings) -> None:
        self.settings = settings

    def list_messages(self, limit: int = 50) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM (
                    SELECT * FROM chat_messages ORDER BY id DESC LIMIT ?
                ) ORDER BY id ASC
                """,
                (limit,),
            ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            try:
                d["metadata"] = json.loads(d.pop("metadata_json", "{}") or "{}")
            except json.JSONDecodeError:
                d["metadata"] = {}
            out.append(d)
        return out

    def clear_history(self) -> None:
        with self.db.connect() as conn:
            conn.execute("DELETE FROM chat_messages")

    def _save_message(
        self,
        role: str,
        content: str,
        provider: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        meta = metadata or {}
        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO chat_messages (created_at, role, content, provider, metadata_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (now, role, content, provider, json.dumps(meta)),
            )
            msg_id = int(cur.lastrowid)
        return {
            "id": msg_id,
            "created_at": now,
            "role": role,
            "content": content,
            "provider": provider,
            "metadata": meta,
        }

    def build_full_app_context(self, user_question: str) -> dict[str, Any]:
        """Gather live state from every module of the application for the chat coach."""
        portfolio = self.orchestrator.portfolio_manager.get_portfolio_summary()
        runs = self.orchestrator.list_runs(limit=2)
        latest_run = runs[0] if runs else None
        tactical = latest_run["decisions"] if latest_run else None
        budget_plan = self.orchestrator.portfolio_manager.divide_budget(
            tactical_candidates=tactical
        ).model_dump()
        news = [
            {
                "title": n.title,
                "impact_chance_pct": round(n.impact_score * 100),
                "direction": n.impact_direction,
                "affects": n.affected_symbols,
                "why": n.impact_rationale,
            }
            for n in self.orchestrator.rss_ingestor.get_priority_items(limit=6)
        ]
        rag_hits = self.orchestrator.vector_store.search(query=user_question, top_k=4)
        alerts = self.orchestrator.notifier.list_notifications(limit=4)

        return {
            "country_and_currency": {"country": "France", "currency": portfolio["currency"]},
            "portfolio_overview": {
                "total_value_eur": portfolio["total_market_value"],
                "total_invested_eur": portfolio["total_cost_basis"],
                "total_profit_or_loss_eur": portfolio["total_unrealized_pnl"],
                "total_profit_or_loss_pct": portfolio["total_unrealized_pnl_pct"],
                "accounts_breakdown_eur": portfolio.get("wrapper_breakdown", {}),
                "holdings": [
                    {
                        "symbol": h["symbol"],
                        "name": h["name"],
                        "account_wrapper": h.get("wrapper", "PEA"),
                        "category": h["asset_class"],
                        "value_eur": h["market_value"],
                        "profit_loss_eur": h["unrealized_pnl"],
                        "profit_loss_pct": h["unrealized_pnl_pct"],
                        "share_of_portfolio_pct": h["weight_pct"],
                    }
                    for h in portfolio["holdings"]
                ],
            },
            "this_month_plan": {
                "month": budget_plan["month_key"],
                "base_monthly_budget_eur": budget_plan["base_monthly_budget"],
                "current_reference_gain_eur": budget_plan["reference_gain"],
                "reinvest_gain_pct": budget_plan["reinvest_gain_pct"],
                "reinvested_gain_added_eur": budget_plan["reinvested_gain_amount"],
                "total_to_allocate_this_month_eur": budget_plan["total_budget"],
                "mode": budget_plan["stance"],
                "plain_explanation": budget_plan["stance_explanation"],
                "suggested_splits": [
                    {
                        "symbol": a["symbol"],
                        "name": a["name"],
                        "wrapper": a["wrapper"],
                        "bucket": a["sleeve"],
                        "amount_eur": a["allocated_amount"],
                        "when": a["optimal_window"],
                    }
                    for a in budget_plan["allocations"]
                ],
            },
            "recent_market_news": news,
            "latest_agent_recommendation": {
                "summary": latest_run["summary"] if latest_run else "No full scan run yet.",
                "decisions": latest_run["decisions"] if latest_run else [],
            },
            "matched_guides_and_rules": [
                {"title": h.title, "category": h.category, "text": h.content}
                for h in rag_hits
            ],
            "curated_stable_options_catalog": [
                {
                    "symbol": c["symbol"],
                    "name": c["name"],
                    "wrapper": c["wrapper"],
                    "category": c["asset_class"],
                    "stability": c["stability"],
                    "approx_unit_price_eur": c["reference_price_eur"],
                    "summary": c["plain_summary"],
                }
                for c in STABLE_DIVERSE_CATALOG
            ],
            "recent_alerts": [
                {"title": a["title"], "amount_eur": a["allocated_amount"], "when": a["optimal_timing"]}
                for a in alerts
            ],
        }

    def _build_smart_local_reply(self, question: str, ctx: dict[str, Any]) -> str:
        """Helpful, personalized plain-English answer when no external LLM key is configured yet."""
        q_low = question.lower()
        p = ctx["portfolio_overview"]
        m = ctx["this_month_plan"]
        guides = ctx["matched_guides_and_rules"]
        news = ctx["recent_market_news"]

        lines: list[str] = []

        # 1. Questions about stable / safe options or starting fresh
        if any(k in q_low for k in ["stable", "stabler", "safe", "calm", "first time", "beginner", "start", "options", "diverse"]):
            lines.append("Since you want **calmer, well-diversified options in Euros (€)**, here are the 5 best building blocks for starting safely in France:")
            lines.append("- **1. Tax-Free Safety Cushion (`LIVRET-A` / `FONDS-EURO`)**: 100% guaranteed capital, zero loss risk.")
            lines.append("- **2. Short Euro Government Bonds (`MTA.PA` 1-3Y)**: Very calm European state bonds.")
            lines.append("- **3. Calm Defensive Stocks (`HLT.PA` Healthcare, `SEL.PA` Euro Dividends, `EUN0.DE` World Minimum Volatility)**: Essential everyday companies that swing much less than tech stocks.")
            lines.append("- **4. Broad European & Global Baskets (`MEUD.PA` Europe 600, `ESE.PA` ~27€/unit, `CW8.PA` MSCI World)**: Hundreds of companies inside a tax-friendly PEA.")
            lines.append("- **5. Real Assets & Crisis Shield (`IQQI.DE` Infrastructure & `4GLD.DE` Physical Gold in €)**: Protects against inflation.")
            lines.append(f"\n**Your current plan ({m['month']}):** {m['plain_explanation']}")
        # 2. Questions about PEA / CTO / Assurance-Vie / Livret A / General Learning
        elif any(k in q_low for k in ["pea", "cto", "assurance", "livret", "tax", "impôt", "france", "etf", "what is"]):
            lines.append("Here is how that works in simple terms for an investor in France:")
            if guides:
                lines.append(f"\n**{guides[0]['title']}**\n{guides[0]['text']}")
            lines.append(
                f"\n**In your own portfolio right now:** You hold **{p['total_value_eur']:,.2f} €** "
                f"across { ', '.join(f'{k}: {v:,.0f} €' for k, v in p['accounts_breakdown_eur'].items()) or 'your accounts' }."
            )
        # 2. Questions about market news
        elif any(k in q_low for k in ["news", "actualit", "market", "today", "happening"]):
            if news:
                top = news[0]
                lines.append(
                    f"Today's top headline for your savings is **\"{top['title']}\"** "
                    f"(estimated **{top['impact_chance_pct']}%** chance of affecting {', '.join(top['affects']) or 'your funds'})."
                )
                lines.append(f"- **What it means:** {top['why']}.")
            else:
                lines.append(
                    "You haven't refreshed market news yet today — click **Update Plan Now** on the Home screen and I will check the latest French, European, and global news for you!"
                )
            lines.append(f"\n**Your current safety stance:** {m['plain_explanation']}")
        # 3. Default: "How should I proceed?" / Monthly plan / Gain vs Hold
        else:
            pnl = p["total_profit_or_loss_eur"]
            lines.append(
                f"Here is the clearest way to proceed for **{m['month']}** based on your numbers:"
            )
            lines.append(
                f"- **Your Portfolio Today:** **{p['total_value_eur']:,.2f} €** total "
                f"(**{pnl:+,.2f} €** / **{p['total_profit_or_loss_pct']:+.2f}%** overall)."
            )
            lines.append(f"- **This Month's Rule:** {m['plain_explanation']}")
            if m["suggested_splits"]:
                lines.append("\n**Suggested Step-by-Step Split for This Month:**")
                for s in m["suggested_splits"]:
                    lines.append(
                        f"- **{s['amount_eur']:,.2f} €** into **{s['name']} (`{s['symbol']}` — {s['wrapper']})** — *{s['when']}*"
                    )

        lines.append(
            "\n*(Tip: Add your free Google Gemini or OpenRouter key in **Settings** anytime to unlock open-ended AI conversation!)*"
        )
        return "\n".join(lines)

    async def ask(
        self,
        user_message: str,
        provider_override: str | None = None,
        model_override: str | None = None,
    ) -> dict[str, Any]:
        """Process a user question with full live application context and persist both turns."""
        clean_q = user_message.strip()
        if not clean_q:
            raise ValueError("Question cannot be empty.")

        prior_history = self.list_messages(limit=10)
        user_saved = self._save_message(role="user", content=clean_q)

        live_ctx = self.build_full_app_context(clean_q)
        llm = create_llm(
            self.settings, provider=provider_override, model=model_override
        )

        reply_text: str | None = None
        provider_used = "local_coach"

        if llm.is_configured():
            system_with_ctx = (
                f"{CHAT_COACH_SYSTEM_PROMPT}\n\n"
                f"=== COMPLETE LIVE APPLICATION CONTEXT (JSON) ===\n"
                f"{json.dumps(live_ctx, indent=2, ensure_ascii=False)}"
            )
            messages: list[LLMMessage] = [
                LLMMessage(role="system", content=system_with_ctx)
            ]
            for prev in prior_history[-8:]:
                role_val = "assistant" if prev["role"] == "assistant" else "user"
                messages.append(LLMMessage(role=role_val, content=prev["content"]))
            messages.append(LLMMessage(role="user", content=clean_q))

            try:
                resp = await llm.agenerate(messages)
                reply_text = resp.content.strip()
                provider_used = f"{resp.provider}:{resp.model}"
            except Exception:
                reply_text = None

        if not reply_text:
            reply_text = self._build_smart_local_reply(clean_q, live_ctx)

        assistant_saved = self._save_message(
            role="assistant",
            content=reply_text,
            provider=provider_used,
            metadata={
                "stance": live_ctx["this_month_plan"]["mode"],
                "total_budget_eur": live_ctx["this_month_plan"]["total_to_allocate_this_month_eur"],
            },
        )
        return {
            "user_message": user_saved,
            "assistant_message": assistant_saved,
            "provider_used": provider_used,
            "context_snapshot": {
                "stance": live_ctx["this_month_plan"]["mode"],
                "total_budget_eur": live_ctx["this_month_plan"]["total_to_allocate_this_month_eur"],
                "portfolio_value_eur": live_ctx["portfolio_overview"]["total_value_eur"],
            },
        }
