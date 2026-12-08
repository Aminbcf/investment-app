"""Memo §1, §4 rows 1, 2, 4 and 9 and Appendix A (A1, A2, A3, A10): the engine's
behaviour, demonstrated on a throwaway database.

Creates a new SQLite database in a temporary folder, so it never touches
data/runtime/. No network access: budgets are computed from stored prices.

A  Start Fresh, then an app restart: the demo portfolio comes back (A2)
B  First month with the live configuration (EUR 100, balanced): lines, wrappers, tranches
C  The same paper gain is added to the budget every month (A1)
D  Unheld tactical symbols are labelled PEA, including US-domiciled VOO (A3)
E  Hold & Protect: 60% of the budget to cash when the portfolio is at a loss (A10)

Usage, from the repository root so the app package is importable:
    uv run python research/strategy_audit_2026_12/engine_checks.py
"""

import sqlite3
import sys
import tempfile
from pathlib import Path

from investment_agent.db import StateDatabase
from investment_agent.portfolio.manager import PortfolioManager

STANCE = "   stance:"

sys.stdout.reconfigure(encoding="utf-8")


def count_holdings(p: Path) -> int:
    con = sqlite3.connect(str(p))
    try:
        return con.execute("select count(*) from holdings").fetchone()[0]
    finally:
        con.close()


db_path = Path(tempfile.mkdtemp(prefix="audit-engine-")) / "state.db"
pm = PortfolioManager(StateDatabase(db_path))

print("A. Start Fresh with the live configuration, then restart the app")
pm.reset_fresh_start(monthly_budget_eur=100.0, risk_profile="balanced", reinvest_gain_pct=25.0)
print("   holdings after Start Fresh:", count_holdings(db_path))
db = StateDatabase(db_path)  # what every app start does
print("   holdings after restart:", count_holdings(db_path))
pm = PortfolioManager(db)
s = pm.get_portfolio_summary()
print("   demo value", s["total_market_value"], "demo unrealized P&L", s["total_unrealized_pnl"])
plan = pm.divide_budget()
print(STANCE, plan.stance, "| base:", plan.base_monthly_budget, "| added from gains:",
      plan.reinvested_gain_amount, "| total budget:", plan.total_budget)

print("\nB. FIRST_START with the live config (EUR 100/month, balanced)")
pm.reset_fresh_start(monthly_budget_eur=100.0, risk_profile="balanced", reinvest_gain_pct=25.0)
p = pm.divide_budget()
print(STANCE, p.stance, "reserve%", p.reserve_pct, "max_single_position_pct", p.max_single_position_pct)
for a in p.allocations:
    print(f"   {a.symbol:10s} {a.wrapper:16s} {a.sleeve:15s} EUR {a.allocated_amount:7.2f}  "
          f"tranche1 {a.tranche_1_now:6.2f} tranche2 {a.tranche_2_staged:6.2f}")

print("\nC. Same gain counted every month (REINVESTING_GAINS uses cumulative unrealized P&L)")
pm.upsert_holding("CW8.PA", "Amundi MSCI World", "stocks_etfs", quantity=100, avg_cost=400.0,
                  current_price=500.0, wrapper="PEA")
for mk in ["2027-01", "2027-02", "2027-03"]:
    pm.set_monthly_budget(base_budget=100.0, month_key=mk)
    q = pm.divide_budget(month_key=mk)
    print(f"   {mk}: base {q.base_monthly_budget:.0f} + gain slice {q.reinvested_gain_amount:.0f} "
          f"= total {q.total_budget:.0f} (stance {q.stance})")

print("\nD. Tactical candidate wrapper labelling for instruments not yet held")
cands = [
    {"symbol": "4GLD.DE", "name": "Xetra-Gold", "asset_class": "commodities", "action": "HEDGE",
     "conviction": 0.8, "timing_signal": "BUY_NOW"},
    {"symbol": "MTA.PA", "name": "Euro Gov 1-3Y", "asset_class": "bonds_cash", "action": "HEDGE",
     "conviction": 0.7, "timing_signal": "BUY_NOW"},
    {"symbol": "VOO", "name": "Vanguard S&P 500 (US-domiciled)", "asset_class": "stocks_etfs", "action": "BUY",
     "conviction": 0.7, "timing_signal": "BUY_NOW"},
]
pm.update_budget_config(risk_profile="growth")
q = pm.divide_budget(tactical_candidates=cands, month_key="2027-03")
for a in q.allocations:
    if a.sleeve == "tactical_catalyst":
        print(f"   tactical {a.symbol:8s} labelled wrapper={a.wrapper:6s} EUR {a.allocated_amount:.2f}")

print("\nE. HOLD_PROTECT when the portfolio is at a loss")
pm.upsert_holding("CW8.PA", "Amundi MSCI World", "stocks_etfs", quantity=100, avg_cost=500.0,
                  current_price=450.0, wrapper="PEA")
pm.update_budget_config(risk_profile="balanced")
r = pm.divide_budget(month_key="2027-03")
print(STANCE, r.stance, "reserve%:", r.reserve_pct, "reserve EUR:", r.reserve_amount,
      "invested EUR:", r.deployable_amount)
