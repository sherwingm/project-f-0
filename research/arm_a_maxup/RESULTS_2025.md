# Arm A first-session exit backtest, 2025

Run 9 December 2026 from the existing one-minute stock-option paths, using the fixed first-session rule registered in S1_arm_a_maxup_20261209_PREREG.md. This is a retrospective slice of previously studied data, not an independent blind validation. The full reproducible script is first_close.py.

The saved Arm A LIVE-CLOSE minute baseline contains 50 entries from 29 April through 18 November 2025. On those 50, the saved historical maximum based on minute highs reached +50% for 19, +100% for 9, and +200% for 7. Mean max up was +75.14%, median +24.78%. The saved baseline booked 3 winners, mean -46.06%, median -59.15%, and -₹178,949.43. These historical highs include the saved engine's exit-day candles through its own close and are not confirmed executable bids.

The fixed candidate checks the first session's 15:19 candle close against 75% of entry and, when at or below that threshold, simulates a sale at the 15:20 candle open minus the historical tick. Both bars must have positive volume. The comparison uses the original saved exit and the project's charges and category slippage. The baseline exit is based on the old closing-bar engine, not a 15:20 bid, and its stored entry/exit bars may have zero volume. The option contract was originally selected using same-day volume, which would not be fully known at the morning entry. The baseline uses older expiry and quiet-day rules.

Of the 50 entries, 6 triggered with a measurable fill, 21 were above threshold, 3 had already exited by the first-session close, 19 lacked a traded 15:19 bar, and one met the threshold but lacked a traded 15:20 bar. Missing bars retain the original result; they are not evidence of a fill.

| Entry | Stock | Difference from saved baseline, percentage points of entry premium | Difference in net rupees |
|---|---|---:|---:|
| 1 Aug | INDIGO | +7.48 | +763.28 |
| 4 Aug | AMBUJACEM | +33.14 | +2,853.08 |
| 8 Aug | HEROMOTOCO | +23.67 | +1,657.85 |
| 29 Oct | INDUSTOWER | +35.70 | +3,611.42 |
| 4 Nov | SHRIRAMFIN | -2.59 | -203.79 |
| 6 Nov | TITAN | -23.84 | -2,585.07 |

Four of six improve. Their mean difference is +12.26 percentage points and total +₹6,096.77 at 1× costs, or +12.07 points and +₹6,006.04 at doubled charges and slippage. Across the full 50-row baseline, with unobservable cases left unchanged, the difference is +1.47 points and the aggregate moves from -₹178,949.43 to approximately -₹172,852.66. This is not an executable portfolio simulation for the 20 unobservable first-session cases. SHRIRAMFIN first reached +50% after the candidate exit.

There are 73 2025 Arm A LIVE rows in the daily file; the minute baseline is 50. Its entry window begins April 2025, so January-March and missing minute contracts are not covered. HDFCBANK, signal 21 July 2025, 2080 call expiring 28 August, has no raw path in the local minutes file. A read-only Upstox expired-contract query on 9 December returned 59 listed contracts but no matching 2080 CE for that expiry, so it could not be added. See GitHub Actions run 48268268588. A successful workflow status means the probe ran, not that this contract was retrieved.

Six triggered observations are insufficient to establish improvement. This retrospective 2025 analysis does not establish a predictive edge or justify changing the live rule. The distinct later 2026 historical split and the observed paper-bid comparison are reported in RESULTS.md.
