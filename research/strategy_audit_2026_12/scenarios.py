"""Memo §5.2, §5.3, §6.6 and §6.8: Bear / Base / Bull for EUR 100 a month over 36 months,
static statistics and shocks for every candidate mix, and the forward 36-month hurdles.

Bear / Base / Bull are the 5th percentile, median and 95th percentile end values over the
114 rolling 36-month windows starting Jul 2014 to Dec 2023 (EUR 3,600 contributed).

Usage: python scenarios.py [DATA_DIR]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CURRENT, GFC_SHOCK, LIVRET_ONLY, STAGFLATION_2027, build_returns, data_dir,  # noqa: E402
                    dca_static, full_period, init_script, shock_pnl)

import numpy as np  # noqa: E402

init_script()
R, _ = build_returns(data_dir())
full = full_period(R)
CUR = CURRENT
pea = 0.005 * 45  # PEA brokerage at the 0.5% cap on EUR 45 of monthly PEA orders
P = [("Current engine lines, no fees", CUR, 0.0),
     ("Current engine lines, CTO orders at €1", CUR, pea + 4 * 1.0),
     ("Current engine lines, CTO orders at €1.99", CUR, pea + 4 * 1.99),
     ("50/40/10 World/Livret A/gold", {"CW8 (MSCI World)": 50, "Livret A": 40, "4GLD (Gold in EUR)": 10}, 0.0),
     ("60/30/10", {"CW8 (MSCI World)": 60, "Livret A": 30, "4GLD (Gold in EUR)": 10}, 0.0),
     ("70/20/10", {"CW8 (MSCI World)": 70, "Livret A": 20, "4GLD (Gold in EUR)": 10}, 0.0),
     ("75/25 World/Livret A", {"CW8 (MSCI World)": 75, "Livret A": 25}, 0.0),
     ("100% Livret A", LIVRET_ONLY, 0.0)]
n = len(full) - 35
liv = np.array([dca_static(full.iloc[i:i + 36], LIVRET_ONLY)[0] for i in range(n)])
print(f"windows {n}: {full.index[0]:%b %Y} .. {full.index[n-1]:%b %Y}")
print("| Plan | fee/m | P5 | Median | P95 | Worst | worst start | below Livret | median IRR | full IRR | full final | full DD |")
for name, w, fee in P:
    res = [dca_static(full.iloc[i:i + 36], w, fee=fee) for i in range(n)]
    fins = np.array([r[0] for r in res])
    irrs = np.array([r[1] for r in res])
    k = int(np.argmin(fins))
    f, irr, dd = dca_static(full, w, fee=fee)
    print(f"| {name} | {fee:.2f} | {np.percentile(fins,5):,.0f} | {np.median(fins):,.0f} | {np.percentile(fins,95):,.0f} | {fins[k]:,.0f} | {full.index[k]:%b %Y} | {np.mean(fins < liv - 1e-9):.0%} | {np.median(irrs):+.1%} | {irr:+.2%} | {f:,.0f} | {dd:.1%} |")

# Static statistics and shocks on EUR 10,000 for every mix without fees.
y22 = {k: (1 + R[k].loc["2022"]).prod() - 1 for k in R.columns}
print("\n| Mix | CAGR | Vol | MaxDD | 2022 | 2022 replay €10k | GFC €10k | 2027 €10k |")
for name, w, _ in P:
    if "fees" in name or "€" in name:
        continue
    cols = list(w)
    wt = np.array([w[c] for c in cols]) / 100
    r = (R.loc[full.index, cols] * wt).sum(axis=1)
    ann = (1 + r).prod() ** (12 / len(r)) - 1
    vol = r.std() * np.sqrt(12)
    cw = (1 + r).cumprod()
    dd = (cw / cw.cummax() - 1).min()
    y = (1 + r.loc["2022"]).prod() - 1
    print(f"| {name} | {ann:+.1%} | {vol:.1%} | {dd:.1%} | {y:+.1%} | {shock_pnl(w, y22):+,.0f} |", end=" ")
    print(f"{shock_pnl(w, GFC_SHOCK):+,.0f} | {shock_pnl(w, STAGFLATION_2027):+,.0f} |")


def fv(rate):
    """Value after 36 months of EUR 100 paid at each month end, at an annual rate."""
    m = (1 + rate) ** (1 / 12) - 1
    v = 0.0
    for _ in range(36):
        v = v * (1 + m) + 100
    return v


# Forward 36-month hurdles at 8 Dec 2026 rates (memo §6.8).
for lab, r in [("Livret A 1.7%", 0.017), ("Livret A 2.5% (Feb-2027 projection)", 0.025),
               ("Fonds euros 2.6% gross, 17.2% PS", 0.026 * (1 - 0.172)), ("Fonds euros 2.6% gross", 0.026),
               ("OAT 10Y 4.44% held, coupons after PFU 31.4%", 0.0444 * (1 - 0.314)), ("OAT 10Y 4.44% gross", 0.0444)]:
    print(f"FV36 {lab}: €{fv(r):,.0f}")
