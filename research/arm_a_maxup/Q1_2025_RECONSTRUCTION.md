# Arm A January–March 2025 data reconstruction

The original v8 selection deliberately started on 1 April 2025. On 9 December, this reconstruction used the event database, sector and stock closes, and cached NSE derivative bhavcopies for day-zero dates from 1 January to 31 March. Two missing entry-day price files, for 13 January and 3 February, were retrieved directly from NSE into a separate scratch cache.

Of 208 earnings events considered, 46 were Arm A beat candidates after signal filters. The historical v7 old-expiry picker selected 31 contracts. One saved trade had an excluded `contract_changed` outcome, and the remaining 30 had saved daily-path exits. A further 15 candidates were refused: one ban, nine no liquid strike in the budget, five below premium floor. The daily engine's date calendar includes the 1 February 2025 trading session.

No exact symbol, signal date, expiry and strike match was found across the existing local minute files with their associated contract manifests. All 31 were requested from Upstox's expired-options API in GitHub Actions run 48273817413. Upstox returned 199,403 candle rows for 29 contracts. It returned no candles for GAIL 187.5 CE (27 February) and PFC 430 CE (27 March).

At the entry-session decision minutes, out of 31 selected paths, 09:16 had 19 traded, nine absent and three zero-volume candles; 15:19 had 16 traded, three absent and 12 zero-volume candles; 15:20 had 15 traded, three absent and 13 zero-volume candles. Nine contracts had positive-volume candles at all three exact times. Full contract-level data is in q1_2025_coverage.csv. The downloaded minute CSV is stored locally under q1_upstox/ and as the Actions artifact, not committed.

This is the older v8/v7 daily-selection proxy, including a strike chosen using the entry day's full volume. Its expiry and quiet-day rules differ from current production. A positive-volume candle is not an executable bid. Missing option quotes and intraday order-book sizes remain unavailable. January–March is newly reconstructed for this investigation but is historical data, not a prospectively sealed holdout.
