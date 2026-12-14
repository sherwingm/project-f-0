# Full qtmath audit — partial work and data gaps

13 December 2026. Requested scope includes all arms and index strategy families, both raw and liquidity-filtered and both 1x and 2x costs. This work is incomplete. No live rules were changed.

## Discovery

`discover.py` inventories 152 trade-named CSV files into `trade_table_inventory.csv` (1,044 file/group rows). Rows are metadata groups, not unique strategies: files may be duplicated, skipped records, research variants, and feature/maximum-up tables. `data/results/S3_G1_forward_trades.csv` is empty and could not be parsed. Some strategies may live in files without `trades` in their names, so the scan is not exhaustive. The requested clean instrument, entry/exit and unique strategy inventory remains incomplete.

`S1_armb_hold_and_nifty_trades.csv`: raw A/LIVE 343, B/LIVE 134, B/H8 134, B/H11 134, B/S8 134, S/LIVE 177, S_miss/LIVE 101. These include records outside the minute window and may include excluded trades. `g1_research/results/g1_live_replay_trades.csv` contains 259 G1 rows, including 154 G1-F rows. The earlier 140 A and 55 B subset is the saved option-minute LIVE-CLOSE baseline, not the full daily source. No assumption is made that B's longer-hold variants are distinct live arms.

## Existing validated raw 1x series

Copied unchanged from `research/arm_ab_qtmath/`: `arm_a_daily_returns.csv`, `arm_b_daily_returns.csv`, `arm_combined_daily_returns.csv` and all nine `cli_*.txt` reports. Each has 459 observed market sessions 2024-10-17–2026-08-24 and an illustrative ₹500,000 initial account. A 140 saved trades, B 55; all B trades match A, so the combined deduplicated series equals A. All nine qtmath CLI runs report no evidence of edge. These use saved historical model fills, not live positions. They include zero-volume marks and entry-day-volume selection, and therefore are neither causally filtered nor look-ahead-free. The CLI's narrative incorrectly says normal VaR understates historical VaR while reporting a larger normal VaR.

## Unfinished / required before claiming results

- Reconstructing a causally chosen option contract requires point-in-time chain and eligibility data for all candidate strikes. Deleting the entry-day-volume filter from a file of already selected contracts cannot undo the selection. Candle data for the preselected contract alone is insufficient.
- An exit candle's volume is only known after the bar and cannot be used at entry. A retrospective execution-quality filter is a selected-sample sensitivity, not an ex-ante causal liquidity gate; zero traded volume does not prove an absent bid. Historical spread/depth is not supplied by OHLCV.
- G1-F and index strategy daily returns must be constructed separately with correct overnight marks, trade dates, matching historical 1x/2x fills, actual session calendars, and strategy-specific instrument mappings. Do not fill missing data with zero or treat daily settlement P&L as daily marked-to-market returns. Non-entry days may have open overnight exposure.
- Establish reproducible pre-session volatility classifications from the appropriate index data; high/low splits cannot be called HMM outputs without fitting a causal past-only model.
- No `master_qtmath_summary.csv`, 2x series, filtered series, regime results or G1-F / other-index CLI outputs have been produced in this partial work. No positive-Sharpe strategy has been identified by the copied A/B baseline reports. Do not interpret missing results as failures or successes.

## 14 December update: G1-F historical 1x

`g1f_daily.py` reconstructed 512 session returns for 2024-10-01–2026-10-26, including 2024-11-01's observed special-session option mark, from 154 saved simulated G1-F trades and real-market option candles. The ₹500,000 illustrative account ends at ₹747,046.08, matching saved net P&L of ₹247,046.08. On entry days of overnight holdings, it uses the observed option close less entry fill and entry fee; the residual recorded net P&L is booked at exit. This time allocation is a model, not an actual account statement.

The retrospective exact entry- and exit-minute positive-volume filter retains 152/154 trades; missing/zero-volume is not proof of an absent bid. It ends at ₹742,618.95. It uses exit-time information and cannot be treated as an ex-ante causal filter; no full-day contract-selection look-ahead was repaired. Entry VWAP proxy is (high+low+close)/3 and is not actual VWAP or a bid/ask spread.

All six G1-F 1x CLI logs at trials 1, 10 and 50 are in this folder. The raw 1x observed annualized Sharpe is 1.6624; the retrospective-filtered value is 1.6391. Both are in-sample and the versioned CLI cannot detect data snooping or bad fills. The 1-trial CLI says EDGE LOOKS REAL, but that is its printed statistical verdict, not proof; trials 10/50 are hypothetical and not known true counts. Its prose incorrectly says normal VaR understates historical VaR even where the printed normal VaR exceeds it. The CLI Kelly outputs are model-based leverage, not a recommended position size.

`partial_qtmath_summary.csv` includes only A, B, deduplicated A+B and G1-F raw/filtered at 1x. Regime labels use previous available VIX close below 12.565 vs at least 12.565, and omit marks older than 3 calendar days; better observed mean does not establish a predictive edge. 2x columns are blank. `g1f_liquidity_audit.json` includes trade-level observations and exclusions. Source 2x trade P&L was calculated using separately simulated fills and may exit at a different time; mapping it to 1x exit dates without a verified 2x replay would be false. Exact volume for a 2026-10-26 exit file is unavailable locally.

This is still partial: all other index strategies, a robust full inventory, 2x costs, a causal contract-selection rebuild and full missing-data acquisition have not been completed. Do not interpret missing rows as results.
