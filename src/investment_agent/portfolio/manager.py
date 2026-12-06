"""Portfolio Manager, Start-Fresh Onboarding & 6-Pillar Stable EUR Budget Engine."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field

from investment_agent.db import StateDatabase, current_month_key, utc_now_iso
from investment_agent.market.catalog import RISK_PRESET_WEIGHTS, STABLE_DIVERSE_CATALOG
from investment_agent.market.market_data import AssetTechnicalSnapshot, MarketDataService

ASSET_CLASS_DEFAULT_ETF: dict[str, tuple[str, str, str]] = {
    "safe_cash": ("LIVRET-A", "Livret A / LDDS (Tax-Free French Savings)", "Livret A / LDDS"),
    "bonds_cash": ("MTA.PA", "Amundi Euro Gov Bond 1-3Y ETF (Short & Calm)", "Assurance-Vie"),
    "stable_equities": ("HLT.PA", "Amundi Europe 600 Healthcare ETF (Defensive)", "PEA"),
    "stocks_etfs": ("ESE.PA", "BNP Paribas Easy S&P 500 / Global Basket", "PEA"),
    "real_assets": ("IQQI.DE", "iShares Global Infrastructure ETF (EUR)", "CTO"),
    "commodities": ("4GLD.DE", "Xetra-Gold Physical ETC (EUR)", "CTO"),
    "forex_macro": ("CSH2.PA", "Amundi Smart Overnight Return EUR", "PEA"),
}

RISK_PROFILE_TACTICAL_SHARE: dict[str, float] = {
    "conservative": 0.15,
    "balanced": 0.30,
    "growth": 0.45,
    "tactical": 0.55,
}


class BudgetLineItem(BaseModel):
    """Concrete Euro allocation recommendation for a specific investment."""

    symbol: str
    name: str
    asset_class: str
    wrapper: str = "PEA"
    sleeve: str  # "reserve" | "core_rebalance" | "tactical_catalyst"
    allocated_amount: float
    share_of_budget_pct: float
    tranche_1_now: float
    tranche_2_staged: float
    timing_signal: str
    optimal_window: str
    rationale: str


class BudgetAllocationPlan(BaseModel):
    """Complete breakdown of this month's Euro budget (First Start, Gain Reinvest, or Hold)."""

    month_key: str = ""
    currency: str = "EUR"
    is_first_time_empty: bool = False
    base_monthly_budget: float = 0.0
    reference_gain: float = 0.0
    reinvest_gain_pct: float = 25.0
    reinvested_gain_amount: float = 0.0
    stance: str = "FIRST_START"  # "FIRST_START" | "REINVESTING_GAINS" | "HOLD_PROTECT"
    stance_explanation: str = ""
    total_budget: float
    monthly_contribution: float
    reserve_pct: float
    reserve_amount: float
    deployable_amount: float
    core_sleeve_amount: float
    tactical_sleeve_amount: float
    risk_profile: str
    max_single_position_pct: float
    allocations: list[BudgetLineItem] = Field(default_factory=list)
    guardrail_notes: list[str] = Field(default_factory=list)


class PortfolioManager:
    """Manages EUR holdings, Start-Fresh reset, French wrappers, and 6-pillar stable budgets."""

    def __init__(self, db: StateDatabase, market_service: MarketDataService | None = None) -> None:
        self.db = db
        self.market_service = market_service or MarketDataService()

    def get_catalog(self) -> list[dict[str, Any]]:
        return list(STABLE_DIVERSE_CATALOG)

    def reset_fresh_start(
        self,
        monthly_budget_eur: float = 500.0,
        risk_profile: str = "conservative",
        reinvest_gain_pct: float = 25.0,
    ) -> dict[str, Any]:
        """Clear all demo holdings, runs, alerts & chat so a first-time user starts cleanly at 0 €."""
        profile_key = risk_profile if risk_profile in RISK_PRESET_WEIGHTS else "conservative"
        weights = RISK_PRESET_WEIGHTS[profile_key]
        reserve_pct = 25.0 if profile_key == "conservative" else (20.0 if profile_key == "balanced" else 15.0)
        now = utc_now_iso()
        m_key = current_month_key()

        with self.db.connect() as conn:
            conn.execute("DELETE FROM holdings")
            conn.execute("DELETE FROM agent_runs")
            conn.execute("DELETE FROM notifications")
            conn.execute("DELETE FROM chat_messages")
            conn.execute("DELETE FROM monthly_budgets")

            conn.execute(
                """
                UPDATE budget_config
                SET total_budget = ?,
                    monthly_contribution = ?,
                    reinvest_gain_pct = ?,
                    emergency_reserve_pct = ?,
                    max_single_position_pct = 40.0,
                    risk_profile = ?,
                    target_weights_json = ?,
                    currency = 'EUR',
                    updated_at = ?
                WHERE id = 1
                """,
                (
                    float(monthly_budget_eur),
                    float(monthly_budget_eur),
                    float(reinvest_gain_pct),
                    reserve_pct,
                    profile_key,
                    json.dumps(weights),
                    now,
                ),
            )
            conn.execute(
                """
                INSERT INTO monthly_budgets (
                    month_key, base_budget, reinvest_gain_pct, realized_monthly_gain, notes, updated_at
                ) VALUES (?, ?, ?, NULL, 'Fresh first-time investor start', ?)
                """,
                (m_key, float(monthly_budget_eur), float(reinvest_gain_pct), now),
            )

        return {
            "portfolio": self.get_portfolio_summary(),
            "budget_plan": self.divide_budget().model_dump(),
        }

    def list_holdings(self) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM holdings ORDER BY (quantity * current_price) DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    def upsert_holding(
        self,
        symbol: str,
        name: str,
        asset_class: str,
        quantity: float,
        avg_cost: float,
        current_price: float | None = None,
        currency: str = "EUR",
        wrapper: str = "PEA",
        sector: str = "",
        notes: str = "",
    ) -> dict[str, Any]:
        sym = symbol.strip().upper()
        price = float(current_price if current_price is not None and current_price > 0 else avg_cost)
        now = utc_now_iso()
        with self.db.connect() as conn:
            conn.execute(
                """
                INSERT INTO holdings (
                    symbol, name, asset_class, wrapper, quantity, avg_cost,
                    current_price, currency, sector, notes, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(symbol) DO UPDATE SET
                    name = excluded.name,
                    asset_class = excluded.asset_class,
                    wrapper = excluded.wrapper,
                    quantity = excluded.quantity,
                    avg_cost = excluded.avg_cost,
                    current_price = excluded.current_price,
                    currency = excluded.currency,
                    sector = excluded.sector,
                    notes = excluded.notes,
                    updated_at = excluded.updated_at
                """,
                (
                    sym,
                    name.strip(),
                    asset_class,
                    wrapper.strip() or "PEA",
                    quantity,
                    avg_cost,
                    price,
                    currency,
                    sector,
                    notes,
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM holdings WHERE symbol = ?", (sym,)).fetchone()
            return dict(row) if row else {}

    def delete_holding(self, symbol: str) -> None:
        with self.db.connect() as conn:
            conn.execute("DELETE FROM holdings WHERE symbol = ?", (symbol.strip().upper(),))

    async def refresh_prices(self) -> dict[str, AssetTechnicalSnapshot]:
        """Fetch live market prices & timing metrics and update SQLite holdings."""
        holdings = self.list_holdings()
        sym_map = {h["symbol"]: float(h["current_price"] or h["avg_cost"] or 100.0) for h in holdings}
        for ac_sym, _, _ in ASSET_CLASS_DEFAULT_ETF.values():
            sym_map.setdefault(ac_sym, 100.0)

        snapshots = await self.market_service.get_snapshots(sym_map)
        now = utc_now_iso()
        with self.db.connect() as conn:
            for h in holdings:
                snap = snapshots.get(h["symbol"])
                if snap and snap.current_price > 0:
                    conn.execute(
                        "UPDATE holdings SET current_price = ?, updated_at = ? WHERE symbol = ?",
                        (snap.current_price, now, h["symbol"]),
                    )
        return snapshots

    def get_budget_config(self) -> dict[str, Any]:
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM budget_config WHERE id = 1").fetchone()
            if not row:
                raise RuntimeError("budget_config missing seed row.")
            d = dict(row)
            d["target_weights"] = json.loads(d.pop("target_weights_json", "{}"))
            d.setdefault("reinvest_gain_pct", 25.0)
            return d

    def get_monthly_budget(self, month_key: str | None = None) -> dict[str, Any]:
        m_key = month_key or current_month_key()
        cfg = self.get_budget_config()
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM monthly_budgets WHERE month_key = ?", (m_key,)
            ).fetchone()
            if not row:
                now = utc_now_iso()
                conn.execute(
                    """
                    INSERT INTO monthly_budgets (
                        month_key, base_budget, reinvest_gain_pct, realized_monthly_gain, notes, updated_at
                    ) VALUES (?, ?, ?, NULL, '', ?)
                    """,
                    (
                        m_key,
                        float(cfg["monthly_contribution"] or cfg["total_budget"]),
                        float(cfg.get("reinvest_gain_pct", 25.0)),
                        now,
                    ),
                )
                row = conn.execute(
                    "SELECT * FROM monthly_budgets WHERE month_key = ?", (m_key,)
                ).fetchone()
            return dict(row) if row else {}

    def list_monthly_budgets(self, limit: int = 12) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM monthly_budgets ORDER BY month_key DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def set_monthly_budget(
        self,
        base_budget: float,
        month_key: str | None = None,
        reinvest_gain_pct: float | None = None,
        realized_monthly_gain: float | None = None,
        clear_manual_gain: bool = False,
        notes: str = "",
    ) -> dict[str, Any]:
        m_key = month_key or current_month_key()
        existing = self.get_monthly_budget(m_key)
        r_pct = float(
            reinvest_gain_pct
            if reinvest_gain_pct is not None
            else existing.get("reinvest_gain_pct", 25.0)
        )
        gain_val = (
            None
            if clear_manual_gain
            else (
                float(realized_monthly_gain)
                if realized_monthly_gain is not None
                else existing.get("realized_monthly_gain")
            )
        )
        now = utc_now_iso()
        with self.db.connect() as conn:
            conn.execute(
                """
                INSERT INTO monthly_budgets (
                    month_key, base_budget, reinvest_gain_pct, realized_monthly_gain, notes, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(month_key) DO UPDATE SET
                    base_budget = excluded.base_budget,
                    reinvest_gain_pct = excluded.reinvest_gain_pct,
                    realized_monthly_gain = excluded.realized_monthly_gain,
                    notes = excluded.notes,
                    updated_at = excluded.updated_at
                """,
                (m_key, float(base_budget), r_pct, gain_val, notes, now),
            )
            if m_key == current_month_key():
                conn.execute(
                    """
                    UPDATE budget_config
                    SET total_budget = ?, monthly_contribution = ?, reinvest_gain_pct = ?, updated_at = ?
                    WHERE id = 1
                    """,
                    (float(base_budget), float(base_budget), r_pct, now),
                )
        return self.get_monthly_budget(m_key)

    def update_budget_config(
        self,
        total_budget: float | None = None,
        monthly_contribution: float | None = None,
        reinvest_gain_pct: float | None = None,
        emergency_reserve_pct: float | None = None,
        max_single_position_pct: float | None = None,
        risk_profile: str | None = None,
        target_weights: dict[str, float] | None = None,
        currency: str | None = None,
        apply_risk_preset: bool = False,
    ) -> dict[str, Any]:
        current = self.get_budget_config()
        resolved_risk = str(risk_profile or current["risk_profile"])
        if apply_risk_preset and resolved_risk in RISK_PRESET_WEIGHTS and target_weights is None:
            new_weights = dict(RISK_PRESET_WEIGHTS[resolved_risk])
        else:
            new_weights = target_weights if target_weights is not None else current["target_weights"]

        weight_sum = sum(float(v) for v in new_weights.values())
        if weight_sum > 0 and abs(weight_sum - 100.0) > 0.5:
            new_weights = {
                k: round((float(v) / weight_sum) * 100.0, 2) for k, v in new_weights.items()
            }

        base_b = float(
            total_budget
            if total_budget is not None
            else (
                monthly_contribution
                if monthly_contribution is not None
                else current["total_budget"]
            )
        )
        m_contrib = float(
            monthly_contribution
            if monthly_contribution is not None
            else (total_budget if total_budget is not None else current["monthly_contribution"])
        )
        r_gain = float(
            reinvest_gain_pct
            if reinvest_gain_pct is not None
            else current.get("reinvest_gain_pct", 25.0)
        )

        updated = {
            "total_budget": base_b,
            "monthly_contribution": m_contrib,
            "reinvest_gain_pct": r_gain,
            "emergency_reserve_pct": float(
                emergency_reserve_pct
                if emergency_reserve_pct is not None
                else current["emergency_reserve_pct"]
            ),
            "max_single_position_pct": float(
                max_single_position_pct
                if max_single_position_pct is not None
                else current["max_single_position_pct"]
            ),
            "risk_profile": resolved_risk,
            "target_weights": new_weights,
            "currency": str(currency or current["currency"] or "EUR"),
        }
        now = utc_now_iso()
        with self.db.connect() as conn:
            conn.execute(
                """
                UPDATE budget_config
                SET total_budget = ?,
                    monthly_contribution = ?,
                    reinvest_gain_pct = ?,
                    emergency_reserve_pct = ?,
                    max_single_position_pct = ?,
                    risk_profile = ?,
                    target_weights_json = ?,
                    currency = ?,
                    updated_at = ?
                WHERE id = 1
                """,
                (
                    updated["total_budget"],
                    updated["monthly_contribution"],
                    updated["reinvest_gain_pct"],
                    updated["emergency_reserve_pct"],
                    updated["max_single_position_pct"],
                    updated["risk_profile"],
                    json.dumps(updated["target_weights"]),
                    updated["currency"],
                    now,
                ),
            )
            conn.execute(
                """
                INSERT INTO monthly_budgets (
                    month_key, base_budget, reinvest_gain_pct, realized_monthly_gain, notes, updated_at
                ) VALUES (?, ?, ?, NULL, '', ?)
                ON CONFLICT(month_key) DO UPDATE SET
                    base_budget = excluded.base_budget,
                    reinvest_gain_pct = excluded.reinvest_gain_pct,
                    updated_at = excluded.updated_at
                """,
                (current_month_key(), base_b, r_gain, now),
            )
        return self.get_budget_config()

    def get_portfolio_summary(self) -> dict[str, Any]:
        holdings = self.list_holdings()
        budget_cfg = self.get_budget_config()
        monthly_rec = self.get_monthly_budget()
        target_weights: dict[str, float] = budget_cfg["target_weights"]

        total_value = 0.0
        total_cost = 0.0
        enriched: list[dict[str, Any]] = []
        class_values: dict[str, float] = {
            "safe_cash": 0.0,
            "bonds_cash": 0.0,
            "stable_equities": 0.0,
            "stocks_etfs": 0.0,
            "real_assets": 0.0,
            "commodities": 0.0,
        }
        wrapper_values: dict[str, float] = {}

        for h in holdings:
            qty = float(h["quantity"])
            cost = float(h["avg_cost"])
            price = float(h["current_price"] or cost)
            mkt_val = round(qty * price, 2)
            cost_val = round(qty * cost, 2)
            pnl = round(mkt_val - cost_val, 2)
            pnl_pct = round(((mkt_val - cost_val) / cost_val) * 100.0, 2) if cost_val > 0 else 0.0

            total_value += mkt_val
            total_cost += cost_val
            ac = str(h["asset_class"])
            class_values[ac] = class_values.get(ac, 0.0) + mkt_val
            w_name = str(h.get("wrapper") or "PEA")
            wrapper_values[w_name] = round(wrapper_values.get(w_name, 0.0) + mkt_val, 2)

            enriched.append(
                {
                    **h,
                    "wrapper": w_name,
                    "market_value": mkt_val,
                    "cost_basis_total": cost_val,
                    "unrealized_pnl": pnl,
                    "unrealized_pnl_pct": pnl_pct,
                }
            )

        for item in enriched:
            item["weight_pct"] = (
                round((item["market_value"] / total_value) * 100.0, 2) if total_value > 0 else 0.0
            )

        asset_class_breakdown: list[dict[str, Any]] = []
        all_classes = list(dict.fromkeys([*class_values.keys(), *target_weights.keys()]))
        for ac in all_classes:
            val = round(class_values.get(ac, 0.0), 2)
            actual_pct = round((val / total_value) * 100.0, 2) if total_value > 0 else 0.0
            target_pct = float(target_weights.get(ac, 0.0))
            if val == 0.0 and target_pct == 0.0:
                continue
            drift_pct = round(actual_pct - target_pct, 2) if total_value > 0 else round(-target_pct, 2)
            asset_class_breakdown.append(
                {
                    "asset_class": ac,
                    "market_value": val,
                    "actual_pct": actual_pct,
                    "target_pct": target_pct,
                    "drift_pct": drift_pct,
                }
            )

        total_pnl = round(total_value - total_cost, 2)
        total_pnl_pct = round((total_pnl / total_cost) * 100.0, 2) if total_cost > 0 else 0.0

        return {
            "currency": budget_cfg["currency"],
            "is_empty": len(enriched) == 0 or total_value <= 0.0,
            "total_market_value": round(total_value, 2),
            "total_cost_basis": round(total_cost, 2),
            "total_unrealized_pnl": total_pnl,
            "total_unrealized_pnl_pct": total_pnl_pct,
            "holdings": enriched,
            "wrapper_breakdown": wrapper_values,
            "asset_class_breakdown": asset_class_breakdown,
            "budget_config": budget_cfg,
            "monthly_budget": monthly_rec,
        }

    def divide_budget(
        self,
        tactical_candidates: list[dict[str, Any]] | None = None,
        snapshots: dict[str, AssetTechnicalSnapshot] | None = None,
        month_key: str | None = None,
    ) -> BudgetAllocationPlan:
        """Compute monthly EUR budget across First-Start, Gain-Reinvestment, or Hold-Protect."""
        summary = self.get_portfolio_summary()
        cfg = summary["budget_config"]
        monthly_rec = self.get_monthly_budget(month_key)
        snapshots = snapshots or {}

        m_key = str(monthly_rec.get("month_key") or current_month_key())
        base_budget = float(monthly_rec.get("base_budget") or cfg["total_budget"])
        reinvest_pct = float(
            monthly_rec.get("reinvest_gain_pct")
            if monthly_rec.get("reinvest_gain_pct") is not None
            else cfg.get("reinvest_gain_pct", 25.0)
        )
        manual_gain = monthly_rec.get("realized_monthly_gain")
        is_empty_portfolio = bool(summary.get("is_empty"))
        reference_gain = round(
            float(manual_gain) if manual_gain is not None else float(summary["total_unrealized_pnl"]),
            2,
        )

        currency = str(cfg["currency"] or "EUR")
        sym_cur = "€" if currency == "EUR" else currency

        # -------------------------------------------------------------------
        # THREE INTUITIVE MODES: FIRST_START | REINVESTING_GAINS | HOLD_PROTECT
        # -------------------------------------------------------------------
        if is_empty_portfolio and manual_gain is None:
            stance = "FIRST_START"
            reinvested_gain_amount = 0.0
            total_budget = round(base_budget, 2)
            effective_reserve_pct = float(cfg["emergency_reserve_pct"])
            stance_explanation = (
                f"Welcome to your fresh start! Since your portfolio is at 0,00 {sym_cur}, "
                f"we first put {effective_reserve_pct:.0f}% into your tax-free Livret A / Euro safety cushion, "
                f"then spread the rest gently across calm, well-diversified investments for stabler growth."
            )
        elif reference_gain > 0 and reinvest_pct > 0:
            stance = "REINVESTING_GAINS"
            reinvested_gain_amount = round(reference_gain * (reinvest_pct / 100.0), 2)
            total_budget = round(base_budget + reinvested_gain_amount, 2)
            effective_reserve_pct = float(cfg["emergency_reserve_pct"])
            stance_explanation = (
                f"You are currently in profit (+{reference_gain:,.2f} {sym_cur})! "
                f"We added {reinvest_pct:.0f}% of those gains (+{reinvested_gain_amount:,.2f} {sym_cur}) "
                f"to your {base_budget:,.2f} {sym_cur} monthly budget, giving {total_budget:,.2f} {sym_cur} "
                f"to invest this month while keeping the rest of your profit protected."
            )
        else:
            stance = "HOLD_PROTECT"
            reinvested_gain_amount = 0.0
            total_budget = round(base_budget, 2)
            effective_reserve_pct = max(float(cfg["emergency_reserve_pct"]), 60.0)
            stance_explanation = (
                f"Your investments are currently at {reference_gain:+,.2f} {sym_cur} (not in profit right now). "
                f"Gain reinvestment is paused (0 {sym_cur} added) and Hold & Protect mode is active: "
                f"keep existing investments steady without selling, and hold {effective_reserve_pct:.0f}% of this month's "
                f"budget safely in Livret A / Euro cash until conditions recover."
            )

        max_pos_pct = float(cfg["max_single_position_pct"])
        risk_profile = str(cfg["risk_profile"]).lower()

        reserve_amount = round(total_budget * (effective_reserve_pct / 100.0), 2)
        deployable = round(max(0.0, total_budget - reserve_amount), 2)

        tactical_share = (
            0.0
            if stance in {"HOLD_PROTECT", "FIRST_START"}
            else RISK_PROFILE_TACTICAL_SHARE.get(risk_profile, 0.30)
        )
        if not tactical_candidates:
            tactical_share = 0.0
        tactical_sleeve = round(deployable * tactical_share, 2)
        core_sleeve = round(deployable - tactical_sleeve, 2)

        total_future_nav = float(summary["total_market_value"]) + total_budget
        max_single_dollar_cap = max((max_pos_pct / 100.0) * total_future_nav, total_budget * 0.45)
        current_holding_val = {
            h["symbol"]: float(h["market_value"]) for h in summary["holdings"]
        }
        holding_wrapper = {
            h["symbol"]: str(h.get("wrapper") or "PEA") for h in summary["holdings"]
        }

        allocations: list[BudgetLineItem] = []
        guardrail_notes: list[str] = []

        # 1. Safety Cushion (Livret A / LDDS / Euro Cash)
        if reserve_amount > 0:
            allocations.append(
                BudgetLineItem(
                    symbol="LIVRET-A",
                    name="Livret A / LDDS (Tax-Free Safety Cushion)",
                    asset_class="safe_cash",
                    wrapper="Livret A / LDDS",
                    sleeve="reserve",
                    allocated_amount=reserve_amount,
                    share_of_budget_pct=round((reserve_amount / total_budget) * 100.0, 2)
                    if total_budget > 0
                    else 0.0,
                    tranche_1_now=reserve_amount,
                    tranche_2_staged=0.0,
                    timing_signal="HOLD" if stance == "HOLD_PROTECT" else "BUY_NOW",
                    optimal_window=(
                        "Keep safely on standby in Livret A / Euro cash while market is down"
                        if stance == "HOLD_PROTECT"
                        else "Set aside immediately in your guaranteed tax-free Livret A / LDDS"
                    ),
                    rationale=(
                        f"Hold & Protect safety cushion ({effective_reserve_pct:.0f}% kept safe while not in profit)."
                        if stance == "HOLD_PROTECT"
                        else f"Guaranteed {effective_reserve_pct:.0f}% Euro safety cushion with zero risk of loss."
                    ),
                )
            )

        # 2. Smart Opportunities Sleeve (when profitable & news highlights an opportunity)
        overflow_to_core = 0.0
        if tactical_sleeve > 0 and tactical_candidates:
            actionable = [
                c
                for c in tactical_candidates
                if str(c.get("action", "BUY")).upper() in {"BUY", "ACCUMULATE_DCA", "HEDGE"}
            ]
            if not actionable:
                overflow_to_core += tactical_sleeve
                tactical_sleeve = 0.0
            else:
                weights = [max(0.15, float(c.get("conviction", 0.6))) for c in actionable]
                w_sum = sum(weights)
                for cand, w in zip(actionable, weights):
                    sym = str(cand.get("symbol", "HLT.PA")).upper()
                    raw_amt = round(tactical_sleeve * (w / w_sum), 2)
                    headroom = max(0.0, max_single_dollar_cap - current_holding_val.get(sym, 0.0))
                    if raw_amt > headroom and sym not in {"LIVRET-A", "FONDS-EURO", "CSH2.PA"}:
                        clipped = round(headroom, 2)
                        overflow_to_core += round(raw_amt - clipped, 2)
                        guardrail_notes.append(
                            f"Capped {sym} at {clipped:,.2f} € to keep your investments well-spread."
                        )
                        raw_amt = clipped

                    if raw_amt <= 0:
                        continue

                    current_holding_val[sym] = current_holding_val.get(sym, 0.0) + raw_amt
                    snap = snapshots.get(sym)
                    sig = str(
                        cand.get("timing_signal")
                        or (snap.timing_signal if snap else "DCA_TRANCHES")
                    )
                    t1_ratio = (
                        1.0
                        if sig == "BUY_NOW"
                        else (0.30 if sig == "WAIT_FOR_PULLBACK" else 0.50)
                    )
                    t1 = round(raw_amt * t1_ratio, 2)
                    t2 = round(raw_amt - t1, 2)

                    allocations.append(
                        BudgetLineItem(
                            symbol=sym,
                            name=str(cand.get("name") or sym),
                            asset_class=str(cand.get("asset_class") or "stable_equities"),
                            wrapper=holding_wrapper.get(sym, "PEA"),
                            sleeve="tactical_catalyst",
                            allocated_amount=raw_amt,
                            share_of_budget_pct=round((raw_amt / total_budget) * 100.0, 2)
                            if total_budget > 0
                            else 0.0,
                            tranche_1_now=t1,
                            tranche_2_staged=t2,
                            timing_signal=sig,
                            optimal_window=str(
                                cand.get("optimal_window")
                                or (snap.timing_summary if snap else "Half now, half in 2 weeks")
                            ),
                            rationale=str(
                                cand.get("rationale")
                                or "Highlighted by recent market news and past history."
                            ),
                        )
                    )

        core_sleeve = round(core_sleeve + overflow_to_core, 2)

        # 3. Diversified Stable Core Sleeve (spreads across non-cash pillars)
        if core_sleeve > 0:
            tw = {
                k: float(v)
                for k, v in cfg["target_weights"].items()
                if k != "safe_cash" and float(v) > 0
            }
            if not tw:
                tw = {"bonds_cash": 40.0, "stable_equities": 35.0, "stocks_etfs": 15.0, "commodities": 10.0}

            breakdown_by_ac = {b["asset_class"]: b for b in summary["asset_class_breakdown"]}
            underweights = [
                (ac, abs(float(breakdown_by_ac[ac]["drift_pct"])))
                for ac in tw
                if ac in breakdown_by_ac and float(breakdown_by_ac[ac]["drift_pct"]) < -0.5
            ]

            if underweights and not is_empty_portfolio:
                gap_sum = sum(g for _, g in underweights)
                class_splits = [
                    (ac, round(core_sleeve * (g / gap_sum), 2)) for ac, g in underweights
                ]
            else:
                tw_sum = sum(tw.values()) or 100.0
                class_splits = [
                    (ac, round(core_sleeve * (w / tw_sum), 2)) for ac, w in tw.items()
                ]

            if class_splits:
                allocated_so_far = sum(amt for _, amt in class_splits[:-1])
                last_ac, _ = class_splits[-1]
                class_splits[-1] = (last_ac, round(max(0.0, core_sleeve - allocated_so_far), 2))

            for ac, amt in class_splits:
                if amt <= 0:
                    continue
                default_sym, default_name, default_wrap = ASSET_CLASS_DEFAULT_ETF.get(
                    ac, ("HLT.PA", "Amundi Europe 600 Healthcare ETF", "PEA")
                )
                chosen_sym, chosen_name, chosen_wrap = default_sym, default_name, default_wrap
                for h in summary["holdings"]:
                    if h["asset_class"] == ac:
                        if current_holding_val.get(h["symbol"], 0.0) + amt <= max_single_dollar_cap:
                            chosen_sym = h["symbol"]
                            chosen_name = h["name"]
                            chosen_wrap = str(h.get("wrapper") or default_wrap)
                            break

                snap = snapshots.get(chosen_sym)
                sig = (
                    "DCA_TRANCHES"
                    if stance in {"HOLD_PROTECT", "FIRST_START"}
                    else (snap.timing_signal if snap else "DCA_TRANCHES")
                )
                t1_ratio = (
                    1.0 if sig == "BUY_NOW" else (0.35 if sig == "WAIT_FOR_PULLBACK" else 0.50)
                )
                t1 = round(amt * t1_ratio, 2)
                t2 = round(amt - t1, 2)
                allocations.append(
                    BudgetLineItem(
                        symbol=chosen_sym,
                        name=chosen_name,
                        asset_class=ac,
                        wrapper=chosen_wrap,
                        sleeve="core_rebalance",
                        allocated_amount=amt,
                        share_of_budget_pct=round((amt / total_budget) * 100.0, 2)
                        if total_budget > 0
                        else 0.0,
                        tranche_1_now=t1,
                        tranche_2_staged=t2,
                        timing_signal=sig,
                        optimal_window=snap.timing_summary
                        if snap
                        else "Invest calmly in 2 steps over the month",
                        rationale=(
                            "Gentle first-time building block for calmer, diversified long-term stability."
                            if stance == "FIRST_START"
                            else "Steady monthly contribution keeping your savings diversified."
                        ),
                    )
                )

        tactical_actual = round(
            sum(a.allocated_amount for a in allocations if a.sleeve == "tactical_catalyst"), 2
        )
        core_actual = round(
            sum(a.allocated_amount for a in allocations if a.sleeve == "core_rebalance"), 2
        )

        return BudgetAllocationPlan(
            month_key=m_key,
            currency=currency,
            is_first_time_empty=is_empty_portfolio,
            base_monthly_budget=base_budget,
            reference_gain=reference_gain,
            reinvest_gain_pct=reinvest_pct,
            reinvested_gain_amount=reinvested_gain_amount,
            stance=stance,
            stance_explanation=stance_explanation,
            total_budget=total_budget,
            monthly_contribution=base_budget,
            reserve_pct=effective_reserve_pct,
            reserve_amount=reserve_amount,
            deployable_amount=deployable,
            core_sleeve_amount=core_actual,
            tactical_sleeve_amount=tactical_actual,
            risk_profile=risk_profile,
            max_single_position_pct=max_pos_pct,
            allocations=allocations,
            guardrail_notes=guardrail_notes,
        )
