# Additional quant-math research on Arm A

10 December 2026. Research only; no orders, deployments or live-rule changes. The function-by-function inventory is QTMATH_FUNCTION_INVENTORY.md. It lists 147 public functions; 15 were applied to project data across this and prior work. The other functions were not all tested as trading strategies: many are numerical components with no specified entry, exit or risk rule. Passing the package's 205 unit tests verifies its examples, not an edge.

## Stock minute retrieval and option Greeks

Using the public read-only Upstox historical-candle endpoint, the fetch script requested matching underlying equity one-minute data for all 171 stock-and-entry-date pairs from the prior Arm A cohort. All 171 returned candles. Files are stored locally under stock_minutes and are not committed. The fetch source is fetch_qtmath_stock_minutes.py. No historical bid/ask quotes were provided by these candle requests.

The preregistered derivatives script matched 09:46 stock and option traded-minute opens for previously measurable paths, and calculated Black–Scholes call IV and delta/gamma/vega/theta/rho using zero dividends, a 6% assumed rate and calendar time to expiry; it also evaluated 0% and 10% rates. Values are model estimates, not observed exchange Greeks. Last-trade opens in the same minute need not be simultaneous. A close rate does not cure missing dividends, stale prices or the model assumptions. IV solved for 12/13 2024, 7/7 Q1 2025, 36/36 later 2025, and 48/48 2026 measured trades; one failed the 0–500% solver bracket. At 0% and 10% rates all 103 base-rate solutions also solved. Greeks and inputs are saved in qtmath_derivatives_results.csv; total rates and comparisons are in qtmath_derivatives_summary.json.

The test was whether delta at least 0.30, or IV at most 100%, separated later +50% highs. Delta >=0.30 vs lower: 2024 0/3 vs 0/9; Q1 2025 4/4 vs 2/3; later 2025 4/13 vs 11/23; 2026 4/8 vs 16/40. The IV above 100% comparison group contained only 2, 1, 3 and 1 trades in the respective periods. No threshold passed the two-test Holm-adjusted Fisher check; observations share signal dates, and historical samples were already examined. No reliable predictive edge is established.

## Recorded paper-trade spreads

The local one-second option recorder has files only for 26–30 October 2026. Under the preregistered amendment, the script read all closed Arm A records in the local origin/paper-state ledger snapshot saved 17 November 2026, selected positions with held-bid peaks entered on those five dates, and matched the first valid post-entry quote within 120 seconds. It measured 33/33 positions across just four distinct signal dates. Bid/ask comes from last values in a one-second aggregate; the two prices may be asynchronous. A held-bid peak may precede this post-entry quote, and the paper positions are not an independent randomized cohort.

The <=10% spread group had 17/26 recorded held-bid +50% peaks; the >10% group 1/7. The sample is clustered and very small, and booked outcomes include discretionary exits, so this is a descriptive lead, not a deployable rule. The first attempt used a filtered winners CSV; it was biased and superseded by this full-ledger snapshot. Order-book imbalance, execution shortfall and market impact need historical quote depth, actual comparable fills or other inputs not established here. Historical one-minute OHLCV cannot recreate a contemporaneous bid, ask or depth.

## Practical verdict

No new tested method supports a live trading change. Existing baseline contracts were picked using entry-day volume and older rules, stored exits can use zero-volume candles, and candle highs do not prove an executable bid. The additional stock data is useful for future controlled tests but does not remove those issues. Many remaining functions need a specific research hypothesis, data and a suitable validation design; they have not been exhaustively applied to this trading system.
