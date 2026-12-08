"""Memo §6.2: the engine's contribution rules replayed on 2014-2026 data.

Shows the gain-reinvestment blow-up (EUR 341,783 asked against EUR 14,900 planned)
and rolling 36-month windows for the rule sets.

Usage: python engine_replay.py [DATA_DIR]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import build_returns, data_dir, full_period, init_script, simulate  # noqa: E402

import numpy as np  # noqa: E402

init_script()
R, _ = build_returns(data_dir())
full = full_period(R)

print(f"## D. EUR 100/month from {full.index[0]:%b %Y} to {full.index[-1]:%b %Y} ({len(full)} months), no fees, fractional units")
print("| Rule set | Total contributed | Final value | Money-weighted return (IRR) | Max drawdown (TWR) | Months in Hold & Protect | Largest monthly budget | Cash share at end |")
print("|---|---|---|---|---|---|---|---|")
res_full = {}
for name, mode in [("App rules as implemented (25% of cumulative paper gain added every month)", "engine_implemented"),
                   ("App rules as documented intent (25% of the month's gain)", "engine_intended"),
                   ("Same pillars, constant monthly plan (no stance switching)", "constant"),
                   ("80% MSCI World + 20% Livret A, constant", "simple8020"),
                   ("100% Livret A", "livret")]:
    o = simulate(full, mode)
    res_full[mode] = o
    print(f"| {name} | €{o['contrib']:,.0f} | €{o['final']:,.0f} | {o['irr']:+.2%} | {o['maxdd']:.1%} | {o['hold']} | €{o['max_budget']:,.0f} | {o['cash_share']:.0%} |")
b = res_full["engine_implemented"]["budgets"]
print("\nImplemented-rule monthly budget path (EUR): "
      + ", ".join(f"{full.index[i]:%Y-%m}={b[i]:,.0f}" for i in range(0, len(b), 18))
      + f", {full.index[-1]:%Y-%m}={b[-1]:,.0f}")

print("\n## E. Rolling 36-month windows, EUR 100/month (EUR 3,600 contributed), all start months Jul-2014..Dec-2023")
print("| Rule set | Bear (5th pct) end value | Base (median) | Bull (95th pct) | Worst window | Worst-window IRR | Share of windows below Livret A |")
print("|---|---|---|---|---|---|---|")
starts = list(range(len(full) - 35))
liv = [simulate(full.iloc[i:i + 36], "livret")["final"] for i in starts]
for name, mode in [("App rules (documented intent)", "engine_intended"), ("Same pillars, constant plan", "constant"),
                   ("80% World + 20% Livret A", "simple8020"), ("100% Livret A", "livret")]:
    fins = []
    irrs = []
    for i in starts:
        o = simulate(full.iloc[i:i + 36], mode)
        fins.append(o["final"])
        irrs.append(o["irr"])
    fins = np.array(fins)
    irrs = np.array(irrs)
    k = int(np.argmin(fins))
    below = np.mean(fins < np.array(liv) - 1e-9)
    print(f"| {name} | €{np.percentile(fins,5):,.0f} | €{np.median(fins):,.0f} | €{np.percentile(fins,95):,.0f} | €{fins[k]:,.0f} (start {full.index[starts[k]]:%b %Y}) | {irrs[k]:+.1%} | {below:.0%} |")

print("\n## F. Cost of the Hold & Protect switch alone (EUR 100/month, full period)")
o1 = res_full["constant"]
o2 = res_full["engine_intended"]
print(f"constant plan IRR {o1['irr']:+.2%} vs app-intent IRR {o2['irr']:+.2%}; months in Hold & Protect: {o2['hold']} of {len(full)}")
