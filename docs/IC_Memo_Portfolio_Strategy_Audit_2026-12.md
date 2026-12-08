# Investment Committee Memo — Portfolio Strategy Validation

**To:** Business Portfolio Manager; Investment Committee  
**From:** Independent strategy review (CIO-level audit, AI-assisted)  
**Date:** 8 December 2026  
**Subject:** Validation of the monthly allocation strategy encoded in the investment app ("Euro Coach") and of its live configuration  
**Market and currency:** France / Eurozone; all figures in euros (€)  
**Status:** **CONDITIONAL — RESTRUCTURE FIRST**  
**Revision:** 2, 8 December 2026. Backtest figures recomputed after a price-dating fix, and the reference-price count corrected (Appendix B). The verdict and recommendations are unchanged.

> **Scope.** The strategy section of the request was left blank, so this memo audits the strategy that actually exists. That means the allocation rules in the application's engine, its instrument catalogue and presets, its news-driven tactical layer, and the live configuration stored in its database on 8 December 2026: €100 a month, balanced profile, 20% emergency reserve, 40% maximum single position, 25% gain reinvestment, and no holdings after a "Start Fresh" reset on 6 December 2026. The template's business-holding dimensions (EBE multiples, BFR, IS, régime mère-fille, holding animatrice, CFE/CVAE, payroll) are mapped to their retail equivalents in §2 and benchmarked in Appendix C. This is not personalised investment advice: the investor's age, horizon, income stability, debts, tax bracket and existing savings are unknown, and §8 makes each of them a gating item.

## 1. Executive verdict

**Status: Conditional — Restructure First.**

The intent is sound: a monthly, unlevered savings plan in French wrappers, with a cash reserve and a balanced mix. Its default lines would have compounded at +6.9% a year since mid-2014, with a 7% worst drawdown. The engine that turns this intent into orders is not fit to receive money:

- it inflates contributions from paper gains;
- it recreates a phantom portfolio after a reset;
- it routes ineligible funds into the PEA;
- it mislabels three lines and misprices nine, one of them by a factor of 25.

At €100 a month it also emits ten orders, none of which can buy a single whole unit. Fix the engine, collapse the plan to three lines and one order a month, and the strategy becomes approvable.

**Recommendation to the Committee:** approve the Tier 0–1 actions now: build the liquidity buffer, and open a PEA and an assurance-vie contract to start their tax clocks. Withhold approval of engine-driven investing until Gates 1–3 in §8 are passed. Exiting the current design costs nothing today, because the live portfolio holds no positions.

### Top three strengths

1. **A correct French foundation with zero leverage.** The design uses the right building blocks for a French saver: the Livret A for the reserve, the PEA for equities, assurance-vie for defensive money, and a CTO only for what a PEA cannot hold. There is no borrowing and no derivatives, and saving is monthly and disciplined.
2. **A default mix that is defensible on risk.** Rebalanced monthly from July 2014 to November 2026, the engine's default lines returned +6.9% a year, with 6.3% volatility, a −6.9% maximum drawdown and −4.1% in 2022, when MSCI World in euros lost 13.7%. Before costs, a €100-a-month plan beat the Livret A in 99% of rolling 36-month windows.
3. **Guardrails in intent, in a small code base.** A reserve floor, position caps, a drawdown stance and alert thresholds already exist. The defects below sit in about twenty identified places in the code and can be fixed and regression-tested in days.

### Top three deal-breaking risks

1. **Engine defects that change euro amounts.**
   - Gain reinvestment adds 25% of *cumulative* unrealised P&L *every month*, so a €10,000 paper gain turns a €100 plan into €2,600 a month. Replayed on 2014–2026 data, the €100 plan would have called for €354,006 of contributions, peaking at €15,783 in a single month.
   - "Start Fresh" re-seeds €16,532.90 of demo holdings carrying €1,302.40 of paper gains, which lifts the first budget from €100 to €425.60.
   - Ineligible funds are flagged for the PEA, and any unheld tactical symbol, including the US-domiciled VOO, defaults to the PEA.
2. **Not executable at €100 a month.** The plan has six lines and tranches of €2.50–€12.50, and buys zero whole units in any line at 8 December prices. Realistic CTO order fees (€1–€1.99) cost €4.22–€8.19 a month, which is 5–10% of the money invested. They cut the median 36-month return from +7.1% to +4.0% or +1.1% a year, and lift the share of windows trailing the Livret A from 1% to 22% or 55%.
3. **No demonstrable edge in the active layer, and pro-cyclical rules.**
   - A keyword scorer on mostly US, English-language headlines drives the tactical sleeve, which can take up to 30% of the invested budget on the balanced profile.
   - The RSI/SMA timing rule lost 0.23% against investing on day one while placing 65% more orders.
   - "Hold & Protect" diverts 60% of contributions to cash after losses. That cost 1.03–1.27 points a year in every 36-month cohort that started into the 2022 drawdown.

## 2. Scope, mapping and assumptions

| Template dimension | Applied here as | Evidence base |
|---|---|---|
| Business portfolio | A personal, multi-wrapper portfolio funded by €100 a month and run by the app's engine | Engine code, catalogue, live database (8 Dec 2026) |
| EBE multiples and valuation | Valuation and drawdown risk of the equity sleeve | Market data 2014–2026; MSCI factsheet |
| Leverage and debt sizing | No borrowing; implicit leverage created by the contribution rules | Engine replays |
| BFR (working capital) | Liquidity: the emergency buffer and the reserve sleeve | Livret A, LDDS and LEP rules |
| Labour costs and social risk | The investor's income stability and behaviour (alerts, overtrading) | INSEE; academic and AMF evidence |
| IS, mère-fille, intégration fiscale, management fees, CFE/CVAE | PFU, PEA, assurance-vie and CTO regimes; holding structures assessed and rejected at this size | LFSS 2026, LF 2026; Appendix C |
| Synergies vs complexity | A 16-line catalogue, three wrappers and a news overlay vs a three-line plan | Backtests |
| Comparable portfolio models | Simple World / Livret A / gold mixes; the Livret A, fonds euros and 10-year OAT as hurdles | §5 and §6.8 |

**Assumptions.**

- The investor is a French tax resident, invests as a retail client, uses no leverage, and holds the "balanced" profile as configured.
- Contributions are a fixed €100 a month.
- Two horizons are tested: 36 months (Bear/Base/Bull) and July 2014 to November 2026 (full period).
- Data are monthly total returns in euros from Yahoo Finance adjusted closes, plus the official Livret A rate path (method in Appendix B).
- Taxes are excluded from the backtests and treated in §6.5.
- **[UNVERIFIED]** marks any figure not confirmed by a primary or reputable secondary source.

## 3. Market regime at 8 December 2026

| Indicator | Level | Date | Source | Implication for the plan |
|---|---|---|---|---|
| ECB deposit facility rate | 2.50% after hikes on 11 Jun and 10 Sep 2026; hold on 29 Oct | Effective 16 Sep 2026 | Euronews; ECB account of the 9–10 Sep meeting | Cash pays again; a hiking cycle is the 2022 analogue, when bonds and equities fell together |
| Market pricing for the 17 Dec ECB meeting | ~92–96% odds of a hike to 2.75% **[UNVERIFIED, secondary]** | Early Dec 2026 | MarketIntelLabs | More pressure on long-duration bonds |
| €STR | 2.444% | 2 Dec 2026 | Banque de France Webstat; Morgen Capital | Money-market yield above the Livret A (1.7%) |
| Euro-area HICP | 3.7% (Oct 4.0%); energy +18.1%; core 2.4% | Nov 2026 flash | Eurostat flash via MLQ.ai | Energy-led inflation; regulated savings negative in real terms |
| France CPI / HICP | 2.9% / 3.2% | Nov 2026, provisional | INSEE | The Livret A at 1.7% loses about 1.2 points a year in real terms |
| France unemployment (ILO) | 8.2%, +0.4 point year on year | Q3 2026 | INSEE | Income risk is rising; the buffer matters more than the mix |
| OAT 10Y / Bund 10Y | 4.44% / 3.21%; spread ~124–130 bp (peak 174.6 bp on 22 Oct) | 8 Dec 2026 | Boursorama; Idéal Investisseur | French risk premium is high; a held OAT competes with risk assets |
| France sovereign ratings | S&P A+ negative (27 Nov 2026); Fitch A+ negative (30 Oct 2026); Moody's Aa3 negative | As dated | France 24/AFP; Agence France Trésor | Downgrade risk, modelled in the spread-stress scenario |
| Brent | ~$89.68/bbl; Strait of Hormuz disrupted since March 2026 | 8 Dec 2026 | Prix du baril | Supply shock; stagflation risk |
| MSCI World (EUR, price) | +15.47% year to date | 30 Oct 2026 | MSCI factsheet | Valuations stretched going into a correction |
| S&P 500 | More than 10% below its 6 Oct high | 20 Nov 2026 | NPR | 20% of the engine's default budget goes to the S&P 500 (ESE) |
| VIX | ~23.3 | 8 Dec 2026 | FXStreet / Danske Bank | Elevated; a drawdown is under way |
| Livret A / LEP | 1.7% / 2.5% since 1 Aug 2026; Livret A projected at 2.5–2.6% on 1 Feb 2027 **[projection, UNVERIFIED]** | Since 1 Aug 2026 | Ministry of the Economy; Meilleurtaux | The riskless hurdle is rising |
| Fonds euros, market average | 2.6% for 2025 (France Assureurs); 2.63% (ACPR) | Published Mar and Jun 2026 | Meilleurtaux; ACPR | Capital-guaranteed alternative for the defensive sleeve |

**Reading.** This is the regime in which the engine's "defensive" bond and dividend lines failed in 2022: energy-led inflation, rising policy rates and a widening French spread. Riskless hurdles (Livret A, fonds euros, OAT held to maturity) are at their highest in a decade. A complex plan that loses 5–10% of each contribution to fees has little room left to justify itself.

## 4. Portfolio Risk & Assumption Matrix

| # | Strategy assumption | French/EU benchmark and evidence | Severity | Required mitigation |
|---|---|---|---|---|
| 1 | Reinvesting 25% of gains accelerates compounding safely | Implemented on *cumulative* unrealised P&L every month (`manager.py:533`, `554`). A €10,000 paper gain makes a €100 plan ask €2,600 a month. The 2014–2026 replay asks €354,006 against €14,900 planned, peaking at €15,783 in Nov 2026 | Critical | Reinvest only realised income or the period's net gain; cap the monthly budget at 1.5× base; require confirmation above base |
| 2 | "Start Fresh" gives a clean slate | Demo holdings are re-seeded whenever the holdings table is empty (`db.py:372–373`): a €16,532.90 phantom portfolio and €1,302.40 phantom gain take the budget from €100 to €425.60 | Critical | Seed demo data only at first install, behind an explicit flag; regression test |
| 3 | Catalogue lines are correctly labelled, priced and wrapper-eligible | CSH2 and MEUD are flagged PEA but are not PEA-eligible (justETF). MTH.PA, labelled "Euro Gov 7–10Y, stability High", is the 25+Y fund (2022 proxy −34.3%, max drawdown −42%). EUN0 is Europe, not World, min vol. SEL tracks Stoxx Europe, not Euro Stoxx, Select Dividend 30. Nine of 14 reference prices are more than 20% off the market, by up to 25.6× (PMEH €328 vs €12.81) | Critical | ISIN-keyed catalogue with a verified PEA flag, duration bucket and daily price sanity check (±20% of the last close) |
| 4 | Unheld tactical symbols can default to the PEA | `manager.py:682` labels 4GLD.DE (a gold ETC), MTA.PA and VOO as PEA. VOO is US-domiciled with no PRIIPs key information document, so EU retail investors cannot buy it (EP question E-9-2021-004745) | Critical | No default wrapper: unknown or non-UCITS symbols are blocked |
| 5 | €100 a month can be spread over six lines in tranches | Tranches of €2.50–€12.50 against unit prices of €33.99–€177 buy zero whole units in any line at 8 Dec 2026 prices. PEA positions are whole units only | High | One or two lines a month; low unit-price PEA ETFs (DCAM ~€6.24, WPEA ~€7.05); one order per line |
| 6 | Brokerage costs are negligible | PEA brokerage is capped at 0.5% of the order (BoursoBank), but 4 CTO orders a month at €1–€1.99 cost €4.22–€8.19 a month, 5.3–10.2% of the €80 invested. The median 36-month IRR falls from 7.1% to 4.0% or 1.1%; windows trailing the Livret A rise from 1% to 22% or 55% | High | No monthly CTO orders; one CTO order a year; a free PEA savings plan for the core |
| 7 | The news-driven tactical sleeve adds return | The scorer is a 0.12 base plus substring keyword weights (`rss.py:123`, `143`). Median score 0.40; 18% of the 109 stored items cross the 0.55 notify threshold and 6% are "critical" (≥ 0.80). 11 substring false positives ("pea" in "peaks", "gold" in "Goldman", "euro" in "Europe"). ~63% of items come from US or global English feeds. The most active retail traders earned 11.4% a year against 17.9% for the market (Barber & Odean 2000) | High | Tactical share 0% until a pre-registered, 24-month out-of-sample test shows net outperformance; news becomes information only |
| 8 | RSI/SMA timing improves entry prices | On MSCI World (CW8), 2014–2026: −0.23% final value against investing on day one, with 243 orders instead of 147. Vanguard (2023): investing at once beat cost averaging about two-thirds of the time | Medium | Invest on a fixed day each month; no tranche splitting |
| 9 | "Hold & Protect" (60% to cash after losses) protects capital | It cuts purchases exactly when prices are low. In 36-month cohorts starting Jul 2021 to Apr 2022 it was active for 8–11 months and cut IRR by 1.03–1.27 points (for example 6.68% vs 7.80%) | High | A fixed emergency fund outside the plan, plus ±5-point rebalancing bands |
| 10 | The bond sleeve is defensive | Euro government 7–10Y lost 19.2% in 2022 (max drawdown −22.0%); the 25+Y proxy lost 34.3%; EUR IG corporates lost 13.6%. 2022 correlations with MSCI World ran from +0.67 to +0.71. The French 10-year spread is 124–130 bp, with negative outlooks from S&P and Fitch. Only 1–3Y government bonds held up (−4.3%) | High | Defensive sleeve in the Livret A, LDDS, LEP and fonds euros (capital guaranteed); any bonds at three years' duration or less |
| 11 | "Calm and defensive" equities reduce risk | 2022 correlations with MSCI World of +0.59 (Select Dividend) to +0.96 (water). In the GFC (Jan 2008 to Mar 2009): Euro Stoxx Select Dividend 30 −68.5%, water −47.2%, Europe healthcare −28.9% | Medium | Treat them as equity; fold them into one world equity line |
| 12 | Real assets diversify | European listed real estate (PMEH) lost 36.4% in 2022, with a −43.0% max drawdown and +0.79 correlation; global infrastructure (IQQI) held up (−0.4%) | Medium | Drop PMEH; infrastructure optional above €25,000 |
| 13 | Gold is a reliable hedge | Gold (4GLD) returned +10.9% a year over 2014–2026 and +7.1% in 2022, with a near-zero correlation (+0.05 in 2022, −0.02 over the period): the only true diversifier. But it is down 7.1% in 2026 to date, and removing it cuts the default mix's CAGR from 6.9% to 5.9%, so part of the backtest is an exceptional gold run | Medium | Cap at 10%; buy once a year; do not extrapolate the 2014–2026 return |
| 14 | The cash reserve earns a safe return | The Livret A pays 1.7% since 1 Aug 2026 against French CPI of 2.9% (Nov): −1.2 points real. The LEP pays 2.5% if eligible (2026 income ceiling €23,028 for a single person); fonds euros averaged 2.6% in 2025 | Medium | LEP first if eligible; size the emergency fund in months of expenses, held outside the plan |
| 15 | The app's tax knowledge is current | The coach's knowledge base still says "30% flat tax" and "17.2% social charges" (`seed_data.py:221`, `229`). Since 1 Jan 2026 the PFU is 31.4% (12.8% + 18.6%) and PEA social charges are 18.6%; assurance-vie stays at 17.2% (LFSS 2026, art. 12) | Medium | A versioned tax table with effective dates, updated after each LF/LFSS vote |
| 16 | The guidance is French-market relevant | The knowledge base recommends SGOV, BIL, VOO, QQQ, IEF and GLD (US-domiciled, no KID) and centres on Fed, FOMC and DXY signals; most of the 7 default RSS feeds are US or English-language | Medium | UCITS equivalents; ECB, Banque de France, INSEE and AMF feeds |
| 17 | Prices are always current | The engine falls back silently to stored reference prices when offline (`market_data.py`), and the coach is fed the same wrong catalogue prices (`advisor.py`) | Medium | A staleness flag; no order sizing on prices older than one trading day |
| 18 | Assurance-vie money is always available | Sapin 2 (CMF art. L631-2-1) lets the HCSF suspend or limit withdrawals for 3 months, renewable, up to 6; never used to date | Low | Never hold the emergency fund in assurance-vie |
| 19 | Position limits are coherent | Reset sets a 40% maximum single position (`manager.py:111`), while the coach's own guidance says 25%. The cap is max(40% of NAV, 45% of the month's budget) (`manager.py:594`), so it never binds on a small portfolio | Low | One limit from one source; use min(), applied after the trade |
| 20 | Tests protect the strategy | 7 tests, none covering the defects above; one test (line 159) asserts that MTH.PA is hit by a rates headline, which encodes the mislabel | Medium | One regression test per fix (Appendix A) |

## 5. Capital Allocation & Stress-Test Summary

### 5.1 Current vs recommended allocation of €100 a month

| Line item | Current engine (live configuration, first month) | Recommended: Phase 2 "Balanced-simple 50/40/10" |
|---|---|---|
| Reserve and defensive | €20 Livret A (reserve sleeve) | €40 defensive: Livret A, LDDS or LEP, then assurance-vie fonds euros |
| Bonds | €20 MTA.PA (euro government 1–3Y), labelled assurance-vie | None: folded into the defensive sleeve |
| "Stable" equities | €25 HLT.PA (Europe healthcare), PEA | None |
| Equities | €20 ESE.PA (S&P 500), PEA | €50 PEA MSCI World ETF (DCAM ~€6.24 or WPEA ~€7.05 a unit) |
| Real assets | €5 IQQI.DE (global infrastructure), CTO | None |
| Gold | €10 4GLD.DE, CTO | €10 accrued in cash; one CTO gold purchase a year |
| Tactical (news and LLM) | Up to 30% of the invested budget when signals fire | €0 (disabled) |
| Orders per month | 10 (5 lines × 2 tranches) | 1 PEA order plus 1 transfer; 1 CTO order a year |
| Whole units bought at 8 Dec prices | 0 in every line | 7–8 units of the World ETF |
| Order fees per month | €4.22–€8.19 (5.3–10.2% of the €80 invested) | €0 on a free savings plan; at most €0.25 otherwise (0.5% PEA cap) |
| Leverage | None | None |
| Backtest DCA IRR, Jul 2014–Nov 2026 | +7.18% before fees; +6.52% or +5.87% after fees | +8.34% (no order fees) |
| Median 36-month IRR | +7.1% before fees; +4.0% or +1.1% after fees | +7.2% |
| Static max drawdown / 2022 | −6.9% / −4.1% | −9.3% / −5.6% |
| Bear case on €10,000: GFC-style crash | −€1,505 | −€1,970 |
| 2027 stagflation and French-spread stress on €10,000 | −€810 | −€1,000 |

The recommended mix carries slightly more equity risk (6.5% volatility against 6.3%). It is not chosen for its backtest return, which benefits from a strong decade for world equities. It is chosen because it can be executed, costs almost nothing, and shows its risk in one number: the equity share.

### 5.2 Bear / Base / Bull: €100 a month for 36 months (€3,600 contributed)

The figures cover 114 rolling windows with start months from July 2014 to December 2023. Bear is the 5th percentile end value, Base the median, Bull the 95th percentile.

| Plan | Bear | Base | Bull | Worst window (start) | Median IRR | Windows trailing the Livret A |
|---|---:|---:|---:|---:|---:|---:|
| Current engine lines, no fees | €3,736 | €3,984 | €4,167 | €3,636 (Apr 2015) | +7.1% | 1% |
| Current engine lines, CTO orders at €1 | €3,578 | €3,816 | €3,991 | €3,482 (Apr 2015) | +4.0% | 22% |
| Current engine lines, CTO orders at €1.99 | €3,430 | €3,658 | €3,826 | €3,338 (Apr 2015) | +1.1% | 55% |
| 50/40/10 World / Livret A / gold | €3,805 | €3,993 | €4,314 | €3,667 (Apr 2017) | +7.2% | 0% |
| 60/30/10 | €3,836 | €4,054 | €4,408 | €3,653 (Apr 2017) | +8.3% | 0% |
| 70/20/10 | €3,867 | €4,113 | €4,518 | €3,637 (Apr 2017) | +9.3% | 1% |
| 75/25 World / Livret A | €3,828 | €4,082 | €4,469 | €3,543 (Apr 2017) | +8.8% | 1% |
| 100% Livret A (historical rates) | €3,629 | €3,640 | €3,752 | €3,628 (Feb 2019) | +0.8% | — |

**Forward hurdles.** These are what the same €3,600 earns over the next 36 months at today's rates. They are arithmetic, not backtests.

| Hurdle | 36-month value |
|---|---:|
| Livret A at 1.7% | €3,690 |
| Livret A at 2.5% (projected for Feb 2027) | €3,733 |
| Fonds euros at 2.6%, net of 17.2% social charges | €3,714 |
| 10-year OAT bought monthly at 4.44% and held, coupons after the 31.4% PFU (price moves ignored) | €3,762 |

**Reading.** Before fees, the engine's lines clear every hurdle in most windows. With realistic fees at €1.99 per CTO order, the historical median of €3,658 would sit below every one of today's low-risk hurdles, even the Livret A at 1.7%. That is equity risk taken for no expected reward.

### 5.3 Shock scenarios on a €10,000 portfolio

| Scenario | Current engine lines | Catalogue-wide pillars (incl. MTH 25+Y, PMEH) | 50/40/10 | 60/30/10 | 70/20/10 | 75/25 | 100% Livret A |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2022 replay (actual calendar-2022 returns) | −€428 | −€906 | −€561 | −€712 | −€863 | −€996 | +€138 |
| GFC-style crash (assumptions calibrated on Jan 2008 to Mar 2009) | −€1,505 | −€1,921 | −€1,970 | −€2,440 | −€2,910 | −€3,325 | +€200 |
| 2027 stagflation and French-spread widening (assumptions) | −€810 | −€1,197 | −€1,000 | −€1,275 | −€1,550 | −€1,812 | +€250 |

**Scenario assumptions** (instrument returns; judgemental, not forecasts):

- **GFC-style crash.**
  - Equities: World and S&P 500 −45%; Stoxx Europe 600 −50%; Euro Stoxx Select Dividend −60%; water −45%; healthcare −30%; min-vol −30% to −35%; infrastructure −35%; European real estate −55%.
  - Bonds: EUR IG corporates −5%; euro government 1–3Y +4%, 7–10Y +8%, 25+Y +10%.
  - Gold +20%; Livret A +2%.
  - Calibration, 2 Jan 2008 to 9 Mar 2009: Stoxx Europe 600 (EXSA) −55.4%; Euro Stoxx Select Dividend 30 (EXSG) −68.5%; water (WAT) −47.2%; Europe healthcare (EXV4) −28.9%; euro government 1–3Y +2.6%, 7–10Y +8.7%, 15–30Y +2.4%.
- **2027 stagflation and French-spread stress** (energy-led inflation, higher policy rates, wider OAT–Bund spread).
  - Equities: World −25%; S&P 500 −27%; Stoxx Europe 600 −30%; Select Dividend −30%; water −22%; healthcare −15%; min-vol −15% to −18%; infrastructure −15%; European real estate −30%.
  - Bonds: EUR IG corporates −8%; euro government 1–3Y −1%, 7–10Y −8%, 25+Y −22%.
  - Gold +15%; Livret A +2.5%.

**Reading.**

- **Why the current lines look safest.** In a crash, 40% of the current lines sits in cash and short bonds and 10% in gold. The "defensive" equity and real-asset lines are not what protects them: spreading over the whole catalogue doubles the 2022 loss (−€906 against −€428).
- **The trade-off of the recommendation.** 50/40/10 gives up €465 more per €10,000 in a GFC-style crash, in exchange for simplicity and execution. The investor must accept that number in writing (Gate 4).

## 6. Dimension-by-dimension audit

| Dimension | Rating | Finding |
|---|---|---|
| 1. Thesis and edge | Red | The passive core needs no edge; the active layer claims an edge it cannot have |
| 2. Capital allocation, leverage and debt sizing | Red | No debt, but the contribution rules act like leverage on paper gains |
| 3. Hidden correlation and stress test | Amber | Bonds and "calm" equities failed together in 2022; gold and cash did the work |
| 4. Operational, labour and BFR realities | Red | Not executable at €100; no emergency fund outside the plan; wrong prices |
| 5. Fiscal, legal and holding structure | Amber | Right wrappers, wrong eligibility flags and outdated tax rates; no holding needed |
| 6. Synergies vs complexity | Red | 16 lines, three wrappers and a news overlay add cost and errors, not diversification |
| 7. Governance, KPIs and triggers | Amber | Alerts exist; a written policy, KPIs and kill/scale rules do not |
| 8. Pre-mortem vs OAT, fonds euros and equities | Amber | The main failure modes are self-inflicted and fixable |

### 6.1 Thesis and edge — Red

**What the engine actually does.** It layers four rule sets:

- (a) monthly cost averaging into six pillars across the Livret A, assurance-vie, PEA and CTO;
- (b) a tactical overlay of up to 30% of the invested budget, driven by RSS headlines and an LLM;
- (c) RSI/SMA entry timing with split tranches;
- (d) contribution scaling with gains, and a defensive switch after losses.

**Edge test.**

- **(a) needs no edge.** Its return is market beta minus cost and tax leakage. A French saver's real edge is structural:
  - the PEA after five years: gains free of income tax, with 18.6% social charges only;
  - assurance-vie after eight years: an annual allowance on gains of €4,600 for a single person or €9,200 for a couple;
  - tax-free regulated savings;
  - funds with a 0.20% TER;
  - near-zero trading costs, which the engine wastes.
- **(b) claims an information edge it cannot have.** The evidence on retail trading is negative: in Barber and Odean (2000), the most active households earned 11.4% a year against 17.9% for the market, and the AMF found that about 9 in 10 retail CFD and forex clients lose money (leveraged products, cited here for the behaviour rather than the instrument). The engine's inputs are public, delayed, mostly English-language headlines scored by keyword substring:
  - every item starts at a score of 0.12;
  - an ECB hearing with Christine Lagarde scored 0.95 ("critical");
  - 11 of the 109 stored titles match keywords by accident.
- **(c) loses money.** Tested on MSCI World from 2014 to 2026, it finished 0.23% behind investing on day one, with 243 orders instead of 147. Vanguard (2023) found that investing at once beat cost averaging about two-thirds of the time.
- **(d) is pro-cyclical** (§6.2).

**US-centric assumptions flagged.**

- The coach's knowledge base and fallbacks recommend SGOV, BIL, VOO, QQQ, IEF and GLD, and reason from Fed, FOMC and DXY signals.
- US-domiciled ETFs have no PRIIPs key information document, so EU retail investors cannot buy them.
- A euro saver's cash benchmark is the Livret A and €STR, not Treasury bills.

**Verdict.** Keep (a). Delete (b), (c) and (d).

### 6.2 Capital allocation, leverage and debt sizing — Red

- **Explicit leverage: none.** There is no borrowing, margin or derivatives. That is correct.
- **Implicit leverage: severe.** The contribution is the base plus 25% of *cumulative* unrealised gain, recomputed every month, so contributions follow the market rather than income. An engine test with a €10,000 gain produced a €2,600 budget in January, February and March 2027 alike. In the 2014–2026 replay the monthly ask grew as follows:

  | Month | Monthly ask |
  |---|---:|
  | Jul 2014 | €100 |
  | Jan 2019 | €222 |
  | Jul 2020 | €606 |
  | Jan 2022 | €1,483 |
  | Jul 2023 | €2,195 |
  | Jan 2025 | €7,038 |
  | Jul 2026 | €12,098 |
  | Nov 2026 | €15,783 |

  That totals €354,006 against €14,900 for the plan as stated. This is pro-cyclical sizing, the household equivalent of a margin loan that grows with prices. No saver can fund it, and the first unfunded month breaks the discipline the plan exists to enforce.
- **The documented intent is also flawed.** Applying 25% to the *month's* gain, together with Hold & Protect, adds €4,732 of contributions over the period (€19,632 against €14,900) for the same money-weighted return (7.46% vs 7.47%). Across 36-month windows it *lowers* the median annual return from 7.1% to 6.4%.
- **Hold & Protect is pro-cyclical.** It sets the reserve to 60% when P&L is zero or negative (`manager.py:569`). A fall in prices is when a monthly saver's euros buy the most units. Cutting risk purchases from 80% to 40% of the budget at those moments cost 1.03–1.27 points a year in the 2021–22 cohorts:

  | 36-month window start | Months in Hold & Protect | App IRR | Constant-plan IRR |
  |---|---:|---:|---:|
  | Jul 2021 | 8 | 8.22% | 9.25% |
  | Oct 2021 | 11 | 8.02% | 9.29% |
  | Jan 2022 | 9 | 7.71% | 8.87% |
  | Apr 2022 | 9 | 6.68% | 7.80% |

- **The position cap never binds.** It is computed as max(40% of NAV, 45% of the month's budget) (`manager.py:594`), so on a young portfolio the 45%-of-budget term always wins.
- **Household debt sizing.** Any consumer or revolving credit that costs more than the plan's expected return (indicatively ~5% APR, a rule of thumb) should be repaid before buying risk assets.

**Verdict.**

- A fixed contribution, indexed each January.
- No gain scaling and no stance switching.
- The buffer held outside the plan.
- Position limits applied after the trade.

### 6.3 Hidden correlation and stress test — Amber

Instrument behaviour, June 2014 to November 2026 (monthly total returns in euros):

| Line (engine role) | CAGR | Volatility | Max drawdown | 2022 | Correlation with MSCI World, full period | Correlation, 2022 |
|---|---:|---:|---:|---:|---:|---:|
| MTA euro gov 1–3Y (bonds) | +0.5% | 1.2% | −5.8% | −4.3% | +0.22 | +0.55 |
| MTD euro gov 7–10Y (intended bond line) | +0.9% | 5.7% | −22.0% | −19.2% | +0.31 | +0.67 |
| MTH euro gov 25+Y (actual ticker; proxy history) | +0.3% | 12.0% | −42.2% | −34.3% | +0.34 | +0.69 |
| IEAC EUR IG corporates | +1.3% | 4.5% | −16.1% | −13.6% | +0.58 | +0.71 |
| HLT Europe healthcare ("stable") | +7.5% | 13.8% | −19.9% | −6.3% | +0.61 | +0.76 |
| World min vol ("stable", as labelled) | +9.8% | 10.2% | −15.1% | −4.3% | +0.75 | +0.93 |
| EUN0 Europe min vol (actual ticker) | +7.6% | 11.1% | −18.8% | −13.2% | +0.73 | +0.84 |
| Euro Stoxx Select Dividend 30 ("stable", as labelled) | +7.2% | 15.9% | −36.3% | −13.5% | +0.65 | +0.59 |
| WAT water ("stable") | +10.6% | 14.0% | −20.4% | −16.7% | +0.81 | +0.96 |
| ESE S&P 500 in EUR (stocks) | +15.1% | 14.1% | −17.6% | −14.1% | +0.98 | +0.99 |
| CW8 MSCI World (reference) | +12.1% | 12.8% | −18.6% | −13.7% | 1.00 | 1.00 |
| IQQI global infrastructure (real assets) | +7.8% | 12.2% | −19.1% | −0.4% | +0.63 | +0.87 |
| PMEH European real estate (real assets) | +1.9% | 18.7% | −43.0% | −36.4% | +0.60 | +0.79 |
| 4GLD gold (commodities) | +10.9% | 14.0% | −24.5% | +7.1% | −0.02 | +0.05 |
| Livret A | +1.3% | 0.3% | 0.0% | +1.4% | — | — |

**Findings.**

- **In an inflation shock, the "bonds_cash" pillar stops being cash.** Its correlation with equities rose to between +0.55 and +0.71 in 2022, and the 7–10Y line lost 19.2%. The 25+Y fund the engine actually buys lost about a third. The 2026 regime (HICP 3.7%, the ECB hiking, a French spread of 124–130 bp) follows the 2022 template.
- **The "stable equities" pillar is equity.** Its 2022 correlations ran from +0.59 to +0.96. From January 2008 to March 2009, Euro Stoxx Select Dividend 30 lost 68.5%, water 47.2% and Europe healthcare 28.9%.
- **Gold was the only true diversifier.** It is the only line uncorrelated with equities, in 2022 (+0.05) as over the whole period (−0.02), and it explains about one point of the default mix's 6.9% CAGR (5.9% without gold). Any backtested mix holding 10% gold is flattered by a decade in which gold returned 10.9% a year.
- **Spreading across more catalogue lines adds risk.** Catalogue-wide pillars, including the 25+Y fund and real estate, lost 9.2% in 2022 against 4.1% for the default lines, with a −11.0% maximum drawdown.
- **Euro stress results are in §5.3.** On €10,000, the current lines lose €428 in a 2022 replay, €1,505 in a GFC-style crash and €810 in a 2027 stagflation and French-spread stress.

**Verdict.**

- The defensive sleeve holds cash-like instruments only: the Livret A, LDDS, LEP, fonds euros, or government bonds of three years or less.
- Equity is one world fund.
- Gold is capped at 10%.
- The equity share is the single risk dial.

### 6.4 Operational, labour and BFR realities — Red

- **Execution.**
  - PEA holdings are whole units. The monthly tranches of €2.50–€12.50 face unit prices of €33.99–€177.00, so they buy zero units in every line.
  - Rounding each line up to one unit would cost €487.84 a month, nearly five times the budget.
  - The plan generates ten orders a month: five invested lines, each in two tranches.
- **Costs.**
  - PEA brokerage is legally capped at 0.5% of the order (€0.23 a month here).
  - The four monthly CTO orders cost €1–€1.99 each, which is €4.22–€8.19 a month, or 5.3–10.2% of the €80 invested.
  - Over 2014–2026 this cuts the money-weighted return from 7.18% to 6.52% or 5.87%.
- **Data integrity.** Nine of the 14 market-priced lines carry a reference price more than 20% away from the 8 December close. Four hold another fund's or share class's price (ratios 1.8 to 25.6) and five are stale (ratios 0.73 to 0.79). The engine falls back to these prices silently when offline, and the AI coach quotes them.

  | Symbol | Catalogue reference price | Close on 8 Dec 2026 | Ratio |
  |---|---:|---:|---:|
  | PMEH.PA | €328.00 | €12.81 | 25.6× |
  | CSH2.PA | €1,054.20 | €110.70 | 9.5× |
  | MTH.PA | €166.40 (the 7–10Y fund's price; MTD is €167.80) | €71.60 | 2.3× |
  | SEL.PA | €42.10 | €23.44 | 1.8× |
  | 4GLD.DE | €81.20 | €111.86 | 0.73× |
  | MEUD.PA | €246.80 | €325.95 | 0.76× |
  | EUN0.DE | €62.40 | €81.63 | 0.76× |
  | CW8.PA | €532.50 | €698.83 | 0.76× |
  | ESE.PA | €26.85 | €33.99 | 0.79× |

- **BFR equivalent: liquidity.**
  - The engine's reserve sleeve (20%, rising to 60%) mixes emergency money with investment money and feeds the P&L and stance logic.
  - A household needs a buffer outside the plan: 3–6 months of essential expenses, or 6–12 months if self-employed or on a single income (a planning rule of thumb).
  - In a labour market at 8.2% unemployment (+0.4 point in a year), with 71,153 business failures in the 12 months to October 2026 (+4.5% year on year, +19.9% above the 2010–19 average), job loss is a bigger threat to a monthly plan than market volatility.
- **Labour equivalent: the investor's attention.**
  - The app polls every 30 minutes and pushes alerts at a 0.55 score, a threshold 18% of items cross.
  - It labels 6% of items "critical".
  - The cost is behavioural (§6.8, failure mode 5).

**Verdict.**

- One order a month, in a fund with a low unit price.
- The buffer held outside the plan.
- Price-integrity checks before any order is sized.

### 6.5 Fiscal, legal and holding structure — Amber

| Wrapper | Role in the plan | Tax on gains (2026 rules) | Clock, ceiling and constraints | Engine issues |
|---|---|---|---|---|
| Livret A / LDDS / LEP | Buffer and defensive sleeve | Exempt | Ceilings €22,950 / €12,000 / €10,000; LEP means-tested (2026 income ceiling for a single person: €23,028) | None |
| PEA | Equities | After 5 years: no income tax, 18.6% social charges. Before 5 years: a withdrawal closes the plan (limited exceptions) and gains are taxed at 31.4% | €150,000 deposit ceiling; eligible EU/EEA equity funds only; whole units | CSH2 and MEUD flagged as PEA but ineligible; unheld tactical symbols default to PEA |
| Assurance-vie | Fonds euros (defensive); unit-linked funds | Before 8 years: 12.8% + 17.2% = 30%. After 8 years: €4,600 / €9,200 allowance on gains, then 7.5% (premiums up to €150,000) + 17.2% | No ceiling; Sapin 2 withdrawal-freeze risk (CMF art. L631-2-1) | MTA listed "in assurance-vie": ETF availability depends on the contract **[verify]** |
| CTO | Only what a PEA cannot hold (gold ETC) | PFU 31.4% (12.8% + 18.6%), or the progressive scale on election | None | Holds 2 of 5 invested lines and 4 of 10 monthly orders |

- **PRIIPs.** US-domiciled ETFs (VOO, SGOV, BIL, QQQ, IEF, GLD) cannot be sold to EU retail investors without a key information document (European Parliament question E-9-2021-004745). The app must never propose them.
- **Outdated tax content.** The coach's knowledge base still states "30% flat tax" and "17.2% social charges". Since 1 January 2026, the PFU is 31.4% and PEA social charges are 18.6% (LFSS 2026, art. 12). Assurance-vie stays at 17.2%. Any after-tax comparison the coach makes is wrong for the CTO and the PEA.
- **Holding structure (template question).** A personal holding company subject to IS is not justified at this size:
  - there are no operating dividends to shelter, and ETF units cannot qualify for the régime mère-fille, which requires stakes of at least 5%;
  - the reduced 15% IS rate applies only to the first €42,500 of profit;
  - running costs are fixed;
  - LF 2026 created a 20% tax on non-professional assets held by holdings worth €5 million or more with mostly passive income **[verify details]**, which shows the direction of travel.

**Verdict.** The wrapper map is right, but the eligibility data and tax rates are not. Gate 1 applies. Revisit a holding structure only if an operating business generates distributable cash (Appendix C).

### 6.6 Synergies vs complexity — Red

**Complexity inventory.** The engine carries all of the following:

- 16 catalogue lines across 7 asset classes;
- 3 investment wrappers plus regulated savings;
- 4 stances and 3 tranche ratios;
- a news scorer with 7 feeds and an LLM synthesis layer;
- rule-based fallback "hedges";
- 30-minute polling.

**Diversification delivered** (static mixes, rebalanced monthly, July 2014 to November 2026):

| Mix | Lines | Orders a month at €100 | CAGR | Volatility | Max drawdown | 2022 |
|---|---:|---:|---:|---:|---:|---:|
| Current engine default lines | 6 | 10 | +6.9% | 6.3% | −6.9% | −4.1% |
| Catalogue-wide pillars | 14 | — | +6.4% | 6.8% | −11.0% | −9.2% |
| 50/40/10 World / Livret A / gold | 3 | 1 | +7.8% | 6.5% | −9.3% | −5.6% |
| 60/30/10 | 3 | 1 | +8.9% | 7.8% | −11.1% | −7.1% |
| 70/20/10 | 3 | 1 | +10.0% | 9.1% | −13.0% | −8.6% |
| 75/25 World / Livret A | 2 | 1 | +9.4% | 9.6% | −14.1% | −9.9% |

**Reading.**

- Diversification is all but exhausted at three lines.
- The extra pillars contribute fees and errors:
  - €4.22–€8.19 a month in order costs;
  - three mislabelled lines;
  - two PEA-eligibility errors;
  - nine reference prices more than 20% off the market;
  - a unit test that encodes a mislabel.
- The one real synergy is educational: a coach that explains French wrappers is valuable, but only if its content is correct.

**Verdict.** Three lines, one order a month.

### 6.7 Governance, KPIs and kill/scale triggers — Amber

**Current state.**

- Alert thresholds exist: notify at 0.55, "immediate" at 0.72, "critical" at 0.80.
- The app polls every 30 minutes and issues LLM recommendations.
- There is no investment policy statement (IPS), no benchmark, no KPI set, no written kill or scale rule and no decision log.

**Cost of exiting each component:**

| Exit route | Cost of exiting | Note |
|---|---|---|
| Current engine-driven plan | €0 today | The live database holds no positions: this is the cheapest moment to restructure |
| Livret A / LDDS / LEP | €0, same day | — |
| PEA before 5 years | Plan closed; gains taxed at 31.4% (12.8% + 18.6%) | Limited exceptions exist **[verify on service-public.fr]** |
| PEA after 5 years | 18.6% social charges on gains; no income tax; partial withdrawals allowed | The clock is the asset: open early |
| Assurance-vie before 8 years | Gain share of the withdrawal taxed at 12.8% + 17.2% | Contract exit fees, if any; Sapin 2 freeze risk |
| Assurance-vie after 8 years | €4,600 / €9,200 annual allowance on gains, then 7.5% + 17.2% | — |
| CTO and gold ETC | 31.4% on gains plus brokerage on the sale | Capital losses can be carried forward 10 years against gains (standard rule) |

**Verdict.** Adopt the cadence, KPIs and triggers in §7.3–7.5 before any automated order.

### 6.8 Pre-mortem: top five failure modes over 24–36 months — Amber

*It is December 2029. The plan has failed: it either returned less than a Livret A, fonds euros or OAT, or it was abandoned. Why?*

Hurdles for €100 a month over the next 36 months (€3,600 contributed), computed at today's rates:

| Hurdle | 36-month value |
|---|---:|
| Livret A at 1.7% | €3,690 |
| Livret A at 2.5% (Feb 2027 projection) | €3,733 |
| Fonds euros at 2.6%, net of 17.2% social charges | €3,714 |
| 10-year OAT bought monthly at 4.44% and held, coupons after 31.4% PFU, price moves ignored | €3,762 |

For the equity reference, the 75/25 World / Livret A mix had a historical median of €4,082 and a worst window of €3,543.

| # | Failure mode | Mechanism | Likelihood if unfixed | € impact (€100 a month, 36 months) | Early warning | Pre-commitment |
|---|---|---|---|---|---|---|
| 1 | Contribution blow-up, then abandonment | Gain top-ups and the phantom demo portfolio demand more than income | High | A €10,000 paper gain asks €2,600 a month; once the plan is abandoned, the hurdle is missed by default | Monthly ask above 1.5× base | Fix A1–A2; cap the budget; confirm anything above base |
| 2 | Fee and execution drag | 10 orders a month, CTO fees, unfillable tranches | Near-certain | Median €3,658–€3,816 against €3,984 before fees; at €1.99 per CTO order, 55% of windows trail the Livret A and the median falls below every hurdle above | Fees above 1% of the monthly flow | One order a month; one CTO order a year |
| 3 | Correlated drawdown in a stagflation and French-spread shock | Bond, dividend and real-estate lines fall with equities; Hold & Protect cuts buying at the bottom | Medium, and the regime is already present | −€810 to −€1,197 per €10,000; −1.03 to −1.27 points of IRR in 2022-type cohorts | OAT–Bund spread above 175 bp; HICP above 4% | Cash-like defensive sleeve; keep buying through drawdowns |
| 4 | Tax or compliance accident | Ineligible fund routed to the PEA; US ETF suggested; outdated tax rates in advice | Medium | Rejected orders at best; at worst a PEA irregularity that risks closure **[verify with broker and BOFiP]** | Any order outside the ISIN whitelist | ISIN whitelist; tax table updated each year |
| 5 | Behavioural failure | 18% of headlines trigger alerts and 6% are "critical"; tactical trades; selling after a fall | Medium–high | The most active traders lagged the market by 6.5 points a year (Barber & Odean); selling at a GFC-style trough locks in −€1,505 to −€3,325 per €10,000 | Any trade outside the monthly order; more than 4 alerts a month | Signed IPS; tactical sleeve off; weekly digest only |

**Bottom line.** Four of the five failure modes are self-inflicted and can be fixed before launch. Only the third is market risk, and §5.3 sizes it in euros.

## 7. Hardened blueprint

### 7.1 Sequencing and allocation tiers

| Tier | Purpose | Instruments and wrapper | Rule | Funding |
|---|---|---|---|---|
| 0: Liquidity buffer (BFR) | Job loss and emergencies | LEP if eligible, then Livret A, then LDDS | 3–6 months of essential expenses (6–12 if self-employed or on a single income); held outside the plan, never in assurance-vie | 100% of monthly savings until full |
| 1: Tax clocks | Start the PEA 5-year and assurance-vie 8-year clocks | PEA at an online broker with free savings plans; low-fee online assurance-vie with a fonds euros and no entry fees | Open both now with a small first deposit | One-off |
| 2: Core plan, default "Balanced-simple 50/40/10" | Long-term growth with one visible risk dial | €50 into a PEA MSCI World ETF (DCAM ~€6.24 or WPEA ~€7.05 a unit, TER 0.20%); €40 defensive (Livret A or LDDS up to the ceilings, then fonds euros); €10 a month accrued in cash for gold, bought once a year as whole units of a physically backed gold ETC on the CTO | One order a month on a fixed day; ±5-point bands; rebalance with new money first | €100 a month, indexed each January |
| 2b: Growth options | Higher expected return | 60/30/10 or 75/25 | Only if the IPS horizon is at least 8 years and the investor signs off the GFC-style loss (−€2,440 or −€3,325 per €10,000) | — |
| 3: Satellite (optional) | Ideas and learning | Any UCITS fund | At most 5% of the portfolio, only after the core reaches €10,000, funded with new money only; reviewed after 24 months against the core | — |
| Engine tactical sleeve | — | — | Disabled (0%) until a pre-registered 24-month out-of-sample test shows it beats the core by at least 1 point a year after costs | — |

### 7.2 Liquidity and BFR buffers

- **Emergency buffer (Tier 0).** It sits outside the portfolio, is never counted in performance and is never invested.
- **Known-expense buffer.** Any money needed within three years (a car, a flat deposit) stays in the Livret A or fonds euros, never in equities.
- **Volatility buffer.** The 40% defensive sleeve is the rebalancing reserve. In a drawdown, new money buys equities first, and no sale is needed while drift stays under 10 points.
- **Withdrawal order:** Livret, then fonds euros, then CTO, then PEA (after five years). This sequence minimises tax and preserves the clocks.

### 7.3 Governance cadence

| Cadence | Time needed | What happens | Output |
|---|---|---|---|
| Monthly, automated | 0 min | The contribution executes the day after payday; no decisions | Broker confirmation |
| Quarterly | 15 min | KPI review (§7.4); check fees and drift; no trades unless a band is breached | One-line log entry |
| Annually, in late January once the 1 February Livret A rate is known | 1 hour | Rebalance with new money; raise the contribution in line with income; update the tax table after the LF and LFSS; re-sign the IPS; check broker and fund costs | Updated IPS |
| Event-driven | As needed | Only pre-committed triggers: life events, band breaches, engine-integrity failures. Never headlines | Decision record |

### 7.4 KPIs and thresholds

| KPI | Green | Amber | Red |
|---|---|---|---|
| Contribution adherence, last 12 months | 12 of 12 | 10–11 | Under 10 |
| Emergency buffer, months of essential expenses | At or above target (3–6) | 2 to target | Under 2 |
| Order fees as % of the monthly contribution | ≤ 0.5% | 0.5–1% | Over 1% |
| Weighted fund TER | ≤ 0.25% | 0.25–0.40% | Over 0.40% |
| Drift of any sleeve from target | ≤ 5 points | 5–10 points | Over 10 points |
| Drawdown against the IPS tolerance in € | Under half the tolerance | Half to full tolerance | Tolerance breached |
| Money-weighted return vs policy benchmark (50% MSCI World EUR / 40% Livret A / 10% gold), rolling 3 years | Within 0.5 point a year | 0.5–1.5 points behind | More than 1.5 points behind |
| Engine integrity test suite | All pass | — | Any failure: engine frozen |
| Trades outside the monthly plan, per quarter | 0 | 1 | 2 or more |

### 7.5 Scale / Hold / Exit criteria

| Decision | Criteria (all required) | Action |
|---|---|---|
| Scale the contribution | Buffer full; 12 of 12 months contributed; savings surplus confirmed | Raise the contribution with income each January |
| Scale the risk | All of the above; horizon of at least 8 years; signed acceptance of the next mix's GFC-style € loss; one real drawdown of at least 10% lived through without selling | Move one step (50/40/10 → 60/30/10 → 75/25), at most one step a year |
| Hold | KPIs green or amber; drawdown within tolerance | Do nothing; keep contributing |
| De-risk a component | Money needed within 3 years, or a drawdown beyond tolerance confirmed at the annual review (never intra-month) | Redirect new money to the defensive sleeve; move the earmarked amount over 6–12 months |
| Kill the engine | Any integrity test fails; monthly ask above 1.5× base; any order outside the ISIN whitelist | Freeze automated orders and revert to the manual one-line plan |
| Kill the tactical sleeve | It stays at 0% unless it passes the pre-registered test in §7.1 | — |
| Exit the whole plan | Life events only (home purchase, job loss beyond the buffer) | Follow the withdrawal order in §7.2 |

## 8. Portfolio Manager validation checklist — Go/No-Go gates

**Status key:**

- **Pass:** proof provided and threshold met.
- **Fail:** threshold not met.
- **Unknown:** proof not yet provided.
- **Open:** action not yet taken.

### Gate 0: Investor readiness (financial proofs)

| # | Proof required | Threshold | Status, 8 Dec 2026 |
|---|---|---|---|
| 0.1 | Budget or 3 months of bank statements | Monthly surplus of at least €100 after expenses | Unknown |
| 0.2 | Statements for the Livret A, LDDS and LEP | Buffer of at least 3 months of essential expenses (6 if self-employed) | Unknown |
| 0.3 | List of debts with their APRs | No consumer or revolving credit above ~5% APR | Unknown |
| 0.4 | Written horizon | Invested money not needed for at least 5 years; nearer needs held in the defensive sleeve | Unknown |

### Gate 1: Fiscal and wrapper proofs

| # | Proof required | Threshold | Status, 8 Dec 2026 |
|---|---|---|---|
| 1.1 | PEA opening confirmation with date | Open, with the 5-year clock running | Open |
| 1.2 | Assurance-vie first-premium date and fee schedule | Open; no entry fees; fonds euros available | Open |
| 1.3 | Latest tax notice (avis d'imposition) | LEP eligibility checked (2026 income ceiling €23,028 for a single person); marginal rate known for the PFU vs progressive-scale choice | Unknown |
| 1.4 | ISIN-level eligibility check for every line (justETF, KID, broker) | 100% of PEA lines eligible; every fund UCITS with a KID | Fail: CSH2 and MEUD flagged PEA; VOO reachable |
| 1.5 | The app's tax table | PFU 31.4%; PEA social charges 18.6%; assurance-vie 17.2% | Fail: coach states 30% and 17.2% |

### Gate 2: Execution proofs

| # | Proof required | Threshold | Status, 8 Dec 2026 |
|---|---|---|---|
| 2.1 | Broker fee schedules (PEA, CTO, assurance-vie) | Order fees no more than 1% of monthly flows | Fail: 5.3–10.2% in the current design |
| 2.2 | Dry run of one month's orders at live prices | Every order buys at least one whole unit; residual cash no more than €10 | Fail: 0 units in all 5 lines |
| 2.3 | Order count | At most 2 orders a month | Fail: 10 |

### Gate 3: Engine integrity (technical proofs)

| # | Proof required | Threshold | Status, 8 Dec 2026 |
|---|---|---|---|
| 3.1 | Gain-reinvestment fix plus test (A1) | A constant gain gives a constant budget; capped at 1.5× base | Fail |
| 3.2 | No demo re-seed after Start Fresh, plus test (A2) | 0 holdings after reset and restart | Fail |
| 3.3 | No default wrapper; ISIN whitelist; tests (A3–A4) | Unknown symbols rejected | Fail |
| 3.4 | Catalogue corrected, plus price sanity test (A5–A8) | 0 mislabels; prices within ±20% of the last close | Fail |
| 3.5 | Stale-price guard plus test (A9) | No order sizing on prices older than one trading day | Fail |
| 3.6 | Replay of the €100 plan over 2014–2026 | Contributions equal €14,900 exactly | Fail: €354,006 |

### Gate 4: Behavioural and social proofs

| # | Proof required | Threshold | Status, 8 Dec 2026 |
|---|---|---|---|
| 4.1 | Signed one-page investment policy statement | States the objective, horizon, contribution, mix, rebalancing rule and a no-news-trading rule | Open |
| 4.2 | Written acceptance of the chosen mix's bear case in € | For example, 50/40/10: −€1,970 on €10,000 in a GFC-style crash, without selling | Open |
| 4.3 | Income-stability assessment | Buffer sized to job and sector risk (unemployment 8.2% in Q3 2026) | Unknown |
| 4.4 | Alert policy | Tactical alerts off; at most a weekly digest | Fail: push alerts at a 0.55 score (18% of items) |

### Gate 5: Governance proofs

| # | Proof required | Threshold | Status, 8 Dec 2026 |
|---|---|---|---|
| 5.1 | KPI sheet with the §7.4 thresholds | Exists, with the first quarterly review dated | Open |
| 5.2 | Policy benchmark | 50% MSCI World EUR / 40% Livret A / 10% gold, written down | Open |
| 5.3 | Calendar | Quarterly and January reviews booked | Open |

**Decision rule.**

- **Engine-driven investing.** Requires Gates 0–3 passed and Gate 4 signed, with Gate 5 completed within 30 days. Today the decision is **No-Go**.
- **Tier 0 and Tier 1 actions.** These need no engine: build the buffer, and open the PEA and the assurance-vie. Today the decision is **Go**.
- **The manual Tier 2 plan.** This can start as soon as Gate 0, items 1.1–1.3 and items 4.1–4.2 are passed:
  - one €50 order into a PEA World ETF;
  - €40 into the Livret A;
  - €10 a month set aside for the annual gold purchase.

## Appendix A — Engine defects and remediation backlog

| ID | Priority | Location | Defect | € impact | Fix | Regression test |
|---|---|---|---|---|---|---|
| A1 | P0 | `portfolio/manager.py:533`, `554` | 25% of cumulative unrealised P&L added to the budget every month | €100 becomes €2,600 a month at a €10,000 gain; €354,006 vs €14,900 over 2014–2026 | Reinvest realised income or the net gain since the last allocation; cap at 1.5× base | A constant gain over 3 months gives a constant budget |
| A2 | P0 | `db.py:372–373` | Demo holdings re-seeded whenever the holdings table is empty | Phantom €16,532.90 portfolio; budget €425.60 | Seed only at first install, behind a demo flag | Start Fresh, then restart: 0 holdings, stance FIRST_START |
| A3 | P0 | `portfolio/manager.py:682` | Unheld tactical symbols default to "PEA" | Gold ETC, MTA and VOO routed to the PEA | Wrapper taken from the catalogue; unknown symbols rejected | VOO is rejected |
| A4 | P0 | `market/catalog.py:75`, `203` | CSH2.PA and MEUD.PA flagged PEA | Ineligible orders | PEA flag from verified ISIN data | Every PEA line is in the eligibility file |
| A5 | P0 | `market/catalog.py:108`; test at line 159 | MTH.PA labelled 7–10Y, stability "High"; it is the 25+Y fund (LU1686832194) | 2022: −34.3% (proxy) vs −19.2% for 7–10Y | Switch to MTD.PA (7–10Y) or relabel as long duration; fix the test | Label, ISIN and duration agree |
| A6 | P1 | `market/catalog.py:141` | EUN0.DE described as World min vol; it is Europe min vol (IE00B86MWN23); World is IQQ0.DE | 2022: −13.2% vs −4.3% | Correct the ticker or the label | Label and ISIN agree |
| A7 | P1 | `market/catalog.py:156` | SEL.PA described as Euro Stoxx Select Dividend 30; it tracks Stoxx Europe Select Dividend 30 | Wrong exposure; reference price €42.10 vs €23.44 | Correct the name and price | Label and ISIN agree |
| A8 | P1 | `market/catalog.py:265` and others | 9 of 14 reference prices more than 20% off: PMEH €328 vs €12.81; CSH2 €1,054.20 vs €110.70; MTH €166.40 vs €71.60; SEL; five more stale by 21–27% (4GLD, MEUD, EUN0, CW8, ESE) | Unit counts off by up to 25× | Price sanity check against the last close | Prices within ±20% |
| A9 | P1 | `market/market_data.py` (fallback) | Silent fallback to stored prices when offline | Orders sized on wrong prices | Staleness flag; refuse to size orders | Offline: no orders |
| A10 | P1 | `portfolio/manager.py:569` | Hold & Protect: reserve set to max(reserve, 60%) after losses | −1.03 to −1.27 points of IRR in 2022 cohorts | Remove; use rebalancing bands | A loss month uses the same split as a gain month |
| A11 | P1 | `portfolio/manager.py:594` | Position cap = max(40% of NAV, 45% of budget) | The cap never binds early on | Use min(); apply after the trade | A single line stays at or under the cap |
| A12 | P1 | `portfolio/manager.py:669`, `758` | Tranche split (0.30–0.35 on WAIT, 0.5 otherwise) | +65% orders; −0.23% | One order per line | One order per line per month |
| A13 | P1 | `rag/seed_data.py:21`, `61`, `77`, `96`, `187` | US ETFs (SGOV, BIL, VOO, QQQ, IEF, GLD) recommended | Not purchasable under PRIIPs | UCITS equivalents | Content check: no US ISINs |
| A14 | P1 | `rag/seed_data.py:221`, `229` | "30% flat tax", "17.2% social charges" | Wrong after-tax comparisons | 31.4% / 18.6% / 17.2%, with effective dates | Tax table check |
| A15 | P2 | `ingestion/rss.py:123`, `143`; `config.py:59` | 0.12 base score; substring keyword matching; notify at 0.55 | 18% of items notify; false positives | Word-boundary matching, source weights, FR/EU feeds; weekly digest | "peaks" does not match "PEA" |
| A16 | P2 | `portfolio/manager.py:93`, `111` vs coach content | 40% maximum position vs 25% in the guidance | Inconsistent advice | One configuration source | Coach and engine agree |
| A17 | P2 | `frontend/src/components/modals/RiskMixModal.jsx` | Presets duplicated in the frontend; "Guaranteed Cash" label also covers CSH2, a money-market ETF that is not guaranteed | Misleading label | Read presets from the API; reserve "guaranteed" for the Livret A and fonds euros | Labels match the backend |
| A18 | P2 | `tests/test_investment_agent.py` | 7 tests, none covering A1–A17 | Regressions go undetected | Add the tests listed above | Continuous-integration gate |

## Appendix B — Methodology and limitations

- **Data.**
  - Monthly total returns in euros from Yahoo Finance adjusted closes, downloaded on 8 December 2026. Each close is dated by its exchange-local trading day, and a month's value is its last close.
  - Instrument statistics cover June 2014 to November 2026; static mixes and DCA replays cover July 2014 to November 2026 (149 months).
  - The Livret A uses its official rate path, applied monthly.
- **Proxies.** Longer histories stand in for the following lines:
  - MTH 25+Y (short history): iShares Euro Government 15–30Y (IBGL).
  - HLT: iShares Stoxx Europe 600 Health Care (EXV4).
  - MEUD: iShares Stoxx Europe 600 (EXSA).
  - The labelled Euro Stoxx Select Dividend 30: EXSG.
  - The labelled World min vol: IQQ0.
- **DCA method.**
  - €100 is invested at each month end. Money-weighted IRR is computed by bisection.
  - Rolling 36-month windows: 114, with start months from July 2014 to December 2023.
  - Two simulators are used:
    - engine-faithful: the reserve is fixed at 20% of each contribution and the core fills underweights;
    - target-steering: every sleeve, including the Livret A, steers to target without selling.
  - The same pillars give 7.47% and 7.18% full-period IRR respectively. The difference comes from method, not substance, so every comparison stays within one simulator.
- **Fees.** PEA brokerage at the 0.5% legal cap; CTO orders at €1 or €1.99; assurance-vie and Livret transfers free; fund TERs embedded in prices. Exit taxes are not modelled.
- **Timing test.** CW8 daily closes, investing on the first trading day of each month; WAIT and DCA tranches complete 10 trading days later.
- **Stress tests.** Judgemental shocks, listed in §5.3; they are not forecasts.
- **Hindsight.**
  - 2014–2026 had strong world equities (CW8 +12.1% a year) and an exceptional gold run (+10.9% a year).
  - The only joint bond–equity drawdown in the sample is 2022.
  - Removing gold cuts the default mix's CAGR from 6.9% to 5.9%.
- **Engine checks.** Run on a copy of the live database; `engine_checks.py` reproduces them on a throwaway database. No production data or code was modified.
- **RSS statistics.** The 109 items stored in the live database on 8 December 2026.
- **Sources not used.** Bpifrance and Xerfi publications were not needed for a retail strategy. Appendix C relies on Argos, Banque de France, Altares and legal sources instead.
- **Revision 2 (8 December 2026).**
  - The first version dated every Yahoo close one day early: the files stamp each close at local midnight, and converting the stamps to UTC moved them to the previous day. In months whose first day was a trading day, the month-end value was the next month's first close (for example, 1 April 2020 instead of 31 March 2020).
  - All backtest figures were recomputed with exchange-local dates. The largest changes:
    - the gain-reinvestment replay asks €354,006 (was €341,783) and peaks at €15,783 (was €15,586);
    - equity and mixed-portfolio maximum drawdowns are up to 4 points smaller;
    - bond–equity correlations in 2022 are higher (+0.55 to +0.71), and gold's is +0.05 (was −0.15);
    - Hold & Protect costs 1.03–1.27 points a year (was 0.95–1.31).
  - The reference-price check now covers every catalogue line: nine lines, not six, are more than 20% off the market.
  - The verdict, the recommendation, the shock scenarios and every gate are unchanged.

## Appendix C — Business-holding benchmarks

These benchmarks are not used in the verdict. They are provided so the same framework can be applied if an operating company or a holding is added later.

| Topic | Benchmark | Date | Source |
|---|---|---|---|
| Mid-market valuation (EBE/EBITDA multiples) | Argos Index: 8.8× EBITDA; funds 10.2×; strategic buyers 7.9× | Q2 2026 | Argos Wityu |
| SME borrowing cost | New loans to SMEs at 3.84% on average; credit standards tightened | Sep 2026 | Banque de France |
| Business failures | 71,153 over 12 months to Oct 2026; +4.5% year on year; +19.9% vs the 2010–19 average | Oct 2026 | Banque de France via Boursorama; France Épargne |
| Payment delays (BFR) | Average delay of 12.3 days beyond terms | Q2 2026 | Altares via Le Journal des Entreprises |
| Statutory payment terms | 60 days from invoice, or 45 days end of month (Code de commerce, art. L441-10) | Standing rule | Standard rule |
| Minimum wage | SMIC €12.02 an hour, €1,823.03 gross a month from 1 Jan 2026; +2.41% on 1 Jun 2026 to €1,867.02 | 2026 | info.gouv.fr |
| Corporate tax | IS at 25%; 15% on the first €42,500 of profit for qualifying SMEs (raising the band to €100,000 was not retained) | LF 2026 (Loi 2026-103) | Swim Legal; LF 2026 |
| Large-company surtax | Contribution exceptionnelle extended | LF 2026 | DLA Piper |
| CVAE | Rate frozen at 0.28%; abolition timetable 2028–2030 **[verify]** | LF 2026 | DLA Piper |
| Holdings tax | 20% on non-professional ("sumptuary") assets of holdings with at least €5 million of assets, controlled at least 50%, with passive income above 50% (CGI art. 235 ter C) **[verify]** | LF 2026 | Actu-Juridique |
| Dividends paid to individuals | PFU 31.4% (12.8% + 18.6%) | From 1 Jan 2026 | LFSS 2026, art. 12 |
| Régime mère-fille | 95% exemption of qualifying dividends (stake of at least 5% held 2 years; 5% add-back, 1% within a tax group) | Standing rule | BOFiP, IS-BASE series **[verify]** |
| Intégration fiscale | At least 95% ownership; group-level IS | Standing rule | BOFiP, IS-GPE series **[verify]** |
| Management fees and holding animatrice | Fees must pay for real services at arm's length (risk: acte anormal de gestion); "animatrice" status needs evidence of real group steering | Standing doctrine | **[verify with counsel]** |
| CFE | Not researched for this memo | — | — |

## Appendix D — Sources

All accessed on 8 December 2026. Publication dates are given where known.

### Macro, rates and markets

- Euronews, "ECB hikes rates to 2.5% as energy shock pushes eurozone inflation higher", 10 Sep 2026. [euronews.com](https://www.euronews.com/2026/09/10/ecb-hikes-rates-to-25-as-energy-shock-pushes-eurozone-inflation-higher)
- European Central Bank, account of the monetary policy meeting of 9–10 September 2026, published 8 Oct 2026. [ecb.europa.eu](https://www.ecb.europa.eu/press/accounts/2026/html/ecb.mg261008~a10153d090.en.html)
- MarketIntelLabs, ECB December 2026 rate-decision preview (market-implied odds; secondary source). [marketintellabs.com](https://marketintellabs.com/research/ecb-december-rate-decision-2026)
- Banque de France Webstat, €STR series. [webstat.banque-france.fr](https://webstat.banque-france.fr/fr/catalogue/estr/ESTR.B.EU000A2X2A25.WT)
- Morgen Capital, €STR barometer (2.444% on 2 Dec 2026). [morgen-capital.fr](https://www.morgen-capital.fr/barometre-des-taux/ester)
- MLQ.ai, "Euro zone inflation eases to 3.7% in November" (Eurostat flash), Dec 2026. [mlq.ai](https://mlq.ai/news/euro-zone-inflation-eases-to-37-in-november-as-energy-and-core-slow/)
- INSEE, consumer prices, November 2026 (provisional). [insee.fr](https://www.insee.fr/fr/statistiques/9161375)
- INSEE, ILO unemployment, Q3 2026. [insee.fr](https://www.insee.fr/fr/statistiques/9118603)
- Boursorama, European market wrap with OAT and Bund yields, 8 Dec 2026. [boursorama.com](https://boursorama.com/bourse/actualites/l-europe-vue-dans-le-vert-en-attendant-le-marathon-des-banques-centrales-actualise-7a026205abdeb2d04b441332a0f49d45)
- Idéal Investisseur, OAT–Bund spread history (peak 174.6 bp on 22 Oct 2026). [ideal-investisseur.fr](https://www.ideal-investisseur.fr/en/markets/oat-bund-spread.html)
- France 24 / AFP, "Dette : S&P maintient la note de la France mais menace de la dégrader", 27 Nov 2026. [france24.com](https://www.france24.com/fr/info-en-continu/20261127-dette-s-p-maintient-la-note-de-la-france-mais-menace-de-la-d%C3%A9grader)
- Agence France Trésor, France's credit ratings (Fitch A+ negative, 30 Oct 2026; Moody's Aa3 negative). [aft.gouv.fr](https://www.aft.gouv.fr/en/frances-credit-ratings)
- Prix du baril, Brent at $89.68 on 8 Dec 2026. [prixdubaril.com](https://prixdubaril.com/news-petrole/75286-brent-sous-90-dollars-malgre-quatre-petroliers-en-feu-a-ormuz.html)
- MSCI, MSCI World Index (EUR, price) factsheet, 30 Oct 2026. [msci.com](https://www.msci.com/documents/10199/255599/msci-world-index-eur-price.pdf)
- NPR, US equities in correction, 20 Nov 2026. [npr.org](https://www.npr.org/2026/11/20/g-s1-154797/nasdaq-sp500-stock-market-ai-sink-negative)
- FXStreet / Danske Bank, "AI-driven sell-off lifts volatility", 8 Dec 2026. [fxstreet.com](https://fxstreet.com/news/equities-ai-driven-sell-off-lifts-volatility-danske-bank-202612080712)

### Regulated savings and fonds euros

- Ministry of the Economy, Livret A and LEP rates from 1 Aug 2026. [presse.economie.gouv.fr](https://presse.economie.gouv.fr/?p=181486)
- info.gouv.fr, Livret A rate increase from 1 Aug 2026. [info.gouv.fr](https://www.info.gouv.fr/actualite/augmentation-du-taux-du-livret-a-a-compter-du-1er-aout-2026)
- Meilleurtaux, Livret A projection for 1 Feb 2027, Nov 2026 (projection). [meilleurtaux.com](https://placement.meilleurtaux.com/livret-epargne/actualites/2026-novembre/livret-a-vers-quel-taux-au-1er-fevrier-2027.html)
- La finance pour tous, LEP income ceilings for 2026, 22 Apr 2026. [lafinancepourtous.com](https://www.lafinancepourtous.com/2026/04/22/livret-depargne-populaire-plafonds-de-revenus-pour-2026/)
- Meilleurtaux, fonds euros at 2.6% in 2025 according to France Assureurs, Mar 2026. [meilleurtaux.com](https://placement.meilleurtaux.com/assurance-vie/actualites/2026-mars/assurance-vie-2025-fonds-euros-a-2-6-selon-france-assureurs.html)
- ACPR, 2025 revaluation of life-insurance contracts, 30 Jun 2026. [acpr.banque-france.fr](https://acpr.banque-france.fr/system/files/2026-06/20260630_AS180_revalorisation_2025.pdf)

### Tax, law and eligibility

- Hagnéré Patrimoine, LFSS 2026 (Loi 2025-1403) art. 12: CSG on capital income from 9.2% to 10.6%, social charges 18.6%, PFU 31.4%. [hagnere-patrimoine.fr](https://www.hagnere-patrimoine.fr/guides-patrimoine/comment-payer-moins-impots/lfss-2026-article-12-prelevements-sociaux)
- DLA Piper, Loi de financement de la sécurité sociale 2026, Jan 2026. [dlapiper.com](https://www.dlapiper.com/fr-fr/insights/publications/2026/01/loi-de-finance-de-la-securite-sociale-2026)
- Meilleurtaux, "PEA : les cotisations sociales passent à 18,6 % en 2026", Feb 2026. [meilleurtaux.com](https://placement.meilleurtaux.com/bourse/actualites/2026-fevrier/pea-les-cotisations-sociales-passent-a-18-6-en-2026.html)
- Selectra, flat tax at 31.4% and the investments that stay at 30% (assurance-vie). [selectra.info](https://selectra.info/finance/actualites/marche/flat-tax-31-4-placements-restes-a-30-pourcent)
- Meilleurtaux, assurance-vie taxation after 8 years. [meilleurtaux.com](https://placement.meilleurtaux.com/assurance-vie/fiscalite-assurance-vie/fiscalite-apres-8-ans.html)
- Village de la Justice, Sapin 2 and assurance-vie (CMF art. L631-2-1). [village-justice.com](https://www.village-justice.com/articles/impact-loi-sapin-sur-assurance-vie-francaise-luxembourgeoise-perspectives)
- Selectra, Sapin 2 withdrawal freeze. [selectra.info](https://selectra.info/finance/actualites/marche/assurance-vie-loi-sapin-2-blocage-retraits)
- European Parliament, written question E-9-2021-004745 (PRIIPs and US ETFs). [europarl.europa.eu](https://www.europarl.europa.eu/doceo/document/E-9-2021-004745_EN.html)
- justETF, Amundi PEA MSCI World (DCAM, FR001400U5Q4): PEA-eligible, TER 0.20%. [justetf.com](https://www.justetf.com/en-at/etf-profile.html?isin=FR001400U5Q4)
- justETF, Amundi Smart Overnight Return (CSH2, LU1190417599): not PEA-eligible. [justetf.com](https://www.justetf.com/en/etf-profile.html?isin=LU1190417599)
- justETF, the fund behind MTH.PA (LU1686832194): 25+Y euro government bonds. [justetf.com](https://www.justetf.com/en/etf-profile.html?isin=LU1686832194)
- Eligibility of MEUD, HLT, SEL, ESE, CW8, WPEA, EUN0 and the water ETF was checked on their justETF profiles in the same session.

### Brokers and costs

- BoursoBank, brokerage fees help page (PEA cap at 0.5%). [boursobank.com](https://www.boursobank.com/aide-en-ligne/bourse/comment-investir-en-bourse/fonctionnement-de-la-bourse/question/quels-sont-les-frais-de-courtage-chez-boursobank-17227195)
- MoneyVox, BoursoBank stock-market tariffs. [moneyvox.fr](https://www.moneyvox.fr/epargne/boursorama-banque/bourse)
- DCA Tracker, Trade Republic review (free savings plans, €1 per order). [dcatracker.fr](https://dcatracker.fr/comparatif/trade-republic)
- S'investir, Trade Republic PEA (whole units). [sinvestir.fr](https://sinvestir.fr/pea-trade-republic/)

### Behaviour and timing evidence

- Barber, B. M. and Odean, T. (2000), "Trading Is Hazardous to Your Wealth", *Journal of Finance* 55(2), 773–806. [doi.org](https://doi.org/10.1111/0022-1082.00226)
- Vanguard (Feb 2023), "Cost averaging: Invest now or temporarily hold your cash?". [vanguard.com](https://corporate.vanguard.com/content/dam/corp/research/pdf/cost_averaging_invest_now_or_temporarily_hold_your_cash.pdf)
- Que Choisir, AMF study: nine in ten retail online traders lose money. [quechoisir.org](https://www.quechoisir.org/actualite-trading-en-ligne-neuf-particuliers-sur-dix-perdent-de-l-argent-n4671/)

### Business benchmarks (Appendix C)

- Argos Wityu, Argos Index mid-market, Q2 2026. [argos.fund](https://argos.fund/mid-market-argos-index-q2-2026/)
- Banque de France, business financing statistics, Sep 2026. [banque-france.fr](https://www.banque-france.fr/fr/statistiques/credit/financement-des-entreprises-2026-09)
- Boursorama / Banque de France, business failures to Oct 2026. [boursorama.com](https://www.boursorama.com/actualite-economique/actualites/france-le-nombre-de-defaillances-d-entreprises-est-reste-stable-en-octobre-selon-la-banque-de-france-8347d7899a66346b9e2fce971160efdf)
- France Épargne, 71,153 business failures at end-October 2026. [france-epargne.fr](https://www.france-epargne.fr/news/defaillances-dentreprises-palier-a-71-153-fin-octobre-les-eti-en-hausse-de-25-sur-un-an)
- Le Journal des Entreprises, Altares Q2 2026 payment delays (12.3 days). [lejournaldesentreprises.com](https://www.lejournaldesentreprises.com/article/altares-chiffre-123-jours-le-retard-de-paiement-moyen-en-france-au-deuxieme-trimestre-2026-2147726)
- info.gouv.fr, SMIC from 1 Jan 2026. [info.gouv.fr](https://www.info.gouv.fr/actualite/le-smic-revalorise-au-1er-janvier-2026)
- info.gouv.fr, SMIC from 1 Jun 2026. [info.gouv.fr](https://www.info.gouv.fr/index.php/actualite/le-smic-revalorise-le-1er-juin-2026)
- Swim Legal, reduced 15% IS rate. [swim.legal](https://www.swim.legal/blog/taux-reduit-is-15-conditions-plafond-calcul-pme)
- Actu-Juridique, the new tax on holding companies. [actu-juridique.fr](https://www.actu-juridique.fr/fiscalite/fiscal-finances/tout-comprendre-sur-la-nouvelle-taxe-sur-les-holdings-patrimoniales/)
- DLA Piper, final Loi de finances 2026, Feb 2026. [dlapiper.com](https://www.dlapiper.com/fr-fr/insights/publications/2026/02/projet-definitif-de-loi-de-finances-2026)

### Code and analysis evidence

- The repository files and line numbers cited in Appendix A.
- Engine replays, backtests and stress tables can be reproduced with the scripts in `research/strategy_audit_2026_12/` in this repository. Its README maps each script to the sections of this memo.
