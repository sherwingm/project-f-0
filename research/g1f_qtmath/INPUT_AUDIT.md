# G1-F qtmath validation: input and reproducibility audit

13 December 2026. This audit concerns both the earlier Arm A work and a requested G1-F statistical validation. No live deployment, order, or server restart.

## Prior Arm A work

The previous expanded Arm A run executed `C:\Users\sherw\.venvs\fo\Scripts\python.exe research/arm_a_maxup/full_2024_profit_replay.py`. It attempted 242 selected contracts under three rules (baseline, +50% target, armed trail), not 500 strategies. Input list, exact script and known limitations: `research/arm_a_maxup/FULL_2024_PROFIT_RESULT.md`, `research/arm_a_maxup/full_2024_profit_replay.py`, and `research/arm_a_maxup/full_2024_profit_results.csv`. Main original files were `C:\Users\sherw\project-f-0\data\results\S1_armb_hold_and_nifty_trades.csv`, `S1_v10_bandarmab2_contracts.csv`, `S1_v10_bandarmab2_minutes.feather`, plus `research/arm_a_maxup/q1_2025_daily_trades.csv`, `q1_manifest.csv`, and local-only `q1_upstox/S1_v10_bandarmq12025_minutes.csv`. Selected entries were 2024-10-17–2026-08-17; saved minute paths are 2024-10-17–2026-09-29 and Q1 2025-01-13–2025-02-27. Prices are historical candles; separate unit tests used synthetic inputs. Two minute input files are local-only, so branch alone cannot reproduce results.

## New G1-F input audit

`g1_research/results/g1_live_replay_trades.csv`, filtered to `g1f == 1`, has 154 rows and entry dates 2024-10-01–2026-10-23. Its SHA-256 is `bca437133dd80567f2c73ee63788aefb62a6e54107045d178a4affc628dbb974`. `index_context_research/regime_investigation/interim/agent2_anatomy/anatomy_dataset.csv` has 154 matching rows, last exit 2026-10-26, SHA-256 `99fc347139a129a2d3067cfcfbba95d803005388d5c7c351229edae7d2f81e9a`. The source describes modeled historic one-lot trades on actual NIFTY option minute candles, not real fills. No actual G1-F live ledger was found in the local `origin/paper-state` snapshot.

The files join one-to-one and all 154 have `repro_status == ok`. The recorded and later engine net percentages differ on 115 rows (maximum 0.26 percentage points), consistent with the documented later date-versioned tax calculation; exit reasons match. A successful data join is not proof of execution or a statistical edge. Entry and close records, and 119 observed entry-session marks for the 119 overnight positions, were extracted from `C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY` using `audit_market_inputs.py`; output `g1f_input_audit.json`. The marks are last-trade candle closes up to 30 minutes old, not guaranteed bid prices. The extractor asserts that 1x modeled entry fill matches the saved rounded fill within ₹0.0051. All 154 saved rows contain a 2x net-P&L value.

## CLI availability and outstanding requirements

The previously supplied local quant-trading-math copy is 1.0.0 and has no `qtmath-check` console entry point. A fresh clone of upstream commit `19e52378e8ac499bd833d51c35bb6efbadf4315c` is version 1.2.0. It was installed in the conversation-local `qtmath-validation-env` and `qtmath-check --help` succeeds. No `qtmath-check` metrics or DSR have been run for G1-F yet.

The current research branch full committed file inventory is `research_branch_inventory_3c0782b97.txt` in the parent workspace; the prior audit inventory at commit 7e4554ec was `research_branch_inventory_7e4554ec.txt`. The 3c0782b97 inventory predates this audit's subsequent commit; compare with `git ls-tree -rl HEAD` for later additions. Staged Q1 files and untracked market files are not committed branch files.

Pending: an approved/verified capital denominator for meaningful daily account returns, and the exact count of all relevant candidate variations tried before selecting G1-F. The project registry records several studies and parameter grids but does not establish one exhaustive exact number. A per-trade-premium series is not a daily portfolio-return series: 119 trades were held overnight, and no-trade days and overlapping positions affect the account path. Do not invent the denominator, variation count or unobserved daily marks. The upstream CLI's default dispersion across variants is an assumption even when a trial count is known.
