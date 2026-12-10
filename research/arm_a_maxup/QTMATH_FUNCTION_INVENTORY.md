# Downloaded quant-math function inventory

Inventory of public top-level functions in the supplied package. "Applied" means used in the current or prior Arm A research; it does not mean validated or independently tested as a strategy. All other functions are untested on these trades. The package unit tests are separate.

Total inventoried: 147.
## level01_probability (14 functions)

Probability utilities: no uniquely defined trading decisions; require a specified event, payoff and causal information.

- `bayes_rule` — not tested on trades; P(A | B) = P(B | A) P(A) / P(B).
- `bayes_posterior` — not tested on trades; Posterior P(A | positive) with the evidence expanded by total probability.
- `expected_sum` — not tested on trades; E[X1 + ... + Xn] = sum of E[Xi], dependence does not matter.
- `expected_portfolio_pnl` — not tested on trades; Expected P&L of a book = sum of weight * expected P&L per position.
- `expected_fixed_points` — not tested on trades; Expected number of cards in their own spot after a random shuffle of n cards.
- `variance` — not tested on trades; Var(X) = E[X^2] - (E[X])^2 for a discrete distribution.
- `variance_of_sum` — not tested on trades; Var(X + Y) = Var X + Var Y + 2 Cov(X, Y).
- `total_expectation` — not tested on trades; E[X] = sum over scenarios of P(Y = y) * E[X | Y = y].
- `expected_trials_until_success` — not tested on trades; Expected number of independent trials until the first success: 1 / p.
- `geometric_pmf` — not tested on trades; P(first success on trial k) = (1 - p)^(k-1) p, k = 1, 2, ...
- `poisson_pmf` — not tested on trades; Poisson P(K = k) = lam^k e^(-lam) / k!  (k scalar or array of ints >= 0).
- `poisson_cdf` — not tested on trades; P(K <= k) for a Poisson(lam), e.g. chance of at most k orders in an interval.
- `normal_coverage` — not tested on trades; Probability a normal variable lands within k standard deviations of its mean.
- `coupon_collector_expectation` — not tested on trades; Expected rolls to see all n faces (coupon collector): n * (1 + 1/2 + ... + 1/n).

## level02_statistics (15 functions)

Statistical and inference utilities: not trading rules. Sample standard error applied previously; other analyses require a defined hypothesis and appropriate independent units.

- `standard_error` — not tested on trades; Standard error of a mean: SE = sigma / sqrt(n).
- `sample_standard_error` — applied to data; Standard error of the mean of a sample (uses ddof=1).
- `required_sample_size` — not tested on trades; Observations needed so that sigma / sqrt(n) equals target_se.
- `sharpe_t_stat` — not tested on trades; t-stat of a Sharpe ratio: t ~ SR * sqrt(T).
- `sharpe_p_value` — not tested on trades; Normal-approximation p-value for a Sharpe t-stat.
- `periods_for_t_stat` — not tested on trades; Periods needed for a given Sharpe to reach t_target: T = (t / SR)^2.
- `ols_beta` — not tested on trades; OLS weights beta = (X'X)^-1 X'y, solved with least squares.
- `ols_beta_one_variable` — not tested on trades; One-variable slope: beta = Cov(x, y) / Var(x).
- `ols_fit` — not tested on trades; Fit y = alpha + beta x. Returns (alpha, beta, r_squared).
- `correlation` — not tested on trades; Pearson correlation rho = Cov(X, Y) / (sigma_x sigma_y).
- `r_squared` — not tested on trades; R^2 = 1 - SS_res / SS_tot.
- `prob_at_least_one_false_win` — not tested on trades; P(at least one false win) = 1 - (1 - alpha)^N.
- `bonferroni_alpha` — not tested on trades; Per-test threshold that keeps the family-wise error near alpha.
- `tests_for_false_win_prob` — not tested on trades; Number of tests at which P(>=1 false win) reaches target_prob.
- `expected_false_wins` — not tested on trades; Expected number of fake winners: N * alpha.

## level03_linear_algebra (16 functions)

Portfolio and covariance utilities: require aligned portfolio returns, assets, holdings and sizing constraints.

- `covariance_matrix` — not tested on trades; Sample covariance matrix of asset returns.
- `covariance_from_vols_corr` — not tested on trades; Build Sigma from volatilities and a correlation matrix: D R D.
- `is_positive_semidefinite` — not tested on trades; True if the symmetric matrix has no eigenvalue below -tol.
- `portfolio_variance` — not tested on trades; Portfolio variance w' Sigma w.
- `portfolio_volatility` — not tested on trades; Portfolio volatility sqrt(w' Sigma w).
- `two_asset_volatility` — not tested on trades; Volatility of a two-asset portfolio with weights w1 and 1 - w1.
- `eigen_decomposition` — not tested on trades; Eigenvalues (descending) and eigenvectors (columns) of a symmetric matrix.
- `pca_explained_variance` — not tested on trades; Share of total variance of each principal component: lambda_k / sum(lambda).
- `pca_components` — not tested on trades; Top-k principal components: (shares, loadings).
- `condition_number` — not tested on trades; kappa = lambda_max / lambda_min of a symmetric matrix.
- `min_variance_weights` — not tested on trades; Fully-invested minimum variance weights: Sigma^-1 1 / (1' Sigma^-1 1).
- `scaled_identity_target` — not tested on trades; Target F = mean variance * identity (the Ledoit-Wolf 2004 target).
- `constant_correlation_target` — not tested on trades; Target F: same variances as S, every pair has the average correlation.
- `shrink_covariance` — not tested on trades; Sigma_hat = delta F + (1 - delta) S.
- `ledoit_wolf_intensity` — not tested on trades; Ledoit-Wolf (2004) shrinkage intensity toward the scaled identity.
- `ledoit_wolf_covariance` — not tested on trades; Ledoit-Wolf shrunk covariance (toward scaled identity) and its delta.

## level04_calculus_optimization (13 functions)

Optimization and calculus utilities: require a defined objective, constraints and decision variables; option Taylor P&L additionally needs synchronized market inputs.

- `taylor_approx` — not tested on trades; Second-order Taylor: f(x+h) ~ f(x) + f'(x) h + 0.5 f''(x) h^2.
- `sqrt_taylor` — not tested on trades; Estimate sqrt(n) by Taylor expansion around a nearby point base**2.
- `option_pnl_taylor` — not tested on trades; Option P&L ~ delta*dS + 0.5*gamma*dS^2 + theta*dt.
- `gradient_descent` — not tested on trades; Plain gradient descent: theta <- theta - lr * grad(theta).
- `max_stable_learning_rate` — not tested on trades; Largest lr for which descent converges on a quadratic with Hessian = curvature: 2/curvature.
- `gd_converges` — not tested on trades; True if gradient descent converges on L = 0.5*curvature*theta^2.
- `lagrange_max_product` — not tested on trades; Maximize x*y subject to x + y = total.
- `equality_constrained_quadratic` — not tested on trades; Minimize 0.5 x'Qx - c'x subject to A x = b by solving the KKT system.
- `mean_variance_weights` — not tested on trades; Markowitz weights w* = (1/gamma) * inv(Sigma) @ mu (no budget constraint).
- `mean_variance_weights_budget` — not tested on trades; Mean-variance weights that sum to 1 (Lagrange on the budget).
- `volatility_drag_growth` — not tested on trades; Geometric growth ~ arithmetic mean - sigma^2/2.
- `jensen_gap` — not tested on trades; E[f(X)] - f(E[X]) over samples. Non-negative for convex f.
- `round_trip_return` — not tested on trades; Compound a sequence of simple returns and return the total return.

## level05_time_series (18 functions)

Time-series utilities: log returns and lag autocorrelation applied in the existing indicator research; other functions need a defined rule, fit and independent evaluation.

- `log_returns` — applied to data; Log returns r_t = ln(P_t / P_{t-1}). They add up over time.
- `simple_returns` — not tested on trades; Simple returns P_t / P_{t-1} - 1.
- `annualize_vol` — not tested on trades; Scale a per-period volatility to a year: sigma * sqrt(periods).
- `deannualize_vol` — not tested on trades; Inverse of annualize_vol: sigma / sqrt(periods).
- `autocorrelation` — applied to data; Lag-k autocorrelation (standard ACF estimator, demeaned, divided by variance).
- `acf` — not tested on trades; Autocorrelations for lags 0..nlags.
- `adf_statistic` — not tested on trades; ADF t-statistic of gamma in  dy_t = a + gamma*y_{t-1} + sum phi_i dy_{t-i} + e_t.
- `adf_test` — not tested on trades; ADF test with constant. Reject unit root (series is stationary) when stat < critical value.
- `hedge_ratio` — not tested on trades; OLS fit ln A = c + beta ln B. Returns (beta, intercept).
- `spread` — not tested on trades; Spread s = ln A - beta ln B. If beta is None it is estimated by OLS.
- `mean_reversion_speed` — not tested on trades; lambda from  ds_t = lambda * s_{t-1} + c + e_t  (OLS). Negative means reverting.
- `half_life` — not tested on trades; Half-life = -ln 2 / lambda, for lambda < 0.
- `half_life_from_series` — not tested on trades; Estimate lambda from the spread, then return its half-life (inf if not reverting).
- `garch_next_variance` — not tested on trades; sigma_t^2 = omega + alpha eps_{t-1}^2 + beta sigma_{t-1}^2.
- `garch_long_run_variance` — not tested on trades; omega / (1 - alpha - beta). Requires alpha + beta < 1.
- `garch_variance_path` — not tested on trades; Conditional variances sigma_t^2 for each return (residual eps_t = r_t, zero mean).
- `garch_forecast` — not tested on trades; Variance forecasts for steps 1..horizon given the one-step variance var_now.
- `garch_neg_loglik` — not tested on trades; Gaussian negative log-likelihood of GARCH(1,1). Pass to scipy.optimize.minimize to fit.

## level06_stochastic_calculus (18 functions)

Stochastic models and simulations: require a calibrated model, parameters and a specified trading policy; simulated prices are not observed option fills.

- `random_walk_variance` — not tested on trades; Variance of a random walk after t steps: Var = t * sigma^2.
- `random_walk_typical_distance` — not tested on trades; Typical distance from the start (one standard deviation): sigma * sqrt(t).
- `simulate_random_walk` — not tested on trades; Simulate fair +1/-1 random walks.
- `brownian_increments` — not tested on trades; Independent Brownian increments dW ~ N(0, dt) with dt = t / n_steps.
- `simulate_brownian_motion` — not tested on trades; Simulate Brownian paths W with W_0 = 0, W_t ~ N(0, t).
- `quadratic_variation` — not tested on trades; Sum of squared increments of a path. For Brownian motion this tends to t,
- `gbm_terminal_price` — not tested on trades; Exact GBM solution: S_t = S0 * exp((mu - sigma^2/2) t + sigma W_t).
- `gbm_expected_price` — not tested on trades; E[S_t] = S0 * exp(mu t).
- `simulate_gbm` — not tested on trades; Simulate GBM paths with the exact discretisation. Shape (n_paths, n_steps + 1).
- `gbm_log_drift` — not tested on trades; Drift of ln S: mu - sigma^2 / 2 (the typical growth rate).
- `volatility_drag` — not tested on trades; Volatility drag: sigma^2 / 2 per year, the gap between the average
- `ito_drift` — not tested on trades; Drift of df under dX = mu dt + sigma dW: f_t + mu f_x + 1/2 sigma^2 f_xx.
- `ito_diffusion` — not tested on trades; Coefficient of dW in df: sigma * f_x.
- `ito_log_drift` — not tested on trades; Ito applied to f = ln S for dS = mu S dt + sigma S dW.
- `gamblers_ruin_win_probability` — not tested on trades; Fair game, stop at 0 or target: P(reach target) = start / target.
- `gamblers_ruin_unfair` — not tested on trades; P(reach target before 0) for +1/-1 bets with win probability p.
- `simulate_gamblers_ruin` — not tested on trades; Monte Carlo estimate of P(reach target before 0) with +1/-1 bets.
- `doubling_strategy_ruin_probability` — not tested on trades; Probability that a double-after-loss strategy hits a bankroll it cannot

## level07_derivatives (14 functions)

Derivatives pricing: IV, Black–Scholes and Greeks computed from fetched spot/option candles under stated assumptions; remaining methods need puts, hedge data, or a separately specified policy.

- `d1_d2` — not tested on trades; Black-Scholes d1 and d2.
- `black_scholes_call` — applied to data; European call price, C = S N(d1) - K exp(-rT) N(d2).
- `black_scholes_put` — not tested on trades; European put price, P = K exp(-rT) N(-d2) - S N(-d1).
- `put_from_call` — not tested on trades; Put price from put-call parity, P = C - S + K exp(-rT).
- `call_from_put` — not tested on trades; Call price from put-call parity, C = P + S - K exp(-rT).
- `parity_gap` — not tested on trades; Arbitrage gap (C - P) - (S - K exp(-rT)). Zero means no arbitrage.
- `delta` — applied to data; Delta, dV/dS. Call: N(d1). Put: N(d1) - 1.
- `gamma` — applied to data; Gamma, d2V/dS2 = pdf(d1) / (S sigma sqrt(T)). Same for call and put.
- `vega` — applied to data; Vega, dV/dsigma = S pdf(d1) sqrt(T), per 1.00 of vol (divide by 100 for 1 vol point).
- `theta` — applied to data; Theta, dV/dt per year (negative for long options; divide by 365 for per day).
- `rho` — applied to data; Rho, dV/dr per 1.00 of rate.
- `implied_vol` — applied to data; Implied volatility: the sigma with BS(sigma) = market price (Brent root find).
- `gamma_pnl` — not tested on trades; Gamma P&L of a delta-hedged option over dt years.
- `breakeven_move` — applied to data; One-day (dt) break-even move for a delta-hedged long gamma position.

## level08_portfolio_risk (12 functions)

Portfolio risk utilities: require a defined portfolio return series, capital allocation, benchmark and costs; not standalone signal strategies.

- `beta` — not tested on trades; Beta = Cov(R_i, R_m) / Var(R_m).
- `capm_expected_return` — not tested on trades; CAPM: E[R_i] = rf + beta * (E[R_m] - rf).
- `alpha` — not tested on trades; Alpha = realized return minus the CAPM expected return.
- `ols_factor_loadings` — not tested on trades; OLS fit of R_i - rf = alpha + b*MKT + s*SMB + h*HML + eps.
- `fama_french_expected_excess` — not tested on trades; Model excess return: alpha + b*MKT + s*SMB + h*HML (error term has mean 0).
- `sharpe_ratio` — not tested on trades; Sharpe ratio = mean(R - rf) / std(R) (sample std, per period).
- `annualize_sharpe` — not tested on trades; SR_year = SR_period * sqrt(periods per year).
- `kelly_bet_fraction` — not tested on trades; Kelly for a bet: f* = (b*p - q) / b with q = 1 - p, b = net odds.
- `kelly_continuous` — not tested on trades; Kelly leverage for a continuous asset: f* = (mu - rf) / sigma^2.
- `parametric_var` — not tested on trades; Normal VaR = z * sigma * V (z = 1.645 at 95%; exact quantile used).
- `parametric_es` — not tested on trades; Normal expected shortfall = sigma * phi(z) / (1 - c) * V.
- `max_drawdown` — not tested on trades; Largest peak-to-trough fall of an equity curve, as a positive fraction.

## level09_microstructure (12 functions)

Microstructure: VWAP/TWAP approximations and recorded midpoint/spread applied. Size imbalance and market impact require synchronized order-book depth and execution data.

- `mid_price` — applied to data; Mid price (bid + ask) / 2.
- `spread_bps` — applied to data; Quoted spread in basis points of the mid: (ask - bid) / mid * 1e4.
- `half_spread_cost_bps` — not tested on trades; Cost of crossing the spread once (half the spread), in bps.
- `book_imbalance` — not tested on trades; I = Q_bid / (Q_bid + Q_ask), in [0, 1]. Above 0.5 the bid side is heavier.
- `weighted_mid` — not tested on trades; Size-weighted mid (P_bid*Q_ask + P_ask*Q_bid) / (Q_bid + Q_ask).
- `sqrt_impact` — not tested on trades; Square-root impact: dP/P = Y * sigma * sqrt(Q / V).
- `vwap` — applied to data; Volume-weighted average price: sum(p*q) / sum(q).
- `twap` — applied to data; Time-weighted average price: equal slices over time, so the plain mean.
- `implementation_shortfall` — not tested on trades; Shortfall = paper P&L - real P&L, as a cost in currency (positive = you lost).
- `reservation_price` — not tested on trades; Avellaneda-Stoikov reservation price r = s - q * gamma * sigma^2 * (T - t).
- `optimal_spread` — not tested on trades; Avellaneda-Stoikov total spread = gamma sigma^2 (T - t) + (2/gamma) ln(1 + gamma/k).
- `as_quotes` — not tested on trades; Bid and ask centred on the reservation price: (r - spread/2, r + spread/2).

## level10_research_ml (15 functions)

Research and ML: these evaluate or fit specified strategies and data, not independently specified entry/exit rules; HMM needs a chosen training and validation process.

- `lag_signal` — not tested on trades; Shift a signal forward in time so it is traded only after it is known.
- `strategy_returns` — not tested on trades; Per-period strategy return: position * asset return - cost * |trade|.
- `survivorship_bias` — not tested on trades; Average return of survivors minus the average of everything that was ever listed.
- `walk_forward_splits` — not tested on trades; Yield (train_idx, test_idx) pairs that roll forward through time.
- `expected_max_sharpe` — not tested on trades; SR0: the Sharpe the luckiest of N worthless tries is expected to show.
- `probabilistic_sharpe_ratio` — not tested on trades; Probability that the true Sharpe is above ``sr_benchmark`` (per-period Sharpe).
- `deflated_sharpe_ratio` — not tested on trades; Probability the best of ``n_trials`` is real: PSR against SR0 as the benchmark.
- `precision` — not tested on trades; P = TP / (TP + FP): how often a 'yes' is right. Returns 0.0 if there are no 'yes'.
- `recall` — not tested on trades; R = TP / (TP + FN): how many real winners you catch. Returns 0.0 if none exist.
- `f1_score` — not tested on trades; F1 = 2PR / (P + R), the harmonic mean of precision and recall.
- `classification_metrics` — not tested on trades; Confusion counts, accuracy, precision, recall and F1 for 0/1 labels.
- `stationary_distribution` — not tested on trades; Long-run share of time spent in each state: pi P = pi.
- `expected_duration` — not tested on trades; Expected number of periods a regime lasts once entered: 1 / (1 - P_ii).
- `hmm_filter` — not tested on trades; Filtered state probabilities P(s_t | r_1..r_t) for a Gaussian HMM.
- `fit_gaussian_hmm` — not tested on trades; Fit a Gaussian HMM with Baum-Welch (EM). Returns (P, means, stds, log_likelihood).

