# Arm A historical replay

See the registered S1_arm_a_maxup_20261209_PREREG.md.

## Recorded max up first

- Discovery (2024-10-17 to 2025-11-12): n=40, hit +50/+100/+200% 25.0% / 15.0% / 7.5%, mean +54.64%, median +23.98%. Booked 1×: 2.5% win, -51.90% mean, -59.64% median, ₹-176,417 net. Booked 2×: 2.5% win, -54.86% mean, -61.62% median, ₹-185,677 net. Arm B overlap 9 of 40.
  Saved results on these same trades: mean max up 54.64%, +50% on 25.0%; saved booked mean -52.27%.
- Validation (2026-01-28 to 2026-08-12): n=34, hit +50/+100/+200% 52.9% / 44.1% / 17.6%, mean +118.55%, median +71.11%. Booked 1×: 14.7% win, -38.69% mean, -56.53% median, ₹-96,378 net. Booked 2×: 11.8% win, -41.81% mean, -59.81% median, ₹-103,458 net. Arm B overlap 21 of 34.
  Saved results on these same trades: mean max up 118.55%, +50% on 52.9%; saved booked mean -38.94%.

## Classification

- Entry premium at most ₹4,000, discovery: 2/2 vs 8/38; lift +78.95 points, one-sided Fisher p=0.0577.
- Entry premium at most ₹4,000, validation: 2/2 vs 16/32; lift +50.00 points, one-sided Fisher p=0.2727.
- 09:46 mark up at least 10%, future +50% only, discovery: 3/5 vs 6/30; lift +40.00 points, one-sided Fisher p=0.0946.
- 09:46 mark up at least 10%, future +50% only, validation: 4/6 vs 7/19; lift +29.82 points, one-sided Fisher p=0.2087.
- Entry premium at most ₹4,000: validation Holm p=0.4174; gate failed.
- 09:46 mark up at least 10%, future +50% only: validation Holm p=0.4174; gate failed.

## 30-minute weak-mark exit

- Discovery, 1× costs: 23 triggered pairs across 17 signal dates. Paired mean +31.42 points, median +31.67, date sign-flip p=0.0000, impact ₹64,493; without biggest positive-impact date (2024-11-11), +30.34 points. All-trades mean change +18.07 points. All-trades new booked result: 2.5% win, -33.83% mean, -32.90% median, ₹-111,923 net.
- Discovery, 2× costs: 23 triggered pairs across 17 signal dates. Paired mean +30.83 points, median +30.96, date sign-flip p=0.0000, impact ₹63,292; without biggest positive-impact date (2024-11-11), +29.77 points. All-trades mean change +17.73 points. All-trades new booked result: 2.5% win, -37.13% mean, -36.23% median, ₹-122,385 net.
- Validation, 1× costs: 13 triggered pairs across 12 signal dates. Paired mean +27.96 points, median +37.12, date sign-flip p=0.0139, impact ₹31,596; without biggest positive-impact date (2026-07-31), +22.68 points. All-trades mean change +10.69 points. All-trades new booked result: 8.8% win, -28.00% mean, -30.83% median, ₹-64,782 net.
- Validation, 2× costs: 13 triggered pairs across 12 signal dates. Paired mean +27.56 points, median +36.68, date sign-flip p=0.0139, impact ₹31,148; without biggest positive-impact date (2026-07-31), +22.34 points. All-trades mean change +10.54 points. All-trades new booked result: 8.8% win, -31.27% mean, -33.28% median, ₹-72,310 net.
- Exit gate failed.

## Coverage and method

- Discovery: 09:16 entry zero or unknown volume: 8, 09:46 checkpoint zero or unknown volume: 4, 09:47 early exit zero or unknown volume: 2, 15:20 baseline exit zero or unknown volume: 21, already +50% by checkpoint: 1, checkpoint forecast eligible: 35, early exit paired: 23, early exit triggered: 25, no saved baseline exit: 37, no saved exit and 09:16 absent bar: 33, no saved exit and no contract path: 4, picked: 106, replayed: 40, saved baseline exit: 69.
- Validation: 09:16 entry zero or unknown volume: 2, 09:46 checkpoint zero or unknown volume: 6, 09:47 early exit zero or unknown volume: 1, 15:20 baseline exit zero or unknown volume: 35, already +50% by checkpoint: 3, checkpoint forecast eligible: 25, early exit paired: 13, early exit triggered: 14, no saved baseline exit: 34, no saved exit and 09:16 absent bar: 31, no saved exit and 09:16 traded: 2, no saved exit and 09:16 zero or unknown volume: 1, picked: 105, replayed: 34, saved baseline exit: 71.

- A/B overlaps contribute once to Arm A. The raw path and manifest match symbol, existing signal date, monthly expiry, strike and entry date. The raw candle table omits expiry, so the manifest path key must be unique.
- A historical trade must have a saved baseline exit date and traded, positive 09:16 entry open and 15:20 exit open. Maximum uses positive-volume candle highs before the scheduled exit and the exit candle's open only. A 09:46 mark and 09:47 modeled early exit also require positive volume. Missing early fills keep baseline.
- Baseline holds the previously recorded exit date fixed and reprices it at the 15:20 open minus one tick. The saved engine chose those dates from its closing bars, so the replay does not recreate live exit decision timing. Both scenarios use project category slippage (1%, 2% or 3% per side) and its option charges. The stress case doubles both booked charges and slippage.
- The saved picker used the total entry day's volume and older expiry and quiet-day rules. Candle highs do not guarantee a sellable bid. Excluded contracts may bias the comparison. The historical periods have already been studied and do not establish a prospective edge.

## Saved-fill sensitivity

This check accepts the historical file's 09:16 entry and saved closing exit fills, including synthetic zero-volume bars. It keeps the 15:20 cutoff for peak measurement and still requires positive volume at 09:46 and 09:47. It trades stricter execution plausibility for wider coverage.

- Discovery: n=69, hit +50/+100/+200% 29.0% / 14.5% / 10.1%, mean +61.21%, median +23.88%. Booked 1×: 4.3% win, -50.18% mean, -59.71% median, ₹-273,487 net. Booked 2×: 4.3% win, -53.16% mean, -61.97% median, ₹-288,752 net.
  Early-exit comparison at 1× costs: n=31, paired mean +26.55 points, date sign-flip p=0.00022.
  Early-exit comparison at 2× costs: n=31, paired mean +26.01 points, date sign-flip p=0.00023.
- Validation: n=71, hit +50/+100/+200% 50.7% / 35.2% / 19.7%, mean +132.53%, median +52.41%. Booked 1×: 15.5% win, +0.74% mean, -57.23% median, ₹10,647 net. Booked 2×: 15.5% win, -3.45% mean, -60.38% median, ₹-10,861 net.
  Early-exit comparison at 1× costs: n=28, paired mean -73.49 points, date sign-flip p=0.93251.
  Early-exit comparison at 2× costs: n=28, paired mean -71.97 points, date sign-flip p=0.93172.

## Completely missing contract paths

- ZYDUSLIFE, signal 2024-11-13, entry 2024-11-14, expiry 2024-12-26, 1100 call.
- HEROMOTOCO, signal 2024-11-18, entry 2024-11-19, expiry 2024-12-26, 5200 call.
- MUTHOOTFIN, signal 2024-11-18, entry 2024-11-19, expiry 2024-12-26, 2000 call.
- HDFCBANK, signal 2025-07-21, entry 2025-07-22, expiry 2025-08-28, 2080 call.

Only the missing raw paths are straightforward backfill candidates. An absent 09:16 bar is ambiguous between missing archive data and no trades at that minute. Present zero-volume bars cannot establish the registered traded-bar fill. Re-fetching the same provider does not create quotes or liquidity.
