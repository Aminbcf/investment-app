

"""Live Market Quotes & Technical Timing Service (Stocks/ETFs, Bonds, Commodities, Forex)."""

from __future__ import annotations

import asyncio
import math
import time
from typing import Any

import numpy as np
import yfinance as yf
from pydantic import BaseModel


class AssetTechnicalSnapshot(BaseModel):
    """Market price and technical timing indicators for an investable asset."""

    symbol: str
    current_price: float
    change_1d_pct: float = 0.0
    change_1m_pct: float = 0.0
    sma_20: float = 0.0
    sma_50: float = 0.0
    rsi_14: float = 50.0
    volatility_ann_pct: float = 15.0
    timing_signal: str = "DCA_TRANCHES"
    timing_summary: str = "Neutral momentum; standard staged entry acceptable."
    source: str = "live"


from investment_agent.market.catalog import NON_MARKET_SYNTHETIC_SYMBOLS, STABLE_DIVERSE_CATALOG

BENCHMARK_CANDIDATES: dict[str, dict[str, str]] = {
    item["symbol"]: {"name": item["name"], "asset_class": item["asset_class"]}
    for item in STABLE_DIVERSE_CATALOG
}


def compute_rsi(closes: np.ndarray, period: int = 14) -> float:
    if len(closes) < period + 1:
        return 50.0
    deltas = np.diff(closes)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)
    avg_gain = float(np.mean(gains[-period:]))
    avg_loss = float(np.mean(losses[-period:]))
    if avg_loss == 0:
        return 75.0 if avg_gain > 0 else 50.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 2)


def classify_timing_signal(
    price: float,
    change_1d_pct: float,
    sma_20: float,
    sma_50: float,
    rsi_14: float,
) -> tuple[str, str]:
    """Derive plain-language 'WHEN best to invest' guidance."""
    if rsi_14 >= 71.0 or change_1d_pct >= 3.8:
        return (
            "WAIT_FOR_PULLBACK",
            f"Price jumped quickly ({change_1d_pct:+.1f}% today). Wait a few days for it to cool down near {sma_20:.2f} € or only put in a small part now.",
        )
    if rsi_14 <= 37.0:
        return (
            "BUY_NOW",
            "Good entry price after a recent dip — favorable moment to invest now.",
        )
    if sma_20 > 0 and sma_50 > 0 and price >= sma_20 >= sma_50 and rsi_14 <= 63.0:
        return (
            "BUY_NOW",
            "Steady, healthy upward trend without overheating — good moment to invest.",
        )
    return (
        "DCA_TRANCHES",
        "Normal market conditions — split your purchase in 2 steps (half now, half in 2 weeks) to smooth out bumps.",
    )


class MarketDataService:
    """Fetches prices and technical timing metrics with in-memory TTL caching and offline fallback."""

    def __init__(self, cache_ttl_seconds: float = 300.0) -> None:
        self.cache_ttl = cache_ttl_seconds
        self._cache: dict[str, tuple[float, AssetTechnicalSnapshot]] = {}

    def _fetch_sync(self, symbol: str, fallback_price: float = 100.0) -> AssetTechnicalSnapshot:
        if symbol in NON_MARKET_SYNTHETIC_SYMBOLS:
            fixed_p = float(fallback_price or NON_MARKET_SYNTHETIC_SYMBOLS[symbol])
            return AssetTechnicalSnapshot(
                symbol=symbol,
                current_price=fixed_p,
                sma_20=fixed_p,
                sma_50=fixed_p,
                rsi_14=50.0,
                volatility_ann_pct=0.0,
                timing_signal="BUY_NOW",
                timing_summary="Capital-protected savings — safe to add anytime with zero market swing.",
                source="guaranteed_rate",
            )

        now = time.monotonic()
        cached = self._cache.get(symbol)
        if cached and (now - cached[0]) < self.cache_ttl:
            return cached[1]

        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="3mo", interval="1d", auto_adjust=True)
            if hist is not None and not hist.empty and "Close" in hist:
                closes = hist["Close"].dropna().to_numpy(dtype=float)
                if len(closes) >= 2:
                    price = round(float(closes[-1]), 4)
                    prev = float(closes[-2])
                    c1d = round(((price - prev) / prev) * 100.0, 2) if prev else 0.0
                    idx_1m = max(0, len(closes) - 22)
                    c1m = (
                        round(((price - float(closes[idx_1m])) / float(closes[idx_1m])) * 100.0, 2)
                        if closes[idx_1m]
                        else 0.0
                    )
                    sma20 = round(float(np.mean(closes[-min(20, len(closes)) :])), 4)
                    sma50 = round(float(np.mean(closes[-min(50, len(closes)) :])), 4)
                    rsi14 = compute_rsi(closes, period=14)
                    rets = np.diff(closes) / closes[:-1]
                    vol = (
                        round(float(np.std(rets) * math.sqrt(252) * 100.0), 2)
                        if len(rets) > 3
                        else 15.0
                    )
                    sig, summary = classify_timing_signal(price, c1d, sma20, sma50, rsi14)
                    snap = AssetTechnicalSnapshot(
                        symbol=symbol,
                        current_price=price,
                        change_1d_pct=c1d,
                        change_1m_pct=c1m,
                        sma_20=sma20,
                        sma_50=sma50,
                        rsi_14=rsi14,
                        volatility_ann_pct=vol,
                        timing_signal=sig,
                        timing_summary=summary,
                        source="yfinance",
                    )
                    self._cache[symbol] = (now, snap)
                    return snap
        except Exception:
            pass

        # Resilient offline fallback using stored portfolio price
        fb_price = round(float(fallback_price or 100.0), 4)
        snap = AssetTechnicalSnapshot(
            symbol=symbol,
            current_price=fb_price,
            sma_20=fb_price,
            sma_50=fb_price,
            rsi_14=50.0,
            timing_signal="DCA_TRANCHES",
            timing_summary="Offline quote snapshot; stage entry in 2 equal tranches.",
            source="cached_portfolio",
        )
        return snap

    async def get_snapshots(
        self,
        symbols_with_fallback: dict[str, float],
    ) -> dict[str, AssetTechnicalSnapshot]:
        """Fetch technical timing snapshots concurrently for multiple symbols."""
        tasks = {
            sym: asyncio.to_thread(self._fetch_sync, sym, fb_price)
            for sym, fb_price in symbols_with_fallback.items()
        }
        results = await asyncio.gather(*tasks.values())
        return dict(zip(tasks.keys(), results))
