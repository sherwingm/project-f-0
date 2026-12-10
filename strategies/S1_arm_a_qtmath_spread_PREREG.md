# Arm A recorded-spread exploratory audit

Registered 10 December 2026 before inspecting these outcomes. Use the local one-second files 26–30 October 2026 and the existing anonymized Arm A paper position list with held-bid peaks. For each position match exact contract and entry day, take the first positive non-crossed bid-close and ask observation at or after its entry within 120 seconds, calculate package spread_bps and compare at most 10% of mid versus larger. Report available positions, distinct signal dates, recorded later-or-earlier held bid +50% hits and booked P&L, plus missing records and invalid books. The observed quote follows the fill and the stored held peak can precede that quote; this is descriptive, not a prospective predictor. A displayed quote is not a guaranteed executable price. Records do not establish simultaneous depth sizes; do not invent imbalance or weighted-mid. No strategy promotion.

## Amendment

The existing CSV is a selected list of positions that met a peak criterion, so its first result is biased and cannot estimate hit rates. Before rerunning on the broader cohort, obtain all closed Arm A positions and their held-bid summaries by reading the existing local origin/paper-state ledger without changing it. Keep the quote and grouping rules unchanged and compare results. The initial selected-list result is not independent or a validation.
