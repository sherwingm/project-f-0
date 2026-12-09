# 2025 Arm A minute-data coverage and Upstox retrieval

The original 2025 contract manifest contains 72 Arm A call option paths. This audit checks the entry-session 09:16 open, 15:19 close and 15:20 open required by the previously registered replay.

| Entry-session minute | Traded candle | Absent candle | Zero-volume candle |
|---|---:|---:|---:|
| 09:16 | 43 | 22 | 7 |
| 15:19 | 33 | 7 | 32 |
| 15:20 | 38 | 7 | 27 |

Counts include one path missing entirely. The counts across times overlap. In all, 44 of 72 contracts have at least one absent or zero-volume decision candle. The complete contract-level inventory is in coverage_2025.csv. An absent candle can mean missing data or no recorded trade. A zero-volume candle is present but does not prove an executable price.

On 9 December, GitHub Actions run 48269153806 requested all 44 paths again through the project's Upstox expired-options API. Upstox returned candles for 43 contracts, totaling 347,177 rows. The remaining contract, HDFCBANK 2080 CE expiring 28 August 2025, was not in the 59 contracts returned for that expiry.

Comparing the three decision minutes in all 43 returned paths, every absent, zero-volume and traded classification matched the existing dataset. No previously unusable decision minute became a positive-volume candle. The new file is saved locally in fetched_coverage/S1_v10_bandarm2025coverage_minutes.csv; it is a data artifact and is not committed. The GitHub run has the downloadable artifact.

This audit addresses the existing selected contracts only. It does not establish why the 2025 source trade list starts in April or recreate missing January–March candidate selection. The absence of a print at a single minute cannot demonstrate that a trade could or could not fill using a bid or ask; a separate source of time-stamped quotes would be required for that.
