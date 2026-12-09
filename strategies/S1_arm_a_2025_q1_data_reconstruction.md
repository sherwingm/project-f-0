# Arm A January–March 2025 contract reconstruction

9 December 2026. Goal: reconstruct the 2025-01-01 through 2025-03-31 Arm A earnings candidates that were excluded by the existing April start, then identify option-minute coverage and retrieve missing paths.

Use the local event store, stock and sector data, cached NSE F&O daily files and the same v8 Arm A beat filter and v7 old-expiry simulation used for the existing 2025 minute cohort. Run the simulation from 1 January, with expiry paths permitted through 30 April, and output one row per trade and the reason counts. Include missing options data in coverage. This is a reconstruction of the earlier historical proxy: it uses same-day option volume to select a strike, lacks live bids, uses the earlier expiry rule and does not apply the later quiet-day filter. It is not a replay of the exact production system.

Match candles by symbol, original filing/signal date, strike, expiry and entry date. Minute files without expiry must first match their own manifest; missing or ambiguous manifest entries are not assumed to match. Request missing paths from the existing Upstox expired-instruments workflow, preserving original data. Record API failures and unavailable contracts. No strategy change or promotion is implied.

## Exit replay registered before reading these outcomes

Use the reconstructed contracts and new Upstox minute paths. Reproduce the existing historical Arm A LIVE-CLOSE engine (09:16 open plus historical tick; 50% daily-close stop, five-session decay or T-1). Require the 09:16 bar to have positive volume and the lot to cost ₹600–8,000 at that price, and require the saved historical baseline replay to complete. Report excluded paths and baseline end-of-session zero-volume bars. These baseline decision prices are last available candle closes and do not establish executable bids.

For trades whose baseline exits after the entry session, if the 15:19 candle close is at most 75% of entry and both 15:19 and 15:20 candles have positive volume, model an exit at 15:20 open minus the historical tick. Keep the baseline when this decision cannot be observed. Compare booked net at 1× and 2× the existing category slippage and charges. Also report +50/+100/+200 max up before baseline exit, candle-high limitations, the number of later first +50% reaches surrendered, and the full trade list with exclusions.

This first-quarter slice was not part of the prior April-start backtest but has been selected after earlier outcomes were examined; it is a retrospective check, not a blind or independent holdout. The selection uses the entry day's full option volume and the historical exit uses closing candles; these can differ from the live rules and market liquidity.
