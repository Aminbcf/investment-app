"""Memo §5.1 and §7.1: the "Balanced-simple" candidates against the current pillars.

Usage: python risk_matched.py [DATA_DIR]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CURRENT, GFC_SHOCK, STAGFLATION_2027, build_returns, data_dir, dca_static,  # noqa: E402
                    full_period, init_script, shock_pnl)

import numpy as np  # noqa: E402

init_script()
R, _ = build_returns(data_dir())
full = full_period(R)


def stats(r):
    ann = (1 + r).prod() ** (12 / len(r)) - 1
    vol = r.std() * np.sqrt(12)
    w = (1 + r).cumprod()
    dd = (w / w.cummax() - 1).min()
    return ann, vol, dd, (1 + r.loc["2022"]).prod() - 1


MIX = {
    "Current pillars (default lines)": CURRENT,
    "Balanced-simple 50/40/10 (World / Livret A / gold)": {"CW8 (MSCI World)": 50, "Livret A": 40, "4GLD (Gold in EUR)": 10},
    "Balanced-simple 60/30/10": {"CW8 (MSCI World)": 60, "Livret A": 30, "4GLD (Gold in EUR)": 10},
    "Balanced-simple 50/25/15/10 (World / Livret A / gov 1-3Y / gold)": {
        "CW8 (MSCI World)": 50, "Livret A": 25, "MTA (Euro gov 1-3Y)": 15, "4GLD (Gold in EUR)": 10},
}
print("| Mix | CAGR (static) | Vol | Max DD | 2022 | DCA IRR EUR 100/m | 36m windows: median IRR | 36m worst IRR | GFC-style on EUR 10k | 2027 stress on EUR 10k |")
print("|---|---|---|---|---|---|---|---|---|---|")
n = len(full) - 35
for name, w in MIX.items():
    cols = list(w)
    wt = np.array([w[c] for c in cols]) / 100
    r = (R.loc[full.index, cols] * wt).sum(axis=1)
    ann, vol, dd, y22 = stats(r)
    f, irr, _ = dca_static(full, w)
    irrs = np.array([dca_static(full.iloc[i:i + 36], w)[1] for i in range(n)])
    g = shock_pnl(w, GFC_SHOCK)
    s = shock_pnl(w, STAGFLATION_2027)
    print(f"| {name} | {ann:+.1%} | {vol:.1%} | {dd:.1%} | {y22:+.1%} | {irr:+.2%} | {np.median(irrs):+.1%} | {irrs.min():+.1%} | €{g:+,.0f} | €{s:+,.0f} |")
