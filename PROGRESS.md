# Progress

Updated at the end of every session. `DECISIONS.md` is authoritative for rules and the strategy record.

**State as of 2026-10-18.**

## Core idea tracker (updated with every step, from 2026-10-18)
How each piece of work moves the user's core ideas forward. Facts and numbers stay in the sections below and in
`DECISIONS.md`; this is the thread that connects them.

### S1 core idea: a company's quarterly results move its stock, and an option can ride that move
| Stage | What it asked | What it found | Where the idea stands |
|---|---|---|---|
| v2-v3 (results miss / strength score) | Do weak results in weak sectors keep falling? | No drift (t −0.7); strength score went the wrong way | Direction "miss → fall" not supported |
| v4-v7 (results-beat continuation, calls) | Does a beat keep rising, and can a call catch it? | The **stock** drifted up after beats in 2021-24 (+1.6 % to +3.7 % over 20 sessions, t 3-4), but **calls lost** after decay and costs | Drift real in the stock, not tradable with cheap calls |
| v8 (2025-26 holdout) | Does the drift still exist? | Gone in 2025-26 (stock +0.2 %) | Continuation idea fails on recent data |
| v9 (results-day calls at the open) | Buy strong numbers on results day itself? | The opposite: strong numbers **fall** from the open, weak ones **rise** (t −5.7 / +) | The first reaction tends to **reverse** within day 0 |
| v10 (results-day fade, paper since 2026-10-15) | Bet on that reversal: strong → put, weak → call, same day | Backtest 2025-26 (descriptive): +5.6 % of premium a trade, t 1.3; stock fades +0.64 % (t 4.2); the result depends on the entry price | **Current form of the idea**, on paper; review at 30 trades / 6 weeks |
| Stop-loss study 2025-26 | Can a stop or target improve it? | A −20 % stop fires on 71 % of trades that end near −21 % anyway: no gain; early targets cut the winners; dips and peaks cluster in the first 15 minutes | Exits: hold to 15:20, no stop, for now |
| 2022-24 re-run (2026-10-18) | Did the fade and the exit findings hold in earlier years? | Fade weaker: +3.6 % a trade, t 0.9 (2023 H1 −14 %), stock fade +0.37 % (t 2.4); exits repeat exactly: stops neutral, early targets hurt, noise in the first 15 minutes | The exit rule (hold to 15:20, no stop) is stable; the fade's edge is small and regime-dependent, so the live paper run decides |
| Diagnostics 2022-26 (2026-10-18) | Why do losers lose? Does a pre-fall, the market or the size of the numbers matter? "Run done → opposite"? | Losers = the stock moving with the numbers (option wins 4-5 % then); pre-run and other pre-entry measures: nothing; NIFTY / sector on day 0 matter but are known only after the close; run done → opposite: no (54-56 %); the fade grows with how extreme NP YoY is, and puts at NP YoY 10-25 % lose in both periods | The core reversal is the stock's own (not the market); the biggest numbers fade most, but no pre-entry filter is proven (the NP YoY 10-25 % lead fails with the VWAP entry in 2025-26): watch item |
| Strike distance study (2026-10-18) | Would a closer strike turn the losers into winners? | No: caps cut the far-strike winners, one step closer is much worse, at the money is worse with the open entry and better only with the VWAP entry, where everything loses | The fade's edge comes from cheap far options multiplying the big fades, and it needs the open price; the live fills decide |
| NP YoY > 25 % shadow track (live, from 2026-10-18) | Do puts on only modest profit growth (10-25 %) lose on live fills too? | Tagging started; so far 1 of 9 live fade trades is a left-out put (INDIANB, +13.9 %) | Tests the strength-of-number lever on new data; judged after ≥ 40 left-out puts |

**Open questions for the idea:** does the day-0 fade survive a realistic live entry (the ask after 09:15, not the open)?
(2022-24 answered: the exit findings hold, the fade is weaker.) Can a time-based exit or a smarter stop help once real minute paths of live trades
are recorded?

### S2 core idea: price plus futures open-interest build-up predicts the next few days
| Stage | What it found | Where the idea stands |
|---|---|---|
| Step 1 screen (48 cells, 2021-26) | Only the **short build-up** (price −3 %+, OI +10 %+, volume 1.5×) kept falling: +0.62 % over 5 sessions, t 3.2 | Real but small edge in the stock |
| Step 2 bought put | −14.2 % of premium (t −2.7): a ₹600-8,000 put is too far below the stock for a 0.6 % move | Not tradable with cheap puts |
| Screen B (run 2026-10-18) + order-book proxy + QIP | Parent indicators and market backdrop: not run (the pinned futures series failed the pre-registered hourly check); sector rotation, gap fill, weak results: 0 of 8 tests pass; order wins and QIP: no fall | No new way to catch a fall; weak results tend to **rise** after day 0 (the fade's call side again), not fall |

## How we work
- **Reporting default (the user, 2026-11-07):** every result leads with the max up after entry: the share of trades reaching +50 / +100 / +200 %, the mean max up and the median max up, then the booked result (win %, average, median, total ₹). Max up is the measure; no exit rule is judged by it. Split by days held (and by days to expiry where it matters).
- **The core idea tracker above is updated with every step**, alongside the detailed log.
- **S1 and S2 are kept separate**: their own specs (`strategies/S1_*`, `strategies/S2_*`), modules, pages, paper
  records and sections below. One commit never mixes S1 and S2 changes.
- **Every step is committed and pushed** to `origin/main` (GitHub is the source of truth across machines), and
  recorded in this file in the same push. A rule or strategy result goes into `DECISIONS.md` in its own commit.
- Working clone from 2026-10-17: `C:\Users\sherw\project-f-0` (fresh `gh repo clone`). Earlier checkouts:
  `D:\project-f-0-main\project-f-0-main` (2026-10-13). `paper-state` is written by the live server only.

---

## S1 · results-based calls (and v10 puts / calls)

### Where it stands (2026-10-17)
- **Backtested versions v2–v9: all closed** (DECISIONS.md). The 2021-24 results-beat drift did not persist in
  Apr 2025 – Sep 2026 (v8 used the holdout by the user's choice, 2026-10-14).
- **Two paper-only runs are live**, and they are the only fresh evidence:
  1. **S1 rule trades** (v7 rules without near-expiry trades; `scanner/forward_s1.py` nightly + `server/rules.py`
     live), arms A / B, each signal bought twice (open, close). Ledger epoch "2026-10-14 S1 rules".
  2. **S1 v10 results-day fade** (`strategies/S1_v10_results_day_fade_paper.md`; `scanner/fade_live.py` +
     `server/fade.py`): strong numbers → put, weak → call, bought 09:15–15:20 on day 0, sold at 15:20 the same day.
     Review at 30 closed trades or 6 weeks, whichever is later; no rule changes during the run.
- **Live paper account at its last save (2026-10-16 11:21 IST)**, cash ₹4,28,829 of ₹5,00,000:
  - S1: TATAELXSI 26 NOV 4000 CE twice (open entry 57.85, close entry 59.21; mark 87.50, about +₹7,100 together).
  - Fade, opened 16 Oct 09:15: NESTLEIND 1250 PE, INDIANB 810 PE, POLYCAB 7700 PE, PERSISTENT 5900 CE,
    TECHM 1620 PE, ANGELONE 300 PE, JIOFIN 220 CE, LTF 245 PE (Oct expiry). **Not sold at 15:20 on 16 Oct**:
    the server stopped saving at 11:21 (see Known issues); `server/fade.py` sells them at the first poll of the next
    session (Mon 19 Oct), which the v10 page does not intend.
  - Closed: BHEL 410 PE (fade, 15 Oct), −₹192 (−3.3 %). Refused: HCLTECH open entry 14 Oct (one lot ₹14,440 >
    ₹8,000); CANBK fade 15 Oct (premium < ₹2).
- **Queued for Mon 19 Oct** (20 Oct is an NSE holiday): S1 forward arm A IRFC, TECHM, WIPRO; arm B TECHM, WIPRO.
  Fade: FEDERALBNK PE, UJJIVANSFB PE (5 filings skipped: numbers neither strong nor weak).

### Log
- **2026-10-13**
  - **S1 v6 closed**: the 3-session decay exit sold after 3.6 sessions on average and lost money (arm A −19 %,
    t −2.3; arm B −3.7 %, N 75), while the futures diagnostic of the same signal stayed strong (B +3.66 % over 20
    sessions, t 4.25). The 2021-22 results events were back-filled into the local event store.
  - **S1 v7 closed**: current-month calls down to 3 sessions left, 5-session decay exit, 50 % stop, T-1. Arm A
    −17.3 % (t −1.5); arm B +31.8 % but t 1.1 and N 84. Near-expiry calls lost most (A −37 %). Per-trade sheets:
    `python -m scanner.trade_sheet`, `data/results/S1_v6_trade_sheet.xlsx`, `S1_v7_trade_sheet.xlsx`.
  - **Forward paper test from 14 Oct** (`scanner/forward_s1.py`, nightly Action, page buttons Arm A / Arm B): S1 v7
    rules without near-expiry trades, one session at a time from NSE's closing files; state
    `data/forward/s1_forward.json`.
  - **Paper account restarted for the S1 rule trades** (`server/rules.py`, epoch "2026-10-14 S1 rules"; the 30 Sep
    system-test trades are archived inside the ledger): each "buy next session" signal bought twice, 1 lot each, at
    the open and at the close (ATP + 1 tick); exits at 15:20 on the last price: 50 % stop, 5 sessions without a new
    closing high, T-1; sold at the best bid. One scoreboard per arm on the results page.
- **2026-10-14**
  - **S1 v8 closed, and the live rules fail on recent data** (holdout used by the user's choice; NSE F&O files for
    2025-02 → 2026-10 cached, ban lists back-filled): calls on any result in a strong sector −27.6 % a trade
    (t −3.4); live rules arm A −3.3 % (t −0.25), arm B −14.5 % (t −1.0); the stock's own 20-session move ≈ 0.
  - **Arm A studies (hindsight)**: `scanner.peak_study` + `scanner.peak_study_sheet`, workbook
    `S1_armA_peak_study.xlsx`, two reports in `data/results/`. No exit or result-quality rule beats the live rule in
    both samples; the losses are entries whose stock does not move.
  - **Quiet results days skipped** (user's decision): a signal whose results-day range is under 3 % of the previous
    close is not bought (forward test and rule trades). The expiry and day-1 rules from the loss study were not
    adopted.
  - **Rule trades' open entry** now walks the day-0 liquid strikes on live prices 09:15–15:20 (retry every
    2 minutes) instead of one strike fixed overnight (HCLTECH's 1330 CE cost ₹14,440 at the 14 Oct open).
  - **S1 v9 and event screens closed** (pre-registered, then run): results-day calls on strong numbers, stock screen
    0 of 32 cells, options 0 of 48 groups; block deals, ex-dividend and QIP screens: no tradable pass
    (`data/results/S1_v9_backtest_report.md`, `event_screen_*.md`). Side observation: on results day the stock moves
    against the headline numbers from the open.
  - **S1 v10 results-day fade, paper only**, pre-registered and built from that observation (the user chose "paper
    only, no backtest claim"): signals nightly and before the open (`.github/workflows/fade-morning.yml`, 07:17 IST),
    NSE F&O holidays in `data/nse_holidays.json` (20 Oct and 10 Nov), fade cards on the results page.
- **2026-10-15**: first fade trades (BHEL closed −₹192; CANBK refused); TATAELXSI arm A bought at the open and close.
- **2026-10-16**: 8 fade positions opened at 09:15; last ledger save 11:21; no 15:20 exits.

---

## S2 · price + futures OI build-up, stock options (1–5 day holds)

### Where it stands (2026-10-17)
- **Step 1 screen** (`strategies/S2_oi_buildup_screen.md`): 1 of 48 cells passed — short build-up (price ≤ −3 %,
  futures OI ≥ +10 %, volume ≥ 1.5×), 5-session short +0.62 %, t 3.2.
- **Step 2 put: closed, failed** (`strategies/S2_step2_short_buildup_put.md`, `data/results/S2_put_backtest_report.md`):
  580 puts, mean −14.2 % of premium, t −2.71, positive only in 2024; the same trades as a short stock +0.66 %. The
  ₹600–8,000 lot puts the strike 5–10 % below the stock, which a 0.66 % move does not reach.
- **S2 page** (`templates/s2.html`, `/s2` on the server, `docs/s2.html` on Pages): the last session's short
  build-ups nightly (`scanner/s2_live.py` → `data/s2/signals.json`), as information only — no S2 trades.
- **Screen B pre-registered, not run** (`strategies/S2_put_screens_B.md`, 2026-10-14): parent indicators, market
  backdrop, sector rotation, gap fill, weak results × pre-move. Gates before any run: cache the yfinance series
  (`data/parents/`, not created yet), freeze `data/financials.json`, recount events. The new modules
  (`scanner.s2_parent_screen`, `s2_market_filter`, `s2_rotation_screen`, `gap_screen`, `s2_weak_results_screen`)
  do not exist yet.

### Log
- **2026-10-14**
  - S2 started (the user stopped tuning S1; its paper trades keep running). Step 1 screen year by year 2021-2026
    (`python -m scanner.s2_screen`, all NSE F&O files 2021-2026 cached). Long build-up is consistently negative for
    a long (recorded as a lead, not promoted).
  - Step 2 pre-registered, run and closed (above). S2 page built.
  - Screen B pre-registered (14 pass-eligible cells, 11 pass tests; about 176 tests on the window so far).

---

## Shared platform

### Built and working
- EOD scan (labels, OI/PCR, strikes, events, verdict card), phone page, GitHub Pages; nightly GitHub Action.
- **Results page is the home page** (`templates/results.html`, `/` on the server; the terminal is at `/terminal`):
  paper account, Arm A, Arm B, fade; each open position is a card (entry, now, max up / dip, stop, auto-exit, P&L,
  Close); closed trades are followed after the sale until T-2.
- **Trading-terminal page** (`templates/index.html`): watchlist, candle chart (Lightweight Charts 4.2.0), option
  charts, tabs Overview / Options / News / Results / Signals, heatmap, movers, alerts, light/dark, phone layout.
  Options only: "Buy CE / Buy PE"; the server refuses futures orders.
- Server: Kotak `avg_cost` (ATP), OHLC, depth, 52-week range, circuits; intraday tick buffer and `server/candles.py`;
  with no live polls the 1m/5m/15m charts show the last session from Kotak's historical API.
- Quarterly results: `scanner/financials.py` (NSE XBRL) → `data/financials.json`, refreshed nightly for stocks that
  just reported (40 a run at most).
- Scan freshness: when eod2_data lags, the build fills missing sessions from NSE's cash-market bhavcopy
  (`scanner/cm_fallback.py`, gaps up to 60 days). The events job re-reads the last 3 days and the next ban list.
- Live server on Render: Kotak feed ~213 stocks every 30 s, live labels, paper orders with real-depth fills,
  charges, stops, kill switch.
- Paper account persistence (`server/durable.py`): committed to `paper-state` on fills, exits, stop triggers and a
  15-minute snapshot; restored on start.
- Position limits (DECISIONS.md): long-option cost ≤ 6 % of capital, max 3 open positions, daily loss halt 2 %
  (rule trades are outside the manual-order limits).
- Backtest engine (`scanner/option_engine.py`): fills, expiry rule, test/holdout split, date-clustered t.
- Guide 17: always-on Mumbai VM (Lightsail or Oracle), IST + NTP, systemd, Tailscale — **not created yet**.

### Secrets and expiries (never the values)
- `LEDGER_GITHUB_TOKEN`: fine-grained GitHub token, Contents read/write on `project-f-0` only, in Render →
  Environment. **EXPIRES 2026-10-30**: renew before then, or the paper account stops being saved
  (`persistence.error` in the summary).
- `APP_PASSWORD`: local `.env` and Render. Render runs `PUBLIC_ACCESS=true` (no login; real orders refused).
- `KOTAK_CONSUMER_KEY`: Render and local `.env` (regenerated 2026-10-13); market data only.

### Log
- **2026-10-17**: **Keep-awake workflow** (`.github/workflows/keep-awake.yml`): visits `/api/live` every 4 minutes
  08:30–15:45 IST on NSE trading days (two starts, 08:30 and 12:00, because a job may run at most 6 hours; skips
  `data/nse_holidays.json` days). Cause found: nothing visited Render during market hours since the opening-snapshot
  workflow was deleted on 2026-09-30; a cold start took 72 s on 17 Oct. First scheduled run: Mon 19 Oct 08:30.

- **2026-10-17 · carried fade trades: closed, rule retired** (S1; docs `c24e9ef` → `584a045`, code `832aad9` → `33fde93`): the eight
  fade trades opened 2026-10-16 and not sold at 15:20 (server asleep) are **excluded from the S1 v10 review**. First they were
  to be kept under a −20 % stop / 25 % trail / T-1 rule (`server/fade.py::_carry_exits`, tested). After the backtest below the
  user decided (later the same day) to **close them and keep the same-day exit strict for every fade trade from Monday
  19 Oct**: `CARRY_DATES` is empty, so the eight are sold at the first poll of 19 Oct (reason `fade_late`, 20 Oct is a holiday)
  and the carry rule never ran live. The code and its tests stay; a guard test pins `CARRY_DATES == set()`. Their result is
  reported beside the v10 review, never in it. The suite's one failure (`test_spec12_step7_model::test_infer_for_scan_adds_the_model_block`)
  fails without these changes too. Not done: a results-page badge for carried trades.
- **2026-10-17 · fade trade sheet** (`data/results/S1_v10_fade_trade_sheet.xlsx`, force-added; `data/results/` is git-ignored): the 434
  backtest trades under the same-day exit (premium, gross and net P&L, net %, the stock's open → close), the live paper fade trades
  from the last ledger save (stale marks), a summary on formulas, and the rule notes. Formulas were checked against pandas with a
  Python formula engine because LibreOffice is not installed here (Excel recalculates on open; a plain-number copy of the summary
  is on the Summary sheet for phone viewers). It was sent to the user's phone.
- **2026-10-17 · deploy check** (`e420aa1`): `/api/paper/summary` now returns `version.commit` (Render's `RENDER_GIT_COMMIT`) and
  `version.fade_carry_dates`, so a deploy can be verified from outside. Confirmed: Render runs `e420aa1`, `fade_carry_dates` is `[]`,
  10 positions open, no persistence error. The Render connector exists in the registry (`mcp.render.com`) but is not connected here.
  LibreOffice install (`winget install TheDocumentFoundation.LibreOffice`) was started and then **abandoned at the user's request**:
  winget was stopped; one elevated `msiexec` could not be stopped from here (access denied) and `soffice.exe` was not present. The
  fade sheet stays verified against pandas (formula engine), not recalculated in LibreOffice.
- **2026-10-17 · sizing question, decided: no change.** The user asked whether trades could be sized by money (as many lots as fit in
  ₹600-8,000, e.g. 7 lots of a ₹1,000 lot instead of 1 lot) in all strategies, then chose to **keep everything as it is**: one lot, ₹600-8,000,
  for the S1 rule trades, the v10 fade, S2 and every backtest. Nothing was changed and the reviews are not restarted.
- **2026-10-17 · fade trade sheet v2: max peak and max dip of the day** (`data/results/S1_v10_fade_trade_sheet.xlsx`, force-added):
  each of the 434 same-day-exit backtest trades now carries the option's day open / high / low / close (from the cached bhavcopy
  price files), MAX PEAK (high vs entry) and MAX DIP (low vs entry) in ₹ per lot and %, the summary adds the average peak / dip and
  the share of trades whose peak reached +30 % / +50 % and whose dip reached −20 %; the live sheet shows the ledger's peak / trough
  since entry. Result: average max peak +83.5 %, average max dip −38.0 %; peak ≥ +30 % in 62 % of trades, ≥ +50 % in 49 %, dip ≤ −20 %
  in 71 %. Hindsight numbers (whole-day high / low, order within the day unknown), not exits. 38 trades have a peak slightly below
  the entry (entry is the open + 1 tick). Verified against pandas with a Python formula engine; LibreOffice is NOT installed (the
  install was abandoned), so there was no LibreOffice recalculation.
- **2026-10-18 · S2 screen B run** (the user's request, with order-book and QIP added; addendum `bf898a9` before any
  return; gates: yfinance 1.7.0 cache pinned in `data/parents/`, financials frozen, F&O 2021 files, corp actions and QIP
  list fetched; recount dropped the order-book cells (50 / 36 events < 100) before returns; an XBRL-date bug found and
  fixed at the recount). Results `data/results/S2_screen_B.md` / `.xlsx` (sent to the phone), 30 events rebuilt from raw
  prices with no mismatch: §1 / §2 not run (hourly check failed: Brent 92.8 %, copper 82.1 % of days within 0.5 %);
  rotation, gap fill, weak results 0 of 8 pass; weak results rose afterwards (already-fallen ones +1.3 % in 5 days,
  descriptive); order wins and QIP showed no fall. DECISIONS updated. Core idea tracker updated.
  Then the user chose "fix check": a date-alignment check written down first (`866d56e`) also failed (Brent 0.60,
  copper 0.53, INFY 0.998); Yahoo's hourly and daily Brent differ by 4-7 % on the same day (different contracts), so
  the free futures data cannot be verified and §1 / §2 stay not run (not changed a second time).
- **2026-10-18 · results site refresh: Arm F workspace** (the user asked; code `e8a6dd5`, `2112408`). `templates/results.html`
  rebuilt as strategy-aware workspaces on one design system: tabs Paper / Arm A / Arm B / **Arm F**, each a config of
  panels rendered by one panel component (same header / loading / empty states), design tokens for arm colours and
  radii (also in `templates/s2.html`). Arm F shows: scoreboard + booked-net line, the next fade list and skipped filings
  (`meta.fade`, new read-only `GET /api/fade`, also embedded in the GitHub Pages copy), the NP YoY > 25 % shadow split
  with progress to 40 left-out puts, open / closed / refused fade trades, earlier lists, and the backtest headlines.
  New everywhere: a 'why' drawer on any trade or signal (numbers, strong / weak, shadow, strike distance, stock
  entry → exit), search (Ctrl+K / 🔍), shareable links (`#armf/POLYCAB`), small booked-net lines per arm. No trading
  rule changed. Checked at phone and desktop width with live data, no console errors.
- **2026-10-18 · NP YoY > 25 % shadow track on live paper** (the user's choice; pre-registered `c01d331`, code
  `23a3d88`). `server/fade.py` tags each fade entry with `np_yoy` / `np_qoq` / `rev_yoy` and `shadow_np25`
  (calls always in; puts only above +25 %); older trades are read from their `why` note. `/api/paper/summary`
  now has `fade_split`: v10 all / shadow / left-out puts / unknown (closed, wins, net ₹, mean net %, open,
  unrealised). v10 still takes every trade. Today's ledger: 9 fade trades, 1 left-out put (INDIANB). Judged after
  ≥ 40 left-out puts have closed. Core idea tracker updated.
- **2026-10-18 · strike distance study done** (the user chose 'a'; pre-registered `afb5a76`, code `6a8bdd6`,
  results `bb930c2`: `data/results/S1_v10_strike_distance.md` / `.xlsx`, sent to the phone). Same signals in both
  windows; baseline reproduces the backtest exactly; 60 sampled trades rebuilt from the price files, no mismatch. No
  variant better: caps 3 / 5 % drop winners, one step closer −14 to −17 points, at the money mixed by entry (worse at
  the open, better at VWAP but still −6 %). v10's strike walk stays; no rule changed. Core idea tracker updated.
- **2026-10-18 · fade diagnostics 2022-26 done** (pre-registered `a5b66f0`, addendum before any table `1521b04`, code `768ea67`; `data/results/S1_v10_fade_diagnostics.md` / `.xlsx` with the answers sheet, sent to
  the phone). 864 fade trades + 2,489 results filings; NIFTY day OHLC from NSE index files (cached, git-ignored).
  Every headline number re-checked from the raw files by separate code (matched). Answers: Q1 partly (1 in 3 losers
  never up; the stock moved with the numbers); Q2 pre-fall no, market yes but only after the fact; Q3 NP YoY yes as a
  candidate (puts 10-25 % lose), QoQ no, revenue no / unclear; Q4 run done → opposite no; other measures mostly no.
  123 bucket tests, ~3.5 expected by chance, 10 passed (9 same-day market / sector). No rule changed; S1 v11 (puts
  only above NP YoY 25 %) waits for the user's go-ahead. Core idea tracker updated.
  **Adversarial check (ultracode workflow, 3 refuters + critic):** all 9 claims survive; corrections folded in —
  the NP YoY lead fails with the VWAP entry in 2025-26 and is chance level (watch item, no v11); "already fell →
  better" is outlier-driven (no difference); POLYCAB / SONACOMS had faded ~6 % before entry; far strikes lose even
  when the stock fades. Code: EPS bands now as in the spec, day range per loser class, blanked features listed.
- **2026-10-18 · the same tests on 2022-24** (pre-registered `ad913d3`, code `02ded63`): 2022 results back-filled from NSE
  into the temporary event store (Jul-Nov 2022 thin: ~20 filings a month), F&O files 2021-12 → 2024-12 cached, day-0 minute
  data for 429 of 436 trades through `/api/history`. Backtest (`S1_v10_backtest_report_2022_24.md`): same-day +3.6 % (t 0.9),
  VWAP entry −14.2 %, stock fade +0.37 % (t 2.4). Stop-loss study (`S1_v10_stoploss_study_2022_24.md` / `.xlsx`, sent to the
  phone): stops neutral (−20 %: +3.3 % vs +3.6 %), targets worse, dips and peaks in the first 15 minutes — the 2025-26 exit
  findings repeat. No rule changed. Core idea tracker updated.
- **2026-10-18 · stop-loss study 2025-26 done** (pre-registered `863c4f6`, proxy-B addendum `b434787`, results in
  `data/results/S1_v10_stoploss_study.md` / `.xlsx`, sent to the phone). Minute data: day-0 1-minute stock candles for all 434
  trades (424 usable) through the new server endpoint `/api/history` (Kotak key stays on Render; refused in market hours).
  **Exact on real prices:** a −20 % stop fires on 71 % of trades that closed at −20.8 % anyway (+6.2 % vs +5.6 % no stop);
  wider stops slightly worse; targets +30 / +50 % worse (they cut winners), +100 % about the same. **Timing:** 53 % of dips and
  42 % of peaks in the first 15 minutes; dip first in 56 %. **Proxies unreliable for levels** (same-day +26-28 % vs +5.6 % real:
  they miss the post-results fall in option value), so trail / stop-from-09:45 are not judged. No rule changed. Next idea if
  wanted: record real minute paths of live trades to judge path rules on real option prices.
- **2026-10-17 · fade timeline, 16 Oct (SL study, with the user)** (`data/results/S1_v10_fade_timeline_2026-10-16.xlsx`,
  force-added): 1-minute option candles for the 8 fade trades from Kotak history via the live server's `/api/intraday`
  (it serves the last session only, for the chain's expiry). All 8 traded above entry at some point; 4 of 8 reached +30 %. Four
  peaked in the first 8 minutes (INDIANB, POLYCAB, TECHM, LTF) and then fell 22-77 % by 15:20; 6 of 8 touched −20 % by 10:03.
  Exits on these paths (mean % of entry, before charges): same-day 15:20 −2.4; stop −20 % +4.9; target +30 % −5.6; stop −20 % +
  target +30 % −1.2; trail 25 % +3.1 — one day, 8 trades, ANGELONE (+179 %) dominates: not evidence, and no rule changed. The
  434 backtest trades have no intraday times (daily high/low only), so a stop study needs minute paths of live trades; the
  user studies the sheet on their side too.
- **2026-10-17 · S1 rule trades: expiry rule changed to ≥ 2 sessions** (DECISIONS `1f6e8a6`; code + data next commit):
  the current monthly expiry is kept while at least 2 sessions remain after day 0 (NSE holidays counted), as the fade does
  (was 10, S1 v7). `python -m scanner.forward_s1 --repick 2026-10-16` moved Monday's queue to the 27 Oct expiry: arm A IRFC
  (no strike ≥ ₹2 at the night pick; the live walk retries), TECHM (1840 CE, ~₹6,350 a lot), WIPRO (187.5 CE, ~₹6,330); arm B
  TECHM, WIPRO. `data/scan.json` meta.forward patched so the server reads it at 08:40 / 09:05 on 19 Oct. Open trades keep their
  expiry (TATAELXSI stays on 23 Nov). The rule trades' paper record is split at this date. Check on Monday that the buys use
  the 27 Oct contracts.
- **2026-10-17 · keep-awake hardened** (`f9c1e3c`): three overlapping starts (08:17, 11:47, 14:17 IST, odd minutes, no longer
  serialised), each to 15:45 IST or 5 h 45 min; the run **fails** (GitHub e-mails the owner) after 3 missed visits in a row; a
  `test_minutes` input for manual runs. Test run 39053665149: 3 of 3 visits answered. A real trading day (Mon 19 Oct) is the first proof.
- **2026-10-17 · fade sheet fixed for phones**: the earlier file had formulas without stored results (openpyxl cannot store them
  and LibreOffice is not installed), so phone viewers showed blank columns. Rebuilt with XlsxWriter, which stores each formula's
  result: 0 empty cells in the 434-row trade sheet when read without calculating.
- **2026-10-17 · why TATAELXSI bought the Nov call, not the Oct one**: the S1 rule trades use S1 v7's expiry rule without near-expiry
  trades: the current monthly only if ≥ 10 sessions remain after day 0. Day 0 was 14 Oct and the 27 Oct expiry had 8 sessions left
  (20 Oct holiday), so the rule took 23 Nov. In hindsight the Oct 4000 CE did better in %: close 10.15 on 15 Oct → 25.10 on 16 Oct
  (+147 %; ₹1,269 a lot), the Nov 4000 CE 57.85 → 93.80 (+62 %; ₹7,231 a lot, so more rupees per lot). One trade; v7's backtest found
  near-expiry calls lost the most (arm A −37 %). No rule change.
- **2026-10-17 · TATAELXSI twice on 15 Oct is by design, but not a clean comparison**: each S1 buy signal is bought twice (open
  walk from 09:15, close walk at 15:20) to compare entry times. On 15 Oct the server was asleep until about 15:17 (first
  `paper-state` write that day was 15:16:58), so the "open" entry filled at 15:17, three minutes before the close entry:
  that pair is not a valid open-versus-close comparison.
- **2026-10-17 · S1 v10 descriptive backtest 2025-26** (pre-registered `d0a4339`, code `1997818`, result `b87037d`;
  `python -m scanner.backtest_s1_v10`, report `data/results/S1_v10_backtest_report.md`, force-added because
  `data/results/` is git-ignored; the trade list stays local). 1,259 results filings → 499 signals → 433 trades (322 puts,
  111 calls), entry day-0 open + 1 tick. **Same-day exit: +5.6 % of premium, median −17 %, hit 40 %, t 1.33, +₹1.24 lakh.
  Carried-trade rule: −10.8 %, median −36.5 %, hit 24 %, t −2.60, −₹2.86 lakh** (the −20 % stop closed 68 % of trades on
  their first close; holding the survivors past day 0 lost money). With a VWAP + 1 tick entry both are negative (−14.9 %,
  −24.9 %), so the result hinges on the entry price and the live fill is later than the open. The stock's day-0 open →
  close moved against the headline by +0.64 % (t 4.2). Descriptive only; not out of sample (2025-26 is the S1 v8
  holdout and the window where the fade was seen). Nothing changed in the live rules. Data fetched for it (local, not in
  git): F&O bhavcopies 2024-12 → 2026-09 in `data/cache`, eod2 in `data/eod2`, the event store from the `state-seed`
  release (used via `EVENTS_DB`, the local `data/events.sqlite` untouched). The suite's one failing test is unchanged.

### 2026-10-19: fade list shows why a signal has not filled
- UJJIVANSFB PE (19 Oct) was not bought because the rule blocks it. At spot ~63 the nearest put asks ~Rs 1.40, under the
  Rs 2 floor, so `walk` stops there (walking further out of the money only gets cheaper). The trader retries every 2
  min and refuses it at 15:20. Before this change the reason lived only in memory.
- `server/fade.py` now keeps today's reason in `rules.fade_wait` (served by `/api/paper/rules`). The walk's
  premium/band reasons name the strike and price. The fade list on the results page has a "Today" column that shows
  bought / refused (reason) / waiting (reason, time checked).
- Pushed with `[skip render]` during market hours. The change goes live on the next deploy.

### 2026-10-19: S1 v10 premium-floor sweep 2025-26 (descriptive, user's request)
- Pre-registered in `strategies/S1_v10_backtest_2025_26.md` (addendum 2026-10-19). `backtest_s1_v10 --min-premium`
  at Rs 2 / 1 / 0.50 / 0.25 / 0.05. Table: `data/results/S1_v10_floor_sweep.md` (`python -m scanner.fade_floor_sweep`).
  The Rs 2 run reproduces the original report exactly.
- Same-day exit (E1). A lower floor adds 50-59 trades with a fill under Rs 2: hit 31-33 %, median -28 to -30 %. Their
  mean looks good (+40 to +52 %), but that comes from one trade: KALYANKJIL 560 PE on 2025-08-08, bought at 1.25 and
  sold at 43.10 (+3,267 %, +Rs 48k). **Without it, the added trades average -13 to -16 % (t about -1.8 to -2.2) and
  lose Rs 45-58k.** E2 is worse.
- No rule change: the live trader stays at Rs 2 (the user decides; DECISIONS.md if it changes).

### 2026-10-19: Arm A / B show why a stock is not bought yet (user's request)
- IRFC (arm A, 19 Oct) was not bought by mid-morning, and nobody could see why. The open-window walk's reason lived only
  in memory. `server/rules.py` now keeps it in `rules.open_wait` (served by `/api/paper/rules`), the same way
  `fade_wait` works. It is cleared on a buy and at the 15:20 refusal. The walk reasons name the strike and price.
- Results page:
  - Paper tab: the "Not bought today" box lists "Still trying" stocks, with the reason and the time checked.
  - Arm A / B: the "Buy next session" table has a "Paper today" column: open entry bought (strike, price), refused or
    waiting, plus the 15:20 entry. It shows only once the paper's first try of the day is on record, so it stays
    hidden on weekends, holidays and stale lists.
  - The page redraws every tab on each paper poll and keeps open sections and the tables' sideways scroll.
- A 3-agent review found 6 low-severity issues; all are fixed:
  - the rules edits and the `/api/paper/rules` copy now run under the ledger lock (`fade_wait` too);
  - the "bought" mark is saved at once, so a restart cannot buy the stock twice (pre-existing gap);
  - the 15:20 refusal uses the saved reason after a restart;
  - a leftover "waiting" row reads "not bought" after 15:20;
  - the column hides when the server is not buying;
  - the sideways scroll is kept.
- No rule change: the walk, the Rs 600-8,000 band, the Rs 2 floor and the 2-minute retry are as before. Tests: the full
  suite passes (the known `test_spec12_step7_model` deselected). Pushed with `[skip render]`; live from the next deploy.

### 2026-10-19: lot-size range check and one-call pricing (the user's idea)
- One lot must cost Rs 600-8,000 and the premium must be at least Rs 2, so a share's premium must lie in
  [max(2, 600 / lot), 8,000 / lot]. Examples: HCLTECH (lot 400) Rs 2-20; WIPRO (3,000) Rs 2-2.67. When the range is
  empty (lot > 4,000), no strike can ever fit. That is 24 of 213 option stocks in the 16 Oct bhavcopy, e.g. IRFC
  (5,425 → at most Rs 1.47), UJJIVANSFB, CANBK, PNB, SAIL, NHPC, IDEA.
- `server/rules.py` `never_fits()`: the open and 15:20 entries (Arm A / B) and the fade entry (`server/fade.py`) now
  refuse such a stock at the first try, with the reason ("never fits: 1 lot is 5,425 shares ..."). Before, they retried
  every 2 minutes all day and refused at 15:20.
- One-call pricing: each try prices every strike its walk may visit (up to 15) in one Kotak `quotes()` call
  (`KotakProvider.quote_many`, `QuoteSource.get_many`). Before, it made one call per strike.
- No rule change: the same strike is picked, and a never-fit stock was never bought before either. The 2-minute retry
  stays (user's choice). Full suite passes. Pushed with `[skip render]`; live from the next deploy.

### 2026-10-19: S1 v10 profit-target exit on day 0 (descriptive, user's request)
- Pre-registered (addendum 2026-10-19 (2)). `python -m scanner.fade_target_exit` → `data/results/S1_v10_target_exit.md`
  / `.xlsx`. A sell at entry × (1 + target) if day 0's high ≥ target + 1 tick, else 15:20. The 15:20 baseline reproduces
  the backtest on all 493 trades.
- Rs 2 floor, 434 trades. 15:20: +5.6 % mean, +Rs 1.26 lakh. +25 %: -2.0 %, -Rs 70k. **+50 %: +1.8 %, +Rs 22k.**
  **+100 %: +6.9 %, +Rs 1.37 lakh (t 2.2).** +200 %: +8.5 %, +Rs 1.40 lakh. Small targets win more often (68 % / 55 %)
  but cap the few big winners that carry the fade. +100 % / +200 % are close to 15:20 and lose in 2025 H1. Optimistic:
  daily data has no timing, and the live buy is later than the open.
- Rs 1 floor: the same pattern, about Rs 20-35k lower than the Rs 2 floor at every target. No rule change.

### 2026-10-19: +100 % target as a shadow exit on live fade trades
- Pre-registered: `strategies/S1_v10_t100_shadow_track.md`. Each new fade position gets `rule.shadow_t100` with a target
  of 2 × entry. `server/fade.py` marks it hit the first time a poll before 15:20 on the entry day sees the best bid at or
  above it. The real exit stays 15:20.
- `/api/paper/summary` → `fade_t100`: real vs shadow closed, wins, mean net %, booked net, targets hit. A new panel on
  the Arm F tab shows it. Judged after 30 tagged trades have closed (t ≥ 2 and the user's agreement to change the rule).
- Goes live with the 15:35 deploy today, so the first tagged trades are the next fade session's.
- Deployed 2026-10-19 at ~15:56 IST with the fade-list "Today" column (60e8551) and this shadow tag (35175c0). Render
  skipped the empty 15:35 commit (383bdd5) and built e2b067a. Today: FEDERALBNK 315 PE sold at 15:20 for Rs 0.25 (bought
  at Rs 2.60, net Rs -5,926). UJJIVANSFB was refused: "premium below Rs 2".

### 2026-10-19: Upstox built as a live source, with a shadow check against Kotak (user's request)
- `server/upstox.py` can now do everything the paper trader needs from Kotak:
  - full market quotes (500 contracts a call) with 5-level depth, ATP, OI, circuits and previous close, in Kotak's
    shape;
  - `quote_one` / `quote_many` for the fill engine and the entry walks;
  - `futures()` for every live contract;
  - `history()` from the v3 candles (intraday for today);
  - options asked by the feed are priced from full quotes, with the chain only as a fallback.
- Its limiter follows the documented 50/s, 500/min, 2,000/30 min, kept lower (40 / 400 / 1,500) so the GitHub jobs
  on the same token keep ~500.
- The instrument file (40 MB of JSON) is now streamed row by row: peak 27 MB instead of 138 MB, the same result.
  Checked on the real file: IRFC lot 5,425, HCLTECH 400.
- **Shadow check, nothing switched:** `server/provider_compare.py` runs while Kotak is live and the Upstox token is
  set.
  - Every 5 minutes of a session (09:20-15:25) it prices the same contracts on both providers: open positions, plus 10
    rotating stocks' near future and near-money call and put.
  - It records last-price gaps, same best bid / ask, volume ratio (the unit check), OI and quote-time lag in
    `data/provider_compare/<date>.json`, mirrored to paper-state, and serves them at `GET /api/data/compare`.
- Tests: `tests/test_upstox.py`; the full suite passes. Pushed with `[skip render]`; live with the 15:35 deploy, so the
  first rounds run on 20 Oct.
- The switch itself (`DATA_PROVIDER=upstox` on Render) comes after a few days of clean rounds, done after market and
  logged in DECISIONS.md. The live stream (WebSocket) is the next step after that.

### 2026-10-19: sub-Rs 2 entries, backtest + live shadow entry
- Pre-registered: `strategies/S1_v10_subfloor_entry.md`. `python -m scanner.fade_subfloor` →
  `data/results/S1_v10_subfloor_entry.md` (+ `S1_v10_subfloor_trades.csv`). The new run: `backtest_s1_v10 --start
  2022-01-01 --end 2024-12-31 --min-premium 0.05 --tag _2022_24_floor0p05`.
- **Fails all three pass conditions.** Tick model: entry open + Rs 0.10, exit close - Rs 0.10, real charges. The 140
  sub-Rs 2 trades lose Rs 52,517 (2022-24: -23k on 81 trades; 2025-26: -29k on 59), win 34 %, t 0.58, and lose
  Rs 1.01 lakh without KALYANKJIL. With 1 tick each side they make +Rs 29k (t 0.95). Under Rs 1 they lose in every
  split. For comparison the >= Rs 2 set under the same tick model makes +Rs 67k (2022-24) and +Rs 1.88 lakh (2025-26).
- Live shadow entry (`server/fade.py`): when a signal is refused only by the Rs 2 floor ("premium below Rs 2" or "never
  fits"), the same walk runs with the floor at one tick. A strike it finds becomes a shadow entry at its ask, kept in
  `rules.fade_shadow_entries`, tracked each poll and netted at the 15:20 bid. `/api/paper/summary` → `fade_subfloor`, and
  the Arm F panel "Shadow entries: sub-₹2 refusals". Judged at 30 closed. The real exit and the +100 % shadow exit
  are untouched. 7 new tests in `tests/test_fade.py`.

### 2026-10-19: nightly 19:30 job saves more data
- From 2026-10-19 the 19:30 GitHub job also saves: each S1 paper trade's 1-minute stock and option candles (the last 7
  days each night); index spot / VIX 1-minute and NSE daily OHLC top-ups; and, on Fridays, a weekly Upstox
  expired-contract top-up.
- The 870 S1 backtest day-0 stock 1-minute files (`data/cache/intraday/*.json`, git-ignored on main) are now on the
  `index-data` branch under `data/index/s1_backtest_intraday/` (`ea6f543`).
- The code was pushed during market hours with `[skip render]`; Render confirmed not redeployed.

### 2026-10-19: Rs 0.50-1 band, +20 % target with a trailing stop on 1-minute data (fails)
- Pre-registered: `strategies/S1_v10_band050_trail.md`. The sample is every 2025-26 fade signal's strike nearest the
  money priced Rs 0.50-1, with >= 50 contracts and a lot of Rs 600-8,000: 147 contracts.
- Minute candles: Upstox expired-instruments covers stock options from the Oct 2024 expiries
  (`index_data/probe_stock_expired.py`). They are fetched on GitHub by the manual `stock-options-probe` workflow
  (`script=fetch_band_minutes`), an artifact that is not committed. 142 of 147 fetched. The minute open and high match
  the bhavcopy on 99 % of contracts.
- `python -m scanner.fade_band050 run` → `data/results/S1_v10_band050_trail.md`. 124 trades simulated (18 had no trade
  by 09:20). Chosen on 2025: R10 (10 % trail), the "best" at -Rs 37k. **2026 test: R10 -Rs 36,802 on 58 trades (mean
  -24.8 %, win 12 %), so it fails.** The 15:20 baseline is worse (-Rs 58k). Every variant loses in both years; stops
  close 65-88 % of trades. Crossing the spread costs about Rs 0.25 on a Rs 0.89 average entry. Per the
  pre-registration, the Rs 1-2 step is not run on this rule.

### 2026-10-19: Rs 0.50-1 band, +100 % variants (fails)
- Addendum 2 of `strategies/S1_v10_band050_trail.md`: A = +100 % target with a 10/20/30 % trailing stop before it;
  B = no stop until +100 %, then a 10/20/30 % trail from the peak. `python -m scanner.fade_band050 run100` →
  `data/results/S1_v10_band050_t100.md`.
- Chosen on 2025: B30 (+Rs 1,293 on 66 trades, the only non-negative variant; 20 % of trades reached +100 %).
  **2026 test: B30 -Rs 56,321 on 58 trades (win 12 %), so it fails.** Only 5 % reached +100 % in 2026. Every A variant
  loses in both years; their stops close 83-100 % of trades. The +20 % test reproduces exactly after the refactor.

### 2026-10-19: audit of the "everything fails" sub-Rs 2 results + "never fits" subset
- **Audit (user: "there is a data or entry problem, check it twice").** The minute data is sound: entry bars all have
  trades, no-trade minutes repeat the last price, and the open and high match the bhavcopy on 99 %. Two real issues:
  - **The tick for cheap stock options is Rs 0.01 since about 2025-11-07.** Sub-Rs 2 prices are all on the Rs 0.05
    grid up to 2025-10-30 and 19-31 % are off it after. The ±2 ticks of Rs 0.05 cost overstates the spread from then
    on.
  - **The Rs 0.50-1 minute trades roughly break even before costs** (-Rs 11k on 124 trades, -0.6 % a trade). The
    assumed Rs 0.10 each side alone makes it about -Rs 81k. The opening-minute spike costs about Rs 3k more than the
    open. Buying later (09:30 / 10:00 / 11:00) is worse.
- **"Never fits" subset** (addendum 2 of `strategies/S1_v10_subfloor_entry.md`; user: trade sub-Rs 2 only when no
  Rs 2+ option fits Rs 600-8,000). `python -m scanner.fade_subfloor_neverfits` → `data/results/S1_v10_subfloor_neverfits.md`.
  Existing backtest costs:
  - Primary (2 × lot > 8,000): 105 trades, 2022-24 +Rs 14k, 2025-26 -Rs 62k, together -Rs 48k (t -0.7), so it **fails**.
  - Secondary (the walk passed a dear Rs 2+ strike): 112 trades, +Rs 32k (t 0.98) but -Rs 16k without KALYANKJIL, so
    it **fails**.

### 2026-10-19: Rs 1-2 band minute test with real ticks (fails)
- Pre-registered: `strategies/S1_v10_band12_trail.md`. The user chose to run it although the Rs 0.50-1 rule failed.
  Costs a side: Rs 0.10 before the tick change on **2025-11-03**, Rs 0.04 from it. The tick change is confirmed in the
  option files: all prices on the Rs 0.05 grid to 31 Oct, about 20 % off it from 3 Nov.
- 212 contracts (107 in 2025, 105 in 2026); 205 got minute candles; 184 simulated. `python -m scanner.fade_band050
  run12` → `data/results/S1_v10_band12_trail.md`.
- Chosen on 2025: B30 (hold until +100 %, then a 30 % trail), +Rs 47,775 on 95 trades. The 15:20 baseline also made
  money in 2025 (+Rs 36,757). **2026 test: B30 -Rs 30,511 on 89 trades (t -1.40), so it fails.** Every exit loses in
  2026, under every cost model, including the optimistic Rs 0.02 a side (best -Rs 2.5k). Same pattern as Rs 0.50-1:
  positive in 2025, negative in 2026.

### 2026-10-19: cheap-option bands, 2022-24 before vs after (daily data)
- Addendum 2 of `strategies/S1_v10_band12_trail.md`. There is no minute data before Oct 2024, so this uses daily
  option prices; B30 (hold until +100 %, then a 30 % trail) is a range. `python -m scanner.fade_band_daily` →
  `data/results/S1_v10_band_daily_2022_24.md`. Check on 2025: the real minute result lands near the optimistic end
  (Rs 1-2: real +47.8k in a range of -63.8k..+87.7k; Rs 0.50-1: real +1.3k, optimistic +0.9k).
- **Rs 1-2, 221 trades:** before (15:20) -Rs 41,050; after B30 between -Rs 1,47,772 and +Rs 5,242 (likely near the
  top). By year (optimistic): 2022 -17k, 2023 +12k, 2024 +10k. With v10's Rs 2+ trades (436, +Rs 24,190): before
  -Rs 16,859, after up to +Rs 29,432.
- **Rs 0.50-1, 151 trades:** before -Rs 83,822; after between -Rs 1,24,657 and -Rs 59,968. It loses in every year
  either way.
- In short: B30 turns Rs 1-2 from a clear loss into about break-even in 2022-24 (+47.8k in 2025 on minute data,
  -30.5k in 2026). Rs 0.50-1 loses in every window. No rule change.

### 2026-10-19: Oct-Nov 2024 minute candles added (both cheap-option bands)
- The Oct-Nov 2024 results season is the earliest Upstox covers. Contract lists: `S1_v10_band12q4_contracts.csv` (28)
  and `S1_v10_band050q4_contracts.csv` (18). Fetched on GitHub (`fetch_band_minutes 12q4 / 050q4`): 24 + 16 had candles.
- `python -m scanner.fade_band050 all` → `data/results/S1_v10_band_minutes_all.md`: every minute window, both bands,
  all ten exits, real-tick costs.
- **Rs 1-2, B30, Oct-Nov 2024 / 2025 / 2026: -Rs 986 / +Rs 47,775 / -Rs 30,511, total +Rs 16,278 on 206 trades (t
  -0.61).** The 15:20 exit: -1.4k / +36.8k / -40.3k = -Rs 4,928. Rs 0.50-1 loses with every exit (best B30 -Rs 34k).
  The verdicts stand.

### 2026-10-20: -20 % stop as a shadow exit on live fade trades
- Pre-registered: `strategies/S1_v10_s20_shadow_track.md`. The user asked for it after FEDERALBNK lost 91 % on
  2026-10-19 under the no-stop 15:20 exit. Each new fade position gets `rule.shadow_s20` (stop 0.80 × entry). On the
  entry day before 15:20, the first poll whose best bid is at or below the stop fires it, **filled at that bid**, not at
  the level. The real exit stays 15:20.
- `/api/paper/summary` → `fade_s20` (real vs shadow, stops fired, how many would have done better at 15:20); a new Arm F
  panel. The bid is read once a poll for both shadow exits (+100 %, -20 %). Judged at 30 tagged trades. 2 new tests.
- Why the rule itself was not changed earlier: on real day prices the -20 % stop was "no real gain" in both windows
  (+6.2 % vs +5.6 % in 2025-26, +3.3 % vs +3.6 % in 2022-24), with fills at the level, which is optimistic.

### 2026-10-20: the -20 % stop on 1-minute prices (user: "how much it peaks after the stop")
- The v10 Rs 2+ trades from Oct 2024 to Sep 2026 (486; 468 had minute candles; fetched on GitHub, `fetch_band_minutes
  v10`). `python -m scanner.fade_s20_minutes` → `data/results/S1_v10_s20_minutes.md`.
- The stop (0.80 × entry) fires on 338 of 468 (72 %), 140 of them in the 09:15 minute. After it fires: median peak
  +3.1 % above entry; 56 % get back to entry, 37 % reach +20 %, 22 % +50 %, 10 % +100 %. But only 23 % close above
  entry (median 15:19 close -31 %).
- **Money with a real fill** (min(stop, the minute's open) - 1 tick): stop +Rs 2,16,629 (t 2.37) vs 15:20 +Rs 1,70,405
  (t 1.71). With the stop off in the 09:15 minute (closer to the live entry): **+Rs 2,50,916 (t 2.47), better in each
  window** (Oct-Nov 2024 +31k vs +29k; 2025 +93k vs +62k; 2026 +127k vs +80k). This disagrees with the daily study's
  "no real gain"; it is descriptive and not pre-registered. The live shadow stop (`shadow_s20`) is the fresh test; no
  rule change.

### 2026-10-20: S1 v11 pre-registered (v10 + -20 % stop), not live
- `strategies/S1_v11_fade_stop20.md` (user: "Write it"): from 09:16 on the entry day, sell at the best bid once it is
  ≤ 0.80 × entry; else 15:20. Everything else is v10. Recorded in DECISIONS.md.
- The live trader stays on v10. v11 is judged only on fresh live trades through `rule.shadow_s20`, now active from
  09:16 (`server/fade.py` `S20_FROM`; 1 new test). At 30 closed tagged trades: mean (v11 - v10) > 0 with t ≥ 2,
  v11 total > v10 total and > 0, not carried by one day, and the user agrees, then switch; else v10 stays.

### 2026-10-20: index jobs moved to GitHub (user: "if moving to GitHub doesn't degrade anything then move")
- **Job queue:** `data/index/job_queue.json` on main (`index_data/job_queue.py`). The hourly
  `.github/workflows/index-scheduler.yml` dispatches the next job to `index-jobs.yml` only when no index-data run is
  queued or running. Two waiting runs in that concurrency group would cancel one, which this avoids.
  - On weekdays from 19:15 IST it also waits until that day's recorder has started; the recorder's cron ran 6.7 h late
    on 19 Oct.
  - An `upstox_expired` run that stops on its time budget puts itself back at the front of the queue, so a backfill
    continues by itself until it is complete.
- **Kotak expired-token probes:** `.github/workflows/kotak-probes.yml`, 16:00 IST on weekdays, with its own
  concurrency group. It probes only on a due date without a result (20 Oct, 27 Oct, 19 Nov), so a late or skipped
  cron is caught up the next day. `index_data/probe_report.py` rewrites the report's table from the results.
- The PC scripts and the three Claude app probe tasks are retired: no PC or app is needed. Seeded queue: the rest of
  SENSEX after part 3.
- Nothing is degraded:
  - the repo is public, so Actions minutes are free;
  - the same jobs and limits run, with only up to an hour's wait between them (the scheduler's period);
  - the probe report row is now written by a script, not by Claude.

### 2026-10-20: entry retry every 30 s (user: "30s")
- `server/rules.py` and `server/fade.py`: `RETRY_SECONDS` 120 → 30, i.e. every live poll, with 5 s of slack for a
  poll that lands early. It applies to the open entry of arms A / B and the fade (arm F). The results page text is
  updated, and there are 2 tests (rule and fade retry at the next poll).
- Decision and v10 addendum: DECISIONS.md (c3ec414). The v10 review also splits trades before and after
  2026-10-21.
- Deployed on 2026-10-20 (an NSE holiday, so no session was disturbed); live from 21 Oct's open.

### 2026-10-20: daily option prices stored per month; history cleaned later (user: "monthly + clean later")
- Measured on the data branch: the current data is 1.76 GB (7,436 files). Each trading night rewrites 15 files,
  about 19 MB of old copies kept by git: ~17 MB of it is the 2026 daily option-price files, plus spot / VIX for the
  month and the status lists. That is ~400 MB a month, ~5 GB a year.
- `index_data/bhavcopy_ohlc.py` now writes `options_daily/<underlying>/<YYYY-MM>.parquet`, so a night rewrites
  ~1.5 MB. `--split-yearly` splits the old yearly files, merging into any monthly file already written; it is safe to
  re-run. Queued on GitHub after SENSEX. Readers list files by glob and need no change. Test:
  `tests/test_bhavcopy_monthly.py`.
- **Clean the history later,** with the user's OK at the time: squash `index-data` to one commit when the repo
  passes ~3 GB, or every few months. It removes only old copies of rewritten files.

### 2026-10-20: S1 v11 is the live fade exit from 2026-10-21; v10 becomes the shadow; Arm F restarts at day 0
- The user's decision ("make this strategy as main, and the old 15:20 exit as shadow"; "make the previous result a side
  record, start the new rule as day 0"), taken before v11's 30-trade test. Recorded in DECISIONS.md and
  `strategies/S1_v11_fade_stop20.md`.
- `server/fade.py`: from 09:16 on the entry day, a poll whose best bid is at or below 0.80 × entry sells at that bid
  (reason `fade_stop`); else 15:20 as before. New positions carry `rule.version = "v11"`, `rule.stop`, and
  `rule.shadow_v10`. For a stopped trade the shadow is the bid at the first poll from 15:20 that day (a later day's if
  missed, flagged late); for a trade not stopped it is "same". `rule.shadow_s20` is retired, having never tagged a trade.
- `/api/paper/summary` → `fade_v10_shadow` (real v11 vs shadow v10, stops, stopped trades that would have done better
  held, t of v10 − v11). Arm F panel "Live v11 (−20 % stop) vs the old 15:20 exit".
- **Arm F scoreboard counts from v11's day 0 (21 Oct) only.** The 10 v10 trades (-Rs 16,391) are a side record: a line
  under the scoreboard, and a collapsed table under "Closed fade trades". The paper tab's Arm F row also counts v11
  only.
- Review at 30 closed v11 trades: if the v10 shadow beats v11 (t ≥ 2), the user is asked whether to switch back.
- Tests: 4 new (stop at the bid, v10 shadow at 15:20, no stop at 09:15, late shadow), replacing the 3 shadow_s20
  tests. The suite still has only its one old failure.

### 2026-10-20: arms A / B with the fade's -20 % stop (prev vs new; descriptive)
- Pre-registered: `strategies/S1_arms_ab_stop20_study.md`. The live rules' A / B trades were re-run (`scanner.backtest_s1_v8`,
  day 0 2025-04-01 to 2026-09-25). Arm B matches the record (74 trades, -14.5 %); arm A gives 175 trades, -5.4 %, vs
  172 and -3.3 % recorded on 2026-10-14, because the data has grown.
- 1-minute candles of each trade's holding days were fetched on GitHub (`fetch_band_minutes ab`, multi-day spans now
  supported): 174 of 175 contracts. `python -m scanner.arms_ab_stop20` → `data/results/S1_arms_ab_stop20.md`.
- **Arm A:** prev -Rs 87,902 vs new -Rs 1,32,357 (173 trades; mean diff -4.2 points, t -0.44). The stop cuts arm A's
  2026 winners (2026: prev +1.32 L, new -23k).
- **Arm B:** prev -Rs 70,163 vs new -Rs 32,478 (73 trades; +7.7 points, t 0.74). Better, but still a loss.
- The stop fires on 93 % / 90 % of trades, most on the first session after entry. Neither arm passes (t < 2), and both
  lose either way: the arms' problem is the entry, as the 2026-10-14 arm A study found. No rule change.

### 2026-10-20: fade without the Arm A days (user: "remove the Arm A also fired ... only keep the Arm A did not fire")
- Pre-registered: `strategies/S1_v10_armA_overlap_filter.md`. `python -m scanner.fade_armA_filter` →
  `data/results/S1_v10_armA_overlap_filter.md`. Both sides were filtered, as asked.
- Arm A fires on the day-0 **close**, after the fade has sold, so the plain filter (**H**) is hindsight only. With the
  v10 exit, H keeps 635 trades for +Rs 4.30 L vs +Rs 1.50 L for all 870 (2022-26). With v11's stop from 09:16
  (minutes, Oct 2024 →) it is +Rs 2.83 L vs +Rs 2.51 L: the -20 % stop already removes most of that damage.
- The usable version (**O**: the same test on the 09:15 open) **fails**. Its dropped trades made +12.4 % in 2022-24 and
  -15.4 % in 2025-26; pooled t -0.07; +5.0 % under v11. The open shows only 95 of the 233 Arm A days. No rule change.
- **Correction (later the same day):** the first run's v11 column was `s20_net` of `S1_v10_s20_minutes_trades.csv`,
  where the stop may fire in the 09:15 minute. v11's live stop starts at 09:16 (addendum in the pre-registration). The
  study now computes it from the minute candles: `fade_s20_minutes.one(..., stop_from="09:16")`, whose default keeps
  the 09:15 report as it was. All 468 trades: +Rs 2,50,916, 316 stops, as in the v11 page. The first run said +Rs 2.21 L
  vs +Rs 2.17 L and +4.7 %. The verdict is unchanged.
  - Arm A clash (real Arm A trades, 2025-04 → 2026-09), v11 from 09:16:
    - fade puts with Arm A also firing (61): -Rs 84k (said -Rs 69k);
    - fade puts without it (205): +Rs 2.25 L (said +Rs 1.88 L);
    - fade calls with Arm A firing (16): +Rs 68k.
  - The arms A / B study and the live code are not touched.

### 2026-10-20: four fixes (user: "fix it now")
- **v11 texts:** the Arm F tab (title, description, position cards, the +100 % and NP > 25 % panels), the signal
  file's `rules` text (`scanner/fade_live.py`) and the v11 page's main text now describe the −20 % stop, else 15:20.
- **Morning signal time:** the docs said 07:20 / 07:45; `fade-morning.yml` is scheduled at 07:17 IST.
- **Tick ₹0.01** in `server/rules.py` (A/B close entry ATP + 1 tick; fallback sale) and `server/fade.py` (fallback
  sale; +100 % target rounding). The sub-₹2 shadow floor stays ₹0.05, as pre-registered; manual orders keep
  `FILL_TICK` ₹0.05 (it also prices futures).
- **F&O ban for live A/B:** `fade_live` writes the session's ban list into `fade.json` (`ban`); `RuleTrader` refuses a
  banned stock in both entries. 3 new tests; the suite: 492 passed, the one known failure.
- DECISIONS.md records the tick and ban fixes. Deployed after market (holiday).

### 2026-10-20: results filed during market hours: fade or keep going? (step 1, stock only)
- Pre-registered: `strategies/S1_intraday_results_reaction.md`. Steps:
  - 669 F&O filings timed 09:15-14:50 (2022-26): `scanner.results_intraday_cases`;
  - their stock 1-minute candles from Kotak on GitHub (`fetch_results_minutes`, 668 fetched);
  - `python -m scanner.results_intraday --nifty-dir <NIFTY50 parquets>`, giving `data/results/S1_intraday_results_reaction.md` / `.xlsx`.
- **Fails:** no first-15-minute bucket keeps the same direction in 2022-24 and 2025-26 (all |t| < 1). After the
  first 15 minutes the stock does neither, fading nor continuing in any steady way. No option test (step 2).
- Extra (descriptive, found after the test): fade backtest trades from market-hours filings lost -Rs 51.9k on 262
  (2022-24 -5.6 %, 2025-26 +0.2 %). From other filings they made +Rs 2.02 L on 608 (+7.5 % / +8.0 %, t 2.10). A lead
  only: needs its own pre-registration.

### 2026-10-20: the stock after an entry at a market-hours announcement (descriptive)
- Addendum in `strategies/S1_intraday_results_reaction.md`. `python -m scanner.results_intraday_path --nifty-dir ...`
  writes `data/results/S1_intraday_results_path.md`. 644 cases; entry = close of the minute after the announcement.
- **The same day:** nothing. From the entry to +5 min / +60 min / 15:20 the mean is about 0 % (all |t| < 1.2 pooled).
  The quick jump happens inside the first minute: mean |move| 0.6 %, missed by any entry.
- **The next open:** strong results go up overnight, +0.79 % (t 4.0). Both windows agree: 2022-24 +0.82 %, 2025-26
  +0.76 %. By the next close +0.54 % (t 1.9), so part fades during that day. Weak results: -0.65 % at the next open
  (66 cases, t -1.3). A lead only (descriptive): an overnight trade needs its own pre-registration.

### 2026-10-20: call one minute after a strong market-hours result, sold at the next open (option backtest)
- Pre-registered: `strategies/S1_intraday_strong_call_overnight.md`. Steps:
  - 118 strong cases, Oct 2024 → Sep 2026: `scanner.intraday_call_contracts`, 1,056 strikes;
  - Upstox minutes fetched on GitHub (`fetch_band_minutes intra`, 1,019 fetched);
  - `python -m scanner.intraday_call_overnight`, giving `data/results/S1_intraday_call_overnight.md`.
- **Fails:** 64 trades, 30 % won, mean -13.2 % of premium, -Rs 55k (t -1.5). 2024-25 -19.5 %, 2026 -3.3 %.
- The stock did rise (+0.54 % to the next open), but the cheap call lost anyway. On losers the stock fell only 0.4 %
  while the call lost 48 %: an overnight hold, out of the money, after the news is out (the option's price loses its
  results premium). Closed with its numbers; no rule change.

### 2026-10-20: weak results in market hours, "already corrected" filing day → next-day call? (user's idea)
- Pre-registered: `strategies/S1_weak_result_day_reversal.md`. `python -m scanner.weak_day_reversal --nifty-dir ...`
  writes `data/results/S1_weak_day_reversal.md`.
- **Fails:** only 13 corrected calls (D ≤ −2 %). They made +49.8 % in 2022-24 (7) but −15.8 % in 2025-26 (6); pooled
  t 0.96. Not corrected: −8.3 % (46).
- The corrected stocks **keep falling** overnight (gap −1.4 %, t −3.2), and the next day shows no bounce.
- Verified by an independent three-way check (workflow: recompute, bias audit, robustness). It found one calendar
  slip (special sessions missing from the NIFTY minutes), now fixed; no trade number changed. No rule change.

### 2026-10-20: skip fade trades whose market-hours filing day already moved >= 2 % the fade's way (both sides)
- Pre-registered with a count gate first: `strategies/S1_fade_filing_day_skip.md`. `python -m
  scanner.fade_filing_day_skip --nifty-dir ...` writes `data/results/S1_fade_filing_day_skip.md`.
- **Gate passed** (37 skips: 16 / 21). **Test passed on the v10 exit:** skipping saves Rs 19k in 2022-24 and 29k in
  2025-26 (mean -22 %, t -2.77).
- **Independently verified** by a workflow (recompute, bias audit, adversarial robustness, judge): correct, no
  look-ahead.
- **But it barely helps the live v11 exit:** 18 trades, -1.8 %, about Rs 2-7k over two years, because v11's -20 %
  stop already cuts these losers.
- **It is puts only:** 24 puts at -27.8 %, t -3.5; 13 calls, too few. 14 trades lack full minutes (Aug 2026 minutes
  end at 15:14). No rule change. The judge suggests a shadow tag at most, which is the user's decision.

### 2026-10-20 evening: queue hand-off, SENSEX restarted, Kotak probe 1
- The hourly scheduler fired once in 8 hours (GitHub cron), and that run died on `No module named pandas`, so SENSEX
  did not continue after part 3. Fixes (dce97fd):
  - `index_data/job_queue.py` uses the standard library only;
  - every index-jobs and recorder run ends with `scripts/index_handoff.sh`, which starts the next queued job when
    nothing else is queued or running, after pulling the latest queue;
  - the scheduler is now only a backup.
- SENSEX's last part was started by hand (run 39433699241). The 16:00 Kotak probe did not fire either; it was
  started by hand.
- **Probe 1: Kotak retains an expired contract's minute data one day after expiry** (1-min 1,923, expiry day 384,
  5-min 462 rows; daily 0; the token is gone from the scrip master). See INDEX_DATA_REPORT.md.

### 2026-10-20: shadow tag fd2 on live fade puts (user: "add it as a shadow tag on live fade puts only")
- Pre-registered: `strategies/S1_v11_fd2_shadow_track.md`. No change to any trade.
- `scanner/fade_live.py` measures D for each put whose filing came 09:15-14:50 on the session before day 0: the
  stock's filing-day move from the minute before the filing to 15:29, minus NIFTY 50's. It uses Kotak 1-minute
  history, through the consumer key added to `daily.yml` / `fade-morning.yml`. D goes on the signal as `filing_day`.
- `server/fade.py` copies it to the position (`rule.shadow_fd2`, puts only); `fd2()` gives `/api/paper/summary` →
  `fade_fd2`, shown in the Arm F panel "Shadow tag: puts whose market-hours filing day already fell ≥ 2 %".
- Review at 20 closed tagged puts. That is about 5 a year in the backtest, so it may take years.
- 7 new tests; the suite: 499 passed, the one known failure.

### 2026-10-20: the reverse trade on the fd2 days (user: "do the reverse and get our profit")
- Pre-registered: `strategies/S1_fade_fd2_reverse.md`. `python -m scanner.fade_fd2_reverse` writes
  `data/results/S1_fade_fd2_reverse.md`.
- **Fails:** the 24 losing puts reversed to calls (23 traded) make +0.8 % a trade, -Rs 4.4k, t 0.06. 2022-24 +7.8 %,
  2025-26 -3.7 %.
- The 13 calls reversed to puts lose -16.6 %.
- Both sides lose on these days: the stock does not move enough to beat the spread, charges and the day's time decay.
  No rule change.

### 2026-10-20: why some v11 stops lose far more than 20 % (user's screenshot of the peak / dip sheet)
- The stop works: 234 of 316 stops sold at about -19 % to -25 %. 55 lost -30 % to -85 %; 49 of those stopped at 09:16
  (the first minute the stop may run) because the option had already collapsed inside the 09:15 minute.
- Cause: the backtest buys at the option's day-0 opening print (bhavcopy open + 1 tick), often stale; the median swing
  inside the first minute is 51 %. BAJFINANCE 2024-10-23: bought 54.45, the 09:15 candle low 7.15, close 8.19.
- 104 of 383 first candles close >= 20 % above the entry, so some big winners may be the same artefact. The live bot buys at
  the live ask, not the opening print. The backtest totals (v10, v11 and the studies built on them) are unreliable in both
  directions until re-run with a realistic entry (the 09:16 candle's open + 1 tick). The user has not yet answered.

### Known issues
- **Render free tier sleeps** after 15 minutes without visits: on 2026-10-16 the ledger was last saved at 11:21, the
  server came back only after 16:00, and the eight fade positions were not sold at 15:20 (they sell at the first poll
  of 19 Oct, per `server/fade.py`). Fixed from 19 Oct by the keep-awake workflow; GitHub may start scheduled runs
  late or skip one, so an external pinger (e.g. cron-job.org, every 5 min, 08:30–15:45 IST) or the guide-17 VM is
  the stronger fix. (Decided 2026-10-17: the eight are closed on Monday and stay out of the v10 review.)
- `paper-state` gets repeated `live_snapshots/*` commits of the same files on every restart (16 Oct 16:17, 16:53;
  17 Oct 00:10, 09:12).
- HCLTECH (arm A, 14 Oct), checked 2026-10-19. The forward test holds it (1350 CE at the day's VWAP ₹18.35 × 400 =
  ₹7,340, after walking 2 strikes up); the paper account never bought it, for two reasons:
  1. **Open entry:** refused at 09:15 by the old one-strike rule. The 1330 CE cost ₹14,440 a lot. The strike walk
     went live at 13:35 that day, but a refusal is final for the day.
  2. **Close entry:** never ran. The ledger's last save that day was 13:41 and `exits_checked` stayed empty. The
     server restarted only at 15:37, after the close (Render free-tier sleep, fixed from 19 Oct by keep-awake). The
     same sleep made the 15 Oct "open" entry of TATAELXSI fill at 15:17, not 09:15.
  - No back-dated trade is added: the paper account records only what it really did.

## Next
1. Check on Mon 19 Oct that the keep-awake runs (08:30), the 8 carried fade positions sell at the first poll (09:15), and the
   new day's fade trades (FEDERALBNK PE, UJJIVANSFB PE) sell at 15:20. Then the always-on VM (guide 17) or an external
   pinger as a second layer.
2. ~~Renew `LEDGER_GITHUB_TOKEN` before 2026-10-30~~: stale (the token was replaced 23 Oct; backups still worked on 31 Oct; check its date in GitHub settings).
3. S2: run screen B in the pre-registered order (cache parents → freeze financials → recount → screens).
4. S1: keep the paper runs untouched; review v10 at 30 closed trades / 6 weeks.


## 2026-10-20 · S1 fade re-run with a realistic entry (09:16 candle open + 1 tick)
Pre-registered `strategies/S1_fade_realistic_entry.md` and `_studies.md`. Oct 2024 – Sep 2026, contracts with day-0 minute
candles. v11 on the ₹2+ set (409): +13.8 % → +2.5 % a trade (₹3.23 L → ₹0.66 L, t 3.0 → 0.9). Floors ₹2/₹1/₹0.5: +2.2 / +0.6 /
−2.2 %. Band ₹0.5–1: −17 % (t −4.1). Targets: ≈ 0. Arm-A filter: fails. The old edge came mostly from the stale opening print.
Nothing live changed. Reports: `data/results/S1_fade_realistic_entry.md`, `S1_fade_realistic_studies.md`.


## 2026-10-21 · S1 fade · can the opening price be bought? Research + two pre-registered tests
Pre-registered `strategies/S1_fade_preopen_entry.md`; report `data/results/S1_fade_preopen_entry.md` (verified by 4 agents).
- Research (official circulars, checked by a refuting agent): **stock options have no pre-open** (NSE/FAOP/71092 excludes
  options; only current-month futures since 8 Dec 2025, plus the cash market). Option orders queue at the broker and reach
  NSE at 09:15 seconds late; the opening print is limit vs limit, first come. A limit gives a price cap, not the print.
- Test 1, option limit at a Black-Scholes price from the cash pre-open price: fails (−1.7 %, 262 of 409 filled; no bug).
- Test 2, the stock in the pre-open auction, fade side, to the close: +0.46 % (t 4.2) at the pre-registered 0.05 % cost;
  with real costs (0.104 %) +0.40 %, t 3.7, but 2022-24 t 1.72. Almost all of it is the first minute after the auction;
  half is generic gap reversal; futures auction prices (Dec 2025+) are untested. Nothing live changed.


## 2026-10-21 · S1 fade · cheap options (< Rs 10) with an expiry-gap cut-off, v12 exit: FAIL
Pre-registered `strategies/S1_fade_cheap_dte.md`; report `data/results/S1_fade_cheap_dte.md`. Realistic entry, v12
same-day exit, lot Rs 600-8,000. Rule-7 (B < Rs 10, >= 7 sessions to expiry): -1.05 % a trade (260, t -0.46); Rule-10:
-1.48 % (185). Baseline (B >= Rs 2): +2.86 % (339, t 1.79). The sub-Rs 2 options lose under every expiry gap
(-3.8 % a trade, 252). Nothing live changes; the Rs 2 floor stays.


## 2026-10-22 · S1 fade · widening trail and the peak-pattern study: v12 stays best
- Widening trail (gap widens past +40 %, `strategies/S1_fade_trail_tiered.md`): FAIL; verified by an independent
  recompute. Most +40 % moves are one-minute spikes that reverse, so a wider gap gives more back (29 trades hurt, 10 helped).
- Peak-pattern study (`strategies/S1_fade_peak_patterns.md`, learn on train, test once): big winners climb slowly with
  deep pullbacks (median 38 % from the high; half touch -20 % first), small winners spike in minutes, and nothing in the
  candles, volume, time or the stock marks the top. The frozen rule (R2 stall 20) and four others all lost to v12 on the
  test half (v12 +3.20 % a trade). Reports: `data/results/S1_fade_peak_patterns.md`, `S1_fade_peak_rules_test.md`.

- 2026-10-22 (evening): live server moved to AWS Lightsail (Tailscale Funnel, public HTTPS); the browser Basic-auth popup replaced by a themed login page (`templates/login.html`, `/login`, a 1-year cookie signed from APP_PASSWORD; Basic auth still works for scripts and the watchdog).
- 2026-10-22 (evening): terminal page (`templates/index.html`, `/terminal`) redesigned as a standard trading terminal: left nav rail (Dashboard, Scanner, Watchlist, Options, Analytics, Saved, Alerts, Scoreboard, S2, Settings); the scanner table is the main view, with presets, editable filter chips (AND / OR, a count per condition), typed quick rules read by fixed patterns (no AI), sortable and selectable columns, and a symbol filter; a side panel holds the chart and tabs, with a new **Why** tab that lists each scan condition with its value, rule and pass / fail, plus the supporting numbers, the label's reasons and the data's time and source; a full options-chain view (±3 / ±5 / all strikes, shading by OI, Δ OI or volume, ITM, ATM and OI walls); saved scans (export / import) with optional alerts on new matches; price alerts on their own page; settings. IV and Greeks are not shown (not in the bhavcopy or the live chain). Saved scans, alerts and settings live in the browser (localStorage). Existing features kept: chart, Overview / Options / News / Results / Signals tabs, call mode, scoreboard, paper orders, movers and heatmap, old `#SYMBOL` links. The AWS VM shows it after `git pull` + restart (outside market hours).
- 2026-10-22 (night): results page, Paper and Arm F tabs: new **Max up** panel (user request: the peak each live trade reached is the real read of the live trades). Per group (all, Arm F live era, Arm F v10 side record, Arm A, Arm B): how many trades went above entry and reached +10 / +20 / +50 / +100 %, median and best max up, against the average booked % (open: % at the bid). Toggle: while held, or any time (adds the after-sale follow-up to T-2). Plus every trade ranked by max up. At the time: 20 trades, while held 11 of 20 reached +20 % and 4 reached +100 %, while the average booked / now was −2.2 %.
- 2026-10-22 (night): **S3, index options (NIFTY first), opened for research** (DECISIONS.md, bbaf528; source: the user's research note "Options Algo Research: Indian Index Markets (2026)"). Split: test 2024-10 → 2025-09, holdout 2025-10 → latest, once per pod. Step 1: `index_data/load.py` (read side of the index store, merge rule) and a sparse checkout of the `index-data` branch at `C:\Users\sherw\fo-index-data` (NIFTY only, ~1 GB). **Data gap found:** the Upstox backfill picked strikes ±5 % around the index 28 days before each weekly expiry, so after a > 5 % move the at-the-money strikes are missing (21 of 107 NIFTY expiry days, 46 of 247 test-window days at 15:00). Fixed: the band now spans the index's lowest / highest close over the window (`upstox_expired.py` `path_range`); a NIFTY re-fill is queued on GitHub (fetches only the missing contracts). Step 2 first pass (`scanner/s3_diagnostics.py`, `data/results/s3_diagnostics.md`), descriptive:
  - Last 30 min on expiry days: variance 1.31x other days (95 % interval 0.97-1.73x; 2024-26 1.6-2.0x, 2022-23 ~1.0x); same weekday control Thursday 1.33x, Tuesday 1.07x. The research's 1.5-1.7x is only partly there. No reversal of the day's move (slope −0.005, t −0.3).
  - Round-number pinning (the number check): none. Expiry closes are within 10 points of a 100 multiple on 16.6 % of days (chance 20 %); 500 multiples 3.5 % (chance 4 %). Max pain: no pull (49 % vs the placebo's 50 %).
  - ATM straddle sold at 15:00 and held to expiry, before costs: mean +13 % of premium, median +31 %, seller wins 65 %, but t 0.7 by expiry, worst −261 %; VIX > 20 loses (6 days). Leans towards calm weeks until the re-fill lands.
  - Expiry-day ATM straddle (strike fixed at 09:20): median value 76 % of 09:20 by 14:15-14:45, mean 107 % (a few big moves); short 09:20 → 14:45 without a stop: mean −7.5 %, median +24 %, worst −429 %, t −0.5 (45 days). Stops decide P1; it waits for the re-fill.
- 2026-10-23: **S3 NIFTY re-fill done** (GitHub 22 Oct: 5,998 new contracts, 37 M rows). 107 of 108 expiry days now have the ATM and ±4-strike prices at 09:20 / 10:00 / 11:15 / 14:45 (2024-12-26 has one strike only). Diagnostics re-run on the full data: the ATM straddle sold at 15:00 and held to expiry keeps +7.8 % of premium before costs (was +13 % on the gappy data), median +26 %, wins 60 %, t 0.2 by expiry; VIX 13-20 +4.9 %. The expiry-day short straddle 09:20 → 14:45 without a stop: mean −5.8 %, median +19 %, worst −429 % (51 days). Max pain: the close ended nearer it than the placebo on 43 % of days (no pull). The gap had flattered sellers, as expected.
- 2026-10-23: **S3 P1 (NIFTY expiry-day iron fly) run on the test window: FAIL, closed** (DECISIONS.md "S3 pods"). Event dates checked against the RBI MPC schedules before the run (Aug 2025 = 7 Aug). 37 trades: win rate 41 %, net −4.9 % of the credit a trade, t −0.68, −₹16,188 total at 1 lot; every fly cell negative; the short straddle with a stop hovers around 0 to +5.6 % (t ≤ 0.8). Three trades hand-checked against the raw parquet (fills = minute close ± slippage, fees ≈ ₹190-240 for 8 orders). Holdout untouched. `scanner/s3_p1.py`, `data/results/S3_P1_report.md`.
- 2026-10-23: **S3 P2 (NIFTY expiry-day long ATM straddle 14:45 → 15:25) run on the test window: FAIL, closed** (DECISIONS.md "S3 pods"). Pre-registered before the run (06733b18). 52 trades: win rate 27 %, net −35.8 % of the premium a trade, t −3.17, −₹14,853 total at 1 lot; all 18 grid cells negative (t −2.5 to −4.2). Two trades hand-checked against the raw parquet. The expiry-day straddle in the last 40 minutes is priced well above the move it delivers. Post-hoc lead (not promotable): the mirror short.
- 2026-10-23: **S3 P2s (NIFTY expiry-day short iron fly ±4, 14:45 → 15:25, 30 % stop) run on the test window: FAIL, closed** (pre-registered b46dcf26, disclosed as not independent of P2). 50 trades: win rate 50 %, stop hit 42 %, net −9.2 % of the credit a trade, t −1.03. Fees and minute-close stops eat the mirror of P2's loss. Every fly cell is negative. Side report (not promotable, the best of 108 cells): the naked short straddle without a stop, 14:30 → 15:15, +18.7 % (t 2.4). New shared runner `scanner/s3_pods.py`.
- 2026-10-23: **S3 P3 (NIFTY 1-3 DTE iron condor) run on the test window: FAIL, closed.** Engine extended for multi-day holds (marks across nights), with a trailing stop for debits and the margin from the real wing widths; marks vectorised (40 saved P1 / P2 / P2s trades re-run with 0 mismatches). The research's VIX 14-20 + ADX < 20 filter leaves 4 trades, so the primary had no regime filter (decided on counts). 49 trades: win rate 73 %, −13.9 % of the credit a trade, t −1.25; 13 of 108 cells positive, best t 0.7. **P5 (VIX-spike condor) closed as not testable:** 6 spike episodes in 2021-2026, counted before any return. **P6** pre-registered from the P2s lead (the naked short straddle 14:30 → 15:15 on expiry): the test window is in-sample, and the holdout is the test.
- 2026-10-23: **S3 P4 (NIFTY 15-min ORB, long ATM option with a trailing stop) FAIL, closed:** 59 trades, win rate 29 %, −3.7 % of the premium a trade, t −0.92; all 24 cells negative. **Lot-size fee check (descriptive):** the ₹20-an-order brokerage is fixed, so at 5 lots every short pod rises 6-18 points (P6 +25 %, t 3.2), while the long straddle stays at −27 %. Late-expiry premium is overpriced, not only under-measured. **P7 (expiry-day late short fly ±4, no stop, 5 lots; pre-registered from that) FAIL, closed:** +18.8 % of the credit, t 2.25 in-sample, but the worst day was −₹22,884 (2025-05-22) against an average month of +₹3,878. Late-expiry short premium keeps failing on the tail, not on the mean.
- 2026-10-23: **S3 D2, expiry natural experiments on spot** (pre-registered, descriptive; `scanner/s3_diag2.py`, `data/results/s3_diag2.md`).
  - NIFTY Thursday lost its weekly expiry (2025-09): last-half-hour variance DiD vs Mon/Wed/Fri 0.92x (95 % 0.43-1.96). Tuesday gained it: 1.31x (0.62-2.90). Direction as the research says; not resolved with one year after the change.
  - **BANKNIFTY Wednesday lost its weekly expiry (2024-11): DiD 0.42x (0.20-0.92)**, a clear calming.
  - BANKNIFTY expiry days 2023-25: the last half hour reverses the day's move: slope −0.076, t −3.2, against −0.014 on other days. Carried by 2024 (t −4.1; 2023 +0.9; 2025 −1.5 on 19 days). It can't be turned into an option pod: BANKNIFTY minute options exist only from Nov 2024, when the expiry became monthly (~12 a year).
- 2026-10-23: **S3 independent review** (a 4-agent workflow: code audit, trade re-check, completeness critic, and a skeptic who reproduced each finding). 10 issues confirmed, none flips a verdict. Fixed:
  - the RBI Aug 2025 date is 08-06 (rescheduled), so 08-07, the worst day of P6 / P7, is traded now;
  - the lot comes from the traded contract (the Jan 2025 weeklies had run at 25, not 75);
  - stray one-bar days are dropped;
  - only expiries that traded on their date count;
  - reports carry the page commit;
  - also fixed: VIX minutes stored at x100 or /100 in 2021-10 → 2023-08 (test window unaffected).

  All pods re-run and still FAIL. P6 is +15.2 % (t 1.77), P7 +14.8 % (t 1.59), each now failing t, halves and the worst day (DECISIONS.md "S3 pods re-run"). New descriptive checks (pre-registered, `data/results/s3_d3_d5.md`):
  - **D3 placebo:** the P6 trade on non-expiry days: −1.7 % of the credit, t −3.31 (186 days). It is an expiry-day effect.
  - **D4 tail study** on spot (credit proxy from VIX, calibrated on P6, corr 0.71): on the 153 NIFTY expiry days of 2021-10 → 2024-09 the same late short straddle would have averaged **−28 % of the credit**; 22 % of days lose more than 1x the credit and 9 % more than 2x. Every year 2021-2024 is negative. The test window (+16.5 %) had unusually small late moves (mean 0.13 % against 0.22 %). **The late-expiry premium "edge" looks like a calm year, not a lasting effect.**
  - **D5 SENSEX:** Friday lost its expiry: DiD 0.69x; Tuesday gained one: 0.46x. Both intervals span 0.1-4.6, so nothing is settled.
  - SENSEX path-band re-fill dispatched for 15:31 IST. R1 (the SENSEX replication, amended before any SENSEX data was read) runs after it lands.
- 2026-10-23: **S3 D6-D7** (pre-registered, descriptive, `data/results/s3_d6_d7.md`):
  - **D6, unconditional short vol on the daily bhavcopy:** the weekly ATM straddle sold at each expiry close and held to the next expiry is −7.2 % of the credit (151 trades 2021-10 → 2024-09, t −1.2; 2022 −5 %, 2023 −20 %, 2024 −7 %) and −2.4 % in the test window. That fits the research's headline: plain premium selling does not pay. The monthly put-write at k 0.94 won 34 of 34 in 2021-24 (+98 % of a small credit, +2 % of margin a trade), then lost −748 % in the test window (April 2025); at k 0.98: +66 % (88 % wins), then −2.6 %.
  - **D7, VIX vs the next 5 sessions' realised vol:** VIX is above RV in every band (+2.5 to +4.1 points; RV > VIX on 7-17 % of days), except **VIX > 22 and rising: +0.5 points, RV > VIX on 38 % of days**. That supports the research's "avoid above 22 when rising". The 14-20 band has the widest gap (+3.3 to +4.1).
- 2026-10-23 15:31 IST: SENSEX Upstox path-band re-fill dispatched after market close (GitHub run 39936076588, `upstox_expired --underlying SENSEX --max-minutes 300`, re-queues itself if stopped). R1 runs when it lands (HANDOFF).
- 2026-10-24: **Paper rule trades filled as real orders** (the user: "do it the paper trading as the real order"; read Kotak Neo and NSE order rules first, plan confirmed; `strategies/S1_paper_real_order_fills.md`, DECISIONS.md). `server/order_sim.py` + `PaperLedger.buy_rule` / `work_orders`, run every second:
  - buy: limit at the ask + Kotak's protection (3 % at Rs 10-100), filled from the NEXT quote only if the asks within the limit hold the whole lot; cancelled after 60 s (or at 15:20) and the walk retries;
  - sell (stop, trail, 15:20, A/B exits): limit at the bid - protection each second, the whole visible bid side from 10 s; the peak stops at the decision;
  - rejected without a last price or outside NSE price protection; the A/B 15:20 entry now pays the real 15:20 ask (old ATP price kept);
  - every trade keeps `instant` (old instant-fill net) and `fill_cost_rs`; `PAPER_REAL_ORDERS=false` restores instant fills. 13 new tests; full suite passes.
- 2026-10-24: **Best-practice additions picked by the user** (after comparing our paper trading with published practice):
  - `scanner/fade_live_vs_backtest.py` (read-only): each live fade trade vs the price the v12 backtest would have booked (09:16 open + 1 tick from the entry probe, the stop/trail level - 1 tick, the 15:19 last trade - 1 tick), gap split into entry and exit;
  - phone alerts by Telegram (`server/alerts.py`, off until TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are in the VM .env): buy filled, buy not filled, sell filled with real vs instant net, sell stuck 30 s, stream lost/back, loop errors, server start, watchdog restart, and the day's result after 15:31.
  - Not taken (offered): blocking stale-price entries, a pre-written stop rule for v12, a shadow loss halt.
- 2026-10-24: **1-second candles from the Upstox WebSocket** (measurement only; the user: "if you find anything new just teach me then do it"). `server/upstox_stream.py` `Candles`: every stream message for an option the trading loops asked about in the last 120 s is a tick; per second it keeps OHLC of the last price and of the best bid, the last ask, tick count and volume; finished seconds go to `data/candles_1s/<date>.jsonl` (1-second loop). Shows the intra-second peak the once-a-second read can miss. Not yet mirrored to paper-state (file size first).
- 2026-10-26: **S3 R1, the SENSEX replication: does not replicate.** The SENSEX path-band re-fill finished on 23 Oct (2 runs, 3,044 contracts; 51 test-window expiry days, 4 missing prices at round-thousand quarterly strikes). Short straddle 14:30 → 15:15: −6.5 % (1 lot) / −2.7 % (5 lots); long straddle −20.6 %; short fly ±6 −8.7 %; non-expiry placebo −1.5 % (t −3.7). Both sides lose on SENSEX, so the late-expiry short-premium idea is closed (DECISIONS). The Python venv moved to `C:\Users\sherw\.venvs\fo` (the old `%TEMP%\fo-venv` was cleared).
- 2026-10-29: **S1 fade live research checkpoint** (research only, no rule / sizing / order change;
  `data/results/S1_fade_checkpoint_2026-10-29_report.md`, tables + per-trade CSV beside it, code
  `scanner/fade_checkpoint_live.py`). **18 measured v12 trades, not 30** (27-29 Oct; 28 counting Arm A/B). All 18 pass
  every record check; VM ledger = GitHub backup (29 Oct observations not yet backed up). Live −₹29,471, 4 wins of 18,
  mean −24.1 % (backtest +2.86 %, 55 %); **14 of 18 stopped** (backtest 40 %), median sale 16.8 % below the stop level.
  Main mechanism: live buys at 09:15:0x and the stop checks only from 09:16; in 9 of 14 stops the bid was through the
  stop before 09:16. The v12 backtest bought at the 09:16 open (stop from 09:17), so it never held that minute.
  27 Oct: 5 of 6 entries on the previous day's book (fixed 28 Oct, `32595932`). Peak capture is minor (5 paying peaks,
  trail exits kept 65-93 %). After the stop: 4 of 14 back to entry on the day, 2 above at 15:20 (candle study 56 % /
  24 %). Shadows: v12 ahead on 18, behind on 19 because of ADANIENSOL (+₹27k held). No entry feature validated; ML not
  justified (18 trades, 3 days).
- 2026-10-29: **S3, free data first (the user's choice).**
  - **Step 1, data:** NSE daily bhavcopy for NIFTY + BANKNIFTY 2018-01 → 2020-12 (`index_data.bhavcopy_ohlc`, the
    same code as 2021+). 740 sessions, matching NSE's index-close days exactly; schema = the 2021 files; 0 duplicates,
    0 bad closes; a liquid ATM pair every day. On `index-data` 5cffec2f; validation in
    `data/results/s3_data_2018_validation.md`. NSE official daily closes (Nifty 50 / Bank / India VIX) 2018 → 2025-09:
    `index_data/index_close.py`, e6ccd264.
  - **Step 2, the count:** "VIX > 22 and rising" (close > 22 and > the close 5 sessions earlier) = 146 days
    2018 → 2025-09 (109 in 2018-21), so step 3 passes.
  - **Step 4:** L1 pre-registered, look-ahead table included, 9f07cdd9.
  - **Step 5, L1 on 2018-21: FAIL.** 30 trades, +7.8 % mean but t 0.64, median −15.8 %, one Mar-2020 trade makes the
    mean, neighbours negative (`data/results/S3_L1_report.md`).
  - **Step 6, D6R:** selling still loses (weekly straddle −1.5 %, puts −67.6 % / −17.1 % of credit;
    `data/results/s3_d6r.md`).
  - **Steps 7-8:** nothing to validate; holdout unread; no data purchase.
  - **Workstream B:** index paper ledger + API + page on branch `index-paper` (13 tests; not merged or deployed; no
    live quote feed yet).
  - The fo venv now also has `requirements-server.txt` (pandas 2.3.3, as the server pins).
- 2026-10-30: **S1 fade 09:15 vs 09:16 entry counterfactual** (read-only; method committed first
  `strategies/S1_fade_0916_entry_counterfactual.md`, results `data/results/S1_fade_0916_counterfactual_2026-10-30_report.md`,
  code `scanner/fade_entry_0916_cf.py`). 19 signals: 13 changed, 4 already after 09:16, 2 unavailable (ADANIENSOL,
  BANDHANBNK: no eligible quote 09:16-09:20). 27-29 Oct: 09:16 −₹12,231 vs booked −₹27,429, but ₹12,247 of the gap is
  27 Oct (previous-day books, already fixed). **28-29 Oct: +₹2,951 on 11 pairs (+2.4 pts, t 1.2; +₹1,478 without LT),
  same stops (7) and wins (4).** Where the walk would keep the same strike at 09:16 (5 trades) the difference is −₹71:
  most of the gain is a smaller stake after the first-minute fall. Verdict: too small to decide; no rule change.
- 2026-10-30: **S3 buy-only, 4 ideas on 2024-10 → 2026-10-28: all FAIL, closed** (the user: buy only, test from 2024
  to today, no permission asks; DECISIONS dfd3e725 / 6a314203). Pages pre-registered at 00b7f0f8 before any run;
  runner `scanner/s3_buy4.py` + 4 signal tests. Event dates checked against RBI's 2026-27 MPC calendar, the Fed's FOMC
  calendar and NSE's Sunday Budget session.
  - **E1 event straddle** (14:45 day before → 14:45 event day): 29 trades (< 30; both Budget sessions missing from
    the spot store), −5.0 % a trade, 28 % won. Ordinary days −3.1 %.
  - **Q1 squeeze straddle** (quiet 5 days + low VIX, hold 3): 34 trades, −2.2 %, 35 % won; no-filter −2.3 %.
  - **B1 breakout + option volume**: 492 trades, −2.9 % (t −1.89); the volume test passes on 492 of 498 breakout days.
  - **G1 gap follow-through**: 35 trades, −1.3 %, 26 % won; halves +23.6 % / −12.7 %.
  - Hand checks vs raw minute files (E1 2026-03-18, G1 2025-03-24) match. Reads go through the new Feather cache
    (162a9a82, ~20-25 % faster). Results `data/results/S3_{E1,Q1,B1,G1}_report.md`.
- 2026-10-30: **S1 fade 09:16 follow-up approved by the user ("Do it")**: the re-run's rules are pre-registered
  (`strategies/S1_fade_0916_rerun_prereg.md`: P1-P4 + C1-C3, verdict at 30 fresh-book pairs, last look at 60), written
  before any 30 Oct trade was seen. `scanner/fade_entry_0916_cf.py` prints the decision table (net % first) and
  replays the recorded walk choice. On the 29 Oct copies its per-trade CSV is identical to 1ac0aa3b's, and today it
  reads NOT A DECISION (11 pairs). A new record-only recorder, `server/fade.py` `walk_0916`
  (`strategies/S1_fade_0916_walk_choice_recorder.md`), writes the live walk's 09:16 choice and follows that contract
  to 15:21. It has 10 tests, including one that the choice matches the live entry on the same book. VM update after
  15:40.
- 2026-10-30 afternoon: **S3 buy follow-ups** (the user: "Do all the things"; pre-registered 65721f06).
  - **Spot store repaired** (data 62a23257, code e6ca79b2): Kotak's 09:15 bar was wrong (open off by up to ~16
    points; first-minute high / low short); Upstox's public candles equal NSE's official open on 923 / 923 sessions
    (was 35 %). Budget sessions 2025-02-01 / 2026-02-01 added; filler-only special sessions dropped. The nightly
    recorder now repairs new days (`daily_extras` step `spot_upstox_repair`). Report `data/results/s3_spot_repair_2026-10-30.md`.
  - **Feather cache bug fixed** (3bc25898): a test store could overwrite real cache copies. First run re-checked: lots
    and VIX identical, so its numbers stood.
  - **F1 re-run on the fixed data:** E1 31 trades −6.2 %, Q1 −2.6 %, B1 −2.5 %, G1 −4.3 %, P4 −2.6 %. All fail.
  - **R2 SENSEX:** E1 −2.8 %, Q1 −8.4 %, B1 −3.4 % (t −2.4), G1 −2.3 %. All fail.
  - **F3a gap-up hint on unseen NIFTY 2022-24 spot:** not supported (+0.03 % after up gaps, t 0.34).
  - **F4 max up:** median peaks +6 % to +14 %, booked −9 % to −18 %.
  - Workbook `data/results/S3_buy_pods_2026-10-30.xlsx`. DECISIONS f45e98f0 / 0f6878b5.
- 2026-11-01: **B1 deep dive** (af902d48, `data/results/S3_B1_deep_dive_2026-11-01.md`): NIFTY falls back into the
  opening range on 435 of 488 breakout days (typically 5 min later); the volume test hardly filters; the trail acts as
  a second stop. **B2 pre-registered** (`strategies/S3_B2_accepted_breakout.md`): breakout must hold 15 closes, exit
  when it fails; stage A on unseen NIFTY 2022-24 spot (hurdle +0.10 % a trade), then options 2024-26 (in-sample,
  labelled), then forward 30 trades. Nothing computed yet.
- 2026-11-01: **NIFTY 1-second recorder** on the live server (user decision; DECISIONS 2026-11-01): the Upstox stream
  records NIFTY indices, the nearest future and ATM ± 10 strikes of 2 expiries to `data/candles_1s_index/` every
  session from 2026-11-02. Record only. Copying the files into `index-data` is still to do.
- 2026-11-01: **B2 closed.** Options 2024-25 −6.7 %, 2025-26 −0.9 % (430 trades, −3.8 %, t −2.75); 2022-24 NIFTY spot
  +0.019 % a trade against the +0.10 % hurdle. Run order was the user's (options first). DECISIONS 2026-11-01.
- 2026-11-02: **NIFTY 1-second recorder, first day + copy to this PC.** 2026-11-02 recorded 09:14-15:32: 1,875,487
  rows (indices ~22.7k each, Nov future 18k, options 1.79 M), 294 MB raw / 44 MB gzip on the server.
  `index_data/pull_1s.py` (c88a9e93) copies each finished day to `<store>/nifty_1s/<day>.parquet` (29.5 MB), checked
  against the server's line count; local only (git-excluded, user's choice: too big for GitHub); the server keeps 7
  days. Nightly Windows task to be registered by the user (`scripts/pull_nifty_1s.cmd`).
- 2026-11-02: **S3 execution audit** (the user: "our execution has some error"; descriptive,
  `data/results/S3_execution_audit_2026-11-02.md`). 976 of 976 P4 / B1 / B2 fills match the raw minute files. Before
  any slippage or charges every buy idea is already <= 0 (P4 −0.6 %, B1 −0.5 %, B2 −1.8 %, P2 −24 %); costs are ~2 % a
  trade. Holding to 15:15 with no stop is no better. Leads, after the fact: 1-2 days to expiry is the worst bucket
  (−4 to −6 %); puts beat calls in P4 / B1 / B2 (largely the same days).
- 2026-11-02: **S3 PUT1 (puts-only downside breakout) closed**: 2022-24 NIFTY spot, 362 trades, −0.006 % a trade
  (t −0.17) against the +0.10 % hurdle; halves +0.014 / −0.028 %; calls +0.053 %. The 2024-26 put lead from the
  execution audit did not hold on unseen years (`data/results/S3_PUT1_report.md`).

- 2026-11-03 · S3 PUT1 rules on 2025-01 → 2026-10 NIFTY spot (descriptive, asked by the user; PUT1 stays closed): puts 229 trades +0.031 % a trade (t 0.84, fell 56 %), calls -0.000 %; 2025 puts +0.009 %, 2026 +0.057 %. Below the +0.10 % hurdle. `data/results/S3_PUT1_2025-26.md`, `scripts/s3_put1_2025_26.py`.
- 2026-11-03 · S3 PUT1 puts on REAL NIFTY option minutes 2024-10 → 2026-10 (descriptive; PUT1 stays closed): 259 trades, ATM weekly put, sold 15:15: mean -1.2 % of premium after costs (median -8.0 %, won 41 %, -₹66,730); max up mean +45 %, median +28 %; ≥ +100 % on 15 %, ≥ +400 % on none. Option minutes before Oct 2024 cannot be downloaded (Upstox / Kotak). `data/results/S3_PUT1_options.md`.
- 2026-11-03 · Max up of every S3 buy idea on real NIFTY option minutes (descriptive): mean / median while held: P2 +50.8 / +20.8 %, P4 +27.9 / +14.3 %, E1 +14.5 / +6.4 %, Q1 +29.8 / +12.2 %, B1 +28.0 / +13.9 %, G1 +23.9 / +13.9 %, B2 +21.3 / +7.7 % (new), PUT1 +41.8 / +25.3 %. L1 not included. `data/results/S3_maxup_all.md`.
- 2026-11-03 · Standing rule (the user): every test reports max up (mean, median, share ≥ +100 %) split by days to expiry; near-expiry options are in scope. `scripts/s3_maxup_all.py` now splits by days to expiry and lists every +100 % trade: 101 trades on 59 different days reached +100 % while held (of 497 days traded). Bought on expiry day (55, almost all P2): max up mean +53.7 %, median +21.9 %, 20 % reached +100 %, sold −30.6 %; 1 day left 10 %; 4+ days 3 %.
- 2026-11-03 · S3 X1 expiry-day buy pre-registered (`strategies/S3_X1_expiry_day_buy.md`), nothing run on its test window yet. Seen first (disclosed): expiry-day scan at 09:20 on 2024-26 minutes (`S3_expiry_day_scan.md`: calls ≥ +100 % max up on 25-36 % of days but sold at 15:15 median −99 %; puts ≥ +100 % on 33-49 %) and the bhavcopy design grid 2024-26 (`S3_X1_design.md`: calls lose in every cell; best: ATM put bought at the previous close, +200 % target, +17.1 % a trade, t 1.45). Test: 2022-01 → 2024-09 on daily bhavcopy, gate t ≥ 2. `scanner/s3_x1.py`, 3 tests.
- 2026-11-03 · S3 X1 rule change before the run (the user: "Keep a 50% SL"): 50 % stop-loss on expiry day; a day
  that touched both stop and target counts as stopped (daily prices hide the order), target-first reported beside
  it. Page, `scanner/s3_x1.py`, 4 tests. Still nothing run on 2022-24.
- 2026-11-03 · S3 X1 run once on 2022-24: **FAIL**, −8.9 % a trade (t −1.06), 50 % stop hit on 113 of 142 trades,
  max up median +59 % (39 % of days ≥ +100 %). Fixes before any output: the expiry day passed to `trade`, lot from
  D6's NSE history (bhavcopy lot column empty before 2024-07). The user: stop using 2022-24 data.
- 2026-11-04 · S3 V1 (cheap-options straddle) pre-registered, `strategies/S3_V1_cheap_straddle.md`. Design
  2024-10 → 2025-09 (`data/results/S3_V1_design.md`): expensive straddles (ratio10 ≥ 1.1) to expiry −29 % a trade;
  cheap (ratio10 < 1.0, 14:45) +6.8 %, t over expiries 1.00. Test 2025-10 → 2026-10 not run yet.
- 2026-11-04 · S3 V1 run once on 2025-10 → 2026-10: **FAIL** (all 6 checks), cheap straddles −10.9 % a trade (51
  trades, t −0.74); expensive −9.0 % (t −1.41, claim 2 not confirmed); every 14:45 straddle −10.8 % (t −2.68). Two
  trades checked by hand against the raw minutes (fills and exits match). The console print crashed on "→" after
  the report was written; fixed by setting stdout to UTF-8 (output unchanged, not re-run).
- 2026-11-04 · S3 B2 optimisation asked by the user ("option down 25 % make it 50 percentage and for 2025 to 2026 make
  it to hold to check whether there is a next day breakout"), 2025-10 → 2026-10, **in-sample** (B2 already ran there),
  `scanner/s3_b2_hold.py`, `data/results/S3_B2_hold_report.md`. 217 trades each: A B2 as run −0.9 % (matches B2's
  half); B 50 % stop +0.5 % (t 0.21); C survivors held to next day 15:15 −1.0 %; D next day judged by its own
  breakout +1.2 % (t 0.34). Halves for D +8.3 % / −5.3 %. The 61 overnight trades: sold day 1 15:15 +35.6 %, D +38.3 %,
  C +30.3 %. 156 of 217 still end on the day-1 fail exit (−13.3 %). One D trade checked by hand (2026-06-29 PE).
- 2026-11-04 · Max up of P4, B1, B2, PUT1 held vs without the exit (to 15:29), `scripts/s3_maxup_breakouts.py`,
  `data/results/S3_maxup_breakouts.md`. Median held / without: P4 +14 / +26 %, B1 +14 / +23 %, B2 +8 / +20 %, PUT1
  +25 / +25 % (PUT1 already holds to 15:15). B2 fail exits: median +3 % held, +13 % without.
- 2026-11-04 · S3 B2 looser fail exit (the user: "Yes, loosen fail exit"), 2025-10 → 2026-10, **in-sample**, 50 % stop,
  `python -m scanner.s3_b2_hold loose`, `data/results/S3_B2_fail_report.md`. Rules: mid (a close past the range
  middle), far (beyond the far edge), c5 (5 closes in a row inside), none; each out 15:15 or with D's overnight rule.
  Best far · next breakout +3.4 % (t 0.60, median −28.6 %); all 8 between −2.0 % and +3.4 %, none with t above 0.6.
  Every variant: first half positive, second half negative (−2.5 % to −11.4 %). Looser exits raise the win rate (24 %
  → 39 %) but the losers get bigger (far fails −37 %, stops −53 %). Total ₹ negative in all (bigger premiums lost
  more). DTE 1 positive in every variant (+10 % to +24 %, t ≤ 1.64), not a rule. One far exit checked by hand.
- 2026-11-04 · S3 PUT1 with B2's rules (the user: "try applying the rule i have said for b2 optimization") and the
  next-open gap as a GIFT Nifty stand-in (the user: "why dont we use the gift nifty to check whether to hold or
  sell"; no GIFT Nifty history is stored). 2024-10 → 2026-10 option minutes, **in-sample**, `scanner/s3_put1_hold.py`,
  `data/results/S3_PUT1_hold_report.md`. 259 trades each: P0 PUT1 −1.2 % (matches); P1 50 % stop −1.5 %; P2 held to
  next day 15:15 +6.6 % (median −50.9 %); P3 next day judged by its breakout +5.1 %; **G1 held overnight, sold at the
  next open +8.4 % (t 1.72, median −14.2 %), both years positive (+7.0 % / +9.7 %)**; G2 +6.8 %, G3 +6.7 %. Of 191
  trades held overnight: gap down 100 (+65.8 % sold at open), up / flat 91 (−9.2 %); the gap is not known at 15:15.
  Gaps after a PUT1 day: down > 0.1 % on 74 of 191 (39 %) against 167 of 512 sessions (33 %). One G1 trade checked.
- 2026-11-04 · S3 G1 pre-registered (the user: "Yes, pre-register G1"), `strategies/S3_G1_put_overnight.md`: PUT1's
  downside first breakout, ATM put of the nearest weekly, 50 % stop, held overnight, sold at the next 09:16. Forward
  only, from 2026-11-05, on the recorder's 1-second bid / ask (`<store>/nifty_1s`, copied by `index_data.pull_1s`).
  `python -m scanner.s3_g1_forward` re-books every session and writes `data/results/S3_G1_forward.md`. 4 tests.
  About 11 trades a month expected (259 in two years), so 30 trades take roughly three months.
- 2026-11-04 · G1 datasheet (the user: "give me the datasheet"), `scripts/s3_g1_datasheet.py` →
  `data/results/S3_G1_datasheet.xlsx` (Summary with formulas and editable bucket edges; Trades: 259 rows, entry-known
  features, hindsight, every variant). G1 with other stops (the user: "what is the result if we keep the sl of 20%"),
  in-sample: 20 % +4.2 % (t 1.05, 177 stopped, won 27 %), 25 % +3.4 %, 30 % +7.4 %, 40 % +7.9 %, 50 % +8.4 %, none
  +8.0 %; worst trade −₹13,324 at every stop (an overnight gap through it). Bucket views (in-sample, not rules): day-1
  gap ≥ +0.3 % −11.0 % (52); OR width 0.5-0.8 % −15.6 % (44); VIX ≥ 17 −2.8 %; signal 09:45-11:29 +16.6 % (70).
  At 15:15 NIFTY back above the range low on 112 trades: holding −39.7 % vs selling −40.0 % (no gain from a 15:15
  filter); still below: holding adds +16.5 points (t 3.77) on 102 trades.
- 2026-11-04 · G1 bucket filters (the user: skip the negative buckets, double the positive ones),
  `scripts/s3_g1_filters.py`, `data/results/S3_G1_filters.md`, in-sample. Return on ₹ paid: G1 +5.5 % (259 trades);
  skip day-1 gap ≥ +0.3 %, OR width 0.5-0.8 % and VIX ≥ 17 → +17.9 % (154 trades, t 2.56, worst −₹6,359, max
  drawdown −₹31,108); plus 2 lots on signal 09:45-11:29 or VIX 12-14 → +21.9 % (239 lots, worst −₹12,415). Doubling
  alone adds ₹ but little return on ₹ paid and raises drawdown. Each of the five filters kept its sign from year 1 to
  year 2, with smaller sizes (OR width −31.4 % → −2.4 %). Re-picked on year 1 only (9 buckets) and applied to year 2:
  +4.3 % → +7.0 % on ₹ paid, 54 of 131 trades kept.
- 2026-11-04 · G1-F forward track added (the user: "Yes, add G1-F"): same trades as G1, skipped on day-1 gap ≥ +0.3 %,
  range width 0.5-0.8 %, VIX ≥ 17 (all from the 1-second file at the signal; the previous close from the previous
  file). `scanner/s3_g1_forward.py` reports both tracks; 6 tests. Page section "Second track".
- 2026-11-04 · G1 / G1-F live paper (the user: "make this live in the website ... the same as how the s1 do"):
  `server/g1_live.py` (G1Trader: 1-minute NIFTY bars from the stream, opening range, first breakout, ask in at the
  minute after the signal, 50 % stop on the bid, out at the next 09:16 bid; restart seeds bars from the recorder file),
  ticked in the fast loop after the recorder; own ledger `data/g1_ledger.json` (git-ignored); `/api/index/g1`;
  `/index` page shows today's status, the open position, trades and the Pods table. `G1_PAPER` switch. 5 tests
  (`tests/test_g1_live.py`); full suite green. Previewed locally with a demo ledger (desktop and phone width).
- 2026-11-04 · Near-expiry buying (the user: "trade on the near expiry ... capture the trade more than 100%"). Kotak Neo
  docs checked: buying near expiry is allowed through the API (NIFTY cash-settled; stock options: delivery margin from
  4 sessions out, full margin from 12:00 on expiry day within 3 % of the price); our own `ALLOW_LOTTERY` /
  `BLOCK_EXPIRY_DAY_ENTRIES` block it. Max-up study (`scanner/near_expiry_maxup.py`, `data/results/near_expiry_maxup.md`,
  `near_expiry_maxup_2026-11-04.xlsx`; descriptive, in-sample): NIFTY 09:20 buys 0-4 sessions out touch +100 % in 30-36 %
  (calls) / 41-53 % (puts); stock options (closes only) 7-24 % / 10-29 %. Held to expiry the median is −100 % everywhere;
  NIFTY calls −19 to −32 % a trade, stock calls −27 to −50 %; "sell at +100 %" is worse than holding (it caps the
  +500 % tail). No rule chosen; a near-expiry build needs a direction signal on its own pre-registered page.
- 2026-11-04 · Near-expiry signal screen (the user: "find the signal"; `scanner/near_expiry_signals.py`,
  `data/results/near_expiry_signals.md`, `near_expiry_signals_2026-11-04.xlsx`). S3 test window only (entry days
  2024-10 → 2025-09), NIFTY 09:20 buys 0-4 sessions out, net of charges; 9 entry-time features x terciles = 108 cells.
  No positive cell reaches t 2 (best +68.9 % held, t 1.26); each is carried by its 3 best days (calls: 16-17 Apr,
  15 May 2025), without them 24 of 25 turn negative. Strong avoids: puts with VIX > 15 (−66 %, t −7.4), puts after a
  5-day rise / above the EMA (−53 to −55 %, t −4.2 / −4.3). Holdout not used. Only lead: G1's trades 1-3 days to expiry
  +5.6 % / +19.2 % by half (4-5 days +9.4 % / −4.6 %), t 1.7 pooled, in-sample.
- 2026-11-04 · **Near Tighty (NT), its own part** (the user: "keep this as a seperate rule , i will name it as a near
  tighty"). `strategies/NT_near_tighty.md` pre-registered; `server/nt_live.py` (G1's trader with a 1-3-sessions-to-
  expiry condition, own ledger `data/nt_ledger.json`, own alerts), `server/nt_pages.py` + `templates/near_tighty.html`
  → `/near-tighty`, `/api/near-tighty`; links from the Results and S2 pages. `server/g1_live.py` gained class
  attributes and three hooks (`entry_skip`, `entry_note`, `tracks`) so a second strategy reuses it; G1 behaves the
  same (its 5 tests pass). `NT_PAPER=true` by default. 5 tests (`tests/test_nt_live.py`).

### 2026-11-05: independent expiry research done; XP expiry-day straddle forward log live
- The user's brief: find expiry patterns that are known before the move. `expiry_research/` holds an independent
  study: no S1/S2/S3 inputs, 2018 → 2026 data. The user approved using all years for this project.
  - Steps: data audit; an expiry calendar checked against NSE / SEBI circulars; leak-free daily panels; a split
    fixed in advance (discovery 2018-22, validation 2023-H1 2024, sealed final Jul 2024 →).
  - Agents: five independent research agents, each with a skeptical reviewer.
  - Tests: about 34,000.
  - Result: **no direction edge** at D-2, after the close or at 15:15. Gaps, PCR, max pain, candles and ML are all at
    chance level for direction. **Size is predictable** (a 5-day fall, call / put OI walls far apart, straddle per
    √days to expiry): 11 of 13 size rules passed the one-time final test. But it is volatility clustering that a VIX
    model matches, and a long NIFTY ATM straddle on those days loses net.
  - Expiry-day same-day straddle: −7.2 % held to 15:15, though max up was +53 % mean / +27 % median and 21 % of days
    reached +100 %.
  - Report: `expiry_research/reports/FINAL_RESEARCH_REPORT.md`. Commit 7d47ae69e.
- The user, "Test do it" → "Both": **XP forward log**, pre-registered in `expiry_research/FORWARD_TEST.md`.
  - Trade: on NIFTY expiry days, buy the same-day ATM CE + PE at the 09:16 asks. Sell at a +20 % target on the
    bids, else at 15:15; hold-to-15:15 is logged alongside.
  - Gate: 40 expiry days.
  - Code: `server/xp_live.py` (own ledger `data/xp_ledger.json`), `/api/index/xp`, an XP section on `/index`,
    `XP_PAPER=true`. 5 tests. A log only: no orders; S1 / G1 / NT untouched.
  - Commit 01d0602c1, deployed to the VM after the close on 2026-11-05. First possible log: Tue 2026-11-10.

### 2026-11-06: G1-F made the main track (user: "make the g1-f as main")
- `/index` now leads with G1-F; G1 is shown as the baseline (Pods table order: "G1-F (main)", "G1 (baseline)").
  The buy alert says whether G1-F counts the trade. The ledger, the rules, the filters and both 30-trade gates are
  unchanged. Paper only. Strategy page, DECISIONS and this log updated.

### 2026-11-06: G1 / G1-F live exit changed to the next session's close (user; 50 % stop kept)
- `server/g1_live.py`: `HOLD_TO_CLOSE` (G1 True, Near Tighty False so NT keeps its 09:16 exit): sell at the best bid at the
  first quote from 15:29 of the next session; a missed close sells at the first bid of the following session. 6 G1 tests +
  5 NT tests pass. Strategy page, DECISIONS and the /index note updated. Deployed after the close (server clock, not the PC's).
- Same day: max up after entry with no exit for G1 / G1-F, SENSEX puts and the call mirror in `g1_research/`
  (commits 23892d7d0, 07ade1de4).

### 2026-11-07: calendar fix, weekend special sessions for the index programs (user: "do calender fix")
- NSE sometimes holds a full Saturday / Sunday session (Budget Sunday 1 Feb 2026; 2024-01-20 and 2025-02-01 were Saturdays).
  The server calendar counted weekdays only, so G1 / G1-F, NT, XP and the NIFTY recorder would have idled on one.
- `server/sessions.py`: `is_index_session(d)` = a normal session OR an announced full weekend session
  (`SPECIAL_SESSIONS` env or `data/special_sessions.json`, empty now); a holiday always wins. Used by `g1_live.py`
  (so NT too), `xp_live.py` and `index_recorder.py`. `is_session` is unchanged, so S1 / S2 timing and fills are not
  touched. The one-hour evening Muhurat session (Sun 8 Nov 2026) is not listed: G1's 09:15 range does not fit it, and
  8 Nov stays a holiday in `data/nse_holidays.json`.
- 5 new tests (`tests/test_special_sessions.py`, one Saturday G1 test); the whole suite passes. To use it: add the date
  to `data/special_sessions.json` once NSE announces a weekend session.
- Also noted: Tue 10 Nov 2026 is a holiday, so the NIFTY weekly expiry moves to Mon 9 Nov; the XP log's first day is
  Mon 9 Nov (it reads the expiry from the option list), not Tue 10 Nov as first written.

### 2026-11-07: handoff for the index chat
- `HANDOFF_INDEX_G1.md` written (state, house rules, live system, research results, open items); pointer added at the top of `HANDOFF.md`.

## 7 Nov 2026 (index chat): breakout score 0-7, history check
Pre-registered g1_research/SCORE_PREREG.md, then ran scripts/g1_score.py on the 259 history signals. Result (SCORE_RESULT.md): the score does not rank max up (rho +0.06 discovery, +0.09 validation, high vs low p 0.25) = Rejected as a predictor; it stays a record only (no filter, no size). Hidden: prev 5-day and EMA20 items overlap (0.59), two items point the wrong way, hump shape (3-4 points best). Nothing changed live.

## 7 Nov 2026 (index chat): breakout score wired live, record only
server/g1_score.py + g1_live.py: every G1 signal is stamped with score 0-7, score %, percentile (history 259 + live so far) and the running average; kept on the day record and the trade; added to the buy alert. It never gates a trade; any failure is swallowed. Near Tighty is not scored (SCORE=False). Daily closes for the two trend items come from Upstox v3 day candles (checked on the VM: matches history, 0.287 / -0.778). Deployed Sat 7 Nov 18:19 IST (ed98cb1ef), all endpoints 200, PAPER=true. First live score at the first G1 signal (Mon 9 Nov earliest).
- 2026-11-05 · S3 N1 pre-registered (`strategies/S3_N1_near_expiry_orb.md`) and its runner `scanner/s3_n1.py`
  (forward from 2026-11-06 on the recorder's bid / ask; `--history` once). History run, description only: 208 trades,
  −24.0 % a trade (t −4.63), won 19 %, expiry day −39.3 %, day before −8.2 %; stopped 75 %.
- 2026-11-05 · Expiry-day blasts (the user's SENSEX 05 Nov 79000 call screenshot, ₹12.75 → ₹309.95: "check how many have
  these happens previous"). `scanner/expiry_blasts.py`, `data/results/expiry_blasts.md`, `expiry_blasts_2026-11-05.xlsx`.
  From the 09:20 price (≥ ₹2, 0-10 strikes out, best of the day in hindsight): ≥ 10x on 14 of 108 NIFTY and 15 of 107
  SENSEX expiry days (Oct 2024 → Oct 2026), ≥ 20x on 7 each. Needs a ≥ 1 % one-way index move after 09:20 (0 of 80
  quiet days, 12 of 16 days ≥ 1.5 %). Of 29 10x days, 9 still ≥ 10x at 15:15, 10 below the 09:20 price. Daily
  bhavcopy 2018 →: NIFTY 58 / BANKNIFTY 58 expiry days with an option ≥ 10x high/open; close ≥ 20x the previous close
  on 11 / 10 days.
- 2026-11-06 · Expiry blasts at 2x (the user: "Check for 2x"). Best option of the day ≥ 2x from 09:20 on 87 of 108 NIFTY
  and 84 of 107 SENSEX expiry days (every ≥ 1 % one-way day; 58 % of 0.25-0.5 % days). One fixed option doubles on
  30-49 % of days but is still ≥ 2x at 15:15 on 5-23 %; "sell at 2x else 15:15" calls −8 to −58 %, puts +8 % ATM to
  −75 % far out, before charges. `data/results/expiry_blasts_options.csv`, sheet "2x by strike".
- 2026-11-06 · Expiry-day profit in ₹ (the user: "how much profit we are taking from it"). `scripts/expiry_blasts_pnl.py`,
  sheet "Profit (₹)": ₹10,000 into one option at 09:20 every expiry day, Oct 2024 → Oct 2026, slippage + charges.
  Sell at 2x else 15:15 loses on 14 of 16 index / side / strike cells (NIFTY 2-out call −₹2.89 lakh on 107 trades,
  SENSEX −₹1.18 lakh); only ATM puts positive (+₹64k NIFTY, +₹69k SENSEX; a period effect). Call + put every day loses
  under every rule. The hindsight ceiling (sold at the exact top) would be +₹11-28 lakh per cell.
- 2026-11-07 · Near Tighty targets (the user: "show me the 2x, 3x etc which makes the good returns"), in
  `near_tighty_research/` (`reports/NT_TARGETS.md`). History, 160 NT trades, 50 % stop kept: sell at next 09:16 with no
  target +12.6 % (t 1.73, +₹1.08 lakh); 5x +12.0 %, 3x +7.9 %, 2x +4.9 %, 1.5x −3.8 %: a lower target gives money back.
  Top 5 trades make more than the total (mean +3.1 % without them). Next 09:16 beats the next close for NT (+12.6 % vs
  +5.7 %; stop hit 42 % vs 61 %). Nothing changed live.
- 2026-11-08 · Near-expiry research, its own part (the user: "from our finding for the other chat which method get good
  result, and keep this as another part of search for the max"): `near_expiry_research/` (`FINDINGS.md`,
  `results/method_scoreboard.csv`, README index). Only the downside opening-range put family is positive (G1-F best: +18.3 %
  t 2.73, +100 % reached by the next close on 38 %; Near Tighty +12.6 %; G1 +8.4 %), all in-sample; buying by days to
  expiry, 09:20 features, expiry-day blasts, N1 (−24 %), the independent expiry study and the G1 add-ons give nothing.
  Live ledgers checked 2026-11-08: 0 trades booked (5 and 6 Nov were upward breakouts). No live change.
- 2026-11-08 · Near Tighty on SENSEX (the user: "SENSEX ... put compute for this", then "this is near tighty why the g1-f is
  here"): `near_tighty_research/reports/NT_SENSEX.md`. G1-F is the index chat's, so it is not used: Near Tighty rule only
  (1-3 sessions to expiry). SENSEX NT, 162 trades, sold next 09:16 with no target: +15.2 % (t 2.29, +₹1.74 lakh at lot 20,
  halves +19.0 / +11.9); NIFTY NT +12.6 %. Max up ≥ +100 %: 25 % by next 09:16, 44 % by next close. History only; nothing
  trades SENSEX live.



## 8 Nov 2026 (index chat): score methods search
Pre-registered 10 ways to build the score (SCORE_METHODS_PREREG.md), fitted on discovery, read once on validation, plus walk-forward and a selection check. None passes (best M2 rho +0.16, p 0.034 alone but 0.126 after 10 tries; walk-forward about 0). Result: SCORE_METHODS_RESULT.md. Score stays a record only.

## 8 Nov 2026 (index chat): formation patterns, one at a time
Pre-registered 28 price-shape features (FORMATION_PREREG.md), 53 single rules, BH 10 %. 0 candidates (best q 0.67); the best two fell to chance on validation. FORMATION_RESULT.md. Nothing changed live.
- 2026-11-08 · Near Tighty, 2025-10 → present (the user: "get the result between the year of 2025 oct to present"):
  `near_tighty_research/reports/NT_OCT2025_ON.md`. Sold next 09:16, no target, 50 % stop: NIFTY 78 trades +19.4 % (t 1.71,
  +₹77.8k), SENSEX 87 trades +11.9 % (t 1.30, +₹82.1k); +100 % reached by the next close on 40 % / 45 %. Earlier period
  NIFTY +6.0 %, SENSEX +19.0 %. Not independent of the 1-3 session cut; nothing live changed.
- 2026-11-08 · Near Tighty R-multiples (the user: "check the R value"): `near_tighty_research/results/nt_r_multiples.csv`. 1R = the
  50 % stop. NIFTY + SENSEX (322 trades, sold next 09:16, no target): expectancy +0.28R (t 2.31), won 43 %, average win +1.85R,
  average loss −0.90R, payoff 2.05, break-even win rate 33 %, profit factor 1.54; 36 % of trades end worse than −1R (gap through
  the stop), worst −1.81R, best +9.75R; without the 5 best +0.17R. Oct 2025 → now (165): +0.31R, PF 1.57. History only.



## 8 Nov 2026 (index chat): G1 follow-through on NIFTY spot, five years
Pre-registered UNDERLYING_PREREG.md; 638 signals from 2021-10 (spot data starts Oct 2021, not 2018). Q0: follow-through vs same-minute baseline +0.06 ATR (p 0.11-0.14, not significant). 78 single rules over 40 features: 0 candidates (best q 0.43). UNDERLYING_RESULT.md. No live change.

## 8 Nov 2026 (index chat): FII/DII positions, news tone, heavyweights vs G1 follow-through
Pre-registered EXTERNAL_PREREG.md; fetched NSE participant OI (1,280 sessions) and GDELT news tone (public); heavyweights from data/eod2. 54 single rules on 638 signals: 0 candidates (best q 0.105). FII/DII cash flows are not available historically (gap). Raw data git-ignored (re-fetch with fetch_external.py). EXTERNAL_RESULT.md.

## 8 Nov 2026 (index chat): drift-free FII/DII positions
EXTERNAL2_PREREG.md: 16 normalised features, 32 rules. 1 candidate (FII futures one-day change, q 0.08); failed validation (35 vs 28 %, p 0.28) and confirmation (37 vs 37 %). Nothing passes. EXTERNAL2_RESULT.md.
- 2026-11-08 · Near Tighty on SENSEX in live paper (the user: "Add sensex"): `NearTightySensexTrader` (own ledger
  `data/nt_sensex_ledger.json`, `/api/near-tighty/sensex`, second section on `/near-tighty`), rules pre-registered in
  `strategies/NT_near_tighty.md`. The server only knew NSE instruments, so `server/upstox.py` loads SENSEX contracts from one
  read-only call (`GET /v2/option/contract`, once a day, background thread); the trader subscribes BSE_INDEX|SENSEX and ATM ± 6
  puts of 2 expiries from 09:00. G1 trader made index-agnostic (class attributes + `subscribe` hook), G1 / NIFTY NT unchanged.
  Tests added (`tests/test_nt_live.py`). Deployed after the close (see the next entry).
- 2026-11-08 12:53 IST (server clock, Sunday): Near Tighty SENSEX deployed to the VM (commit 9d9a937cc), service active, new route
  answers (401 = login), no errors in the log. Not yet verified live: the SENSEX contract load (`Upstox SENSEX option contracts: N` in
  the journal) happens on the first session day from 09:00 (Mon 2026-11-09); first possible SENSEX trade Thu 2026-11-12.
- 2026-11-08 · Correction and check for Near Tighty SENSEX: SENSEX expires Thursdays and 10 Nov is a holiday, so Mon 9 Nov is 2 sessions
  from the 12 Nov expiry: the SENSEX track can trade on Mon 9 Nov and Wed 11 Nov (Thu 12 Nov is 5 sessions from the next expiry: no
  trade). The earlier "Thursday at the earliest" was NIFTY's calendar. A one-time read-only check is scheduled for Mon 2026-11-09 09:20 IST
  (scheduled task `check-nt-sensex-feed-mon-9-nov`): SENSEX contracts loaded, subscriptions, ledger status.


## 8 Nov 2026 (S1 chat): results-page trade pages, Arm A / B live tables, gap column; today's-book fix live; fade carry closed
Paper buys wait for today's book (4e2ce3e8, live; first real test Mon 9 Nov 09:15). Results page: design pass, motion, a row opens its own trade page with the best-bid chart and after-sale hour, Arm A / B tabs with live tables and filters, Won / Lost on open positions, Gap open column (definition is an assumption, unconfirmed), /api/paper/path and /api/paper/gaps; VM at 32891bb9. Fade profit-target carry FAILED (-8.2 % vs +2.2 %). New link https://3-109-99-56.sslip.io (Funnel link was down). Details in HANDOFF.md "1-8 Nov 2026".

## 9 Nov 2026 (index chat): FII/DII positions vs NIFTY next day, all sessions
EXTERNAL3_PREREG.md: 1,228 sessions, 64 rules. Direction: nothing. Size: retail (Client) index-futures net high vs its 60-session past gives more big-move days (42/29, 34/22, 33/26 %; confirmation p 0.051), no pass by the plan. EXTERNAL3_RESULT.md.

## 9 Nov 2026 (index chat): score board on /index
The 0-7 score is now a board on /index: score, %, band, percentile, running average, the strong points (what scored, with its value), the same on every trade row and in the sell alert, and a max-up-by-band table (G1-F and G1). API /api/index/g1 carries score_meta and tracks[].bands. Record only. Deployed Mon 9 Nov 00:23 IST (23e55edb2, before the session); all endpoints 200, PAPER=true, no errors. First scored signal: today at the earliest.

## 9 Nov 2026 (index chat): verification of public option-buying claims
VERIFY_PREREG.md (fab94a8b5, before numbers) -> VERIFY_RESULT.md. ATM vs ITM on G1: no strike beats ATM per rupee at risk (ITM = more wins, smaller losses, fewer +100 % runs). Call mirror held overnight LOSES at every strike (ATM -10.8 % a trade). Zerodha ORB on premium: -1.1 %, win 39 % (not their 48 %), negative every year. Forum 2 %/2 %: negative every year. 30-min ORB bot: loses gross and net. 11.5-year trail rule: least bad, still negative intraday. Nothing live changed.
- 2026-11-10 · Near Tighty moved onto the /index page (the user: "I don't want a seperate page ... keep it in the index page itself"):
  two sections ("Near Tighty · NIFTY", "· SENSEX") + rows in the Pods table; API `/api/index/nt`, `/api/index/nt_sensex`; `/near-tighty`,
  `server/nt_pages.py`, `templates/near_tighty.html` and the nav links removed. Ledgers and rules unchanged. Also: first live SENSEX
  trade 2026-11-09 (SENSEX 12 Nov 80700 PE, ₹714, lot 20, open over the 10 Nov holiday; sells Wed 11 Nov 09:16 or at the 50 % stop).

- 2026-11-10 · Arm B longer-hold exits (H8, H11, S8) and NIFTY test, pre-registered in `strategies/S1_armb_hold_and_nifty.md`, run once
  (`scanner/armb_hold_and_nifty.py`, `data/results/S1_armb_hold_and_nifty.md`). Part 1: no variant passes (2025-26 means -19 %, -19 %, -7 % against
  the live exit's -15 %; 2023-24 H8 +9.7 %, H11 +1.3 %, S8 +16.1 %, all t < 1). Part 2: net % tracks the NIFTY window return in every group
  (corr 0.2-0.4); the flat-NIFTY intercept is <= 0 or its 95 % interval includes 0 for arms A and B; the live S1 gain since 28 Oct (NIFTY +10.3 %) is that pattern.
  2023-24 here = events from 2023 only (2021-22 events not on this PC). Nothing live changed.
- 2026-11-10 · S1 NIFTY-above-50-day-average filter, pre-registered (`strategies/S1_nifty_regime_filter.md`), run once (`scanner/nifty_regime_filter.py`,
  `data/results/S1_nifty_regime_filter.md`): fails. Kept trades: arm A -12.4 % (2023-24) and -14.6 % (2025-26); arm B +2.4 % (t 0.07) and -8.2 %.
  In 2023-24 the dropped trades did better than the kept ones (arm B +97 % on 12). The trend filter does not select winners. Nothing live changed.

## 10 Nov 2026 (index chat): ATM vs ITM added to the research docs
Written into g1_research/README.md and strategies/S3_G1_put_overnight.md (strike stays ATM; ITM = more wins, smaller typical loss, fewer big doubles, about twice the capital, no better return per rupee). Result file: VERIFY_RESULT.md.

## 10 Nov 2026 (index chat): live-style replay from Oct 2024
Results of the live rule replayed on history (ATM put, next close, 50% stop, 1 lot, engine fills and charges): G1-F 154 trades +Rs 2.47 lakh (+Rs 2.13 lakh at 2x costs), win 41%, avg +19.7%, t 2.41, max drawdown -Rs 41.6k, 7 of 23 months negative; passes its 30-trade gate checked at 60, 90, 120, 150 trades (not at 30). G1 259 trades +Rs 40k (-Rs 13k at 2x), t 0.94, drawdown -Rs 115k, never passes. In-sample. Trade list: g1_research/results/g1_live_replay_trades.csv.
- 2026-11-10 · S1 arms A/B redone on 1-minute candles (user: daily-candle tests not accepted), pre-registered in `strategies/S1_armab_minutes.md`, run once
  (`scanner/armab_minutes.py`, `data/results/S1_armab_minutes.md`; candles from the `stock-options-probe` workflow, `S1_v10_bandarmab2_minutes.csv`, local only).
  Contracts expiring Oct 2024 onward only (Upstox has no earlier expired stock-option minutes). Entry 09:16 open + 1 tick, a mean 7.2 % dearer than the
  daily VWAP entry; 75 contracts had no 09:16 trade and are dropped. Live rule on closes: arm A -24.4 % (t -2.2, n 140), arm B -19.1 % (n 55);
  with an intraday 50 % stop worse (A -28.8 %, B -31.8 %). H8, H11, S8 all <= 0 or t < 1. No variant passes. Also committed the Arm B hold test's max up/dip columns.
- 2026-11-10 · S1 fade live rule re-tested on every contract with 1-minute candles (user's request, `scanner/fade_minutes_retest.py`,
  `data/results/S1_fade_minutes_retest.md`): 339 trades (of 870; the rest have no minutes), entry 09:16 open + 1 tick. v12 (live) +2.86 % a trade,
  t 1.79, win 55 %, +1.75 % without the top 3; v10 hold-to-15:19 +3.88 %, t 0.78, median -18.9 %. Positive in both halves under v12 but not significant. Matches the earlier realistic-entry studies.
- 2026-11-10 · What the fade's 50-lot rule changed (user's question), pre-registered `strategies/S1_fade_novolume.md`, `scanner/fade_novolume_test.py`,
  `data/results/S1_fade_novolume.md`: removing the rule changes the strike for 19 of 486 signals and adds 3 more (22 of ~489, 4.5 %). Minute fetch 20/22
  (NAUKRI, SONACOMS: no candles). None of the 20 new picks has a 09:16 candle (no trade at the open), so none can be entered at the pre-registered 09:16 price;
  old picks for the same signals: 6 testable, 5 of 6 also thin. No evidence the skipped options would have been buyable at the open. Nothing live changed.
- 2026-11-10 · Fade volume rule at 100 lots instead of 50 (user's request), pre-registered `strategies/S1_fade_vol100.md`, `data/results/S1_fade_vol100.md`:
  14 of the 486 picks at 50 had < 100 lots; 9 change strike (all 9 minute-fetched, all had a 09:16 candle), 5 signals drop out (4 had no 09:16 trade
  anyway; DELHIVERY -24 % v12). New strike vs old on the 4 comparable days: v12 +22 % vs +44 %, v10 -8 % vs +26 %: 4 trades, no conclusion. The 339-trade live-rule
  result (+2.86 % v12) is unchanged by dropping the 5 signals (only 1 of them is in it). Nothing live changed.
- 2026-11-11 · Nearer/farther strike than the walk's pick (user's request), pre-registered `strategies/S1_strike_neighbours.md`, `scanner/strike_neighbours.py`,
  `data/results/S1_strike_neighbours.md` (minute candles; fetch 1,265/1,303 fade, 540/545 Arm A/B). Fade (326 trades): the pick (+3.4 %, t 2.16) beats the
  neighbours; nearer strikes -2.5 % / -2.0 % paired, farther +0.5 % / +2.0 % (t 0.5 / 1.7): no offset passes. Arm A/B: the -2 strike passes the pre-registered rule on 9 pairs
  (+15.6 % paired, t 3.0, own mean +43 %), the -1 strike improves by +8.4 % (t 2.9) but its own mean stays -24 %; farther strikes are worse. Only 9 / 22 pairs: the dearer
  strikes are mostly outside the Rs 8,000 lot band, so this is a selection of cheap-lot stocks. No shadow tag made. Nothing live changed.

## 2026-11-11 · S1 strike choice, 09:15 volume rule, next strike (fade v12 and arms A / B on 1-minute candles)
Pre-registered `strategies/S1_strike_choice_minutes.md`; `python -m scanner.strike_choice_minutes run` -> `data/results/S1_strike_choice_minutes.md`.
- **Which strike (fade, v12, 401 signals):** no strike beats the walk's pick (+3.6 %, +Rs 1.08 lakh). Paired difference: ATM -0.6 points (t -0.6), 1 closer -0.2, 1 further -1.7, 2 further -0.8, ITM1 -0.7, ITM2 -2.5 (t -2.2); 3 further +1.7 (t 0.7). ATM and ITM lots are over Rs 8,000 in 84-93 % of trades.
- **09:15 volume rule instead of the whole-day 50 contracts:** train picks >= 1 lot; test +3.17 % vs today's +3.82 %. Changes about half the picks; no gain.
- **Next strike when the pick has no 09:16 trade:** fade 43 of 59 found, mean -1.7 % (t -0.4), lowers the total. Arms A / B: 17 / 9 trades found, all variants lose; the arms stay failed.
- One signal was in the F&O ban on its day (RBLBANK 2025-10-20), dropped. Minute files stay out of git (artifacts of the GitHub fetch).

## 11 Nov 2026 (index chat): 1-minute data audit
g1_research/DATA_AUDIT.md: spot 1,238 of 1,240 sessions complete (2 partial in Nov 2021), no duplicates / OHLC errors / zero prices; VIX clean; options present and consistent on all 259 G1 days (entry bar 259/259, gaps <= 1 min). Found: index feed is flat 15:15-15:28 since 3 Aug 2026 (same in the live recorder: NSE feed, not an error); does not affect G1. No result changes.
- 2026-11-11 · Fade entry 09:15 vs 09:16 (user's request), pre-registered `strategies/S1_fade_entry_0915_0916.md`, `scanner/fade_entry_time.py`,
  `data/results/S1_fade_entry_time.md`. Minutes (285 fade trades buyable at both): live exit E15 +4.1 % vs E16 +3.8 %, paired +0.3 % (t 0.08), halves -5.8 / +5.7;
  hold-to-close E15 -4.0 % worse (t -1.5); the 09:15 open is on average +16 % (median +4 %) dearer; 09:15 candle range median 47 %. Seconds (26-30 Oct, 23 trades, ask/bid):
  every entry second loses, 09:15:01 -11 % vs 09:16:00 -11.5 %, 09:16:30 -6.7 % (noise); spread paid ~10 %. Neither shown better; no change to the live entry.
- 2026-11-11 · Fade exits v10 / v11 / v12 side by side on minute and second data (`scanner/fade_exit_versions.py`, `data/results/S1_fade_exit_versions.md`, descriptive):
  minutes, 314 trades: v10 +3.4 % (t 0.7, win 40 %, median -18 %), v11 +4.2 % (t 1.2, win 26 %, median -21 %), v12 +3.4 % (t 2.2, win 56 %, median +5.8 %, both halves positive); paired
  differences all t < 0.3. Seconds (23 live trades, ask/bid): all three lose; v11 worst at 09:15:10 (win 6 %), v12 least bad at 09:16:00 (-11.5 %). Same average, v12 steadier. No change.
- 2026-11-11 · Fade v12 max up / dip while held and after the sale on minute candles (user's request; `scanner/fade_v12_maxup.py`, `data/results/S1_fade_v12_maxup.md`, descriptive):
  314 trades: held max up mean +24 % / median +17 %, held max dip -15 / -14; after the sale the option peaks at mean +66 % / median +37 % the same day (day high +71 / +44), ends the day at +5 / -17 %;
  stop exits (124) held +5 % up, dip -28 %; trail exits (190) held +36 % up and sold at +22 %, after-sale peak +88 %. 7 trades reached +100 % while held, 62 after the sale / on the day.
  Later sessions (carry candles, 312 trades): peak mean +141 %, median +54 %, >= 100 % in 128 trades. Candle highs, upper bounds on a bid.
- 2026-11-12 · `scanner/real_vs_paper_fills.py` (+ `tests/test_real_vs_paper_fills.py`, 4 tests): compares the user's REAL broker fills (a CSV of date, time, tradingsymbol, side,
  qty, price, typed in or exported from the tradebook) with the paper account's fills; reports the cost (% worse than paper), the seconds between the fills and partial fills. Places no orders;
  live trading was not switched on. Run: `python -m scanner.real_vs_paper_fills <paper_ledger.json> <real_fills.csv>`.

## 12 Nov 2026 (index chat): G1-C (call option buying, paper) set up
strategies/S3_G1C_call_overnight.md (rules written first, 01c75b7ea; history NEGATIVE disclosed) -> server/g1c_live.py (G1CTrader: OPT = CE, no filters, no score), G1Trader now takes the option side as a class attribute (G1 / G1-F / Near Tighty unchanged). Own ledger data/g1c_ledger.json, API /api/index/g1c, /index section + Pods row, G1C_PAPER env (default on). Tests tests/test_g1c_live.py. Deployed Thu 12 Nov 17:49 IST (1d46d134e), all endpoints 200, PAPER=true. First possible trade: Fri 13 Nov.

## 12 Nov 2026 (index chat): XP on 1-minute history
g1_research/scripts/xp_history_minute.py (107 NIFTY expiry days, Oct 2024 - Oct 2026, engine fills and charges): max up reaches +100 % on 21 %, mean +54 % / median +30 %; the XP rule (+20 % target else 15:15) wins 57 % but averages -11.0 % (t -2.70), -Rs 1.13 lakh for 1 lot, 13 of 107 days at or below -72 % (the live day was -72 %); hold to 15:15 -5.3 %. XP loses in history on both halves. No live change.

## 12 Nov 2026 (index chat): minimum breakout size
DEPTH_PREREG.md (+ Amendment 1) -> DEPTH_RESULT.md: requiring the break to be X % beyond the range does not help (0 of 12 tests; median depth is only 0.017 %). For puts the tiniest breaks did best (kept worse than dropped, t -2.71, suggestive only after 12 tries); calls no effect. Live rule unchanged.

## 13 Nov 2026: Claude Code workflow, research infrastructure and validation tests (approved by the user)
Added (new files only, no production code changed): CLAUDE.md (about 500 tokens: layout, read-first list, research rules, clock, deploy, reply style); docs/research/{README.md,SOURCES.md,experiments.csv,VALIDATION_INVENTORY.md} (sources list, 16-row run registry back-filled from git, validation inventory with known production differences); tests/test_validation_lookahead.py and tests/test_validation_execution.py (32 tests: look-ahead property, closed minutes, entry timing, live vs history signal and stop parity, edge cases); docs/CLAUDE_CODE_CHEATSHEET.md; and, local only (.claude/ is git-ignored): .claude/skills/deploy-vm, .claude/skills/research-loop, .claude/agents/research-verifier. Full suite: 794 passed. Auto-compact stays OFF (the user). No production behaviour changed; differences found are documented in VALIDATION_INVENTORY.md.

## 13 Nov 2026: follow-ups approved by the user ("do all")
(1) .gitignore now tracks .claude/skills and .claude/agents (deploy-vm, research-loop, research-verifier committed); data/g1c_ledger.json ignored like the other ledgers. (2) Stale preview entries removed from the local .claude/launch.json. (3) Unused connectors switched off for this and new sessions: Figma, Google Calendar, Google Drive, BigQuery (plugin servers cannot be toggled from a session; the user can disable them in the app). (4) STT is now versioned by trade date: server/charges.py STT_HISTORY and leg(..., on=date); scanner/s3_engine.py passes each leg's own date. Live and every other caller pass no date and are unchanged; S1 / S2 backtests not switched. Effect on the G1 replay: +Rs 861 (G1), +Rs 556 (G1-F), no verdict changes (g1_research/CHARGES_DATED_RESULT.md). Tests: tests/test_charges_dated.py (9); whole suite 803 passed. The server on the VM was not redeployed (no live change).

## 13 Nov 2026 (index chat): handoff rewritten before a manual /compact
HANDOFF_INDEX_G1.md now holds the live results (G1 -73 %, G1-C -50.75 % first trade, XP -72.5 %), the rules, research results, infrastructure added on 13 Nov, known history-vs-live differences and next steps. Auto-compact stays off.

## 13 Nov 2026: stress test and reality audit of S1 fade v12, G1, G1-F (approved by the user with 14 conditions)
Pre-registered `stress_audit/PREREG.md` (+ `AMENDMENTS.md`) at dafc8f685, freeze 13 Nov 17:48:58 IST (`FREEZE.json`); offline, nothing in production changed, sealed expiry data untouched. Report: `stress_audit/results/STRESS_REPORT.md`, trade audit `TRADE_AUDIT.xlsx`, registry E-20261113-02.
- Engine: S1 baseline reproduces exactly (339 trades, +2.86 %, Rs 68,160, t 1.79); the G1 simulator equals `s3_engine` to the rupee on 259 trades and reproduces the stored replay.
- S1 v12 has no slippage term; +2.9 % becomes +0.9 % at 1 % a side, -1.1 % at 2 %, -1.5 % with entry one candle later, -2.4 % combined. Median trade lasts 3 minutes (136 stops, 203 trails, 0 exits at 15:19); the opposite intrabar order changes 200 of 339 trades (+0.2 %); bounds -2.3 % to +5.4 %.
- G1 +5.5 % (t 0.94) falls to about Rs -3k to +6k with +1 % / 2x slippage; loses in high-VIX and high-volatility periods and 2026 H2; every same-day-exit setting is negative. G1-F +19.7 % stays positive in all stresses and 27 of 27 neighbours, but its filters are in-sample.
- Charges are small (x2: -Rs 20.7k on S1; Rs 35.03 vs 35.53: +Rs 23). Verdicts: insufficient evidence for all three; prospective holdout n = 0. No improvements applied; list in section 13 of the report awaits approval.

## 14 Nov 2026 (index chat): G1-C optimization study
Pre-registered (`g1_research/G1C_OPT_PREREG.md`, Amendment 1 adds the two gap claims from the user's notes). 240 call signals, discovery 113 / validation 127. 22 cells tested, none survives BH 10 % (best t +0.14); GAP075 too few (4). Baseline live rule in discovery: max up +100 % on 21 %, mean +74 %, median +40 %; booked -4.35 % a trade (t -0.56). Validation not opened. G1-C unchanged. Result: `g1_research/G1C_OPT_RESULT.md`.
- 2026-11-14 · S1 minute backtests re-run (identical) and extended: fetched NSE F&O files 28 Sep-13 Nov, results events 10 Aug-13 Nov, eod2 closes to 13 Nov (471/473). Arm A/B: no finished trade after 26 Sep.
  Fade extension, day 0 9-21 Oct: 15 picks, 8 buyable at 09:16, v12 -22.6 %, v10 +20 %; combined v12 +2.27 % (t 1.43). `S1_extension_oct2026.md`, `scanner/s1_extension_picks.py`, `scanner/fade_extension_test.py`, experiments E-20261114-02.

## 14 Nov 2026 (index chat): index strategy research program (19 studies)
At the user's request ("explore everything", after a pasted Master Research Report). Pre-registered `index_research/PROGRAM.md` (+ A1-A3). Studies R01-R19 on NIFTY / BANKNIFTY / SENSEX: gap-and-go, overnight / intraday drift (+ real futures), IB breakout and sweeps, Supertrend, TWAP reversion, overnight option selling, pre-event selling, next-week expiry for G1 / G1-C, VRP straddles with VIX / VoV filters, bank pairs, daily ML, intraday momentum, trend filters, short-term reversal, VIX spikes, calendar effects, index ratio, calendar straddle. 4 cells passed discovery (overnight after an up day x3, turn of the month); all failed validation. 0 candidates. Costs (about 0.035 % a futures round trip, 0.06 % after the April 2026 STT; about 3 % of credit for 1-lot option selling) exceed the edges found. Report `index_research/REPORT.md`, log `index_research/NOTES.md`, 19 registry rows. Research only; nothing live changed.

- 2026-11-14 · Gemini-handoff hypotheses for S1 Arm A and Arm B, pre-registered (`strategies/S1_armab_gemini_hypotheses.md`) and run on minute candles, arms separate: HYP-A-01 (15:20 entry) A +6.0 pts (t 1.70), B +8.0 (t 1.46); HYP-B-01 (underlying stop) A +1.7 (t 0.45), B +4.7 (t 0.48); HYP-A-02 (live 2-session expiry rule vs 10) worse (A -45.7 pts on 23 pairs, B -61.0 on 9), not significant. Holm over the three per arm: none passes. Variants stay negative. Results `data/results/S1_armab_gemini_*.md`, registry E-20261114-G01..G03. Nothing live changed.

- 2026-11-15 · Spread of stock options by time of day from the live 1-second recorder (`scanner/spread_by_time.py`, `data/results/S1_spread_by_time.md`, descriptive): first minute median 7.9 % (mean 17.1 %, 43 % of contract-days above 10 %), 09:16-09:20 median 3.8 %, 09:21 onward about 1.7-2.0 %, 15:15-15:25 median 1.9 %. Matches the live call arms (open entry mean 11.7 %, close entry 2.3 %). 5 days, one regime; registry E-20261115-S01. No rule changed.
## 15 Nov 2026 (index chat): the pasted "How Trading Really Works" post
Already-tested parts named and not re-run (breakouts, acceptance, failed breakouts, pullbacks, reversions, trend / VIX filters, squeeze). Two new tests pre-registered (A5): R20 daily swing setup (0 of 6 pass; NIFTY +0.05 %, BANKNIFTY +0.42 % a trade, not significant) and R21 ADR "don't buy extensions" on G1 / G1-C (0 of 5 pass; for calls it points the wrong way: stretched entries +30 % vs -15 %). Nothing live changed.

## 15 Nov 2026 (index chat): S1 daily-candle old data vs Oct 2024 to present vs minutes vs live
At the user's request (pre-registered `strategies/S1_daily_vs_minute_vs_live.md`, script `scanner/s1_daily_vs_minute_vs_live.py`, result `data/results/S1_daily_vs_minute_vs_live.md`). Fade same-day sale on daily candles: old data +1.4 % (t 0.37), Oct 2024 on +5.7 % (t 1.42), same sign, not significantly different, but the years swing from -7 % to +11 %. Minutes v12 +2.9 %; live v12 -5.7 % (58 trades). Matched trades correlate 0.83. Arm B flips sign (old +31.8 % quoted, recent -14.5 %). 2017-18 not available.

## 15 Nov 2026 (index chat): daily-candle studies by year, 2018-2026, Covid excluded
At the user's request: slices of saved trade files (A6, window fixed before numbers). Results in `index_research/results/Y1_by_year.md`. Most cells change sign between years; weekend / Monday / turn-of-month effects fade after 2022; the calendar straddle is negative every year. Live S1 / index strategies have no daily history before 2021 / Oct 2024, so they are not in this view.

## 16-17 Nov 2026 (index chat): index context research and GIFT Nifty data
Fetched GIFT Nifty daily settlements and combined OI from NSE IX (861 days, 10 Jul 2023 to 13 Nov 2026; `index_context_research/data/gift/`, git-ignored; urllib timed out, curl works). Unified pre-entry dataset for G1 / G1-F / G1-C / XP and 17 factors; 67 cells; 1 survivor in discovery (XP, 5-day VIX change) failed validation; no validated factor; combinations not run. Near-misses (not significant after correction): ATM IV (G1 puts better in low IV, G1-C calls in high IV) and put-call OI for G1-C. Report `index_context_research/MASTER_INDEX_REPORT.md`, commit e9cb5128e. Pre-registration was written but not committed before the run (the mission said not to commit); its hash is in the manifest.

## 17 Nov 2026 (index chat): daily-candle analogs of the index strategies, 2018-2026
At the user's request (A7, rules fixed before numbers): puts and calls on daily breakouts, the G1-F gap / VIX filters and the expiry-day straddle, real daily option prices, Covid excluded. Overlap years agree with the real minute results. Puts: -5 % in 2018-21, +3.5 % in 2022-26; calls the mirror (+4.9 % then -3.0 %); the expiry-day straddle loses in both eras (about -11 %, t -2.1 / -2.6). `index_research/results/DP_summary.md`.

## 17 Nov 2026 (index chat): proxy (model-priced) replay Oct 2021 to Oct 2026, and a VIX data fault found
Proxy replay of G1 / G1-F / G1-C / XP on NIFTY minutes with Black-Scholes prices scaled to VIX (A8). It matches the real G1 replay (correlation 0.93) but fails for XP (+8 % vs real -11 %). Proxy years Oct 2021-Sep 2024: G1 -5.3 %, G1-F -3.9 %, G1-C -2.8 % (none significant): the put edge is not there before Oct 2024. Found: the cached 1-minute VIX for 2021-10 to 2023-08 holds unrepaired rows (0.24, 3079); `index_data.load.vix_1m` repairs them. First proxy run discarded; R02 and the combination study re-run (conclusions unchanged; one R02 sentence corrected). `index_research/results/PX_summary.md`.

## 17-18 Nov 2026 (index chat): regime investigation (why G1-F does well or poorly) and approved data downloads
At the user's request, with five independent agents (data inventory, G1-F trade anatomy, regimes, GIFT overnight regimes, institutional / global / news) plus a statistical audit, coordinated here. Downloads approved by the user: GIFT NIFTY bhavcopy (06:30 open, 867 days from Jul 2023), all NSE indices, full-market breadth, Yahoo global series, FII / DII cash (third party, Dec 2025 to Nov 2026, Sep 2026 missing). Result: no market condition known before entry explains G1-F's periods with statistical support (4 nominal hits vs 1.8 expected, smallest corrected q 0.37, none consistent across both years); G1-F's outcome is set by the next-session move after entry; top 8 trades are 77 % of rupees. Leads (unproven): cash open in line with GIFT, normal vs low VIX, FII / DII divergence, G1-C after bullish run-ups. Disclosures: GIFT definition corrected to same-contract after first results; one inventory script read metadata of two prospective-window recorder files. Plan `index_context_research/regime_investigation/PREREG_REGIME.md`; deliverables `FINAL_FINDINGS.md` and six others; commit 1380e8d08.


## 2026-11-18: G1-F conditions re-tested with deduplication and skew-resistant tests (E-20261118-V2)
36 tests reduced to 23 clusters; winsorised t, permutation, Mann-Whitney, Spearman and G1 sibling pooling on Year 1: no survivor at q < 0.10 (best q 0.285 vs original 0.367; other methods >= 0.9). Plan PREREG_V2_POWER.md (12ca29fa1); results index_context_research/regime_investigation_v2/V2_RESULTS.md. No rule or data changed.


## 2026-11-18: G1-F time-stop and inverse-vol sizing (E-20261118-V3)
Year-1 audit and grid; gate chosen S_iv14 (IV-14 sizing) failed Year 2 (Sharpe 1.37 -> 1.27). Time-stop T30_0 also passed Year 1 but Year 2 left unopened (needs user decision). Plan PREREG_V3_EXIT_SIZING.md (46120f9e8); results index_context_research/regime_investigation_v2/V3_RESULTS.md. No live rule changed.

- 2026-12-09 00:26 IST. Deployed ae04d8e40 to AWS after merging the NSE file retry and index status JSON fixes. Verified eight HTTP 200 responses including /api/index/status with valid JSON, paper mode, matching backed-up ledger counts, and zero post-restart tracebacks. First scheduled run with the retry remains to be observed.

## 2026-12-10: Arm A profit capture (E-20261210-A50M, E-20261210-A50B)
Next-minute +50% and armed 20% trail research completed; low coverage and short local bid history prevent validation. No live changes. See research/arm_a_maxup/MINUTE_PROFIT_CAPTURE_RESULT.md.

## 2026-12-10: expanded Arm A profit capture from 2024 (E-20261210-A50ALL)
Replayed 242 selected paths independently under baseline, target and trail; 13 timing tests passed. Unknown baseline outcomes are not treated as unchanged. No live change. See research/arm_a_maxup/FULL_2024_PROFIT_RESULT.md.

## 2026-12-13: Arm A/B baseline daily qtmath validation (E-20261213-S1-QTMATH)
Reconstructed 459-session account series, including two special sessions; nine requested upstream CLI runs completed. All report no evidence of edge; CLI VaR prose is numerically wrong and is preserved/flagged. No live changes. See research/arm_ab_qtmath/RESULT.md.

## 2026-12-14: qtmath audit extension (E-20261214-QTMATH-EXT)
Corrected retrospective S1 endpoint screens, checked index primary baselines and recovered six missing-price replays; updated a G1-F outcome from newer source data. Incomplete research audit; no live changes. See research/full_qtmath_audit/RESULT_EXTENSION_20261214.md.

## 2026-12-14: qtmath full scoped audit
367 existing cell/screen rows: 341 computed, 20 lack historical marks, six exhaust simulated equity. Corrected 15:39 session interpretation and checked 22 held G1-F days for omitted post-15:30 stops. Full details: `research/full_qtmath_audit/RESULT_CURRENT_20261214.md`. No live changes.
