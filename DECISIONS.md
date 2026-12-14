# Decisions

Standing decisions for this repository. Code, specs and prompts follow this file; changing a decision means
editing this file on purpose, in its own commit, with the reason.

## Scope
- **Stock F&O only** for S1, S2 and everything that trades (paper or live). The universe loader drops index rows
  (`scanner/universe.py`).
- **Exception, 2026-10-22 (the user: "This chat is fully for building the index", plan approved):** **S3, index
  options, NIFTY first**, may be researched and backtested. No S3 paper or live trade until a pod passes its gate and
  holdout and the user agrees, in a separate entry here. See "S3 · index options" below.

## Orders
- **Paper before real.** Real orders need a deliberate configuration change (`PAPER=false` plus a configured
  broker); nothing switches it implicitly. `PUBLIC_ACCESS=true` refuses real orders outright.
- **Position limits** (paper, and live when it comes; `server/config.py`):
  - a long-option position may cost at most **6 % of paper capital** in premium (₹30,000 on ₹5,00,000);
  - at most **3 open positions**;
  - **daily loss halt at 2 %** of capital (no new entries until the next session); the other defaults in guide 12
    are unchanged.
  - **The loss halts (kill switch) block manual paper orders only, never the rule trades** (Arms A, B and F buy through
    `PaperLedger.open_rule`, which does not consult `server/risk.py`). Checked 2026-10-20: with the weekly halt latched,
    a fade entry is still bought. **Decision 2026-10-20 (the user):** "lift the weekly-loss halt for this week so v11 can
    trade from 21 Oct". Nothing has to be lifted for that: v11 (Arm F) trades this week whatever the halt says. The
    weekly halt latched on 2026-10-19 (week P&L −₹23,097, mostly the v10 side-record trades sold that day) stays on for
    manual orders until Monday 2026-10-26. The page now says the halt covers manual orders only.
  - **The fade's exits are checked about every second (the user, 2026-10-21: "build the 1-second exit loop for open
    fade positions").** A separate thread (`FADE_FAST_SECONDS`, default 1; 0 = off) makes one quote call for today's
    open fade contracts only and runs the stop, the v12 trail and the trail/+100 % shadows on those bids
    (`server/fade.py` `fast_tick`). The 30 s universe poll is unchanged and still checks them too. Kotak: one call a
    second sits well inside 25/s; the shared limiter keeps the server under its 200/min hold. Shadows of already
    sold trades (v11/v10 after a trail sale) stay on the 30 s poll.
  - **Below-Rs 2 rule, live paper from 2026-10-23 (the user, 2026-10-22: "keep that 2-7 to the live", v12, real paper).**
    A fade signal refused only by the Rs 2 floor is bought at the first two-sided strike (spread <= 10 %) when its
    listing-day price was Rs 2-7, with as many lots as cost <= Rs 8,000; exit v12. Listing prices: `data/listing/`,
    updated by the nightly job. Not proven (backtest +2.3 % a trade, t 0.55, years disagree).
    `strategies/S1_v12_sub2_listing.md`.
  - **S1 v12 is the live fade exit from 2026-10-22 (the user, 2026-10-21: "make the Trail (-20 % stop, trail on at
    +10 %, gap 2 %) as v12 and make it live").** v11's -20 % stop stays; on the entry day from 09:16, a bid >= 1.10 x
    entry switches a trail on, and the first bid <= 0.98 x the highest bid since sells (`fade_trail`); else 15:20.
    v11 (stop only) and v10 (15:20) are tracked as shadows on every v12 trade; the 5 % trail tag stays. Backtest
    (realistic entry, 2025-26, 362 trades): +3.25 % a trade, t 2.18, vs v11 +0.23 %; not proven better than v11
    (t 1.55), the 2 % gap was picked after seeing results, and live bids/spreads may be worse than the backtest.
    Reviewed at 30 closed v12 trades. `strategies/S1_v12_fade_trail2.md`.
  - **The weekly loss halt is removed (the user, 2026-10-21: "remove this rule").** `WEEKLY_LOSS_HALT_PCT` and the
    weekly latch are gone from `server/risk.py`; an old weekly latch is dropped on the next check. The daily loss halt
    (2 %) stays, and like before it blocks manual paper orders only, never the rule trades.
  - **Shadow tag "trail" on every fade trade (the user, 2026-10-21: "add a shadow tag ... -20 % stop + trailing stop
    (start +10 %, gap 5 %) ... no change to the trades; review at 30 closed trades").** `rule.shadow_trail`, from 09:16
    on the entry day on the best bid: on at a bid >= 1.10 x entry, then sold (shadow) at a bid <= 0.95 x the highest
    bid since; else the same as v11. `strategies/S1_v11_trail_shadow_track.md`; backtest
    `data/results/S1_fade_trail20_grid.md` (failed its test vs v11: +2.0 points, t 0.8).
  - **Shadow tag fd2 on fade puts (the user, 2026-10-20: "add it as a shadow tag on live fade puts only ... no change to
    the trades. Review at 20 tagged trades").** A put is tagged when its results were filed 09:15-14:50 on the session
    before day 0 and the stock already fell >= 2 % (market-adjusted) by that day's close. Tag only; every put is still
    traded by v11. Basis: `data/results/S1_fade_filing_day_skip.md` (passes on the v10 exit, worth little under v11).
    Track: `strategies/S1_v11_fd2_shadow_track.md`.
  - **Live rule trades follow two written rules they had missed (fixes, not rule changes; the user, 2026-10-20: "fix it
    now"), from 2026-10-21:**
    1. **Tick ₹0.01.** NSE's stock-option tick has been ₹0.01 since 2025-11-03; `server/rules.py` and
       `server/fade.py` still used ₹0.05. The A/B close entry is now the ATP + ₹0.01, and the fallback sale when there
       is no bid is the last price − ₹0.01. The +100 % shadow target rounds up to ₹0.01. The sub-₹2 shadow walk keeps
       its pre-registered ₹0.05 floor. Manual paper orders keep `FILL_TICK` ₹0.05, because it also prices futures,
       whose tick is not ₹0.01.
    2. **F&O ban list for arms A / B.** S1 v4–v7 skip a stock in the F&O ban on the entry day, and the forward test
       did, but the live trader did not. Both A/B entries now refuse it ("in the F&O ban today"). The list is the
       session's NSE ban list from the fade signal file (`meta.fade.ban`, written nightly and before the open). A file
       for another session blocks nothing. The fade already skipped banned stocks.
  - **Paper rule trades are filled as real orders from 2026-10-26 (the user, 2026-10-24: "do it the paper trading as
    the real order"; confirmed: real-order fill is the main P&L, an unfilled buy cancels after 60 s and the entry
    retries, the A/B 15:20 close entry is filled the same way).** A buy is a limit at the ask plus Kotak's protection,
    filled from the next quote (~1 s later) only if the asks within the limit hold the whole order; a sell chases
    the bid each second until filled. The A/B 15:20 entry now pays the real 15:20 book, not the day's ATP + ₹0.01
    (the confirmed gap of 24 Oct). Every trade also keeps the old instant prices and their net (`closed.instant`),
    so v12's review compares like with like. Still paper: no broker order. `strategies/S1_paper_real_order_fills.md`.
  - Backtests size **one lot costing ₹600–8,000** (lot size × entry fill), from S1 v6 on (2026-10-12). Reason: at
    the at-the-money strike, v4's ₹2,000–8,000 budget left 3 trades and v5's ₹10,000–30,000 band left 57, short of
    the 200 the gate needs; v6 keeps lots cheap by walking up the strikes instead. S1 v5 and earlier used
    ₹10,000–30,000.
- **S1 rule trades' expiry (paper; user's decision 2026-10-17):** the current monthly expiry while **at least 2 sessions** remain after day 0 (NSE holidays counted), else the next monthly — as the S1 v10 fade. S1 v7's rule needed 10 sessions; v7's backtest found its near-expiry calls lost the most, so this is a deliberate change of the live paper rules, applied from the signals of 2026-10-16 (bought 2026-10-19); trades already open keep their expiry. The paper record of the rule trades is split at this date.
- **Entry retry every 30 s (paper; user's decision 2026-10-20, "30s"):** an entry that finds no affordable strike
  is retried at most every 30 seconds (every live poll) until 15:20, not every 2 minutes. This applies to the S1
  rule trades' open entry (arms A / B) and the S1 v10 fade (arm F), **from the session of 2026-10-21**.
  - It changes only the timing of retries. The signals, the strike walk, the Rs 600-8,000 band, the Rs 2 floor, the
    15:20 refusal and every exit stay the same.
  - Why: an entry fills up to 90 s sooner once a strike becomes affordable, and the v10 backtest's edge depends on
    a fill near the open. The cost is small since 2026-10-19: one quote call per try (`quote_many`).
  - v10 is pre-registered with "no rule changes during the run". The review reports trades before and after
    2026-10-21 separately as well as pooled (addendum in `strategies/S1_v10_results_day_fade_paper.md`).
- **`ALLOW_LOTTERY=false`.**
- **No buckets.** Paper trades are one group; no A/B/C/D or other tags on trades anywhere.
- **Long options only.** No option selling, no spreads, no futures positions: every trade is a bought CE or
  PE, with maximum loss = the premium paid. (Futures may appear in a diagnostic, never as a trade.)

## One strategy: S1, by version
There is one strategy, **S1**, iterated by pre-registered versions (S1 v1, v2, v3 …) until one clears the gate.
Ideas from elsewhere (for example a results-beat signal) enter only as components of a new S1 version.

Each version moves forward only through these steps, in order:
1. **Define** it on one page with no open parameters (`strategies/S1_vN_*.md`), committed before any run.
2. **Diagnostic** on the stock returns first, as the version's page specifies.
3. **Backtest on the test window only: 2021-01-01 to 2024-12-31**, with the engine's fills and expiry rule
   (`scanner/option_engine.py`) and the post-April-2026 charges (`server/charges.py`,
   `CHARGES_EFFECTIVE = 2026-04-01`).
4. **Gate** on the test window. Pass = all of:
   - net mean per trade > 0 after costs;
   - date-clustered t >= 2;
   - positive in each sub-period of the test window (2021-22 and 2023-24);
   - at least 200 trades.
5. **Holdout: 2025-01-01 to the latest session**, evaluated **once**, and only for a version that passed the gate
   on 2021-2024. It must be positive with date-clustered t >= 1.
6. **Paper** for at least 6 weeks or 30 trades, with fills and costs within 20 % of the backtest and no rule
   changes during the run.
7. **Live** only after 4, 5 and 6 pass, one lot.

A version that fails is **closed with its numbers**. The next version starts from the diagnostic, not from
re-tuning the same rules. Every report states the test-window / holdout split.

## S1 versions

| Version | Status | Record |
|---|---|---|
| S1 v1 · weak-sector naked put, 1-month-low exit | Superseded before running | Replaced by v2 before any v1 result was read |
| S1 v2 · weak-sector results-miss put debit spread (`strategies/S1_v2_weak_sector_put.md`) | **Closed** at the signal level | Results-miss signals in weak sectors, net of the leave-one-out sector: 10 sessions −0.34 %, t −0.7; 20 sessions −0.11 %, t −0.2; N 119. Option arms untradable on liquidity (0 trades); the technical arm had 17 trades, t 0.56 (`data/results/S1_v2_backtest_report.md`) |
| S1 v3 · strength score, one trade a day (`strategies/S1_v3_strength_score.md`) | **Closed** at the diagnostic stop | Selected stocks, signed, net of the leave-one-out sector, 2021-2024: 5 sessions −0.16 %, t −1.66; 20 sessions −0.46 %, t −2.34 (< 1.5: stop); N 1,923. Option backtest not run (`data/results/S1_v3_backtest_report.md`) |
| S1 v4 · results-beat continuation, long calls (`strategies/S1_v4_results_beat.md`) | **Closed**: failed the gate | Test window 2021-2024, 20-session exits: arm A 3 trades, mean −13.9 %, t −0.48; arm B 1 trade. Of 434 beats reaching entry, 320 (A) had an ATM call premium per lot above the ₹8,000 budget cap (median ₹25,000–37,000 per lot) and 110 traded < 50 contracts on day +1. Futures diagnostic (not a trade), 20 sessions net of 0.1 %: A +1.17 %, t 2.40, N 432 (2021-22 −1.24 %, 2023-24 +3.04 %); B +3.12 %, t 3.76, N 152 (`data/results/S1_v4_backtest_report.md`) |
| S1 v5 · results-beat continuation, long calls, ₹10,000–30,000 band (`strategies/S1_v5_results_beat.md`) | **Closed**: failed the gate (N) | Test window 2021-2024, 20-session exits. Arm A: 170 trades, mean −1.23 % of premium, t −0.13 (2021-22 −17.0 %, 2023-24 +6.3 %). Arm B (strong sector): 57 trades, mean +42.7 %, median −14.0 %, t 2.29, positive in both sub-periods (+42.2 %, +42.9 %), N 57 < 200. Of the beats reaching entry, 131 (A) had a one-lot premium above ₹30,000 and 110 traded < 50 contracts on day +1 (`data/results/S1_v5_backtest_report.md`) |
| S1 v6 · results-beat continuation, long calls, ₹600–8,000 per lot by walking up the strikes, decay exit (`strategies/S1_v6_results_beat_walk.md`) | **Closed**: failed the gate | Test window 2021-2024, primary variant (3-session decay, ≥ 50 contracts). Arm A: 234 trades, mean −19.0 % of premium, median −37.9 %, hit rate 9 %, t −2.32 (2021-22 −9.3 %, 2023-24 −23.2 %). Arm B: 75 trades, mean −3.7 %, t −0.17 (2021-22 +64.1 % on 17 trades, 2023-24 −23.5 %). The decay exit sold after 3.6 sessions on average (99 % of exits), long before the 20-session drift. Side reports: 5-session decay, arm B 74 trades, +37.5 %, t 1.27; arm A −12.3 %, t −1.10; ≥ 20 contracts changes little. Futures diagnostic (not a trade), 20 sessions net of 0.1 %: A +1.59 %, t 3.22, N 389; B +3.66 %, t 4.25, N 139 (`data/results/S1_v6_backtest_report.md`) |
| S1 v7 · results-beat continuation, long calls, near-expiry calls allowed (3-9 sessions left: ≥ 500 contracts, ₹600–3,000), 5-session decay + 50 % stop, T-1 (`strategies/S1_v7_results_beat_near_expiry.md`) | **Closed**: failed the gate | Test window 2021-2024 (looked at for v2-v6 and v6 what-ifs before v7 was written), primary variant. Arm A: 258 trades, mean −17.3 % of premium, median −58.1 %, hit rate 10 %, t −1.52 (2021-22 −10.5 %, 2023-24 −20.5 %). Arm B: 84 trades, mean +31.8 %, median −56.9 %, t 1.07 (2021-22 +124.6 % on 18 trades, 2023-24 +6.5 %), N 84 < 200. Near-expiry trades lost most: A 75 trades −37.3 %, B 19 trades −12.1 %; the 50 % stop closed 87–95 % of them, after 2.2 sessions on average. The stop closed 69 % (A) / 62 % (B) of all trades. Side reports: v6's expiry rule with the same exits, A −11.8 % (t −1.01), B +37.8 % (t 1.21, N 74); no stop, A −20.9 %, B +25.4 %; near-expiry at ≥ 50 contracts changes little. Futures diagnostic unchanged: A +1.59 %, t 3.22; B +3.66 %, t 4.25 (`data/results/S1_v7_backtest_report.md`, sheet `S1_v7_trade_sheet.xlsx`) |
| S1 v8 · calls on any result (beat or miss) in a strong sector, with the live paper rules (arms A, B) beside it, on recent data (`strategies/S1_v8_strong_sector_any_result.md`) | **Closed**: failed the gate; the live rules failed too | **Holdout used by the user's choice on 2026-10-14**: day 0 2025-04-01 → stock closes to 2026-09-25. Live rules (v7 old_expiry): arm S 168 trades, mean −27.6 % of premium, median −56.4 %, t −3.42 (2025 −43.2 %, 2026 −19.5 %); S_miss 94 trades, −37.8 %, t −4.91; arm A (all beats) 172 trades, −3.3 %, t −0.25 (2025 −46.3 %, 2026 +27.7 % from a few large winners, median −57.7 %); arm B 74 trades, −14.5 %, t −1.01. Futures diagnostic (not a trade), 20 sessions net of 0.1 %: S +0.37 %, t 0.68, N 227; A +0.19 %, t 0.35, N 243; B +0.09 %, t 0.13, N 107: the 2021-24 results-beat drift (A t 3.2, B t 4.2) did not persist. In 2021-24 the same code gives S +0.3 % (t 0.02), A −11.8 %, B +37.8 % (= v7). After this run the only unseen evidence is the live paper account from 2026-10-14 (`data/results/S1_v8_backtest_report.md`) |
| S2 step 1 · price + futures OI build-up, stock-level screen (`strategies/S2_oi_buildup_screen.md`) | **1 of 48 cells passes** → step 2 (option design) may be written for it | 2021-01-01 → 2026-09-25, enter at d+1's open, signed, net of 0.1 %. Pass: **short build-up** (price ≤ −3 %, combined futures OI ≥ +10 %, volume ≥ 1.5× its 20-day average), short for 5 sessions: N 965, mean +0.62 %, median +0.85 %, hit 59 %, t 3.17; years 2021 +1.10, 2022 +1.31, 2023 −0.79, 2024 +0.38, 2025 +0.98, 2026 +0.74; net of the sector +0.77 %, t 4.51. The whole short build-up family is positive (t 2-3.9) but below the bar elsewhere. Long build-up is consistently negative for a long (the stock falls after it; t −4 to −6 at 1-3 sessions) — not the pre-registered direction, recorded as a lead for a later screen. Short covering and long unwinding: nothing (`data/results/S2_screen_report.md`) |
| Study (hindsight, not a test) · S1 arm A peak / exit / result quality and loss-stopping, on the 405 arm A trades of 2025-26 (172) and 2021-24 (233) (`scanner/peak_study.py`, reports `data/results/S1_armA_peak_exit_study.md`, `S1_armA_loss_study.md`) | Recorded 2026-10-14; 190 agent findings, each checked by 3 skeptics | No exit rule beats the live rule on the mean in both samples (every clustered t vs live within ±1.7); targets, fixed-day, combo and half-lot rules are worse on the mean in both. The upside is 15-17 trades per sample at ≥ +100 % (max +1,068 % / +1,557 %); without the ≥ +300 % trades the live mean is −43 % / −39 %. The peak is a 1-2 session spike that gives back ~40 % within two sessions. ~75 % of lost rupees are trades where the stock went nowhere (median stock move at the stop −1.9 %); the stock needs ~8 % to pay the option. No QoQ / YoY / beat-size category separates winners from losers in both samples. Only same-direction entry rule: skip ≤ 15 calendar days to expiry (1 winner in 48; pooled p 0.01, not significant per sample). Only robust early signal: a day-1 close ≤ 75 % of entry (sell there; t vs live 2.0 / 2.5, 0-1 winners cut). Combined: 2021-24 mean −4.9 %, 2025-26 +3.7 %, median still −52 % / −56 %; the mean stays within noise of zero. Candidate side arm: a 25 % ratcheting trail from entry (fewer −50 % trades, same mean). Conclusion: the loss comes from the entry (stocks that do not follow through), not the exit; arm A cannot be made profitable by exit or filter rules on this evidence |
| S1 v9 · calls bought on the results day itself (day 0 open) on strong numbers, arms A / B, methods v7 / v4 / v5 (`strategies/S1_v9_and_event_screens.md` + addendum) | **Closed**: stock screen 0 of 32 strong cells pass; options 0 of 48 groups pass | 2021-01-01 → 2026-09-25; financials.json frozen at SHA-256 ef159e3c…a97c36 (212 stocks). **Stock, long from day 0's open, net of 0.1 %:** NP YoY > 10 % & QoQ > 0 & revenue YoY > 0, arm A: day 0 −0.67 % (t −5.7), +5 −0.49 % (t −2.2), N 910, negative in 5-6 of 6 years; > 25 %: day 0 −0.97 % (t −6.8), N 614; arm B smaller but also negative; gap ≤ 5 % changes nothing. Baseline open → close for the same stocks on all days −0.19 %. Side report (weak numbers, short): loses, day 0 −0.76 % (t −3.5), +5 −1.17 %: weak-number stocks **rise** from the open. **Options:** v7 open entry, arm B: NP > 25 % +50.4 % of premium, median −57 %, t 1.59, N 132, 3 of 6 years (2025 −44 %, 2026 −31 %); arm A −6 to −14 %; v7 at the day's VWAP −26 to −31 % (A, t −4.7); v5 −2 to −29 %; v4 untradable (6-15 trades: the at-the-money lot is above its ₹8,000 budget). Observation (post hoc, not promotable on this data): on results day the stock moves **against** the headline numbers from the open, both sides, in nearly every year (`data/results/event_screen_results.md`, `S1_v9_backtest_report.md`) |
| Event screens · block deals, ex-dividend, QIP (same page) | **Closed**: no tradable pass | Block deals 0 of 24 (closest: ≥ ₹500 cr on an up day, long 5 sessions +1.23 %, t 2.87, N 83, positive 6 of 6 years). Ex-dividend: the stock falls by less than the dividend (excess −0.18 / −0.32 / −2.01 % by yield bin); the two "stock short" passes (yield 1-2 %: +1.07 %, t 10.1; ≥ 2 %: +2.31 %, t 15.2) are the dividend coming off the price, owed by a short; the put across the ex-date loses −8.7 / −13.8 / −19.9 % of premium. QIP: 20 F&O events, 0 of 4 (`data/results/event_screen_*.md`) |
| S2 step 2 · short build-up put (`strategies/S2_step2_short_buildup_put.md`) | **Closed**: failed | 970 signals, 580 puts, 1 lot ₹600-8,000 (average ₹6,567), d+1 VWAP + 1 tick, 5 sessions with 50 % stop: mean −14.2 % of premium, median −47.4 %, hit 23 %, t −2.71, total −₹5.14 lakh, positive only in 2024; the same trades as a short stock: +0.66 %, t 3.16. The ₹8,000 band puts the strike 5-10 % below the stock, which a 0.66 % move does not reach (`data/results/S2_put_backtest_report.md`) |
| S2 screen B · parent indicators, market backdrop, sector rotation, gap fill, weak results; + order-book hype (proxy) and QIP re-run (`strategies/S2_put_screens_B.md` + addendum 2026-10-18) | **Closed: 0 of 8 run pass tests pass; §1 and §2 not testable with the free futures data** (2026-10-18) | Gate 1: S2 step 2 recorded (failed), so a stock-level pass needs a mean ≥ +1.0 % for a put backtest. Gate 2: yfinance 1.7.0 cache `data/parents/` fetched 2026-10-18, 2020-04-01 → 2026-09-25 daily (SHA-256: INFY 1ba3bbce…, USDINR=X 0b962821…, BZ=F aca5b10e…, HG=F 694b47f6…, TIO=F c2a0b43e…, ALI=F d5a15873…, ^GSPC adf01b70…; full hashes in `python -m scanner.s2_parents`); known closes check: BZ=F 127.98 (2022-03-08), 111.14 (2022-03-09). Gate 3: `data/financials.json` frozen at SHA-256 f42ae227…85bc73e45d6, mtime 2026-10-17 12:12, 212 stocks (commit f277a0c). Test accounting: 13 pass tests (16 pass-eligible cells) on top of ~165 earlier tests on this window. **Gate 4 recount (2026-10-18, no returns):** §1 P1 280 shock dates (36/54/53/47/47/43 a year), P2 152 (21/28/22/30/26/25); §2 base 943, F1 on 478, F2 on 444, F3 on 368; §3 139 events on 120 dates; §4 G1 1,139, G2 440, G3 299; §5 W1 191 on 146 dates (none in 2021: the results store starts Dec 2021; an XBRL-date reading bug that dropped 2,244 filings was fixed before any return); **§6 O1 50 and O2 36 events: below N 100, dropped as pass tests before any return, descriptive only** → 11 pass tests remain. **Results (`data/results/S2_screen_B.md`; 30 sampled events rebuilt from raw prices, no mismatch):** §1 / §2 **not run**: the pre-registered daily-vs-1h check failed (share of days within 0.5 %: BZ=F 92.8, HG=F 82.1, ALI=F 42.2, INFY 100; spec: the run aborts), not loosened after the fact. §3 rotation R1 h1 +0.18 % (t 1.1), R2 h3 −0.16 %: fail. §4 gap fill G1 h1 +0.44 % (t 2.4), G2 +0.53 % (t 1.7), G3 +0.63 % (t 1.5): fail (also with the 0.35 % haircut); same-day h0 G1 +0.54 % (t 3.5) is the descriptive auction-price bound. §5 W1 (weak, not yet fallen) h3 −0.57 %, h5 −0.53 %: fail, the stock **rose**; the control (weak, already fell) rose more: short −1.32 % at h5 (t −3.2), descriptive only (side reports never promote). §6 order-book proxy (descriptive): every order win short h5 −0.35 % (t −1.5); O1 +0.40 % / −0.13 %, O2 +0.32 % / +0.73 % on 50 / 36 events. §7 QIP re-run unchanged: 20 events, 0 of 4. S2's put side has no new lead; running total ≈ 176 tests on 2021-26. **Addendum 2 (the user chose "fix check", before any §1 / §2 return):** a date-alignment check (daily vs last-1h-close returns, lag-0 correlation ≥ 0.80 and ≥ 0.50 above lags ±1) also failed: BZ=F 0.60, HG=F 0.53, INFY 0.998 (pass). Diagnosis: the check's "last 1h close of the ET date" picks 18:00-23:00 bars of the next futures session (a flaw in the check's wording), and, decisively, Yahoo's hourly and daily Brent disagree by 4-7 % on the same Friday (2026-09-18, 2026-09-25: different contracts / rolls). Not changed a second time: the free futures series cannot be verified, so §1 and §2 stay not run |
| S1 v10 · results-day fade, paper only (`strategies/S1_v10_results_day_fade_paper.md`) | **Paper run** from 2026-10-15; review at 30 closed trades or 6 weeks, whichever is later | Rules unchanged. **Eight trades excluded from the review (user's decision, 2026-10-17):** the fade trades opened 2026-10-16 and not sold at 15:20 that day (NESTLEIND, INDIANB, POLYCAB, PERSISTENT, TECHM, ANGELONE, JIOFIN, LTF), because the live server slept from 11:21 to after 16:00 and the pre-registered same-day exit did not run. **Decision of 2026-10-17 (later the same day): the eight are closed, not kept** — they are sold at the first poll of Monday 2026-10-19, the same-day exit stays strict for every fade trade, and the carry rule (−20 % stop, 25 % trail, T-1) is retired; it never ran live. Their results are reported beside the review, never in it. The same applies to any later fade trade not sold on its day 0. **Descriptive backtest 2025-01-01 → 2026-09-25 (2026-10-17; not out of sample, no gate, no rule change; `strategies/S1_v10_backtest_2025_26.md`, `data/results/S1_v10_backtest_report.md`):** 1,259 results filings → 499 signals (322 puts, 111 calls traded) → 433 trades, 1 lot ₹600-8,000, entry day-0 open + 1 tick. Same-day exit: mean +5.6 % of premium, median −17.1 %, hit 40 %, t 1.33, +₹1.24 lakh. The carried-trade rule (−20 % stop, 25 % trail, T-1): mean −10.8 %, median −36.5 %, hit 24 %, t −2.60, −₹2.86 lakh; the stop closed 68 % of trades on the first close. Entering at the day's VWAP + 1 tick instead of the open: same-day −14.9 % (t −12.8), carry rule −24.9 %: the result depends on the entry price, and the live fill (ask at the first poll that fits) is later than the open. The stock's own day-0 open → close moved against the headline by +0.64 % (t 4.2). **Stop-loss study 2025-26 (2026-10-18; descriptive, `strategies/S1_v10_stoploss_study_2025_26.md`, `data/results/S1_v10_stoploss_study.md`):** on REAL day prices (no proxy) a −20 % stop fires on 71 % of trades, which closed at −20.8 % on average anyway: mean +6.2 % vs +5.6 % without a stop (no real gain); −30/−40/−50 % stops +5.1 / +3.6 / +3.4 %; targets +30 / +50 % cut the winners (−2.0 / +1.8 %), +100 % +7.1 %. Dips and peaks cluster in the first 15 minutes (53 % / 42 %); the dip comes first in 56 %. The minute-path proxies overstate the same-day exit (+26-28 % vs +5.6 % real; they miss the post-results fall in option value), so path rules (trail, stop from 09:45) are not judged. No rule changed. **Same tests on 2022-24 (2026-10-18; descriptive; 2022 H2 thin: 12 trades, NSE filings missing for Jul-Nov 2022):** 436 trades, same-day exit +3.6 % of premium (t 0.9; puts +3.7 %, calls +3.2 %; 2023 H1 −14.2 %), VWAP entry −14.2 % (t −10.9); the stock's day-0 fade +0.37 % (t 2.4; puts +0.24 %, t 1.3). Exact stops on real prices: −20 % fires on 72 % of trades that closed at −19.6 % anyway (+3.3 % vs +3.6 % no stop), −30/−40/−50 % +3.9 / +3.9 / +3.7 %; targets +30 / +50 / +100 % −4.0 / −1.8 / +1.1 %. Dips 50 % / peaks 42 % in the first 15 minutes; dip first in 54 %. The 2025-26 exit findings repeat; the fade itself is weaker and not significant in 2022-24. **Diagnostics 2022-26 (2026-10-18; `strategies/S1_v10_fade_diagnostics.md` + addendum; descriptive; 864 trades, 2,489 filings; re-checked from raw files):** 1 in 3 losers never rose 10 % (80 % of them: the stock moved with the numbers); option won 57-66 % when the stock faded, 4-5 % when it did not. Pre-run, gap, 52-week place, volume, OI, filing time, EPS, strike distance, days to expiry: nothing consistent. NIFTY / sector on day 0 matter a lot but are known only after the close; the market's average share of the fade is ~0. "Run done → opposite": no (54-56 %). Only pre-entry lead: puts with NP YoY 10-25 % lose (−12 % / −8 % vs +11 % / +16 % above 25 %; pooled t −3.5, below the Bonferroni 3.54; EPS YoY 10-25 % the same). **Adversarial check (3 agents + critic, 2026-10-18): all 9 claims survive, but the lead is weak** — with the same-contract VWAP entry it holds only in 2022-24 (2025-26 t −1.0), trimming halves the 2025-26 gap, and 1 pass among ~105 pre-entry tests (~3 expected by chance) is chance level. A watch item, not an S1 v11. No rule changed. **Strike distance study (2026-10-18; `strategies/S1_v10_strike_distance_study.md`; descriptive; same signals, baseline reproduces the backtest exactly):** no variant passes the guard. Caps 3 % / 5 % only drop far-strike trades that earned +3 to +12 % (open entry); one step closer −17 / −14 points a trade (t −8.6 / −9.7); at the money (~₹19-21k a lot, over budget) −7.6 / −7.8 points with the open entry but +6.9 / +7.5 with the VWAP entry, still a loss there (−5.9 % / −6.5 %). With the VWAP entry every strike rule loses. v10's strike walk stays. **Shadow track on live paper (2026-10-18, the user's choice; `strategies/S1_v10_np25_shadow_track.md`):** every v10 fade position is tagged with its numbers and `shadow_np25` (calls + puts with NP YoY > 25 %); v10 still takes every trade; `/api/paper/summary` → `fade_split`. Judged only after ≥ 40 left-out puts (NP YoY 10-25 %) have closed: a new S1 v11 only if they lose and trail the shadow with |t| ≥ 2 and the user agrees |
| S1 v11 · the v10 fade with a −20 % stop (`strategies/S1_v11_fade_stop20.md`) | **Live (paper) from 2026-10-21, the user's decision of 2026-10-20 ("make this strategy as main, and the old 15:20 exit as shadow"), taken before the pre-registered 30-trade test.** The v10 15:20 exit is now a shadow tag (`rule.shadow_v10`) | One change: from 09:16 on the entry day, sell at the best bid once it is ≤ 0.80 × entry; else 15:20. Prompted by 1-minute prices (Oct 2024 → Sep 2026, 468 trades, descriptive, not pre-registered): stop +₹2,50,916 (t 2.47) vs 15:20 +₹1,70,405 (t 1.71), better in each window; daily-price studies had found "no real gain". Judged only on fresh live trades through `rule.shadow_s20` (aligned to 09:16): at 30 closed tagged trades, mean (v11 − v10) net % > 0 with t ≥ 2, v11 total > v10 total and > 0, not carried by one day, and the user agrees → switch the live fade exit; else v10 stays. **Since the switch:** the same test runs in reverse at 30 closed fade trades — if the v10 shadow beats v11 (mean (v10 − v11) > 0 with t ≥ 2) the user is asked whether to switch back; otherwise v11 stays |

## Closed earlier ideas
Closed before the S1 structure; not reopened except as a component of an S1 version.

| Idea | Headline result |
|---|---|
| Buildup labels, long | +₹54 per lakh of alpha against ₹250 of costs |
| Shorting short-buildup | −₹487 per trade |
| Options under ₹2, 3–7 sessions to expiry | −26 % to −65 % of stake |
| EOD model | Brier 0.674 vs 0.667 for the base rate |

## 2026-11-07 · Reporting default: max up first (user decision)
**Reporting default (the user, 2026-11-07):** every result leads with the max up after entry: the share of trades reaching +50 / +100 / +200 %, the mean max up and the median max up, then the booked result (win %, average, median, total ₹). Max up is the measure; no exit rule is judged by it. Split by days held (and by days to expiry where it matters). It is descriptive and changes no rule, no gate and no live behaviour. The live `/index` Pods table now shows max up average, median and the share ≥ +100 % before the booked columns.

## 2026-11-04 · Near-expiry strategy exempt from our own near-expiry guards, that strategy only (user decision)
The user, 2026-11-04: "leave my own code rules only for this strategy" (after the Kotak Neo docs showed near-expiry buying
is allowed through the API). `NEAR_EXPIRY_STRATEGIES` (default `near_expiry`) names the rule-trade strategies
(`rule["strategy"]`) that may trade cheap / near-expiry options: their exits use the lottery fill rule instead of the
`ALLOW_LOTTERY` refusal (`server/liquidity.py` `rules_for`, used by `server/paper.py` `_auto_exit`). Rule entries
(`buy_rule`) never went through `ALLOW_LOTTERY`, the expiry-day block or the manual T-2 exit, so nothing else changes.
Unchanged for every other strategy (S1 fade, Arms A/B, G1 ...) and every manual order: `ALLOW_LOTTERY=false`,
`BLOCK_EXPIRY_DAY_ENTRIES=true`, the per-trade risk cap, position counts, limit orders only. No near-expiry strategy
exists yet; the study (`data/results/near_expiry_maxup.md`) found no edge from time to expiry alone, so it needs its own
pre-registered page with a direction signal before it trades. Broker limits still apply (Kotak: strikes within 15 %
of the index / 20 % of a stock, zero-OI strikes off on non-expiry days, delivery margin on stock options near expiry).

## 2026-10-22 · Daily loss halt removed (user decision)
The user does not want loss halts. The 2 % daily halt (manual orders only; rule trades were never blocked) is removed,
like the weekly one on 21 Oct: `server/risk.py` has no kill switch, an old `halts` latch is dropped, `DAILY_LOSS_HALT_PCT`
is gone from config, render.yaml and the AWS env template. Unchanged: the per-trade risk cap, the new-position counts,
the margin cap, the expiry-day block (manual orders) and the drawdown review banner (not a block).

## 2026-10-22 · Fade entry retried every second from 09:15:00 (user decision)
The live fade entry was tried at each 30 s poll, so it usually filled around 09:15:45. Now the server is always on
(AWS), `server/fade.py` `entry_tick` runs every second from 09:15:00 to 15:20. It makes one quote call per second for all
waiting signals' strikes, then runs the same walk and buys at the ask, unchanged. The 30 s poll still runs too. The entry
probe (`strategies/S1_v11_entry_probe.md`) reuses that call. Arms A/B keep the 30 s retry. This does not reproduce v11's
backtest entry (the 09:15:00 opening print); the probe measures how close a 1-second buy gets.

## 2026-10-22 · Live prices from the Upstox stream, Kotak as fallback; no 30 s polls while streaming (user decision)
The server is always on (AWS), so prices are pushed instead of polled. `server/upstox_stream.py` keeps one Upstox v3
WebSocket open (`full` mode: last price, 5-level depth, ATP, volume, OI) using the read-only Analytics Token (tested
from the VM 22 Oct: authorized, connected, data received). The live feed, paper fills, rule trades and fade read from
it. Anything it does not have, and everything while it is down (no message for 15 s), comes from Kotak as before.
While it streams, the feed runs every second (`LIVE_FAST_SECONDS=1`), and Arms A/B and fade entries retry at every poll.
With Kotak only, the 30 s poll and retries come back automatically (the Kotak rate limits need them). The PCR still
comes from the Kotak chain sweep, now 4 stocks every 10 s. Chart ticks are kept every 10 s.
This switches the fill source mid-review (v12 and the below-Rs 2 rule): each quote carries `source`. The Upstox-vs-Kotak
compare keeps comparing Kotak's own quotes.

## 2026-10-22 · S3 · index options, research and backtest only (user decision)
Source: the user's research note "Options Algo Research: Indian Index Markets (2026)" (pasted 2026-10-22). Its claims
are hypotheses until our data confirms them. S3 is separate from S1 and S2; nothing in S1/S2 changes.
- **Data:** `index-data` branch. NIFTY 1-min options with OI from Oct 2024 (Upstox expired + Kotak recorder, merge rule
  in `INDEX_DATA_REPORT.md`); spot / VIX 1-min from Oct 2021; daily option OHLC from 2021.
- **Split (minute data starts Oct 2024):** test 2024-10-01 → 2025-09-30; holdout 2025-10-01 → latest session,
  evaluated **once** per pod and only after the test gate passes. Spot / VIX diagnostics may use 2021 → latest.
- **Structures:** backtests may use short legs, spreads, straddles, iron flies and condors. The "Long options only" rule
  still governs every paper and live trade; changing it is a separate decision.
- **Each pod** is defined on its own page (`strategies/S3_<pod>.md`) with no open parameters, committed before its run.
  A parameter grid (heatmap) is allowed only if the page fixes the grid and names the primary cell in advance.
- **Costs:** `server/charges.py` (2026 rates: STT 0.15 % on sells, ₹20 an order, exchange charges, GST). A long ITM leg
  is squared off before the close (no exercise STT). Slippage 0.5 % of premium a fill; 1 % for legs ≥ 2 strikes from the
  money and for fills 09:15-09:30 or 15:00-15:30.
- **Gate (test window), all of:** net mean per trade > 0 after costs, and still > 0 at 2× costs; date-clustered t ≥ 2;
  positive in each half of the test year; worst day smaller than the average month's profit; the primary cell's
  neighbours (±20 % on each parameter) also net positive. Minimum trades per pod are fixed on its page (an expiry-day pod
  takes every expiry in the window, ~50).
- **Holdout:** net mean > 0 and Sharpe within 30 % of the test window's.
- **Results** go into a "S3 pods" table in this file, passed or closed with their numbers.


## S3 pods

| Pod | Status | Record |
|---|---|---|
| S3 G1 / G1-F · exit changed to the next session's close (`strategies/S3_G1_put_overnight.md`) | **From 2026-11-06** (user decision; 50 % stop kept; before any live trade) | Peak measure reaches +100 % on 38 % (G1-F) vs 23 % at 09:16; booked history about equal or slightly lower; paper only; Near Tighty unchanged |
| S3 G1-F · main track of the index put (`strategies/S3_G1_put_overnight.md`) | **Main from 2026-11-06** (user decision "make the g1-f as main") | Display and alerts only; the ledger still records every G1 trade with its G1-F flag; G1 kept as the baseline; both gates (30 trades each) unchanged; paper only |
| XP · NIFTY expiry-day same-day ATM straddle, 09:16 asks, +20 % target else 15:15 (`expiry_research/FORWARD_TEST.md`) | **Forward log** from 2026-11-05 (user decision "Both"), verdict at 40 expiry days; no orders | Independent expiry study (`expiry_research/reports/FINAL_RESEARCH_REPORT.md`): no direction edge; size predictable but not tradeable as a long straddle; expiry-day straddle −7.2 % to 15:15, max up +53 % mean |
| S3 P1 · NIFTY expiry-day iron fly, 11:15, combined stop 30 %, out 14:45, VIX 13-20 (`strategies/S3_P1_expiry_day_fly.md`) | **Closed**: failed the gate (2026-10-23) | Test window 2024-10 → 2025-09, 53 expiry days → 37 trades (1 without prices, 2 event days, 13 VIX outside 13-20). Win rate 41 %, stop hit 49 %. Net −4.9 % of the credit a trade (median −33.7 %, t −0.68), −₹438 a trade at 1 lot, total −₹16,188; halves +0.3 % / −15.7 %; 2× costs −14.6 %; worst day −₹3,544 against an average month of −₹1,799. Neighbours (stop 25 / 35 %, 10:00) all negative; every fly cell in the grid negative (−1.6 % to −20 %). Side report, not promotable (picked after seeing the grid, all t < 1): the short straddle with a 20-35 % stop is about zero to +5.6 % (best 10:00 with a 25 % stop, +5.6 %, t 0.7). Fees are large at 1 lot (8 orders ≈ ₹190-240 against a credit of ~₹1,400-7,000). Holdout not run (`data/results/S3_P1_report.md`) |
| S3 P2 · NIFTY expiry-day long ATM straddle, 14:45 → 15:25, no stop or target (`strategies/S3_P2_expiry_last30_straddle.md`) | **Closed**: failed the gate (2026-10-23) | Test window 2024-10 → 2025-09, 53 expiry days → 52 trades (1 without prices). Win rate 27 %; the index moved more than the premium paid on 38 % of days. Net −35.8 % of the premium a trade (median −50.5 %), t −3.17; −₹286 a trade at 1 lot, total −₹14,853; halves −65.2 % / −8.5 %; 2× costs −47.4 %. Every grid cell negative (−25 % to −39 %, t −2.5 to −4.2), targets included. The last-half-hour variance (1.31x) is far smaller than what the expiry-day straddle charges for it. Side note, not promotable (seen after the run): the mirror trade (selling it) would have earned before costs, which a new pod could only test on its own pre-registered page. Holdout not run (`data/results/S3_P2_report.md`) |
| S3 P2s · NIFTY expiry-day short iron fly ±4, 14:45 → 15:25, combined stop 30 % (`strategies/S3_P2s_expiry_last40_short.md`; not independent of P2) | **Closed**: failed the gate (2026-10-23) | Test window, 53 expiry days → 50 trades (1 without prices, 2 event days). Win rate 50 %, stop hit 42 %. Net −9.2 % of the credit a trade (median 0.0 %), t −1.03; −₹34 a trade, total −₹1,714; halves −8.0 % / −10.3 %; 2× costs −33.4 %. The mirror of P2 does not carry over: fees (8 orders ≈ ₹193 on a ₹1,561 credit) and minute-close stops on a ~27-point credit eat it; every fly cell (±2, ±4) is negative. Side report, not promotable (108 cells, picked after the run): the naked short straddle without a stop is +13.8 % at 14:45 → 15:25 (t 1.3) and +18.7 % at 14:30 → 15:15 (t 2.4, the best of 108 cells). Holdout not run (`data/results/S3_P2s_report.md`) |
| S3 P5 · NIFTY iron condor after a VIX spike into 22-30 (`strategies/S3_P5_vol_spike_condor.md`) | **Closed: not testable** (2026-10-23), counted before any return | VIX close 22-30 and ≥ 20 % above two sessions earlier, one per episode: test window 1 (2025-04-07), holdout 2 (2026-03-09, 2026-03-20), 2021-01 → 2024-09 3 (Jan-Feb 2022). 6 episodes in ~5¾ years against a 30-trade minimum; not reopened by loosening the rule |
| S3 P3 · NIFTY 1-3 DTE iron condor, T-2 15:00, shorts at 0.175 delta, wings 100 pts, 50 % target, stop at a loss of 100 % of the credit, else 15:15 on expiry (`strategies/S3_P3_short_dte_condor.md`) | **Closed**: failed the gate (2026-10-23) | Test window, 53 expiries → 49 trades (2 without prices, incl. 2025-04-07, the crash day, so the tail is if anything understated; 2 event ranges). Win rate 73 %, stop hit 27 %. Net −13.9 % of the credit a trade (median +32.3 %), t −1.25; −₹52 a trade, total −₹2,552; halves −34.5 % / +4.0 %; 2× costs −40.6 %. Credit ~20.7 points (₹1,176) against fees ~₹198 for 8 orders. 13 of 108 grid cells positive, best +10.2 % (t 0.7). The research's VIX 14-20 + ADX < 20 filter (side report) leaves 4 trades, −17.7 %. Holdout not run (`data/results/S3_P3_report.md`) |
| S3 P6 · NIFTY expiry-day naked short ATM straddle 14:30 → 15:15, no stop (lead from P2s; `strategies/S3_P6_expiry_late_naked_straddle.md`) | **Closed**: failed the (in-sample) test-window gate (2026-10-23); holdout not run | 50 trades: win rate 70 %, +18.7 % of the credit a trade (median +32.8 %), t 2.45; +₹255 a trade (t 1.38 in ₹: the lot went 25 → 75), total +₹12,769; halves +29.5 % / +7.8 %; 2× costs +9.2 %; neighbours +13.8 to +16.8 %. **Fails on the tail:** worst day −₹4,421 against an average month of +₹1,064, the naked-short risk the research warns about. In-sample by construction (the best of P2s's 108 cells), so even a pass would only have opened the holdout (`data/results/S3_P6_report.md`) |
| S3 P4 · NIFTY 15-min opening-range breakout, long ATM option (next weekly), VIX < 14 + 20-day-EMA trend, 25 % stop + 25 % trail, out 15:15 (`strategies/S3_P4_orb_directional.md`) | **Closed**: failed the gate (2026-10-23) | Test window, 247 sessions → 59 trades (6 skipped: no breakout or no price; 3 of them in the 2024-12-26 expiry, which has one strike only). Win rate 29 %; exits trail 35, stop 12, time 12. Net −3.7 % of the premium a trade (median −14.7 %), t −0.92; −₹437 a trade, total −₹25,790; halves +5.4 % / −7.7 %. All 24 grid cells negative (−2.3 % to −8.1 %). Side reports: no filter −3.3 % (241 trades, t −1.6); calls −9.0 %, puts +1.1 % (not promotable). Holdout not run (`data/results/S3_P4_report.md`) |
| S3 P7 · NIFTY expiry-day short iron fly ±4, 14:30 → 15:15, no stop, 5 lots (lead from P2s / P6 and the lot-size fee finding; `strategies/S3_P7_expiry_late_fly_5lots.md`) | **Closed**: failed the (in-sample) test-window gate (2026-10-23); holdout not run | 50 trades: win rate 70 %, +18.8 % of the credit a trade (median +30.2 %), t 2.25; +₹931 a trade (t 1.01), total +₹46,534; halves +32.4 % / +5.2 %; 2× costs +13.7 %; neighbours +16.1 to +18.9 %. **Fails on the tail again:** worst day −₹22,884 (2025-05-22, the call side up 93 points in 45 minutes) against an average month of +₹3,878; deepest drawdown −₹47,697. ±200-point wings do not cap a late-expiry move of that size. Descriptive lot re-pricing (all pods, 1 → 5 → 10 lots): P1 −4.9 → +1.5 → +2.2 %, P2s −9.2 → +9.1 → +11.4 %, P3 −13.9 → +1.9 → +3.8 %, P6 +18.7 → +25.1 → +25.9 %, P2 (long) −35.8 → −27.4 → −26.3 % (`data/results/S3_P7_report.md`) |

## 2026-10-23 · S3 corrections from the independent review (before the re-runs)
A 4-agent review (code audit, trade re-check, completeness critic, and a skeptic who reproduced every finding)
confirmed 10 issues; none turns a FAIL into a PASS. Fixed in 32bd807c:
- **Event date.** The August 2025 RBI decision was on **2025-08-06** (the MPC was moved to 4-6 Aug, press release
  2025-2026/497). The P1 page's "correction" to 08-07 used the original schedule. 2025-08-07, an ordinary Thursday expiry
  and the worst day of P6 and P7, had been skipped.
- **Lot size.** `lot_on` took the day's first bhavcopy row (the near-month future), so the lot-75 weeklies of
  2025-01-02 / 09 / 16 / 23 ran at lot 25. It now takes the traded contract's lot by (trade date, expiry).
- A stray one-bar Saturday (2025-08-23) in the spot store was counted as a session (P3 T-3, P4 count). Days under 60 bars
  are now dropped.
- The diagnostics' expiry calendar counted listed expiry dates that never traded on their own date (later moved). Only
  dates where a contract traded on its expiry date count now.
- **Provenance:** reports now name the commit of their strategy page, and the runner refuses an uncommitted page.
- **Known store gaps, recorded, not fixed:**
  - the 2024-12-26 NIFTY expiry holds one strike (the week of 20-26 Dec 2024 is skipped everywhere; spot moved −1.5 %
    on 12-20);
  - quarterly expiries lack some round-thousand strikes (P3 on 2025-03-25 sold 23950 instead of 24000);
  - 2025-04-07's band stops at 21100 PE;
  - the 2025-02-01 Budget session is missing from spot and VIX.
- **Recorded for the holdout:** the expiry-afternoon spot of the holdout period has already been looked at in descriptive
  tables (diagnostics §1 by year, D2's Tuesday-after group). Any further expiry-afternoon spot work stops at 2025-09-30,
  and SENSEX (R1) is the main independent test.
- **About 420 looks** at the NIFTY test-window option returns so far. Only 5 primaries are independent and pre-registered
  (P1, P2, P2s, P3, P4); of these only P2 (t −3.17) survives a Bonferroni or Holm correction.

All S3 pods are re-run with these fixes, and the S3 pods table is updated with the corrected numbers.

### S3 pods re-run with the review fixes (2026-10-23; supersedes the numbers in the rows above)
Fixes 32bd807c: the 2025-08-06 event date, the lot of the traded contract, stray days dropped. All verdicts unchanged.

| Pod | Trades | Win rate | Net per trade | t | Other | Verdict |
|---|---|---|---|---|---|---|
| P1 fly 11:15 30 % stop | 37 | 41 % | −4.0 % of credit | −0.56 | −₹16,330 total | FAIL |
| P2 long straddle 14:45 → 15:25 | 52 | 29 % | −34.8 % of premium | −3.08 | the only independent primary with \|t\| ≥ 2 | FAIL |
| P2s short fly 14:45 → 15:25 30 % stop | 51 | 49 % | −7.9 % | −0.92 | stop hit 43 % | FAIL |
| P3 condor T-2 | 49 | 73 % | −12.2 % | −1.09 | halves −30.8 / +4.0 % | FAIL |
| P4 ORB long | 59 | 29 % | −3.6 % of premium | −0.91 | 247 sessions | FAIL |
| P6 naked straddle 14:30 → 15:15 | 51 | 71 % | +15.2 % | 1.77 | halves +31.0 / −0.0 %; worst −₹7,107 vs avg month +₹449 | FAIL (t, halves, worst day) |
| P7 fly ±4 14:30 → 15:15, 5 lots | 51 | 69 % | +14.8 % | 1.59 | halves +33.0 / −2.8 %; worst −₹35,747 vs +₹672 | FAIL (t, halves, worst day) |

Descriptive after the fixes:
- **D3 placebo:** the P6 trade on test-window non-expiry days: 186 trades, −1.7 % of the credit, t −3.31. The late
  premium is an expiry-day effect, and outside expiry days selling it loses.
- **Diagnostics:** last-half-hour variance on expiry days is 1.33x.
- **D2:** the BANKNIFTY lost-Wednesday DiD is 0.39x (0.18-0.86). The BANKNIFTY expiry reversal is t −2.8 on the real
  expiry dates (111 days).
- **D4 tail study (spot, pre-registered):** with a VIX-based credit proxy calibrated on P6's trades (corr 0.71), the
  P6 trade averages −28 % of the credit on the 153 NIFTY expiry days of 2021-10 → 2024-09. Every year 2021-2024 is
  negative; 9 % of days lose more than 2x the credit. The test window was a calm year (mean 14:30 → 15:15 move 0.13 %
  against 0.22 %). The late-expiry short-premium leads (P6, P7) are not reopened on the NIFTY holdout. R1 (SENSEX) still
  runs as pre-registered.
- **D6 (daily bhavcopy, descriptive):** the weekly ATM short straddle held to expiry is −7.2 % of the credit
  (2021-10 → 2024-09, 151 trades, t −1.2) and −2.4 % in the test window. The monthly put-write at k 0.94 won 34 of 34 in
  2021-24, then lost 7.5x its credit once (April 2025). **D7:** India VIX is above the next week's realised vol in
  every band except VIX > 22 and rising (+0.5 points; RV above VIX on 38 % of days).
| S3 R1 · SENSEX replication of the late-expiry premium (`strategies/S3_R1_sensex_late_expiry_replication.md` + amendment) | **Does not replicate** (2026-10-26) | SENSEX test window, after the path-band re-fill (3,044 new contracts). R1a short straddle 14:30 → 15:15: 1 lot −6.5 % of the credit (t −0.52), 5 lots −2.7 % (t −0.22), worst day −₹29,740. R1b long straddle 14:45 → 15:25: −20.6 % (t −1.69). R1c short fly ±6, 5 lots: −8.7 % (t −0.66). Both sides lose on SENSEX expiry afternoons (costs and spread, no overpricing to harvest); the result holds without the 2 days shared with NIFTY expiries. Placebo on non-expiry days: −1.5 % (t −3.74). Together with D4, P6 / P7's NIFTY test-window edge is treated as specific to that period; the late-expiry short-premium idea is closed (`data/results/S3_R1_summary.md`) |

| S3 L1 · NIFTY long ATM straddle when India VIX > 22 and rising, 5 sessions (`strategies/S3_L1_vix_rising_long_straddle.md`, pre-registered at 9f07cdd9) | **Fail, closed** (2026-10-29) | First test on the new free years 2018-2021 (NSE daily bhavcopy 2018-20 added to `index-data`, 740 sessions, validated). Signal count 2018 → 2025-09 on NSE's official VIX: 146 days (109 in 2018-21), so the 30-day minimum was met. 30 trades: mean +7.8 % of the debit (+5.2 % at 2× costs) but t 0.64, median −15.8 %, 30 % won; one trade (Mar 2020, +254 %) makes the mean, and without it the mean is −0.6 %. Worst −₹41,409 against an average month of +₹4,788. Neighbours VIX 17.6 (−6.2 %), hold 4 (−1.6 %) and hold 6 (−12.3 %) are negative. The no-filter baseline is −5.0 %. 11 signals were skipped (March / May / Aug 2020): no expiry ≥ 10 days out had a 100-contract ATM pair. **Not validated:** the Oct 2022 → Sep 2024 window (about 2 signals) and the holdout were not read. **The ₹18k dataset is not bought** (L1 did not pass) |
| S3 D6R · D6's weekly short straddle and monthly put-write on 2018-2021 (`strategies/S3_D6R_shortvol_2018_2021.md`, at 248f0130) | **Still loses** (2026-10-29) | Same rules as D6; spot = NSE's official close. Weekly ATM straddle −1.5 % of the credit (161 trades, 60 % won, t −0.20; 2018 monthly-only −38.9 %). Put k 0.94: −67.6 % (91 % won; March 2020 = −6,862 %). Put k 0.98: −17.1 % (81 % won). On % of margin the puts are slightly positive (+0.44 % / +0.86 % a month), because the big-premium months weigh more. On the 2021 overlap, the official close vs the 15:29 spot moves trades by 10.6 points on average. Plain option selling stays closed, and it is outside "long options only" anyway |

## 2026-10-30 · S3 · buy-only, tested on 2024 → today (user decision)
- **Buy options only** (the user, 2026-10-30): "only options buy no selling as I don't have the capital". New S3 pods are
  long premium only; selling structures are not researched further.
- **Window** (the user, 2026-10-29: "take the backtest from the 2024 to current"; 2026-10-30: "Test all this … don't
  ask"): the four buy pods E1, Q1, B1, G1 run once on the whole 1-minute option era, **2024-10-01 → 2026-10-28** (the
  latest stored session). The gate's halves are the old test window (2024-10-01 → 2025-09-30) and the old holdout
  (2025-10-01 → 2026-10-28), so both must be positive. **The holdout is used up for these four pods**; the forward
  check for any pass is paper trading (branch `index-paper`), not a new backtest window.
- Everything else in "S3 · index options" stands (costs, slippage, gate, pages committed before the run). A pass does
  not turn anything on.

### S3 buy pods, 2024-10-01 → 2026-10-28 (2026-10-30; all four closed)
Pages committed at 00b7f0f8 before the run; runner `scanner/s3_buy4.py` (36fbbfc6). Halves = old test window / old
holdout. Two trades re-checked by hand against the raw minute files (E1 2026-03-18 straddle, G1 2025-03-24 call):
fills, slippage, strike, lot and P&L match.

| Pod | Verdict | Numbers |
|---|---|---|
| S3 E1 · long ATM straddle 14:45 E−1 → 14:45 E across RBI, Budget, FOMC (next session), US election (`strategies/S3_E1_event_straddle.md`) | **Closed: fail** | 32 events; both Budget sessions (2025-02-01 Sat, 2026-02-01 Sun) are missing from the spot store, 2024-12-18 has no 14:45 price → **29 trades (< 30)**. Win rate 28 %, −5.0 % of the premium a trade (median −8.9 %, t −1.24), total −₹6,079; 2× costs −6.7 %. Neighbours E−2 → E −7.1 %, E−1 → E+1 −4.5 %, exit 12:00 −2.5 %. FOMC −3.0 % (15), RBI −6.6 % (13). Two big winners (2026-03-19 FOMC +76.5 %, 2026-04-08 RBI +48.0 %) carry it; the other 27 average −10.0 %. Ordinary session pairs (baseline): −3.1 % (474 trades, t −2.57): options already price the event in |
| S3 Q1 · long ATM straddle after a quiet spell (5-session range ≤ 20th pct, VIX ≤ 60-day median), 14:45 → 3 sessions (`strategies/S3_Q1_squeeze_straddle.md`) | **Closed: fail** | 34 trades, win rate 35 %, −2.2 % of the premium (median −15.4 %, t −0.35), total −₹30,875; halves +1.4 % / −5.3 %; worst −₹9,410 against an average month of −₹2,205. Neighbours −8.7 % to +1.8 % (hold 2 the only positive one, t 0.4). No-filter baseline −2.3 % (126 trades): the quiet filter adds nothing |
| S3 B1 · 15-min opening-range breakout, ATM option volume ≥ 2× its 30-minute median, long ATM, 25 % stop + 25 % trail, out 15:15 (`strategies/S3_B1_orb_volume.md`; not independent of P4) | **Closed: fail** | 492 trades, win rate 29 %, −2.9 % of the premium (median −15.7 %, t −1.89), total −₹167,360; halves −3.2 % / −2.5 %; all 7 cells −2.7 % to −3.4 %. **The volume test is not selective:** 492 of the 498 first-breakout days pass it (the breakout minute nearly always has a volume burst); the no-volume baseline is −3.2 % |
| S3 G1 · gap ≥ 0.5 % confirmed by the 09:29 close, long ATM in the gap's direction, 25 % stop + 25 % trail, out 15:15 (`strategies/S3_G1_gap_follow.md`) | **Closed: fail** | 87 big gaps, 35 confirmed → 35 trades, win rate 26 %, −1.3 % of the premium (median −16.1 %, t −0.16), total −₹3,376; halves +23.6 % / −12.7 %; neighbours −0.4 % to −7.1 %. Calls +12.0 % (17), puts −13.8 % (18): a split seen after the run, not promotable. No-confirmation baseline −1.3 % (87) |

**Together:** no buy idea of the four makes money after costs on 2024-10 → 2026-10. Every primary has a median trade
of −9 % to −16 %: a long option loses most days and needs a rare big move to pay, and the four signals do not pick
those moves out better than chance. Nothing is promoted; nothing changes in S1, S2 or the paper system.

### S3 buy pods + P4 re-run on the repaired spot store (2026-10-30; supersedes the numbers above; all still closed)
The spot store's 09:15 bar was wrong (Kotak; open off by up to ~16 points before 2025-09, high / low short) and the two
Budget sessions were missing; repaired from Upstox's public candles, which equal NSE's official open on 923 / 923
sessions (`data/results/s3_spot_repair_2026-10-30.md`, data 62a23257). Re-run with the same code (36fbbfc6) and pages,
pre-registered in `strategies/S3_buy_followups_2026-10-30.md` F1. The first run's lots and VIX were also re-checked
after a Feather-cache bug (3bc25898): identical to the clean files.

| Pod | First run | Re-run | Verdict |
|---|---|---|---|
| E1 event straddle | 29 trades, −5.0 %, t −1.24 | **31 trades** (Budget days in), −6.2 %, median −8.9 %, t −1.55, 26 % won | fail |
| Q1 squeeze straddle | 34, −2.2 %, t −0.35 | 34, −2.6 %, median −15.7 %, t −0.42 | fail |
| B1 breakout + volume | 492, −2.9 %, t −1.89 | 488, −2.5 %, median −15.2 %, t −1.66 | fail |
| G1 gap follow-through | 35, −1.3 %, t −0.16 | 33, −4.3 %, median −18.4 %, t −0.54 | fail |
| P4 ORB long (test window 2024-10 → 2025-09) | −3.6 % | 58, −2.6 %, median −12.1 %, t −0.66 | fail |

**R2, the same four on SENSEX** (F2; lot fixed at 20): E1 31 trades −2.8 % (16 % won); Q1 31, −8.4 %; B1 486,
−3.4 % (t −2.40, reliably negative); G1 35, −2.3 % (calls +2.0 % on 18, puts −6.9 % on 17). **All fail: nothing
replicates.**
**F3a, G1's "calls work" hint on unseen NIFTY spot 2022-01 → 2024-09: not supported** (0 of 4 checks). After a
confirmed up gap NIFTY moved +0.03 % by 15:15 (45 gaps, t 0.34), every session +0.01 %, down gaps −0.14 %; half 2
of the up gaps was negative. The call/put split of the first run was noise. G1 stays closed.
**F4, max up (descriptive):** median trades peaked at only +6 % (E1) to +14 % (B1, G1) above the premium while held
and were booked at −9 % to −18 %. Peaks of +50 % came on 2 of 31 (E1), 7 of 34 (Q1), 85 of 488 (B1), 2 of 33 (G1).
No exit is chosen from this (it would be fitted on seen data).

## 2026-10-30 · S1 fade · 09:16 entry: a pre-registered re-run and a walk-choice recorder (user decision)
The user approved the three next steps from the 09:15 vs 09:16 counterfactual ("Do it", 30 Oct). None of them
changes v12's entry, exit or sizing.
- **Re-run at 30 fresh-book pairs, rules fixed now:** `strategies/S1_fade_0916_rerun_prereg.md`, written before any
  30 Oct fade trade was looked at. A real effect needs all four: mean ≥ +5 pts of the premium, a date-clustered t
  that clears the small-sample bar on ≥ 6 days, ≥ +2.5 pts without the largest pair, and ≥ 3 net stops avoided.
  Three sign checks must not fail. CLOSE below +2 pts or t < 1; otherwise one more look at 60 pairs, and then
  CLOSE. A PASS only leads to a proposal for a forward test.
- **The walk's own 09:16 choice is recorded** (measurement only): `server/fade.py` `walk_0916`,
  `strategies/S1_fade_0916_walk_choice_recorder.md`. It records which contract the live entry would have bought at
  09:16 and that contract's book to 15:21 (observation phase `walk_0916`, choices in `data/walk_0916/<date>.json`,
  mirrored to `paper-state`). It places no order and touches no ledger field. It goes live after the close on 30 Oct.
- **Net % of the premium first, rupees second** in the re-run's tables: the two entries put different rupees at risk.

## 2026-11-01 · NIFTY 1-second recorder on the live server (user decision, record only)
- The user: "i want to do the same for the index as it was done for the websocket for stocks". The live server's
  Upstox stream now also records NIFTY all session, 09:14-15:31: NIFTY 50, Nifty Bank and India VIX (last price), the
  nearest NIFTY future, and CE / PE of the two nearest weekly expiries within 10 strikes of ATM (the strikes follow the
  spot; a strike watched once stays watched to the close). About 90 contracts, against the 2,000-key cap.
- Same 1-second candle rows as the stock options (`data/candles_1s`), in their own folder `data/candles_1s_index/`;
  earlier days are gzipped. Code `server/index_recorder.py`; switch `INDEX_RECORD` (default on).
- Measurement only: no orders, no paper trades, no change to S1 / S2 rules, entries, exits or ledgers. A failure is
  logged and never stops the trading loop.
- Not yet done: copying the files from the VM into the research store (`index-data`); the nightly Kotak 1-minute
  recorder stays the source for S3 tests until then.

## 2026-11-02 · Paper buys wait for today's order book (user decision)
- The user: "build it with tests now, and deploy". Plan `strategies/S1_paper_entry_todays_book.md`.
- Why: on 29 / 30 Oct three fade buys (JSWENERGY, GODREJCP, BLUESTARCO) filled at 09:15 on the previous session's
  bid / ask after a trade of today had printed, so the 27 Oct last-trade check let them through. On the 23 live trades:
  −3.5 % a trade as booked, −12.2 % on today's book.
- Rule: a stream quote is on today's book once it shows today's open or a day volume of 0. `server/peak.py`
  `old_book` (= the 27 Oct last-trade check, or the stream still showing yesterday's volume with no open). Used by the
  fade entry walk, the below-₹2 rule, Arm A / B's 09:15 entries and the real-order fill. Stream quotes only (Kotak's
  option quotes are not checked for these fields) and only before 09:30, so a missing field never holds a buy all day.
  `entry_quote` records `todays_book` and `day_open`.
- Exits unchanged: a trade is only bought on today's book and the stream keeps that day's open, so the 09:16 stop and
  trail never see yesterday's book.
- Not an S1 rule change: signal, walk, strike, spread and lot limits and exits are the same; some 09:15 buys come a
  few seconds later. Probe check 28 – 30 Oct: the 3 old-book buys held back, 0 of 14 normal buys delayed.

## 2026-11-09 · After-sale price path to T-2, and the Muhurat session as a gap's previous close (user decisions)
- **Record the price path of a sold option until its T-2 day** (the user: "2 a", asked after the results page showed only 10 minutes after a 15:20 sale).
  `server/paper.py` `_follow_path`: after the first hour (the existing 60-minute recorder), one `after_exit` observation row every 120 s per sold
  trade, plus one at once when the after-sale highest or lowest bid is beaten, until `after.until`. It reuses the quote `_follow_closed` already
  fetches (no extra broker call), is measurement only, and touches no trade, P&L or rule. About 5 MB a day for 90 sold trades (observations are
  mirrored to `paper-state`, so watch the repo size). Only trades sold from 9 Nov on get the longer path.
- **Gap = the open against the last close** (the user: "from the last close price, calculate how much it has opened"). A special session counts as the
  last close: Sunday 8 Nov 2026 (the Diwali Muhurat, listed as a holiday so the server recorded nothing in it) is read from `data/muhurat/2026-11-08.json`
  (`scanner/muhurat_pull.py`, Upstox's public 1-minute history, last prices, traded candles only) and put into each held trade's day edges, so Monday's
  gap reads against the Muhurat close and the Muhurat session's own gap against Friday's. The column also shows the latest day's gap.
- **What the Muhurat session did to the 45 open options:** 30 traded in it (15 did not); median -6 % against Friday's last price, widest -19 % / +30 %; none came
  near its 50 % stop level. The index has no candles for a special session in Upstox's free history, so Nifty's own move is not in the data.

### S3 B2 · accepted opening-range breakout: closed (2026-11-01)
Page `strategies/S3_B2_accepted_breakout.md` (rules 58bb8114; run order changed by the user aa374ccd, before any number).
Runner `scanner/s3_b2.py`; reports `data/results/S3_B2_report.md`, `S3_B2_stageA_report.md`.

| Stage | Window | Trades | Result | Verdict |
|---|---|---|---|---|
| B · options | 2024-10-01 → 2025-09-30 | 213 | −6.7 % of the premium a trade, win rate 21 % | |
| B · options | 2025-10-01 → 2026-10-28 | 217 | −0.9 %, win rate 23 % | |
| B · options, whole window | 2024-10 → 2026-10 | 430 | −3.8 % (t −2.75), 2x costs −5.7 %; all 6 neighbours negative | **FAIL** |
| A · NIFTY spot | 2022-01-03 → 2024-09-30 | 595 | +0.019 % NIFTY move a trade (t 1.26) against the +0.10 % hurdle | **FAIL** |

Waiting 15 closes turned B1's breakout (+0.003 % on 2022-24 spot) into +0.019 %: a real but tiny change, about a fifth of
what the option's costs and decay need. Exits: 262 breakouts failed (−11.5 % a trade), 62 stops (−29.3 %), 106 held
to 15:15 (+30.4 %). B2 is closed; stage C does not run.

### S3 PUT1 · downside first breakout, puts only, 2022-24 NIFTY spot: closed (2026-11-02)
Page `strategies/S3_PUT1_downside_breakout_spot.md` (c35b837f, before the run); runner `scanner/s3_put1.py`.
**FAIL** on 4 of 5 checks: 362 trades, NIFTY's fall entry → 15:15 −0.006 % a trade (median −0.012 %, t −0.17; hurdle
+0.10 %), fell on 49 %; halves +0.014 % / −0.028 %; neighbours OR 12 −0.010 %, OR 18 +0.029 %. Side reports: calls under
the same rules +0.053 % (t 1.63, also below the hurdle), puts with P4's filters +0.019 % (36), puts with the failure exit
−0.010 %. The 2024-26 put advantage in P4 / B1 / B2 does not appear on the earlier years: the put lead is closed.

### S3 X1 · NIFTY expiry-day ATM put bought the evening before, +200 % target, 50 % stop, 2022-24: closed (2026-11-03)
Page `strategies/S3_X1_expiry_day_buy.md` (7ae966db; 50 % stop added by the user before the run, 34e909c3); runner
`scanner/s3_x1.py`, daily bhavcopy. **FAIL** on 5 of 6 checks: 142 trades, −8.9 % of the premium a trade (median
−52.4 %, t −1.06), won 18 %; halves −2.1 % / −16.1 %; neighbours −19.8 % (+100 %), −3.2 % (+300 %), −17.3 % (1 out).
Max up still large: mean +102 %, median +59 %, 39 % of days reached +100 %, yet the 50 % stop took 113 of 142 trades
(26 at the open). Best case (target first on the 6 days that touched both) +1.7 %, t 0.18. Side: ATM call −16.1 %,
open entry −7.9 %, no target −0.7 %, no stop −13.0 %. The lead is closed; the 2024-26 +17 % was in-sample. The user
said after this run to stop using the 2022-24 data; it is not used again for this idea.

### S3 V1 · NIFTY ATM straddle bought at 14:45 when ratio10 < 1.0 (cheap), held to expiry, 2025-10 → 2026-10: closed (2026-11-04)
Page `strategies/S3_V1_cheap_straddle.md` (402cc7fe); runner `scanner/s3_v1.py`; report `data/results/S3_V1_report.md`.
**Claim 1 FAIL** on all 6 checks: 51 trades (needed 60), −10.9 % of the premium a trade (median −27.8 %), t over 22
expiries −0.74, won 39 %; halves −20.7 % / −4.6 %; 2× costs −13.1 %; every neighbour negative (ratio10 < 0.9 −15.4 %,
< 1.1 −14.5 %, ratio5 < 1.0 −9.9 %, 09:45 −4.7 %). Max up mean +50 %, median +23 %, ≥ +100 % on 20 %. Only DTE 4+ was
positive (+7.7 %, 21 trades, t 0.41), not a rule and not rescued. **Claim 2 NOT CONFIRMED:** ratio10 ≥ 1.1 lost −9.0 %
(172 trades) but t over expiries −1.41 (needed ≤ −2), so it does not become a filter. Every 14:45 straddle held to
expiry lost −10.8 % (259 trades, t −2.68): in this year a bought straddle lost whether it looked cheap or dear. The
design's +6.8 % was in-sample. The cheap-straddle lead is closed.

### S3 G1 · NIFTY downside ORB put, held overnight, sold at the next open: pre-registered, forward test open (2026-11-04)
Page `strategies/S3_G1_put_overnight.md`; runner `scanner/s3_g1_forward.py` (4 tests). Picked as the best of seven
in-sample PUT1 variants on 2024-10 → 2026-10 option minutes (`data/results/S3_PUT1_hold_report.md`): +8.4 % of the
premium a trade (t 1.72, 259 trades, both years positive). No unseen option history is left, so the only test is
forward: sessions from 2026-11-05 out of the live 1-second recorder, bought at the real ask, sold at the real bid,
50 % stop, out at the next session's 09:16. Verdict at 30 trades on the S3 buy gate. Research only; nothing is
enabled, S1 / S2 and the live server untouched.
**G1-F added (2026-11-04, before any forward session):** a second track on the same trades that skips the day when
the day-1 opening gap is ≥ +0.3 %, the opening range is 0.5 % to under 0.8 % wide, or India VIX is ≥ 17 at the
signal. In-sample 154 trades, +17.9 % on the ₹ paid, t 2.56, picked from nine bucket tables on the same data. Judged
apart on its own first 30 trades.
**G1 live paper on the website (2026-11-04, the user: "make this live in the website", then "the same as how the s1
do"):** `server/g1_live.py` trades G1 / G1-F as paper on the live server from the next session, in its own ledger
(`data/g1_ledger.json`), shown on `/index`. Paper only, no orders; S1 / S2 rules and the S1 paper account unchanged.
The user lifted the "do not deploy research commits" rule for this change. The verdict is still the forward runner's.

## 2026-11-04 · NT · Near Tighty, its own part (user decision)
The user: "keep this as a seperate rule , i will name it as a near tighty dont mix with the nifty index , i will be a
seperate part form it", then "Wait, then build". Near Tighty (NT) is a part of its own beside S1, S2 and S3, not an S3
pod: own page `strategies/NT_near_tighty.md`, own paper ledger `data/nt_ledger.json` (`server/nt_live.py`), own
website page `/near-tighty` and API `/api/near-tighty`, own results; it changes nothing in S1, S2, S3, G1 or `/index`.
- **Rule:** G1's entry and exit (downside first breakout of the 09:15-09:29 range, ATM put of the nearest weekly at
  the ask, 50 % stop on the bid, else sold at the next session's 09:16 bid), traded **only when that expiry is 1-3
  sessions after the signal day**. No VIX / gap / trend filter.
- **Why this rule:** the near-expiry studies (`data/results/near_expiry_maxup.md`, `near_expiry_signals.md`): +100 % is
  common near expiry but holding or selling at +100 % loses, and no 09:20 feature picks the winners; G1's in-sample
  trades 1-3 sessions out earned +5.6 % / +19.2 % by year (161, t 1.71), 4-5 sessions +9.4 % / −4.6 %. Found after
  the fact, so forward only.
- **Test:** paper on the live server from its first session, real bid / ask, charges, 1 lot; verdict at 30 trades on
  the page's gate (about 4-5 months). Paper only; real orders only on a pass and a separate user decision.
- **Overlap:** on 1-3-session days G1 takes the same put in its own ledger; each counts it once in its own record.
- Kotak Neo allows these buys through the API (checked 2026-11-04: NIFTY options are cash-settled; limit orders only,
  static IP, 10 orders a second).

### 7 Nov 2026 - G1 breakout score (record only)
Score 0-7 (7 entry-time items), score %, expanding percentile. Verdict on history: Rejected as a predictor of max up (validation rho +0.09, p 0.25); kept as a record only; re-judge at 30 live signals, max up first, by band. See g1_research/SCORE_RESULT.md.

### S3 N1 · NIFTY near-expiry ORB, option 2 strikes out, sold the same day: pre-registered, forward test open (2026-11-05)
Page `strategies/S3_N1_near_expiry_orb.md` (the user: "Yes, write the page"); code name `near_expiry` (the strategy
exempt from `ALLOW_LOTTERY`, 2026-11-04). Expiry day and the session before only; first 09:15-09:29 range breakout
09:30-13:00 picks call or put; strike 100 points out; 50 % stop; sold 15:15; no target. Led by the near-expiry max-up
study (time to expiry alone has no edge; a +100 % target lowers the mean). Forward only from 2026-11-06 on the
recorder's bid / ask; S3 buy gate at 30 trades (about four months). One in-sample history run is allowed as a
description, never the verdict. Nothing runs on the live server and nothing is ordered.

**N1 history run (2026-11-05, description only, not the verdict; `data/results/S3_N1_history.md`):** 2024-10-01 →
2026-10-28, 208 trades: mean −24.0 % of the premium (median −52.5 %, t −4.63), won 19 %, −₹1,04,019, stopped 75 %;
calls −27.9 %, puts −21.0 %; expiry day −39.3 % (won 5 %), day before −8.2 %; both halves negative. Max up while held
median +39 %, ≥ +100 % on 25 %. By the page it neither passes nor fails N1; the forward test stays open unless the user
closes it. Runner `scanner/s3_n1.py` (5 tests).

## 2026-11-08 · NT · Near Tighty on SENSEX added as a second forward track (user decision: "Add sensex")
Same rule as the NIFTY track, on BSE SENSEX weekly puts (step 100, lot from the contract list), 1-3 sessions to expiry, 50 % stop,
sold at the next 09:16, no target. Pre-registered in `strategies/NT_near_tighty.md` ("SENSEX track") before any SENSEX forward session.
Evidence disclosed there (history +15.2 %, t 2.29, in-sample). Paper only: `server/nt_live.py` `NearTightySensexTrader`, own ledger
`data/nt_sensex_ledger.json`, `/near-tighty` and `/api/near-tighty/sensex`, `NT_SENSEX_PAPER`. Own 30-trade gate, never pooled with NIFTY.
NIFTY Near Tighty, G1, G1-F and S1 / S2 unchanged. Code: the G1 trader became index-agnostic (class attributes + a `subscribe` hook;
G1 and NIFTY Near Tighty behave as before, their tests pass); `server/upstox.py` gained a read-only SENSEX contract loader.

### 9 Nov 2026 - G1-C (call mirror) not supported
Verification Test 1: the G1 call mirror held to the next close with the 50 % stop lost at every strike (ATM -10.8 % a trade, -Rs 1.6 lakh over 235 trades, 2024-10 to 2026-10). G1-C is not built unless the user decides otherwise; strike stays ATM for G1 (no strike beat ATM). See g1_research/VERIFY_RESULT.md.

## 2026-11-10 · NT · Near Tighty moves onto the /index page; no separate page (user decision)
The user: "I don't want a seperate page in the website for near tighty, keep it in the index page itself". The `/near-tighty` page and
`/api/near-tighty*` are removed; the NIFTY and SENSEX tracks are two sections of `/index` ("Near Tighty · NIFTY", "Near Tighty · SENSEX"),
their results join the Pods table, the API is `/api/index/nt` and `/api/index/nt_sensex`. Rules, ledgers (`data/nt_ledger.json`,
`data/nt_sensex_ledger.json`), gates and everything else unchanged; the Results and S2 pages lose their "Near Tighty →" link (the
generated `docs/` copies lose it on the next nightly build).

### 12 Nov 2026 - G1-C paper set up at the user's request
The call mirror of G1 runs as paper only with its own 30-trade gate (strategies/S3_G1C_call_overnight.md). History says the rule loses (VERIFY_RESULT.md Test 1); this is a forward record, judged at 30 trades, no auto-promotion, no real orders.

### 13 Nov 2026 - Project CLAUDE.md, research registry and validation tests adopted
The user approved the Claude Code audit plan: project CLAUDE.md, docs/research/SOURCES.md and experiments.csv (one row per run, append only), validation tests (new files only) and the deploy-vm / research-loop skills plus the research-verifier agent. Production calculations were not changed; the known differences (minute-close vs per-second stops, one charges table for all dates, flat slippage, partial opening range accepted) are documented in docs/research/VALIDATION_INVENTORY.md for a separate decision. Auto-compaction stays off.

### 13 Nov 2026 - STT versioned by date for the S3 engine (user approved)
History trades in the S3 engine are charged the STT of their own day (options sale 0.0625 % / 0.10 % / 0.15 % before 2024-10-01 / to 2026-03-31 / from 2026-04-01). Other charge components stay one table; S1 / S2 backtests still use the current table. Result files recorded before this date are not recomputed. Effect on G1 history: +Rs 861 over two years, no verdict changes.

### 14 Nov 2026 - G1-C optimization: no candidate
23 pre-registered cells (exits, ITM strikes, entry-time skip filters, the gap-and-go and "small gap when extended" claims from the user's notes): none survives discovery (BH 10 %), validation not opened. G1-C keeps its live paper rules and 30-trade gate (`g1_research/G1C_OPT_RESULT.md`).

### 14 Nov 2026 - S1 minute backtests re-run and extended to Oct 2026: no change
The Arm A/B (140 and 55 trades) and fade (339 trades) minute-candle results reproduce exactly. After fetching the missing NSE files and results events, Arm A/B has no finished trade after 26 Sep (4 signals, no completed contract), and the fade adds 15 picks (day 0 9-21 Oct), 8 testable at 09:16: v12 -22.6 % on 8 trades, v10 +20 % (one winner). Earlier + extension: v12 +2.27 % a trade (t 1.43, 347 trades) against +2.86 % (t 1.79). Read against the rule fixed in `strategies/S1_extension_oct2026.md`: "fails" (extension mean <= 0), on a sample too small to confirm or reject. No rule or live change (`data/results/S1_extension_oct2026.md`).

### 14 Nov 2026 - Index strategy research program: no candidate
19 pre-registered studies (`index_research/PROGRAM.md`, report `index_research/REPORT.md`): no strategy family passes discovery and validation; nothing is proposed for paper or live. Option selling and futures were researched only because the user asked for every family; the buy-only decision of 30 Oct is unchanged.

### 14 Nov 2026 - S1 Arm A / Arm B: three hypotheses from the Gemini handoff, none passes
Pre-registered before any number (`strategies/S1_armab_gemini_hypotheses.md`), minute candles, Arm A and Arm B separate, Holm over three per arm. HYP-A-01 (enter at the 15:20 average price): Arm A +6.04 points (t 1.70, halves -3.1 / +10.2), Arm B +8.03 (t 1.46); both variants still negative (-18.1 %, -11.0 %). HYP-B-01 (underlying-stock stop): +1.74 (t 0.45) and +4.74 (t 0.48). HYP-A-02 (live 2-session expiry rule against the tested 10-session rule): the live rule is worse on the paired signals (A -45.7 points on 23 pairs, B -61.0 on 9) but not significant; most near-expiry picks have no baseline trade, and those extra trades average -11.9 % (A) and -10.1 % (B). No variant passes after Holm. The handoff's 7.4 % morning-spread figure belongs to the fade; the arms' live entry spread is 11.7 % at 09:15 and 2.3 % at 15:20. Nothing live changed (`data/results/S1_armab_gemini_a01_b01.md`, `_a02.md`, `_holm.csv`).

### 17 Nov 2026 - Index context research: no validated factor
Pre-entry conditions (gap, VIX, GIFT basis, US overnight, futures price / OI, FII futures, option IV / put-call OI / skew, breadth proxy, events) tested on the existing index strategies: none holds out of sample; no rule, filter or live behaviour changes (`index_context_research/MASTER_INDEX_REPORT.md`). Real GIFT pre-open data, news with timestamps, FII/DII cash flows and BANKNIFTY / SENSEX trade records are missing and noted as data limits.

### 18 Nov 2026 - Regime investigation: no validated market condition for G1-F
Pre-entry conditions (direction, VIX, GIFT overnight, global markets, breadth, FII / DII, participant positioning, news / events) were tested on the recorded results of G1-F, G1, G1-C and XP: none holds up after multiple-comparison correction or across both years. No rule, filter, parameter or live behaviour changes; no switching system; leads are recorded as unproven only (`index_context_research/regime_investigation/FINAL_FINDINGS.md`). Missing data that limits the conclusion: GIFT 09:00 level, FII / DII cash before Dec 2025 and for Sep 2026, timestamped news.

### 10 Dec 2026 — Arm A +50% profit capture
Minute-close target and armed 20% trail improved selected historical paths but failed the 20-date validation gate; local paper bids were mixed, with large upside sacrificed on a manual exit. Research only; no rule changes. See research/arm_a_maxup/MINUTE_PROFIT_CAPTURE_RESULT.md.

### 10 Dec 2026 — Arm A expanded 2024–26 profit replay
Expanded independent-path target replay yields 49 selected target closures but only 24 comparable baseline/target closures; 2024 had five with no target. The selection is highly censored and no live rule is validated. See research/arm_a_maxup/FULL_2024_PROFIT_RESULT.md.

### 13 Dec 2026 — existing Arm A/B qtmath validation
Standard qtmath-check reports no evidence of edge on all nine requested checks using saved LIVE-CLOSE baseline daily account returns. The 55 Arm B trades are a subset of Arm A, so deduplicated A+B equals A. Historical zero-volume marks and entry-day-volume selection remain. No rule changes. See research/arm_ab_qtmath/RESULT.md.

## 2026-12-14: qtmath audit interpretation
Existing historical results remain descriptive research, not evidence authorizing promotion or sizing. Arm A/B retain entry-day-volume look-ahead; endpoint volume screens are retrospective. G1-F positive in-sample metrics do not validate live profitability. Missing marks and exhausted-equity scenarios remain explicitly incomplete. See `research/full_qtmath_audit/RESULT_CURRENT_20261214.md`.
