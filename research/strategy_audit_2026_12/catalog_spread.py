"""Memo §6.3 and Appendix B: catalogue-wide pillars, and the default mix without gold.

Usage: python catalog_spread.py [DATA_DIR]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CATALOGUE_SPREAD, CURRENT, build_returns, data_dir, full_period, init_script  # noqa: E402

import numpy as np  # noqa: E402

init_script()
R, _ = build_returns(data_dir())
full = full_period(R)
for name, w in [("catalog-wide", CATALOGUE_SPREAD), ("current default", CURRENT),
                ("current without gold (gold->Livret A)", {**CURRENT, "4GLD (Gold in EUR)": 0, "Livret A": 30})]:
    cols = [c for c in w if w[c] > 0]
    wt = np.array([w[c] for c in cols]) / 100
    r = (R.loc[full.index, cols] * wt).sum(axis=1)
    ann = (1 + r).prod() ** (12 / len(r)) - 1
    vol = r.std() * np.sqrt(12)
    cw = (1 + r).cumprod()
    dd = (cw / cw.cummax() - 1).min()
    y = (1 + r.loc["2022"]).prod() - 1
    print(f"{name}: CAGR {ann:+.1%} vol {vol:.1%} maxDD {dd:.1%} 2022 {y:+.1%}")
