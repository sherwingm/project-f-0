# Timestamp-safe Arm A replay and remaining data gaps

10 December 2026. Reproducible implementation: causal_replay.py and test_causal_replay.py; full row results and coverage: causal_replay_results.csv and causal_replay_summary.json. Registered in strategies/S1_arm_a_causal_replay_PREREG.md. Four focused timing/censorship tests pass. No live rules, services or orders were changed.

## What changed

The prior minute engine selected exits from the last candle of the session. This research replay instead uses a traded 15:20 option open as the decision-price proxy and the next traded 15:21 open minus the appropriate historical tick as a possible fill. It re-evaluates the existing stop, five-session decay and T-1 exit for each held session rather than holding the original exit date fixed. Entry uses a traded 09:16 open plus the date's tick. A missing required decision or execution candle censors the path; no zero-volume fill is invented. Fees and slippage are modeled at 1x and 2x. These are last-trade candle proxies, not actual historical asks or bids.

Correction: an initial research run mistakenly applied the generic paper-account T-2 forced exit to rule trades. The server explicitly excludes rule positions from that forced exit. That run was discarded and the correction was registered before the corrected run. The corrected replay uses the rule's T-1 condition. Because initial aggregate results were seen, this is a descriptive analysis, not a blind test.

## Coverage and selected outcomes

Out of 242 selected contracts, 24 completed the strict replay across 21 distinct signal dates. The remainder are 78 missing traded entry candles, 63 outside the modeled entry budget/floor, 62 missing a required 15:20 decision, 7 missing the entry session, 6 missing full paths, and 2 missing a required 15:21 execution. These categories are the first blocking reason for each contract and do not describe all underlying data gaps. Missing at a single minute may indicate no trade rather than missing archive data; neither case proves there was no quote or fill.

- 2024: 5 closed, 0/5 reached +50%, 0/5 +100% or +200%; mean booked -65.26%, median -64.14%.
- Q1 2025 reconstruction: 3 closed, 2/3 reached +50%, none +100% or +200%; mean booked -57.55%, median -59.14%.
- Later 2025: 5 closed, 3/5 reached +50%, 2/5 +100%, 2/5 +200%; mean booked -17.78%, median -67.90%.
- 2026: 11 closed, 7/11 reached +50%, 7/11 +100%, 4/11 +200%; mean booked -43.04%, median -56.03%.

These are completed, selected and heavily censored paths; they are not a trustworthy estimate of all trades or live performance. A candle high is not a sellable bid. Returns are after modeled fees and slippage, and the original contract selection remains based in part on entry-day total volume, older expiry rules and an older quiet-day rule. The replay covers the selected contract, not every strike that could have been selected live.

## Indicator sensitivity

The separately registered causal_indicator_test.py checks the four earlier candle indicators plus delta and IV against +50% highs after 09:46 and before this replay's new exit. Reuse of previous features means an additional preselection by the prior research. Only 22 observations remain across all periods, and group counts are tiny. In 2026 the above-VWAP group was 3/6 versus 3/4 at/below; none of the computable six-indicator Holm-adjusted tests in any cohort passed. This is not evidence that the rules cannot work; it is insufficient data to establish a prediction.

## What a stronger backtest still needs

1. Point-in-time options-chain quotes at each entry, with strike, expiry, lot, bid, ask, depth, volume as known then and the exchange ban list, to reconstruct the actual contract walk without future-day volume.
2. Time-stamped option bids/asks and sizes throughout each holding period, to replay realistic entry, stop checks, exits and capacity rather than infer fills from candles.
3. Point-in-time events, signal calculation, session calendars, expiry rules and rule versions, plus independent validation dates and realistic latency, charges and partial fills.
4. Historical exchange order-and-trade data, where available and licensed, can improve market reconstruction. NSE describes paid historical order and trade data for the F&O segment at https://betanseapi.nseindia.com/static/market-data/eod-historical-data-subscription. It is not currently connected here; do not imply it was acquired or that any paid data is available without a subscription.

The current provider's minute re-fetches did not turn the missing/zero-volume decision bars into traded candles. These missing inputs cannot be manufactured by a mathematical formula, and the other library utilities are not automatically strategies. No method has yet demonstrated a robust, executable improvement.
