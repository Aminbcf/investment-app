"""Shared data loading, mixes and simulators for the December 2026 strategy audit.

Every analysis script in this folder imports from here, so the memo's numbers come
from one implementation of the return series, the IRR and the two DCA simulators.
See README.md for which script reproduces which part of the memo.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = HERE / "data"

# Backtest period used throughout the memo: 149 month-ends.
FULL_START, FULL_END = "2014-07", "2026-11"


def init_script() -> None:
    """UTF-8 console output (Windows) and no pandas/yfinance warnings."""
    sys.stdout.reconfigure(encoding="utf-8")
    warnings.filterwarnings("ignore")


def data_dir() -> Path:
    """The data directory: data/ next to the scripts, filled by fetch_data.py and git-ignored.

    The scripts take no paths from the command line, so they read and write only here.
    """
    return DEFAULT_DATA_DIR


def read_close(d: Path, sym: str, clean: bool = True) -> pd.Series:
    """Daily adjusted closes saved by fetch_data.py, indexed by exchange-local trading date.

    Yahoo stamps each close at local midnight ("2026-12-08 00:00:00+01:00"). The date is
    taken as written: converting to UTC first would label every close one day early and
    push the first close of a month into the previous month's end."""
    s = pd.read_csv(f"{d}/{sym}.csv", index_col=0)
    s.index = pd.to_datetime(s.index.str[:10])
    s = s.iloc[:, 0].astype(float)
    if clean:
        s = s.dropna()
        s = s[s > 0]
    return s


# Return-series labels: the columns of build_returns() and the keys of every mix below.
MTA = "MTA (Euro gov 1-3Y)"
MTD = "MTD (Euro gov 7-10Y, intended)"
MTH = "MTH (Euro gov 25+Y, actual ticker)"
IEAC = "IEAC (EUR IG corp)"
EUN0 = "EUN0 (Europe min vol, actual)"
WORLD_MIN_VOL = "World min vol (labelled)"
SEL = "SEL (Euro Stoxx Sel Div 30)"
HLT = "HLT (Europe healthcare)"
WAT = "WAT (Water)"
MEUD = "MEUD (Stoxx Europe 600)"
CW8 = "CW8 (MSCI World)"
ESE = "ESE (S&P 500 in EUR)"
IQQI = "IQQI (Global infra)"
PMEH = "PMEH (Europe real estate)"
GOLD = "4GLD (Gold in EUR)"
LIVRET_A = "Livret A"

# Catalogue line (or reference fund) -> Yahoo series used. Proxies stand in where
# a line's own history starts after mid-2014 (memo, Appendix B).
INSTR = {
    MTA: "IBGS.AS",  # proxy pre-2017; MTA.PA too short for 2014 start
    MTD: "MTD.PA",
    MTH: "IBGL.AS",  # 15-30Y proxy, understates 25+Y duration
    IEAC: "IEAC.AS",
    EUN0: "EUN0.DE",
    WORLD_MIN_VOL: "IQQ0.DE",
    SEL: "EXSG.DE",
    HLT: "EXV4.DE",
    WAT: "WAT.PA",
    MEUD: "EXSA.DE",
    CW8: "CW8.PA",
    ESE: "ESE.PA",
    IQQI: "IQQI.DE",
    PMEH: "PMEH.PA",
    GOLD: "4GLD.DE",
}

# Official Livret A rate path: (date the rate took effect, % a year).
# Extend this list when the rate changes (1 February and 1 August reviews).
LIVRET_A_PATH = [
    ("2013-08-01", 1.25), ("2014-08-01", 1.00), ("2015-08-01", 0.75), ("2020-02-01", 0.50),
    ("2022-02-01", 1.00), ("2022-08-01", 2.00), ("2023-02-01", 3.00), ("2025-02-01", 2.40),
    ("2025-08-01", 1.70), ("2026-02-01", 1.50), ("2026-08-01", 1.70),
]


def livret_a_rate(ts: pd.Timestamp) -> float:
    """Annual Livret A rate in force on a date, as a fraction."""
    r = None
    for d, v in LIVRET_A_PATH:
        if ts >= pd.Timestamp(d):
            r = v
    return r / 100.0


def build_returns(d: Path) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """Monthly total returns in EUR, Jun 2014 to Nov 2026, one column per INSTR key
    plus "Livret A" (official rate path, accrued monthly). Also returns the daily series."""
    daily = {k: read_close(d, v) for k, v in INSTR.items()}
    start, end = pd.Timestamp("2014-05-30"), pd.Timestamp("2026-11-30")
    me = {k: s.resample("ME").last() for k, s in daily.items()}
    monthly = pd.DataFrame(me).loc[start:end]
    r = monthly.pct_change().dropna(how="all")
    r[LIVRET_A] = [livret_a_rate(ts - pd.offsets.MonthBegin(1)) / 12 for ts in r.index]
    return r, daily


def full_period(r: pd.DataFrame) -> pd.DataFrame:
    return r.loc[FULL_START:FULL_END]


def irr_monthly(flows: list[tuple[int, float]]) -> float:
    """Annualised money-weighted return by bisection.
    flows: (month index, amount), contributions negative and final value positive."""
    def npv(r):
        return sum(a / ((1 + r) ** t) for t, a in flows)
    lo, hi = -0.99, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(lo) * npv(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (1 + (lo + hi) / 2) ** 12 - 1


# --------------------------------------------------------------------------
# Mixes (weights in %) and shock assumptions
# --------------------------------------------------------------------------

# The engine's balanced profile as it buys today: the default line of each pillar.
CURRENT = {LIVRET_A: 20, MTA: 20, HLT: 25, ESE: 20, IQQI: 5, GOLD: 10}

# The same pillars spread evenly over every catalogue line (MTH as the 25+Y fund it is).
CATALOGUE_SPREAD = {
    LIVRET_A: 20,
    MTA: 20 / 3, MTH: 20 / 3, IEAC: 20 / 3,  # bonds
    EUN0: 25 / 4, SEL: 25 / 4, HLT: 25 / 4, WAT: 25 / 4,  # "stable" equities
    MEUD: 20 / 3, CW8: 20 / 3, ESE: 20 / 3,  # equities
    IQQI: 2.5, PMEH: 2.5,  # real assets
    GOLD: 10,
}

LIVRET_ONLY = {LIVRET_A: 100}

# Judgemental shocks (memo §5.3), not forecasts. GFC-style: calibrated on
# 2 Jan 2008 to 9 Mar 2009 where Yahoo data exist (static_plans.py, section N0).
GFC_SHOCK = {
    LIVRET_A: 0.02, MTA: 0.04, MTD: 0.08, MTH: 0.10, IEAC: -0.05,
    EUN0: -0.35, WORLD_MIN_VOL: -0.30, SEL: -0.60, HLT: -0.30, WAT: -0.45,
    MEUD: -0.50, CW8: -0.45, ESE: -0.45, IQQI: -0.35, PMEH: -0.55, GOLD: 0.20,
}
# 2027 stagflation plus a French-spread widening.
STAGFLATION_2027 = {
    LIVRET_A: 0.025, MTA: -0.01, MTD: -0.08, MTH: -0.22, IEAC: -0.08,
    EUN0: -0.18, WORLD_MIN_VOL: -0.15, SEL: -0.30, HLT: -0.15, WAT: -0.22,
    MEUD: -0.30, CW8: -0.25, ESE: -0.27, IQQI: -0.15, PMEH: -0.30, GOLD: 0.15,
}


def shock_pnl(weights: dict[str, float], shock: dict[str, float], capital: float = 10_000.0) -> float:
    """EUR change of a portfolio of `capital` under a shock (weights in %)."""
    return sum(capital * w / 100 * shock[k] for k, w in weights.items())


# --------------------------------------------------------------------------
# Simulator 1: target-steering DCA (memo Appendix B)
# --------------------------------------------------------------------------

def dca_static(rets: pd.DataFrame, weights: dict[str, float], base: float = 100.0, fee: float = 0.0):
    """EUR `base` a month; each contribution (net of `fee`) buys the sleeves furthest
    below target, with no selling. Every sleeve, the Livret A included, steers to target.
    Returns (final value, money-weighted IRR, max drawdown of the time-weighted path)."""
    cols = list(weights)
    w = np.array([weights[c] for c in cols]) / 100.0
    vals = np.zeros(len(cols))
    flows = []
    twr = []
    for t, ts in enumerate(rets.index):
        r = rets.loc[ts, cols].values.astype(float)
        start = vals.sum()
        vals = vals * (1 + r)
        if start > 0:
            twr.append(vals.sum() / start - 1)
        tot = vals.sum() + base - fee
        target = w * tot
        gap = np.clip(target - vals, 0, None)
        invest = base - fee
        alloc = gap / gap.sum() * invest if gap.sum() > 0 else w * invest
        vals = vals + alloc
        flows.append((t, -base))
    final = vals.sum()
    flows.append((len(rets.index) - 1, final))
    wv = np.cumprod(1 + np.array(twr))
    dd = (wv / np.maximum.accumulate(wv) - 1).min()
    return final, irr_monthly(flows), dd


# --------------------------------------------------------------------------
# Simulator 2: engine-faithful DCA (portfolio/manager.py divide_budget)
# --------------------------------------------------------------------------

# Pillar -> return column: the default catalogue line the engine buys for each pillar.
COL = {"safe_cash": LIVRET_A, "bonds_cash": MTA, "stable_equities": HLT,
       "stocks_etfs": ESE, "real_assets": IQQI, "commodities": GOLD}
# Balanced-profile target weights (%).
TW = {"safe_cash": 20, "bonds_cash": 20, "stable_equities": 25, "stocks_etfs": 20, "real_assets": 5, "commodities": 10}
# The pillars the core budget fills: every pillar except the reserve.
CORE_TW = {c: w for c, w in TW.items() if c != "safe_cash"}
ENGINE_MODES = ("engine_implemented", "engine_intended")


def _monthly_budget(mode, empty, pnl, month_gain, base, reserve_pct, reinvest_pct):
    """This month's budget and reserve %, and whether Hold & Protect applied."""
    if mode not in ENGINE_MODES or empty:
        return base, reserve_pct, False
    if pnl > 0:
        gain = pnl if mode == "engine_implemented" else max(0.0, month_gain)
        return base + gain * reinvest_pct / 100, reserve_pct, False
    return base, max(reserve_pct, 60.0), True


def _underweight(val):
    """Core pillars more than 0.5 point below target, with their shortfall in points."""
    tot = sum(val.values())
    under = []
    if tot > 0:
        for c, w in CORE_TW.items():
            drift = val[c] / tot * 100 - w
            if drift < -0.5:
                under.append((c, -drift))
    return under


def _pillar_buys(budget, res, val, empty, fee_per_month):
    """The reserve goes to the Livret A. The rest fills the most underweight pillars, or
    follows the target weights when none is underweight or the portfolio is empty."""
    reserve = budget * res / 100
    core = max(0.0, budget - reserve - fee_per_month)
    buys = {"safe_cash": reserve}
    under = _underweight(val)
    if under and not empty:
        g = sum(x for _, x in under)
        for c, x in under:
            buys[c] = buys.get(c, 0) + core * x / g
    else:
        s = sum(CORE_TW.values())
        for c, w in CORE_TW.items():
            buys[c] = buys.get(c, 0) + core * w / s
    return buys


def _month_buys(mode, budget, res, val, empty, fee_per_month):
    """This month's purchases by pillar, and the MSCI World purchase (simple8020 only)."""
    if mode == "simple8020":
        return {"safe_cash": 0.2 * budget}, 0.8 * budget
    if mode == "livret":
        return {"safe_cash": budget}, 0.0
    return _pillar_buys(budget, res, val, empty, fee_per_month), 0.0


def simulate(rets, mode, base=100.0, reserve_pct=20.0, reinvest_pct=25.0, fee_per_month=0.0):
    """Replay the engine's monthly budget rules.

    mode:
      engine_implemented  budget = base + 25% of CUMULATIVE unrealised P&L (the code today);
                          Hold & Protect (60% reserve) when P&L <= 0
      engine_intended     budget = base + 25% of the MONTH's gain; Hold & Protect when P&L <= 0
      constant            budget = base, reserve fixed at reserve_pct
      simple8020          80% MSCI World + 20% Livret A
      livret              100% Livret A
    The reserve goes to the Livret A; the rest fills the most underweight pillars."""
    val = dict.fromkeys(TW, 0.0)
    cost = dict.fromkeys(TW, 0.0)
    world = world_cost = 0.0  # MSCI World held outside the pillars (simple8020 only)
    flows, twr, budgets = [], [], []
    contrib_total = max_budget = 0.0
    months_hold = 0
    idx = list(rets.index)
    for t, ts in enumerate(idx):
        r = rets.loc[ts]
        # 1) market move during month t on existing holdings
        start_total = sum(val.values()) + world
        for c in val:
            val[c] *= (1 + r[COL[c]])
        world *= (1 + r[CW8])
        end_total_pre = sum(val.values()) + world
        if start_total > 0:
            twr.append(end_total_pre / start_total - 1)
        # 2) decide this month's budget at month-end
        pnl = (sum(val.values()) - sum(cost.values())) + (world - world_cost)
        empty = (sum(val.values()) + world) <= 0
        budget, res, hold = _monthly_budget(mode, empty, pnl, end_total_pre - start_total,
                                            base, reserve_pct, reinvest_pct)
        months_hold += int(hold)
        budgets.append(budget)
        max_budget = max(max_budget, budget)
        # 3) allocate
        buys, world_buy = _month_buys(mode, budget, res, val, empty, fee_per_month)
        world += world_buy
        world_cost += world_buy
        for c, a in buys.items():
            val[c] += a
            cost[c] += a
        contrib_total += budget
        flows.append((t, -budget))
    final = sum(val.values()) + world
    flows.append((len(idx) - 1, final))
    w = np.cumprod(1 + np.array(twr))
    dd = (w / np.maximum.accumulate(w) - 1).min() if len(w) else 0.0
    cash_share = val["safe_cash"] / final if final else 0
    return {"contrib": contrib_total, "final": final, "irr": irr_monthly(flows), "maxdd": dd,
            "hold": months_hold, "max_budget": max_budget, "cash_share": cash_share, "budgets": budgets}
