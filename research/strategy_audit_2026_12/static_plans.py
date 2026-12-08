"""Memo §5.1, §5.3 and Appendix B: target-steering DCA plans, rolling windows, GFC
calibration and the shock scenarios on EUR 10,000.

L  EUR 100/month, Jul 2014 to Nov 2026, with and without order fees
M  rolling 36-month IRR percentiles and windows trailing the Livret A
N0 GFC returns (2 Jan 2008 to 9 Mar 2009) used to calibrate the GFC-style shock
N  shock scenarios on a EUR 10,000 portfolio

Usage: python static_plans.py [DATA_DIR]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CATALOGUE_SPREAD, CURRENT, GFC_SHOCK, LIVRET_ONLY, STAGFLATION_2027,  # noqa: E402
                    build_returns, data_dir, dca_static, full_period, init_script, read_close)

import numpy as np  # noqa: E402

init_script()
D = data_dir()
R, _ = build_returns(D)
full = full_period(R)

CUR = CURRENT
REC1 = {"CW8 (MSCI World)": 75, "Livret A": 25}
REC2 = {"CW8 (MSCI World)": 70, "Livret A": 20, "4GLD (Gold in EUR)": 10}
LIV = LIVRET_ONLY
print("## L. EUR 100/month, Jul-2014..Nov-2026, flows steer to target (no selling)")
print("| Plan | Monthly fees | Final value | IRR | Max drawdown |\n|---|---|---|---|---|")
for name, w, fee in [("Current pillars (default lines)", CUR, 0.0), ("Current pillars, 10 orders x €1", CUR, 10.0),
                     ("Current pillars, 10 orders x €1.99", CUR, 19.9),
                     ("Recommended: 75% World + 25% Livret A (free plan)", REC1, 0.0),
                     ("Recommended: 70% World + 20% Livret A + 10% gold", REC2, 0.0), ("100% Livret A", LIV, 0.0)]:
    f, i, dd = dca_static(full, w, fee=fee)
    print(f"| {name} | €{fee:.2f} | €{f:,.0f} | {i:+.2%} | {dd:.1%} |")

print("\n## M. Rolling 36-month windows (EUR 3,600 in): IRR percentiles and share of windows trailing 100% Livret A")
print("| Plan | 5th pct | Median | 95th pct | Worst | Windows below Livret A |\n|---|---|---|---|---|---|")
n = len(full) - 35
liv = np.array([dca_static(full.iloc[i:i + 36], LIV)[0] for i in range(n)])
for name, w, fee in [("Current pillars, no fees", CUR, 0.0), ("Current pillars, €10/month fees", CUR, 10.0),
                     ("Current pillars, €19.90/month fees", CUR, 19.9), ("Recommended 75/25, free plan", REC1, 0.0),
                     ("Recommended 70/20/10, free plan", REC2, 0.0)]:
    res = [dca_static(full.iloc[i:i + 36], w, fee=fee) for i in range(n)]
    fins = np.array([r[0] for r in res])
    irrs = np.array([r[1] for r in res])
    print(f"| {name} | {np.percentile(irrs,5):+.1%} | {np.median(irrs):+.1%} | {np.percentile(irrs,95):+.1%} | {irrs.min():+.1%} | {np.mean(fins < liv - 1e-9):.0%} |")


def ret_window(sym_file, a, b):
    s = read_close(D, sym_file, clean=False).loc[a:b]
    return s.iloc[-1] / s.iloc[0] - 1, s.index[0].date(), s.index[-1].date()


print("\n## N0. GFC calibration where Yahoo data exists (2 Jan 2008 -> 9 Mar 2009)")
for f in ["EXSA.DE", "EXV4.DE", "EXSG.DE", "WAT.PA", "IBGS.AS", "IBGM.AS", "IBGL.AS"]:
    r, a, b = ret_window(f, "2008-01-01", "2009-03-09")
    print(f"{f}: {r:+.1%} ({a} -> {b})")

y22 = {k: (1 + R[k].loc["2022"]).prod() - 1 for k in R.columns}
print("\n## N. Shock scenarios on a EUR 10,000 portfolio (EUR change)")
print("| Portfolio | 2022 replay (actual returns) | GFC-style crash (calibrated assumptions) | 2027 stagflation + French spread stress (assumptions) |\n|---|---|---|---|")
for name, w in [("Current pillars, default lines", CUR), ("Current pillars spread over all catalog lines", CATALOGUE_SPREAD),
                ("Recommended 75% World / 25% Livret A", REC1), ("Recommended 70/20/10 with gold", REC2)]:
    def pnl(sc):
        return sum(10000 * wt / 100 * sc[k] for k, wt in w.items())
    print(f"| {name} | €{pnl(y22):+,.0f} | €{pnl(GFC_SHOCK):+,.0f} | €{pnl(STAGFLATION_2027):+,.0f} |")
