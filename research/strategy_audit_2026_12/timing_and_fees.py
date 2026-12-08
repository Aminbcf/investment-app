"""Memo §4 rows 5, 6, 8 and 9 and §6.2: entry timing, whole units, fee drag, Hold & Protect.

G  the engine's RSI/SMA entry rule vs investing on day one (CW8 daily closes)
H  can the live plan's tranches buy one whole unit? (prices: closes on 8 Dec 2026)
I  rolling 36-month IRR percentiles for the engine rule sets
J  2021-22 cohorts: cost of Hold & Protect
K  fee drag on the constant pillar plan

Usage: python timing_and_fees.py [DATA_DIR]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import build_returns, data_dir, full_period, init_script, read_close, simulate  # noqa: E402

import numpy as np  # noqa: E402

init_script()
D = data_dir()

# ---- G. Timing signal test on CW8 daily (app's RSI/SMA rule vs invest on day 1)
p = read_close(D, "CW8.PA", clean=False).loc["2014-06-01":"2026-11-30"]


def rsi(c, n=14):
    d = np.diff(c[-(n + 1):])
    g = np.where(d > 0, d, 0).mean()
    lo = np.where(d < 0, -d, 0).mean()
    if lo == 0:
        return 75.0 if g > 0 else 50.0
    return 100 - 100 / (1 + g / lo)


first_days = p.groupby([p.index.year, p.index.month]).head(1).index
units_a = units_b = 0.0
orders_a = orders_b = 0
counts = {"BUY_NOW": 0, "WAIT_FOR_PULLBACK": 0, "DCA_TRANCHES": 0}
pos = {d: i for i, d in enumerate(p.index)}
for d in first_days:
    i = pos[d]
    if i < 60 or i + 10 >= len(p):
        continue
    hist = p.values[:i + 1]
    price = hist[-1]
    c1d = (hist[-1] / hist[-2] - 1) * 100
    sma20 = hist[-20:].mean()
    sma50 = hist[-50:].mean()
    r = rsi(hist)
    # Same thresholds as market/market_data.py classify_timing_signal and the
    # tranche ratios in portfolio/manager.py (0.35 on WAIT, 0.5 on DCA_TRANCHES).
    if r >= 71 or c1d >= 3.8:
        sig, t1 = "WAIT_FOR_PULLBACK", 0.35
    elif r <= 37 or (price >= sma20 >= sma50 and r <= 63):
        sig, t1 = "BUY_NOW", 1.0
    else:
        sig, t1 = "DCA_TRANCHES", 0.5
    counts[sig] += 1
    units_a += 100 / price
    orders_a += 1
    units_b += 100 * t1 / price
    orders_b += 1
    if t1 < 1.0:
        units_b += 100 * (1 - t1) / p.values[i + 10]
        orders_b += 1
final_price = p.values[-1]
n = sum(counts.values())
print("## G. Entry-timing rule on MSCI World (CW8), EUR 100 on the first trading day of each month,", n, "months")
print("| Rule | Final value | Orders | Difference |\n|---|---|---|---|")
print(f"| Invest everything on day 1 | €{units_a*final_price:,.0f} | {orders_a} | — |")
print(f"| App timing rule (RSI/SMA, split tranches 10 trading days apart) | €{units_b*final_price:,.0f} | {orders_b} | {units_b/units_a-1:+.2%} |")
print("signal counts:", counts)

# ---- H. Fee drag and whole-unit feasibility of the live plan (EUR 100/month, balanced, FIRST_START)
# Closing prices on 8 Dec 2026 (fetch_data.py, _meta.json).
prices = {"MTA.PA": 128.51, "HLT.PA": 177.00, "ESE.PA": 33.99, "IQQI.DE": 36.48, "4GLD.DE": 111.86,
          "DCAM.PA": 6.24, "WPEA.PA": 7.05}
plan = [("MTA.PA", 20.0), ("HLT.PA", 25.0), ("ESE.PA", 20.0), ("IQQI.DE", 5.0), ("4GLD.DE", 10.0)]
print("\n## H. Live plan at 8-Dec-2026 prices: can the tranches buy one whole unit?")
print("| Line | Monthly amount | Tranche | Unit price | Whole units per tranche |\n|---|---|---|---|---|")
for sym, amt in plan:
    print(f"| {sym} | €{amt:.2f} | €{amt/2:.2f} | €{prices[sym]:.2f} | {int((amt/2)//prices[sym])} |")
for fee in (1.0, 1.99):
    orders = 2 * len(plan)
    print(f"order fee €{fee:.2f}: {orders} orders = €{orders*fee:.2f}/month = {orders*fee/80:.1%} of the €80 invested")

# ---- I. Rolling 36-month windows on IRR (apples to apples)
R, _ = build_returns(D)
full = full_period(R)
print("\n## I. Rolling 36-month windows: money-weighted return (IRR) percentiles")
print("| Rule set | 5th pct | Median | 95th pct | Worst |\n|---|---|---|---|---|")
for name, mode in [("App rules (documented intent)", "engine_intended"), ("Same pillars, constant plan", "constant"),
                   ("80% World + 20% Livret A", "simple8020"), ("100% Livret A", "livret")]:
    irrs = np.array([simulate(full.iloc[i:i + 36], mode)["irr"] for i in range(len(full) - 35)])
    print(f"| {name} | {np.percentile(irrs,5):+.1%} | {np.median(irrs):+.1%} | {np.percentile(irrs,95):+.1%} | {irrs.min():+.1%} |")

print("\n## J. Windows that start just before the 2022 rate shock (Hold & Protect activity)")
print("| Start | Months in Hold & Protect (of 36) | App IRR | Constant-plan IRR |\n|---|---|---|---|")
for st in ["2021-07", "2021-10", "2022-01", "2022-04"]:
    i = list(full.index.strftime("%Y-%m")).index(st)
    a = simulate(full.iloc[i:i + 36], "engine_intended")
    c = simulate(full.iloc[i:i + 36], "constant")
    print(f"| {st} | {a['hold']} | {a['irr']:+.2%} | {c['irr']:+.2%} |")

print("\n## K. Fee drag on the constant pillar plan, full period")
for fee in (0.0, 1.0, 1.99):
    o = simulate(full, "constant", fee_per_month=10 * fee)
    print(f"fee €{10*fee:.2f}/month -> IRR {o['irr']:+.2%}, final €{o['final']:,.0f} on €{o['contrib']:,.0f}")
