# Arm A live paper peaks and historical replay

Data snapshot 9 December 2026, about 13:04 IST. The [registered plan](../../strategies/S1_arm_a_maxup_20261209_PREREG.md) fixed the thresholds, timing, comparison groups and validation gates. It also records when the first-session close confirmation was added.

## What went up in live paper trading

- 83 closed Arm A positions across 43 distinct stock-and-earnings signals, with 80 positions having a recorded held bid. Their best held bids reached **+50% on 55/80 (68.8%)**, **+100% on 50/80 (62.5%)**, and **+200% on 37/80 (46.3%)**. Mean max up was +329.14% and median +174.15%. At the signal level, at least one fill reached +50% for 35 of 42 signals with bid data. There were two additional still-open positions, reported separately.
- The dashboard's last traded prices identified 62 closed positions at +50% while held and 76 when the post-sale follow-up was included. These are different measures. This audit uses the bid while held. At all 55 bid peaks the recorded display size could cover the full position. That is evidence of a quoted opportunity, with no claim that the trade would have filled at the peak under a different policy.
- Morning fills reached +50% on 25/41 measured positions, and afternoon fills on 30/39. Those groups share earnings signals. Among the 55 bid winners, the median peak occurred nine calendar days after entry and just two positions reached their final observed peak on entry day.
- The [position list](live_winners.csv) supplies symbols, dates, entry modes, bid peaks, size and booked returns. It includes entries meeting either the dashboard or bid definition. Filter to `status=closed` and `maxup_bid_pct >= 50` for the 55 closed positions in the primary count.

## What was booked in live paper trading

- 35/83 closed positions booked positive net P&L. Mean net return was +167.06% of premium, median −18.00%, and sum +₹915,118.92. **Twenty of the 55** that reached +50% by held bid still booked a loss.
- The 12 manual exits contributed +₹542,575.26, about 59% of the booked total. The other 71 closed positions booked +₹372,543.66, with a **−51.02% median** and 23 winners. The three largest stock-and-earnings signals accounted for +₹408,373.52 of the booked total. This paper tape is concentrated and contains discretionary exits.
- Among measured fills, only one cost ₹4,000 or less per lot. It hit +50%, compared with 54/79 above ₹4,000. That is too little live evidence for an entry filter.
- At roughly 30 minutes after a morning fill, 5/5 with a gain of at least +10% later hit +50%, versus 14/28 of the weaker group. Five had already reached +50% and five lacked a usable checkpoint. The positive group contains just five paper fills.
- A hypothetical 30-minute exit for a negative mark had 25 sized bid opportunities. Relative to the booked exits, the average fell **119.09 points** of original premium at 1× costs, and **118.87 points** at 2×. The median improved by 23.03 and 22.99 points. The average stayed negative when any one signal date was removed (−140.59 to −88.21 points at 1×). It cut some losers earlier and surrendered more upside overall.

Sources: AWS paper ledger, the held price observation logs from 26 October onward, and an independent count in the GitHub paper-state mirror. See the [live audit code](live_audit.py) and [machine-readable live output](live_audit.json).

## Historical checks and possible exit improvement

The [historical replay](HISTORICAL_RESULTS.md) examined 211 originally selected Arm A contracts. Only 140 had the saved baseline results and 74 also had traded entry and exit bars required for the strict comparison. The missing 71 include 4 fully missing contract paths. A further 66 saved baseline trades were excluded from the strict comparison because the entry or exit candle had no volume. This selection substantially affects results.

- The +10% checkpoint and the ₹4,000 entry-cost predictor both failed their pre-registered validation sample and statistical gates. The live +10% result involved five qualifying positions and is an unconfirmed lead.
- The 30-minute weak-mark exit improved the strict historical subset, but failed the validation minimum of 20 triggered trades. Including the broader saved-fill baseline reversed its validation result to −73.49 percentage points. The live bid replay also reduced the average by 119.09 points. This is not a supported improvement.
- The prior first-session-close lead was checked separately. If the 15:19 traded option close was at most 75% of entry, the replay sold at the 15:20 traded open minus one tick. Among 13 discovery triggers the improvement averaged **19.10 points** of entry premium. Among 11 validation triggers it averaged **23.69 points**, and **23.31 points** with doubled costs. Three triggered positions later first reached +50% after the hypothetical exit. With missing traded checkpoint and execution bars, 28 discovery and 29 validation positions could not be evaluated for this decision. Only 11 validation triggers met the check, below the registered minimum of 20. It is a lead for prospective paper observation, not a confirmed improvement. See [first-close code](first_close.py).
- The saved exit baseline uses the old 15:29 decision and can contain carried prices on zero-volume candles, while the candidate requires traded 15:19 and 15:20 bars. It also uses historical v7 expiry and selection rules. The two cost stresses model charges and slippage, rather than actual historical bids. These differences could change the comparison.

## First-session exit checked against additional live paper bids

Under Amendment 2, 37 closed morning positions qualified for a first-session check. Three lacked a recent bid at 15:20. Of the other 34, 13 met the 25% loss threshold, and all 13 had a subsequent bid within 120 seconds with displayed size sufficient for the position.

The hypothetical exit changed the average booked return on those 13 positions by **−92.21 percentage points**, although the median changed by **+17.90 points**. Excluding two discretionary exits, the average change across the remaining 11 positions was **−28.32 points**, and the median was **+17.95 points**. Six triggered positions first reached +50% after the proposed exit. Actual bids are not guaranteed fills and this is an exploratory, small, selected sample.

The live check contradicts the historical average gain. The first-session exit is not validated and must not be promoted on these findings. No tested feature makes a future +50% move certain. Retrieval of four entirely missing historical paths remains incomplete.
