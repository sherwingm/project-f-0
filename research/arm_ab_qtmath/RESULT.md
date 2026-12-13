# Existing Arm A/B baseline — qtmath-check

13 December 2026. Only saved LIVE-CLOSE baseline trades were used; no trading rules or parameter grids were changed. The three trial counts are hypothetical CLI sensitivities, not the audited number of historical strategies. Upstream quant-trading-math 1.2.0 commit 19e52378e8ac499bd833d51c35bb6efbadf4315c.

459 observed market sessions: 2024-10-17 through 2026-08-24, including the two special sessions. Start ₹500,000 per illustrative account, the project paper-capital default, not a verified live balance. Returns are account equity changes with existing simulated trade cashflows, fees, category slippage, and saved 15:29 close marks (18:59 and 14:44 for the special sessions). They are simulated results from market candles, not actual live fills. Flat returns correspond to observed market sessions, not invented trades.

Arm A 140 trades, B 55, every B record matches A, combined deduplicated is exactly A. Ending equity A ₹237,160.14, B ₹438,695.36; saved net reconciliation differs by ₹0.04 and ₹0.01 due to rounding. Arm A used 153 zero-volume closing marks out of 623, B 61 of 278; these are carried model prices, not verified bids. Original baseline selection used full entry-day volume, older rules and can include zero-volume entry/exit candles. Results are not proof of a tradable edge.

Caution: the CLI incorrectly says normal VaR “understates” historical VaR in this output: 3.82% is greater than 3.23% for A, and 1.36% is greater than 0.91% for B. The raw CLI text below is preserved verbatim. Its Sharpe/PSR/DSR calculations cannot correct hindsight, biased selection, dependence or missing fills; `--trials` 10 and 50 are not actual verified trial counts.

## Raw CLI reports

### A — trials 1

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 1
Return / Vol      -34.2% / 36.8% per year
Sharpe            -0.93  (t=-1.25, two-sided p=0.211)
PSR / DSR         11% / n/a (1 trial)
Min track record  never at this Sharpe
Max drawdown      58.6%  (longest under water 459 periods)
VaR 95%           3.23% hist / 3.82% normal
ES  95%           6.13% hist / 4.79% normal
Skew / Kurtosis   0.69 / 20.2
Kelly             full -2.5x, half -1.3x

Why:
  - Sharpe -0.93 over 1.8 years is not significant at 5% (t=-1.3, one-sided p=0.895).
  - Probabilistic Sharpe: 11% chance the true Sharpe is above zero (need 97.5%).
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 58.6%; longest time under water 459 periods.
  - Fat left tail (skew 0.69, kurtosis 20.2): normal VaR 3.8% understates the historical 3.2%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### A — trials 10

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 10
Return / Vol      -34.2% / 36.8% per year
Sharpe            -0.93  (t=-1.25, two-sided p=0.211)
PSR / DSR         11% / 0%
Min track record  never at this Sharpe
Max drawdown      58.6%  (longest under water 459 periods)
VaR 95%           3.23% hist / 3.82% normal
ES  95%           6.13% hist / 4.79% normal
Skew / Kurtosis   0.69 / 20.2
Kelly             full -2.5x, half -1.3x

Why:
  - Sharpe -0.93 over 1.8 years is not significant at 5% (t=-1.3, one-sided p=0.895).
  - Probabilistic Sharpe: 11% chance the true Sharpe is above zero (need 97.5%).
  - After 10 trials the luckiest worthless strategy would show a Sharpe near 1.17; deflated probability is 0%.
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 58.6%; longest time under water 459 periods.
  - Fat left tail (skew 0.69, kurtosis 20.2): normal VaR 3.8% understates the historical 3.2%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### A — trials 50

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 50
Return / Vol      -34.2% / 36.8% per year
Sharpe            -0.93  (t=-1.25, two-sided p=0.211)
PSR / DSR         11% / 0%
Min track record  never at this Sharpe
Max drawdown      58.6%  (longest under water 459 periods)
VaR 95%           3.23% hist / 3.82% normal
ES  95%           6.13% hist / 4.79% normal
Skew / Kurtosis   0.69 / 20.2
Kelly             full -2.5x, half -1.3x

Why:
  - Sharpe -0.93 over 1.8 years is not significant at 5% (t=-1.3, one-sided p=0.895).
  - Probabilistic Sharpe: 11% chance the true Sharpe is above zero (need 97.5%).
  - After 50 trials the luckiest worthless strategy would show a Sharpe near 1.69; deflated probability is 0%.
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 58.6%; longest time under water 459 periods.
  - Fat left tail (skew 0.69, kurtosis 20.2): normal VaR 3.8% understates the historical 3.2%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### B — trials 1

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 1
Return / Vol      -6.3% / 13.1% per year
Sharpe            -0.48  (t=-0.65, two-sided p=0.517)
PSR / DSR         26% / n/a (1 trial)
Min track record  never at this Sharpe
Max drawdown      20.9%  (longest under water 333 periods)
VaR 95%           0.91% hist / 1.36% normal
ES  95%           2.12% hist / 1.71% normal
Skew / Kurtosis   -1.01 / 29.6
Kelly             full -3.7x, half -1.8x

Why:
  - Sharpe -0.48 over 1.8 years is not significant at 5% (t=-0.6, one-sided p=0.742).
  - Probabilistic Sharpe: 26% chance the true Sharpe is above zero (need 97.5%).
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 20.9%; longest time under water 333 periods.
  - Fat left tail (skew -1.01, kurtosis 29.6): normal VaR 1.4% understates the historical 0.9%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### B — trials 10

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 10
Return / Vol      -6.3% / 13.1% per year
Sharpe            -0.48  (t=-0.65, two-sided p=0.517)
PSR / DSR         26% / 1%
Min track record  never at this Sharpe
Max drawdown      20.9%  (longest under water 333 periods)
VaR 95%           0.91% hist / 1.36% normal
ES  95%           2.12% hist / 1.71% normal
Skew / Kurtosis   -1.01 / 29.6
Kelly             full -3.7x, half -1.8x

Why:
  - Sharpe -0.48 over 1.8 years is not significant at 5% (t=-0.6, one-sided p=0.742).
  - Probabilistic Sharpe: 26% chance the true Sharpe is above zero (need 97.5%).
  - After 10 trials the luckiest worthless strategy would show a Sharpe near 1.17; deflated probability is 1%.
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 20.9%; longest time under water 333 periods.
  - Fat left tail (skew -1.01, kurtosis 29.6): normal VaR 1.4% understates the historical 0.9%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### B — trials 50

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 50
Return / Vol      -6.3% / 13.1% per year
Sharpe            -0.48  (t=-0.65, two-sided p=0.517)
PSR / DSR         26% / 0%
Min track record  never at this Sharpe
Max drawdown      20.9%  (longest under water 333 periods)
VaR 95%           0.91% hist / 1.36% normal
ES  95%           2.12% hist / 1.71% normal
Skew / Kurtosis   -1.01 / 29.6
Kelly             full -3.7x, half -1.8x

Why:
  - Sharpe -0.48 over 1.8 years is not significant at 5% (t=-0.6, one-sided p=0.742).
  - Probabilistic Sharpe: 26% chance the true Sharpe is above zero (need 97.5%).
  - After 50 trials the luckiest worthless strategy would show a Sharpe near 1.69; deflated probability is 0%.
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 20.9%; longest time under water 333 periods.
  - Fat left tail (skew -1.01, kurtosis 29.6): normal VaR 1.4% understates the historical 0.9%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### COMBINED — trials 1

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 1
Return / Vol      -34.2% / 36.8% per year
Sharpe            -0.93  (t=-1.25, two-sided p=0.211)
PSR / DSR         11% / n/a (1 trial)
Min track record  never at this Sharpe
Max drawdown      58.6%  (longest under water 459 periods)
VaR 95%           3.23% hist / 3.82% normal
ES  95%           6.13% hist / 4.79% normal
Skew / Kurtosis   0.69 / 20.2
Kelly             full -2.5x, half -1.3x

Why:
  - Sharpe -0.93 over 1.8 years is not significant at 5% (t=-1.3, one-sided p=0.895).
  - Probabilistic Sharpe: 11% chance the true Sharpe is above zero (need 97.5%).
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 58.6%; longest time under water 459 periods.
  - Fat left tail (skew 0.69, kurtosis 20.2): normal VaR 3.8% understates the historical 3.2%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### COMBINED — trials 10

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 10
Return / Vol      -34.2% / 36.8% per year
Sharpe            -0.93  (t=-1.25, two-sided p=0.211)
PSR / DSR         11% / 0%
Min track record  never at this Sharpe
Max drawdown      58.6%  (longest under water 459 periods)
VaR 95%           3.23% hist / 3.82% normal
ES  95%           6.13% hist / 4.79% normal
Skew / Kurtosis   0.69 / 20.2
Kelly             full -2.5x, half -1.3x

Why:
  - Sharpe -0.93 over 1.8 years is not significant at 5% (t=-1.3, one-sided p=0.895).
  - Probabilistic Sharpe: 11% chance the true Sharpe is above zero (need 97.5%).
  - After 10 trials the luckiest worthless strategy would show a Sharpe near 1.17; deflated probability is 0%.
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 58.6%; longest time under water 459 periods.
  - Fat left tail (skew 0.69, kurtosis 20.2): normal VaR 3.8% understates the historical 3.2%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```

### COMBINED — trials 50

```text
Verdict: NO EVIDENCE OF EDGE

Observations      459   trials tried 50
Return / Vol      -34.2% / 36.8% per year
Sharpe            -0.93  (t=-1.25, two-sided p=0.211)
PSR / DSR         11% / 0%
Min track record  never at this Sharpe
Max drawdown      58.6%  (longest under water 459 periods)
VaR 95%           3.23% hist / 3.82% normal
ES  95%           6.13% hist / 4.79% normal
Skew / Kurtosis   0.69 / 20.2
Kelly             full -2.5x, half -1.3x

Why:
  - Sharpe -0.93 over 1.8 years is not significant at 5% (t=-1.3, one-sided p=0.895).
  - Probabilistic Sharpe: 11% chance the true Sharpe is above zero (need 97.5%).
  - After 50 trials the luckiest worthless strategy would show a Sharpe near 1.69; deflated probability is 0%.
  - Sharpe is not above the luck benchmark, so no track record length would be enough.
  - Max drawdown 58.6%; longest time under water 459 periods.
  - Fat left tail (skew 0.69, kurtosis 20.2): normal VaR 3.8% understates the historical 3.2%.
  - Kelly leverage is zero or negative: the sample mean does not justify any bet.

Statistical check, not proof. It cannot see look-ahead bias, costs or regime change.
```
