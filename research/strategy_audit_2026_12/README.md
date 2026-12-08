# Strategy audit, December 2026: analysis scripts

These scripts produce every backtest, engine replay and statistic in the [Investment Committee memo](../../docs/IC_Memo_Portfolio_Strategy_Audit_2026-12.md). They are research code. Nothing in `src/` imports them, and they never write to the app's database.

## Reproduce the memo's numbers

From the repository root:

```bash
# 1. Download daily prices from Yahoo Finance into research/strategy_audit_2026_12/data/
uv run python research/strategy_audit_2026_12/fetch_data.py

# 2. Run every market-data analysis; outputs go to data/results/
uv run python research/strategy_audit_2026_12/run_all.py

# 3. Engine behaviour, on a throwaway database (no network, never touches data/runtime/)
uv run python research/strategy_audit_2026_12/engine_checks.py

# 4. News-scorer statistics, read-only on the app's database
uv run python research/strategy_audit_2026_12/rss_stats.py data/runtime/investment_agent.db
```

Compare `data/results/` with [`reference_output/`](reference_output/), which holds the outputs from the 8 December 2026 download the memo used. A later download can move some figures slightly:

- Yahoo revises adjusted closes when funds pay distributions.
- The Livret A rate path in `common.py` stops at the 1 August 2026 rate. Extend `LIVRET_A_PATH` after each review.
- `rss_stats.py` reads whatever news items the database holds now. The reference output used the 109 items stored on 8 December 2026.

`fetch_data.py` and the market-data scripts read and write only `data/` next to them, and take no paths from the command line. That folder is git-ignored: price histories are downloaded, not committed. `fetch_data.py` overwrites the files there, so copy the folder first to keep an earlier download.

## Which script supports which part of the memo

| Script | Memo sections | What it computes |
|---|---|---|
| `common.py` | — | Price loading, Livret A rate path, mixes, shock assumptions, IRR, the two DCA simulators |
| `fetch_data.py` | — | Daily adjusted closes for the catalogue lines and the proxy funds |
| `instruments.py` | §6.3, §6.6 | Risk of each line, correlation with MSCI World, static mixes |
| `catalog_prices.py` | §6.4, Appendix A (A8) | Catalogue reference prices against the latest close, with a ±20% check |
| `catalog_spread.py` | §6.3, Appendix B | Pillars spread over the whole catalogue; the default mix without gold |
| `engine_replay.py` | §1, §4, §6.2 | Gain-reinvestment blow-up and each rule set, July 2014 to November 2026 |
| `timing_and_fees.py` | §4, §6.1, §6.2, §6.4 | RSI/SMA entry timing, whole units at €100 a month, Hold & Protect cohorts, fee drag |
| `static_plans.py` | §5.1, §5.3 | Target-steering plans, GFC calibration, shock scenarios on €10,000 |
| `fee_cases.py` | §4, §5.1, §6.4 | Realistic order fees on the live plan |
| `risk_matched.py` | §5.1, §7.1 | The "Balanced-simple" candidates against the current pillars |
| `scenarios.py` | §5.2, §5.3, §6.6, §6.8 | Bear / Base / Bull over 36 months, statistics and shocks per mix, forward hurdles |
| `engine_checks.py` | §1, §4, Appendix A (A1, A2, A3, A10) | Start Fresh re-seeding, gain double-counting, PEA default for unheld symbols, Hold & Protect |
| `rss_stats.py` | §4, §6.1, §6.4 | Share of news items above each alert threshold; keywords matched inside longer words |
| `run_all.py` | — | Runs the market-data scripts and saves each output as Markdown |

## Method notes

- **Two simulators** (memo, Appendix B). `simulate` replays the engine's rules: a fixed 20% reserve, with the rest filling the most underweight pillars. `dca_static` steers every sleeve, the Livret A included, toward its target without selling. Their results differ by method, so compare plans within one simulator.
- **Dates.** Yahoo stamps each close at local midnight. `read_close` keeps the exchange-local trading date; converting to UTC would shift every close one day early. Revision 2 of the memo corrected exactly that.
- **Proxies.** Longer histories stand in for lines whose own history starts after mid-2014 or whose ticker and label disagree (`INSTR` in `common.py`).
- **Scope.** Shock scenarios are judgemental assumptions, not forecasts. Taxes are not modelled, and fees appear only where a script says so.
