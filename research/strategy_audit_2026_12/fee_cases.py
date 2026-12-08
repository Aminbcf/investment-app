"""Memo §4 row 6, §5.1 and §6.4: realistic order fees on the live plan.

PEA brokerage at the 0.5% legal cap on the EUR 45 of monthly PEA tranches, plus four CTO
orders a month at EUR 1 or EUR 1.99.

Usage: python fee_cases.py [DATA_DIR]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CURRENT, LIVRET_ONLY, build_returns, data_dir, dca_static, full_period, init_script  # noqa: E402

import numpy as np  # noqa: E402

init_script()
R, _ = build_returns(data_dir())
full = full_period(R)
CUR = CURRENT
pea_fee = 0.005 * 45  # 4 PEA tranches totalling EUR 45, capped at 0.5% of order value
n = len(full) - 35
liv = np.array([dca_static(full.iloc[i:i + 36], LIVRET_ONLY)[0] for i in range(n)])
print("| Fee case (EUR 100/month) | Fees per month | Share of the EUR 80 invested | Full-period IRR | 36m median end value | 36m windows trailing Livret A |")
print("|---|---|---|---|---|---|")
for name, fee in [("No fees (free fractional plans everywhere)", 0.0),
                  ("PEA capped at 0.5% + 4 CTO orders at €1", pea_fee + 4 * 1.0),
                  ("PEA capped at 0.5% + 4 CTO orders at €1.99", pea_fee + 4 * 1.99)]:
    f, irr, _ = dca_static(full, CUR, fee=fee)
    fins = np.array([dca_static(full.iloc[i:i + 36], CUR, fee=fee)[0] for i in range(n)])
    print(f"| {name} | €{fee:.2f} | {fee/80:.1%} | {irr:+.2%} | €{np.median(fins):,.0f} | {np.mean(fins < liv - 1e-9):.0%} |")
