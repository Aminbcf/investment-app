"""Download the daily price histories the audit uses from Yahoo Finance.

Writes one CSV of adjusted closes per symbol, plus _meta.json (name, currency, first and
last date, last close), into data/ next to this script, overwriting the files of any
earlier download. Yahoo revises adjusted closes when funds pay distributions, so a later
download can move the memo's numbers slightly.

Usage: python fetch_data.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import data_dir, init_script  # noqa: E402

import yfinance as yf  # noqa: E402

# Catalogue lines (src/investment_agent/market/catalog.py) plus the two low-unit-price
# PEA MSCI World ETFs the memo recommends (DCAM, WPEA).
CATALOGUE = ["CSH2.PA", "MTA.PA", "MTH.PA", "IEAC.AS", "EUN0.DE", "SEL.PA", "HLT.PA", "WAT.PA", "MEUD.PA",
             "CW8.PA", "ESE.PA", "IQQI.DE", "PMEH.PA", "4GLD.DE", "DCAM.PA", "WPEA.PA"]
# Longer or correct histories that stand in for short-lived or mislabelled lines
# (memo, Appendix B), and the GFC calibration series (static_plans.py, N0).
PROXIES = ["EXSA.DE", "EXV4.DE", "IBGM.AS", "IBGL.AS", "EXSG.DE", "IQQ0.DE", "MTD.PA", "IBGS.AS"]

init_script()
out = data_dir()
out.mkdir(parents=True, exist_ok=True)
meta = {}
for s in CATALOGUE + PROXIES:
    try:
        t = yf.Ticker(s)
        try:
            info = t.info or {}
        except Exception as e:  # metadata is optional; prices are what matter
            info = {"_err": str(e)[:80]}
        h = t.history(period="max", interval="1d", auto_adjust=True)
        if h is not None and not h.empty:
            h["Close"].to_csv(out / f"{s}.csv")
        meta[s] = {
            "longName": info.get("longName") or info.get("shortName"),
            "currency": info.get("currency"),
            "quoteType": info.get("quoteType"),
            "rows": 0 if h is None else len(h),
            "first": None if h is None or h.empty else str(h.index[0].date()),
            "last": None if h is None or h.empty else str(h.index[-1].date()),
            "last_close": None if h is None or h.empty else round(float(h["Close"].iloc[-1]), 2),
        }
    except Exception as e:
        meta[s] = {"error": str(e)[:120]}
    print(s, meta[s], flush=True)
(out / "_meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
print(f"Saved {sum(1 for v in meta.values() if v.get('rows'))} series to {out}")
