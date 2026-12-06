"""Curated Catalog of Diverse & Stabler EUR Investment Options for Investors in France."""

from __future__ import annotations

from typing import Any

# Six intuitive, beginner-friendly diversification pillars
ASSET_CATEGORIES: dict[str, dict[str, str]] = {
    "safe_cash": {
        "label": "Safe & Guaranteed Cash",
        "description": "Zero or near-zero price swings. Capital stays safe and accessible in Euros.",
    },
    "bonds_cash": {
        "label": "Steady Government & Corporate Bonds",
        "description": "Loans to stable European governments and top-rated companies paying regular interest.",
    },
    "stable_equities": {
        "label": "Calm & Defensive Stocks (Low Volatility)",
        "description": "Everyday essentials, healthcare, utilities, and steady dividend payers that swing less.",
    },
    "stocks_etfs": {
        "label": "Broad World & European Stock Baskets",
        "description": "Hundreds of global and European companies in one diversified basket for long-term growth.",
    },
    "real_assets": {
        "label": "Infrastructure & Real Estate",
        "description": "Power grids, water networks, and European property with steady inflation-linked income.",
    },
    "commodities": {
        "label": "Gold & Crisis Protection",
        "description": "Physical gold in Euros that historically holds value during inflation or market stress.",
    },
    "forex_macro": {
        "label": "Currencies & Global Reserve",
        "description": "Currency diversification and cash buffers.",
    },
}


STABLE_DIVERSE_CATALOG: list[dict[str, Any]] = [
    # -------------------------------------------------------------------------
    # 1. SAFE & GUARANTEED EURO SAVINGS (Ultra-Stable)
    # -------------------------------------------------------------------------
    {
        "symbol": "LIVRET-A",
        "name": "Livret A / LDDS (Tax-Free French Savings)",
        "asset_class": "safe_cash",
        "wrapper": "Livret A / LDDS",
        "stability": "Ultra-High (Guaranteed)",
        "risk_score": 1,
        "reference_price_eur": 1.00,
        "live_market_ticker": False,
        "region": "France",
        "plain_summary": (
            "100% guaranteed by the French state, zero tax, instant withdrawal anytime. "
            "Ideal foundation for your emergency cushion before taking any market risk."
        ),
    },
    {
        "symbol": "FONDS-EURO",
        "name": "Fonds en Euros (Capital-Guaranteed Assurance-Vie)",
        "asset_class": "safe_cash",
        "wrapper": "Assurance-Vie",
        "stability": "Ultra-High (Guaranteed)",
        "risk_score": 1,
        "reference_price_eur": 100.00,
        "live_market_ticker": False,
        "region": "France / Eurozone",
        "plain_summary": (
            "Capital-protected Euro fund inside a French Assurance-Vie contract that locks in "
            "annual interest gains every year without falling in value."
        ),
    },
    {
        "symbol": "CSH2.PA",
        "name": "Amundi Smart Overnight Return EUR",
        "asset_class": "safe_cash",
        "wrapper": "PEA",
        "stability": "Very High",
        "risk_score": 1,
        "reference_price_eur": 1054.20,
        "live_market_ticker": True,
        "region": "Eurozone",
        "plain_summary": (
            "Earns the official European Central Bank (ECB) daily interest rate inside your PEA "
            "with almost zero daily ups and downs."
        ),
    },
    # -------------------------------------------------------------------------
    # 2. STEADY EUROPEAN GOVERNMENT & QUALITY CORPORATE BONDS
    # -------------------------------------------------------------------------
    {
        "symbol": "MTA.PA",
        "name": "Amundi Euro Government Bond 1-3Y UCITS ETF",
        "asset_class": "bonds_cash",
        "wrapper": "Assurance-Vie",
        "stability": "Very High",
        "risk_score": 2,
        "reference_price_eur": 124.80,
        "live_market_ticker": True,
        "region": "Eurozone (Short-Term State Bonds)",
        "plain_summary": (
            "Short-term 1-to-3-year bonds from stable Eurozone countries (France, Germany, Netherlands). "
            "Much calmer than long-term bonds."
        ),
    },
    {
        "symbol": "MTH.PA",
        "name": "Amundi Euro Government Bond 7-10Y UCITS ETF",
        "asset_class": "bonds_cash",
        "wrapper": "Assurance-Vie",
        "stability": "High",
        "risk_score": 2,
        "reference_price_eur": 166.40,
        "live_market_ticker": True,
        "region": "Eurozone (Medium-Term State Bonds)",
        "plain_summary": (
            "Medium-term Eurozone government bonds that provide steady income and tend to rise "
            "when central banks lower interest rates."
        ),
    },
    {
        "symbol": "IEAC.AS",
        "name": "iShares Core Euro Corporate Bond UCITS ETF",
        "asset_class": "bonds_cash",
        "wrapper": "CTO",
        "stability": "High",
        "risk_score": 2,
        "reference_price_eur": 120.50,
        "live_market_ticker": True,
        "region": "Europe (Investment-Grade Companies)",
        "plain_summary": (
            "Spreads your money across thousands of bonds from solid, top-rated European companies "
            "for slightly higher steady yield than government bonds."
        ),
    },
    # -------------------------------------------------------------------------
    # 3. CALM & DEFENSIVE STOCKS FOR "STABLER MARKETS"
    # -------------------------------------------------------------------------
    {
        "symbol": "EUN0.DE",
        "name": "iShares Edge MSCI World Minimum Volatility ETF (EUR)",
        "asset_class": "stable_equities",
        "wrapper": "CTO",
        "stability": "Moderate-High (Calmest Global Stocks)",
        "risk_score": 3,
        "reference_price_eur": 62.40,
        "live_market_ticker": True,
        "region": "Global Developed (Switzerland, Japan, US, Europe)",
        "plain_summary": (
            "Specifically filters for the world's steadiest, least-jumpy companies (consumer "
            "essentials, pharmacies, utilities, telecoms) for smoother rides in bumpy markets."
        ),
    },
    {
        "symbol": "SEL.PA",
        "name": "Amundi Euro Stoxx Select Dividend 30 UCITS ETF",
        "asset_class": "stable_equities",
        "wrapper": "PEA",
        "stability": "Moderate-High (Established Dividend Payers)",
        "risk_score": 3,
        "reference_price_eur": 42.10,
        "live_market_ticker": True,
        "region": "Eurozone",
        "plain_summary": (
            "PEA-eligible basket of 30 mature, cash-generating Eurozone companies with a track "
            "record of paying regular dividends."
        ),
    },
    {
        "symbol": "HLT.PA",
        "name": "Amundi Stoxx Europe 600 Healthcare UCITS ETF",
        "asset_class": "stable_equities",
        "wrapper": "PEA",
        "stability": "Moderate-High (Defensive Healthcare)",
        "risk_score": 3,
        "reference_price_eur": 145.60,
        "live_market_ticker": True,
        "region": "Europe (France, Switzerland, Denmark, UK)",
        "plain_summary": (
            "Leading European healthcare and medicine makers — people need healthcare in good "
            "and bad economies, making it a classic stabilizer inside a PEA."
        ),
    },
    {
        "symbol": "WAT.PA",
        "name": "Amundi MSCI Water ESG Screened UCITS ETF",
        "asset_class": "stable_equities",
        "wrapper": "PEA",
        "stability": "Moderate-High (Essential Utilities)",
        "risk_score": 3,
        "reference_price_eur": 64.30,
        "live_market_ticker": True,
        "region": "Global Developed",
        "plain_summary": (
            "Essential water treatment, distribution, and utility companies with steady, predictable demand."
        ),
    },
    # -------------------------------------------------------------------------
    # 4. BROAD DIVERSIFIED WORLD & EUROPEAN STOCK BASKETS
    # -------------------------------------------------------------------------
    {
        "symbol": "MEUD.PA",
        "name": "Amundi Stoxx Europe 600 UCITS ETF (EUR)",
        "asset_class": "stocks_etfs",
        "wrapper": "PEA",
        "stability": "Moderate (600 European Companies)",
        "risk_score": 3,
        "reference_price_eur": 246.80,
        "live_market_ticker": True,
        "region": "Europe (France, Germany, Switzerland, UK, Nordics)",
        "plain_summary": (
            "600 large and mid-sized companies across 17 stable European countries in Euros — "
            "less concentrated in volatile tech giants than US-only indexes."
        ),
    },
    {
        "symbol": "CW8.PA",
        "name": "Amundi MSCI World UCITS ETF (EUR)",
        "asset_class": "stocks_etfs",
        "wrapper": "PEA",
        "stability": "Moderate (1,400+ Global Companies)",
        "risk_score": 4,
        "reference_price_eur": 532.50,
        "live_market_ticker": True,
        "region": "23 Developed Countries Worldwide",
        "plain_summary": (
            "The classic all-in-one global stock basket for a French PEA, spreading risk across "
            "23 developed economies."
        ),
    },
    {
        "symbol": "ESE.PA",
        "name": "BNP Paribas Easy S&P 500 UCITS ETF (EUR)",
        "asset_class": "stocks_etfs",
        "wrapper": "PEA",
        "stability": "Moderate (500 Largest US Companies)",
        "risk_score": 4,
        "reference_price_eur": 26.85,
        "live_market_ticker": True,
        "region": "United States (priced in EUR)",
        "plain_summary": (
            "Low-price per unit (~27 €) making it very easy to invest small monthly Euro amounts inside a PEA."
        ),
    },
    # -------------------------------------------------------------------------
    # 5. INFRASTRUCTURE & REAL ESTATE (Tangible Income Assets)
    # -------------------------------------------------------------------------
    {
        "symbol": "IQQI.DE",
        "name": "iShares Global Infrastructure UCITS ETF (EUR)",
        "asset_class": "real_assets",
        "wrapper": "CTO",
        "stability": "Moderate-High (Regulated Grids & Roads)",
        "risk_score": 3,
        "reference_price_eur": 31.90,
        "live_market_ticker": True,
        "region": "Global Developed",
        "plain_summary": (
            "Electricity grids, railways, water networks, and toll roads whose revenues often "
            "adjust automatically with inflation."
        ),
    },
    {
        "symbol": "PMEH.PA",
        "name": "Amundi FTSE EPRA Europe Real Estate UCITS ETF",
        "asset_class": "real_assets",
        "wrapper": "PEA",
        "stability": "Moderate (European Property Basket)",
        "risk_score": 3,
        "reference_price_eur": 328.00,
        "live_market_ticker": True,
        "region": "Europe",
        "plain_summary": (
            "Diversified basket of listed European residential, commercial, and logistics real estate."
        ),
    },
    # -------------------------------------------------------------------------
    # 6. GOLD & CRISIS PROTECTION
    # -------------------------------------------------------------------------
    {
        "symbol": "4GLD.DE",
        "name": "Xetra-Gold Physical ETC (EUR)",
        "asset_class": "commodities",
        "wrapper": "CTO",
        "stability": "High Crisis Hedge",
        "risk_score": 3,
        "reference_price_eur": 81.20,
        "live_market_ticker": True,
        "region": "Physical Gold Vaulted in Germany (EUR)",
        "plain_summary": (
            "Backed 100% by physical gold bars in Euros — historically protects purchasing power "
            "when stock markets or currencies are stressed."
        ),
    },
]


RISK_PRESET_WEIGHTS: dict[str, dict[str, float]] = {
    "conservative": {
        "safe_cash": 30.0,
        "bonds_cash": 25.0,
        "stable_equities": 20.0,
        "stocks_etfs": 10.0,
        "real_assets": 5.0,
        "commodities": 10.0,
    },
    "balanced": {
        "safe_cash": 20.0,
        "bonds_cash": 20.0,
        "stable_equities": 25.0,
        "stocks_etfs": 20.0,
        "real_assets": 5.0,
        "commodities": 10.0,
    },
    "growth": {
        "safe_cash": 10.0,
        "bonds_cash": 15.0,
        "stable_equities": 25.0,
        "stocks_etfs": 35.0,
        "real_assets": 5.0,
        "commodities": 10.0,
    },
    "tactical": {
        "safe_cash": 10.0,
        "bonds_cash": 15.0,
        "stable_equities": 20.0,
        "stocks_etfs": 35.0,
        "real_assets": 10.0,
        "commodities": 10.0,
    },
}


NON_MARKET_SYNTHETIC_SYMBOLS: dict[str, float] = {
    item["symbol"]: float(item["reference_price_eur"])
    for item in STABLE_DIVERSE_CATALOG
    if not item["live_market_ticker"]
}
