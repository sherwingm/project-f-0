# Arm A January–March 2025 contract reconstruction

9 December 2026. Goal: reconstruct the 2025-01-01 through 2025-03-31 Arm A earnings candidates that were excluded by the existing April start, then identify option-minute coverage and retrieve missing paths.

Use the local event store, stock and sector data, cached NSE F&O daily files and the same v8 Arm A beat filter and v7 old-expiry simulation used for the existing 2025 minute cohort. Run the simulation from 1 January, with expiry paths permitted through 30 April, and output one row per trade and the reason counts. Include missing options data in coverage. This is a reconstruction of the earlier historical proxy: it uses same-day option volume to select a strike, lacks live bids, uses the earlier expiry rule and does not apply the later quiet-day filter. It is not a replay of the exact production system.

Match candles by symbol, original filing/signal date, strike, expiry and entry date. Minute files without expiry must first match their own manifest; missing or ambiguous manifest entries are not assumed to match. Request missing paths from the existing Upstox expired-instruments workflow, preserving original data. Record API failures and unavailable contracts. No strategy change or promotion is implied.
