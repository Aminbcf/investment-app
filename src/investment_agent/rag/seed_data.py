"""Starter investment instructions and financial knowledge base for the Local Vector DB."""

from __future__ import annotations

from typing import Any

SEED_DOCUMENTS: list[dict[str, Any]] = [
    # =========================================================================
    # PERSONAL INVESTMENT INSTRUCTIONS & GUARDRAILS (category = "instruction")
    # =========================================================================
    {
        "doc_id": "inst-capital-preservation-sizing",
        "title": "Capital Preservation & Position Sizing Mandate",
        "category": "instruction",
        "asset_class": "all",
        "tags": ["risk", "sizing", "guardrails", "rebalancing", "max-weight"],
        "content": (
            "1. Never allocate more than the configured max_single_position_pct (default 25%) "
            "of total portfolio + budget value to a single security.\n"
            "2. Always retain at least emergency_reserve_pct (default 15%) of deployable budget "
            "in liquid cash or ultra-short US Treasury bills (e.g., SGOV, BIL) as dry powder.\n"
            "3. Scale tactical allocations proportionally to conviction and portfolio impact "
            "probability: high-conviction catalysts (>=75% impact chance corroborated by "
            "historical precedent) may receive up to 40% of tactical capital; moderate catalysts "
            "(55%-74%) receive 15%-25% in staged tranches.\n"
            "4. Rebalance core asset classes (Stocks/ETFs, Bonds/Cash, Commodities, Forex/Macro) "
            "whenever an asset class drifts by more than 5 percentage points from target weight."
        ),
    },
    {
        "doc_id": "inst-rss-priority-triage",
        "title": "RSS Flow Priority Triage & Catalyst Filtering Rules",
        "category": "instruction",
        "asset_class": "all",
        "tags": ["rss", "priority", "impact", "triage", "noise-filtering"],
        "content": (
            "1. Treat live RSS news flows as Priority #1 signal intake for detecting macro regime "
            "shifts, central bank policy surprises, inflation releases, geopolitical supply shocks, "
            "and sector earnings inflections.\n"
            "2. Score every incoming RSS event from 0.0 to 1.0 on its probability of materially "
            "affecting our current portfolio holdings or target asset classes over the next 1-90 days.\n"
            "3. Filter out sensationalist commentary or single-company gossip unrelated to our "
            "holdings; require historical precedent lookup via Google Search before recommending "
            "major portfolio shifts.\n"
            "4. Trigger actionable notifications when impact probability meets or exceeds the "
            "notification threshold (default 55%) or when urgent risk mitigation is warranted."
        ),
    },
    {
        "doc_id": "inst-timing-and-entry-discipline",
        "title": "Entry Timing & Tranche Execution Discipline",
        "category": "instruction",
        "asset_class": "all",
        "tags": ["timing", "entry", "dca", "rsi", "moving-average", "tranches"],
        "content": (
            "1. Determine BOTH 'where best to invest' (optimal ticker/ETF) AND 'when best to invest' "
            "(entry timing window).\n"
            "2. Avoid chasing assets with RSI-14 > 70 or single-day parabolic spikes > 4%: "
            "instead recommend DCA_TRANCHES (e.g., 40% now, 60% on a 2%-4% pullback toward the "
            "20-day SMA) or WAIT_FOR_PULLBACK.\n"
            "3. When RSI-14 < 38 on a high-quality core ETF (e.g., VOO, QQQ, IEF, GLD) during "
            "temporary macro panic while long-term fundamentals remain intact, favor BUY_NOW or "
            "accelerated 2-tranche accumulation.\n"
            "4. Specify concrete timing windows (e.g., 'Immediate market session', 'Split over 2 "
            "weekly tranches', or 'Wait until post-FOMC volatility settles')."
        ),
    },
    {
        "doc_id": "inst-budget-division-protocol",
        "title": "Three-Sleeve Budget Division Protocol",
        "category": "instruction",
        "asset_class": "all",
        "tags": ["budget", "allocation", "sleeves", "cash-management"],
        "content": (
            "Divide every available investment budget into three transparent sleeves:\n"
            "- Reserve / Dry Powder Sleeve: Strictly >= emergency_reserve_pct parked in cash or "
            "0-3 month Treasury ETFs (SGOV) earning risk-free yield while awaiting pullbacks.\n"
            "- Core Strategic Sleeve: Closes underweight gaps in target asset allocation across "
            "Stocks & ETFs, Bonds & Cash, Commodities & Precious Metals, and Forex/Macro.\n"
            "- Tactical Opportunity Sleeve: Directed to the highest risk-adjusted opportunities "
            "surfaced by Priority RSS catalysts, validated by Google historical evidence."
        ),
    },
    # =========================================================================
    # FINANCIAL & MACROECONOMIC KNOWLEDGE BASE (category = "knowledge")
    # =========================================================================
    {
        "doc_id": "know-fed-rates-asset-rotation",
        "title": "Federal Reserve Interest Rate Cycles & Cross-Asset Rotation",
        "category": "knowledge",
        "asset_class": "bonds_cash",
        "tags": ["fed", "interest-rates", "fomc", "treasuries", "equities", "duration"],
        "content": (
            "Historical evidence across FOMC cycles (1995, 2001, 2007, 2019, 2022-2025):\n"
            "- Hawkish Rate Hikes: Compress long-duration equity multiples (Nasdaq/QQQ) and hurt "
            "long-duration bonds (TLT, IEF). Ultra-short T-bills (SGOV) and value/energy outperform.\n"
            "- Fed Pause / Peak Rates: Intermediate Treasuries (IEF, 7-10Y) historically begin "
            "outperforming cash 1-3 months BEFORE the first rate cut as yields price in easing.\n"
            "- Non-Recessionary ('Soft Landing') Rate Cuts (e.g., 1995, 2019): Broad US equities "
            "(VOO/SPY) and quality growth (QQQ) rally +15% to +25% over the following 12 months, "
            "while Gold (GLD) benefits from falling real yields.\n"
            "- Recessionary Rate Cuts (e.g., 2001, 2008): Sovereign Treasuries (IEF, TLT) and Gold "
            "(GLD) strongly outperform equities during the initial drawdown phase."
        ),
    },
    {
        "doc_id": "know-inflation-gold-commodities",
        "title": "Inflation Regimes, Real Yields, Gold & Broad Commodities",
        "category": "knowledge",
        "asset_class": "commodities",
        "tags": ["inflation", "cpi", "pce", "gold", "gld", "oil", "dbc", "real-yields"],
        "content": (
            "Gold (GLD, IAU) and Broad Commodities (DBC, GSG, USO) play distinct roles in inflation:\n"
            "- Gold's primary macroeconomic driver is 10-year US real yields (nominal 10Y Treasury "
            "yield minus inflation breakeven), central bank reserve diversification, and fiscal "
            "deficit concerns. Historically, when real yields decline or stagflation fears rise, "
            "Gold exhibits strong positive returns with low equity correlation.\n"
            "- Energy & Industrial Commodities (DBC, Oil) respond directly to physical supply shocks "
            "(OPEC+ cuts, shipping lane disruptions) and global manufacturing PMI acceleration. "
            "During 1970s-style supply shocks and 2021-2022 inflation spikes, commodities were the "
            "top-performing asset class while both stocks and nominal bonds fell together."
        ),
    },
    {
        "doc_id": "know-yield-curve-recession-playbook",
        "title": "Treasury Yield Curve Inversions, Steepening & Credit Spreads",
        "category": "knowledge",
        "asset_class": "bonds_cash",
        "tags": ["yield-curve", "2s10s", "recession", "credit-spreads", "tlt", "ief"],
        "content": (
            "A 2Y-10Y US Treasury yield curve inversion warns of restrictive monetary policy, "
            "historically preceding recessions with a 12-24 month variable lag. Crucially, equity "
            "drawdowns typically begin NOT when the curve first inverts, but during 'bull steepening' "
            "— when short-term 2Y yields fall rapidly because labor market data weakens and the "
            "Fed rushes to cut rates. Widening high-yield credit spreads (>450 bps OAS) confirm "
            "financial stress; tight spreads (<320 bps) signal resilient corporate balance sheets."
        ),
    },
    {
        "doc_id": "know-usd-forex-global-impact",
        "title": "US Dollar Index (DXY) & Forex Spillovers on Portfolios",
        "category": "knowledge",
        "asset_class": "forex_macro",
        "tags": ["forex", "usd", "dxy", "eurusd", "currencies", "multinationals"],
        "content": (
            "Currency movements transmit macro policy across every asset class:\n"
            "- Surging US Dollar (DXY rising): Creates FX headwinds for S&P 500 multinationals "
            "(~40% international revenue), pressures dollar-priced commodities, and tightens "
            "global financial conditions. Favors domestic US equities and USD cash/T-bills.\n"
            "- Weakening US Dollar (DXY falling): Historically acts as a strong tailwind for "
            "Gold (GLD), broad commodities (DBC), international developed/emerging equities (VXUS), "
            "and US large-cap technology exporters."
        ),
    },
    {
        "doc_id": "know-equities-earnings-etf-selection",
        "title": "Equity Valuations, Earnings Cycles & Core-Satellite ETF Strategy",
        "category": "knowledge",
        "asset_class": "stocks_etfs",
        "tags": ["stocks", "etfs", "voo", "qqq", "earnings", "valuation", "pe-ratio"],
        "content": (
            "Over horizons >12 months, S&P 500 (VOO/SPY) and Nasdaq-100 (QQQ) returns are driven "
            "primarily by forward EPS growth and free-cash-flow margins, whereas 1-3 month moves "
            "are dominated by discount-rate shifts and positioning sentiment.\n"
            "- When forward S&P 500 P/E exceeds 21x, equity multiples become sensitive to upside "
            "bond yield surprises (10Y Treasury > 4.5%); favor disciplined DCA over lump-sum "
            "chasing and maintain bond/commodity ballast.\n"
            "- Core low-cost broad ETFs (VOO, VTI) provide diversified beta; sector or factor "
            "satellites (QQQ for AI/secular growth, XLV/XLP for defensive quality, XLE for energy) "
            "allow targeted expression of RSS macro themes without idiosyncratic single-stock blowup risk."
        ),
    },
    {
        "doc_id": "know-geopolitical-shock-precedents",
        "title": "Geopolitical & Supply-Chain Shock Historical Precedents",
        "category": "knowledge",
        "asset_class": "commodities",
        "tags": ["geopolitics", "oil", "gold", "safe-haven", "volatility", "vix"],
        "content": (
            "Across post-WWII geopolitical shocks (1973 Oil Embargo, 1990 Gulf War, 2022 Ukraine, "
            "Red Sea/Middle East escalations), empirical S&P 500 studies show:\n"
            "- Purely localized shocks without sustained energy disruption cause median S&P 500 "
            "pullbacks of ~5% lasting ~3 weeks, recovering fully within 6-8 weeks.\n"
            "- Shocks that physically curtail crude oil supply (>2% global supply offline) or "
            "trigger sustained inflation spikes lead to deeper stagflationary drawdowns. In those "
            "scenarios, Gold (GLD, 4GLD.DE), Energy/Commodities (DBC, XLE), and short-term Euro/Treasury "
            "reserves (CSH2.PA, SGOV) serve as effective portfolio shock absorbers."
        ),
    },
    {
        "doc_id": "inst-france-monthly-gain-reinvestment-rule",
        "title": "Monthly Euro Budget: Reinvest Partial Gains When Up, Hold Steady When Down",
        "category": "instruction",
        "asset_class": "all",
        "tags": ["france", "euro", "monthly-budget", "reinvest", "gains", "hold", "pea"],
        "content": (
            "1. Every month we set a base investment budget in Euros (€).\n"
            "2. IF WE ARE GAINING (portfolio profit > 0 €): We can compound momentum safely by "
            "reinvesting a modest slice (default 25% of current gains) alongside this month's base "
            "budget, while keeping 75% of gains protected.\n"
            "3. IF WE ARE NOT GAINING (profit <= 0 € / market downturn): Do NOT reinvest any gains "
            "and avoid aggressive chasing. Switch to a calm 'Hold & Protect' stance — hold existing "
            "quality ETFs (never panic-sell inside a PEA), keep extra safety cash in Livret A / LDDS "
            "or Euro money-market funds (CSH2.PA), and only invest gently if prices are clearly on sale.\n"
            "4. Always explain every suggestion in plain, friendly everyday language without heavy "
            "financial jargon."
        ),
    },
    {
        "doc_id": "know-france-pea-cto-assurance-vie-guide",
        "title": "Investing in France: PEA, Assurance-Vie, CTO & Livret A Explained Simply",
        "category": "knowledge",
        "asset_class": "all",
        "tags": ["france", "pea", "cto", "assurance-vie", "livret-a", "ldds", "tax", "pfu", "cw8"],
        "content": (
            "Key French personal investment accounts in plain language:\n"
            "- Livret A & LDDS: 100% tax-free, instant-access government-regulated savings in Euros. "
            "Ideal first step for your 3-6 month emergency safety cushion.\n"
            "- PEA (Plan d'Epargne en Actions, up to 150,000 € deposits): Best account in France for "
            "long-term stock ETFs! After 5 years from opening, capital gains and dividends are 0% "
            "income-tax (only 17.2% social charges vs 30% flat tax). Popular PEA ETFs in EUR include "
            "CW8.PA (MSCI World), ESE.PA (S&P 500), PUST.PA / PANX.PA (Nasdaq-100), and CSH2.PA "
            "(Euro overnight safe cash).\n"
            "- Assurance-Vie: Flexible French wrapper combining safe 'Fonds en Euros' (capital "
            "guaranteed) and 'Unités de Compte' (bonds like MTH.PA, ETFs, real estate); tax benefits "
            "mature after 8 years and offer strong inheritance advantages.\n"
            "- CTO (Compte-Titres Ordinaire): No deposit limit and access to assets not allowed in a "
            "PEA — such as Physical Gold ETCs in EUR (4GLD.DE, PHAU.AS) or global commodities. Gains "
            "withdrawn are taxed at the 30% PFU ('flat tax')."
        ),
    },
    {
        "doc_id": "know-plain-language-investing-basics",
        "title": "Plain-Language Guide: Stocks, Bonds, Gold & Monthly Investing",
        "category": "knowledge",
        "asset_class": "all",
        "tags": ["beginner", "guide", "etf", "diversification", "dca", "euro"],
        "content": (
            "How the pieces of a balanced Euro portfolio work together:\n"
            "- Stock ETFs (like CW8.PA MSCI World or ESE.PA S&P 500): Own hundreds of the world's "
            "biggest companies in one simple basket. Highest long-term growth, but prices bounce up "
            "and down in the short term.\n"
            "- Bonds & Safe Cash (like CSH2.PA, MTH.PA, Livret A): Steady interest-paying investments "
            "that act like shock absorbers when the stock market has a rough month.\n"
            "- Gold & Commodities (like 4GLD.DE): Protection against rising everyday living costs "
            "(inflation) and global crises.\n"
            "- Investing gradually each month ('lissage' / DCA) removes the stress of guessing the "
            "exact market bottom."
        ),
    },
    {
        "doc_id": "know-stabler-markets-first-time-diversity",
        "title": "First-Time Investor Guide: Building a Calm, Stabler Portfolio in France",
        "category": "knowledge",
        "asset_class": "all",
        "tags": ["beginner", "stable", "low-volatility", "diversification", "first-time", "france"],
        "content": (
            "If you are investing for the first time and prefer stabler, calmer markets rather than "
            "wild tech swings, spread your money across 6 complementary cushions:\n"
            "1. Guaranteed French Savings (Livret A / LDDS & Assurance-Vie Fonds en Euros + CSH2.PA): "
            "Zero loss risk, instant safety net.\n"
            "2. Short & Medium Eurozone Bonds (MTA.PA 1-3Y & MTH.PA 7-10Y): Steady European state "
            "bonds with gentle movements.\n"
            "3. Calm Defensive Stocks (Minimum Volatility EUN0.DE, European Dividends SEL.PA, "
            "Healthcare HLT.PA, Water Utilities WAT.PA): Essential businesses people rely on every day.\n"
            "4. Broad Europe & World Baskets (Stoxx Europe 600 MEUD.PA, MSCI World CW8.PA, S&P 500 ESE.PA): "
            "Hundreds of companies in one basket.\n"
            "5. Infrastructure & Property (Global Infrastructure IQQI.DE, European Real Estate PMEH.PA): "
            "Power grids, roads, and buildings with inflation-linked rents/tolls.\n"
            "6. Physical Gold in Euros (4GLD.DE): Crisis insurance when inflation or geopolitics flare up."
        ),
    },
]
