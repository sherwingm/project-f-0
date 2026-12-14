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

## 14 December: 2x cost update and recovered NIFTY data

Restored missing `2026-10-26.parquet` for NIFTY expiry 2026-10-27 from locally cached `origin/index-data` Git blob, SHA256 c3124075342b952483584706ba44e142533903ade6ac7f742961df58e036e619. The recovered file causes the current engine to stop the 2026-10-23 G1-F trade at 14:09 on 26 Oct: 1x -₹4,827.69 versus previously saved +₹3,727.39; 2x -₹4,955.82 versus saved +₹3,474.02. The old saved result used incomplete data.

Replayed 154 original G1-F entries at 1x/2x with the current engine; no exit-date differences. Restored data and later dated fees change results; max discrepancy from saved is ₹8,555.08 at 1x. Net +₹239,046.55 at 1x and +₹205,490.12 at 2x. The 512-session equity series use observed intermediate marks and each replay's recorded exit P&L; do not use the older daily series as the paired baseline. See g1f_2x_replay_audit.csv and six CLI logs.

CLI annual return/Sharpe: 1x 20.0% / 1.62, 2x 17.7% / 1.42. DSR at 10 trials is 81% / 70%; at 50 trials 51% / 38%. Trial counts are illustrative, not verified. The one-trial CLI verdict is an unadjusted in-sample statistic, not proof. Its VaR explanation is reversed where normal VaR exceeds historical VaR.

Arm A/B fixed-fill 2x cost stress: A net -₹299,612.72, B -₹75,388.78 versus A -₹262,839.90 and B -₹61,304.65 at 1x. They double estimated fees and slippage while holding old fill prices and exit decisions fixed, not full 2x engine replays. Daily files and nine CLI logs are labeled fixedfill_2x.

Other index strategies, 2x liquidity filtering, causal strike selection and a complete master table remain unfinished. With restored data the old saved exit-timestamp filter now retains 153/154, but that filter does not use the corrected exit for the changed trade; no corrected filtered comparison is claimed.

## Corrected G1-F 1x/2x volume comparison

Both scenarios are now filtered separately at their own actual engine entry and exit minute, after restoring the missing 2026-10-26 file. Each retains 153/154 records; the excluded 2026-10-19 trade has no exact 15:29 exit candle on 2026-10-21. This is a retrospective completeness screen, not a causal trading rule or proof of an absent quote. Recomputed 1x net ₹238,346.81, 2x net ₹205,052.20; raw 154-trade net ₹239,046.55 and ₹205,490.12. At 1x the filtered CLI reports annualized return 19.9%, Sharpe 1.61; at 2x 17.7%, Sharpe 1.42. DSR trial 10: 81% / 70%; trial 50 is in the six saved `g1f_corrected_volume_*` logs. All model, data and selection limitations previously documented apply.

`master_qtmath_partial.csv` collects the available A/B fixed-fill 2x sensitivities and corrected G1-F raw and filtered 1x/2x runs, not a complete master table. Arm 2x fixes previous fills and stops; G1-F re-simulates cost-dependent fills and stop checks. Different data windows and methods preclude a direct fair ranking.

## Remaining index checks

The S3 P4 saved primary-cell records contain 248 sessions from 2024-10-01 to 2025-09-30, all trades closing on the entry day. Comparison with nonempty F&O daily files finds the 2024-11-01 special session absent. There is no saved strategy evaluation for that session, so inserting a zero or calling the resulting series complete would be unsupported. The existing P4 strategy and many other index cells remain unprocessed in this audit; no additional data was fetched in this update. Any later sealed periods remain sealed. Therefore the overall audit and complete master table remain unfinished.

## P4 index recorded-sample check

The P4 primary cell in `data/results/S3_P4_trades.csv` records 248 days and 58 traded events, with separately saved 1x and 2x outcomes. `p4_recorded_sample.py` uses the `traded` indicator, not hypothetical net values on rows not traded, and constructs arithmetic-equity daily returns on INR 500,000. Net outcomes are -INR 22,297.01 and -INR 31,413.69; qtmath annualized return / Sharpe are -4.59% / -1.46 and -6.54% / -2.05. All six CLI outputs are saved. This is an incomplete recorded-sample diagnostic: the 2024-11-01 special session is missing, and the source reports missing prices. Zero returns for non-traded saved rows reproduce recorded outcomes, not proof all missing observations were flat. No liquidity screen or causal repair was performed. Do not rank against other strategies without resolving coverage and window differences. The remaining index strategies remain unprocessed.
