"""Memo §6.3 and §6.6: instrument risk, correlation with MSCI World, static mixes.

Usage: python instruments.py [DATA_DIR]
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import INSTR, build_returns, data_dir, init_script  # noqa: E402

import numpy as np  # noqa: E402

init_script()
R, daily = build_returns(data_dir())


def stats(r):
    r = r.dropna()
    ann = (1 + r).prod() ** (12 / len(r)) - 1
    vol = r.std() * math.sqrt(12)
    w = (1 + r).cumprod()
    dd = (w / w.cummax() - 1).min()
    y22 = (1 + r.loc["2022"]).prod() - 1 if len(r.loc["2022"]) else float("nan")
    roll12 = (1 + r).rolling(12).apply(np.prod, raw=True) - 1
    return ann, vol, dd, y22, roll12.min()


print("## A. Instrument risk, Jun-2014..Nov-2026, monthly total return in EUR (Yahoo adjusted closes)")
print("| Instrument | CAGR | Vol (ann.) | Max DD (monthly) | 2022 | Worst 12m | 2026 YTD (to 8 Dec) |")
print("|---|---|---|---|---|---|---|")
for k in list(INSTR) + ["Livret A"]:
    ann, vol, dd, y22, w12 = stats(R[k])
    if k == "Livret A":
        ytd = "≈1.4%"
    else:
        s = daily[k]
        base = s.loc[:"2025-12-31"].iloc[-1]
        ytd = f"{s.iloc[-1]/base-1:+.1%}"
    print(f"| {k} | {ann:+.1%} | {vol:.1%} | {dd:.1%} | {y22:+.1%} | {w12:+.1%} | {ytd} |")

print("\n## B. Correlation with MSCI World (CW8), monthly")
print("| Instrument | 2014-2026 | 2022 only | 2026 only |")
print("|---|---|---|---|")
for k in INSTR:
    if k.startswith("CW8"):
        continue
    c_all = R[k].corr(R["CW8 (MSCI World)"])
    c22 = R[k].loc["2022"].corr(R["CW8 (MSCI World)"].loc["2022"])
    c26 = R[k].loc["2026"].corr(R["CW8 (MSCI World)"].loc["2026"])
    print(f"| {k} | {c_all:+.2f} | {c22:+.2f} | {c26:+.2f} |")


def mix(weights):
    cols = list(weights)
    w = np.array([weights[c] for c in cols]) / 100
    return (R[cols] * w).sum(axis=1)


MIXES = {
    "App 'balanced' as the engine buys it (default line per pillar)": {
        "Livret A": 20, "MTA (Euro gov 1-3Y)": 20, "HLT (Europe healthcare)": 25,
        "ESE (S&P 500 in EUR)": 20, "IQQI (Global infra)": 5, "4GLD (Gold in EUR)": 10},
    "App 'balanced', pillars spread over all catalog lines (MTH=25+Y)": {
        "Livret A": 20, "MTA (Euro gov 1-3Y)": 20 / 3, "MTH (Euro gov 25+Y, actual ticker)": 20 / 3,
        "IEAC (EUR IG corp)": 20 / 3, "EUN0 (Europe min vol, actual)": 25 / 4, "SEL (Euro Stoxx Sel Div 30)": 25 / 4,
        "HLT (Europe healthcare)": 25 / 4, "WAT (Water)": 25 / 4, "MEUD (Stoxx Europe 600)": 20 / 3,
        "CW8 (MSCI World)": 20 / 3, "ESE (S&P 500 in EUR)": 20 / 3, "IQQI (Global infra)": 2.5,
        "PMEH (Europe real estate)": 2.5, "4GLD (Gold in EUR)": 10},
    "Simple: 60% MSCI World + 40% Livret A": {"CW8 (MSCI World)": 60, "Livret A": 40},
    "Simple: 60% MSCI World + 25% Euro gov 1-3Y + 15% Livret A": {
        "CW8 (MSCI World)": 60, "MTA (Euro gov 1-3Y)": 25, "Livret A": 15},
    "Simple: 80% MSCI World + 20% Livret A": {"CW8 (MSCI World)": 80, "Livret A": 20},
    "100% Livret A": {"Livret A": 100},
}
print("\n## C. Static mixes, monthly rebalanced, Jun-2014..Nov-2026")
print("| Mix | CAGR | Vol | Max DD | 2022 | Worst 12m |")
print("|---|---|---|---|---|---|")
for name, w in MIXES.items():
    ann, vol, dd, y22, w12 = stats(mix(w))
    print(f"| {name} | {ann:+.1%} | {vol:.1%} | {dd:.1%} | {y22:+.1%} | {w12:+.1%} |")
