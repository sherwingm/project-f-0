"""Fixed exploratory indicators; see S1_arm_a_qtmath_multimethod_PREREG.md."""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, r'C:\Users\sherw\Downloads\quant-trading-math-main\quant-trading-math-main')
from qtmath.level09_microstructure import vwap, twap
from qtmath.level05_time_series import log_returns, autocorrelation
from scanner.armab_minutes import run_one

res = ROOT / 'data' / 'results'
base = pd.read_csv(res / 'S1_armab_minutes_trades.csv')
base = base[(base.arm == 'A') & (base.variant == 'LIVE-CLOSE') & base.excluded.isna()].copy()
details = pd.read_csv(res / 'S1_armb_hold_and_nifty_trades.csv')
details = details[(details.arm == 'A') & (details.variant == 'LIVE') & details.excluded.isna()]
base = base.merge(details[['symbol', 'entry_date', 'signal_date', 'strike', 'expiry']],
                  on=['symbol', 'entry_date'], validate='1:1')
manifest = pd.read_csv(res / 'S1_v10_bandarmab2_contracts.csv')
manifest = manifest[manifest.side == 'CE']
assert not manifest.duplicated(['symbol', 'day0', 'strike']).any()
base = base.merge(manifest[['symbol', 'day0', 'strike', 'expiry']],
                  left_on=['symbol', 'signal_date', 'strike', 'expiry'],
                  right_on=['symbol', 'day0', 'strike', 'expiry'], validate='m:1')
base['cohort'] = base.entry_date.str[:4]
base.loc[base.cohort == '2025', 'cohort'] = '2025 Apr-Dec'
bars = pd.read_feather(res / 'S1_v10_bandarmab2_minutes.feather')
bars = bars[bars.side == 'CE'].copy()
bars['d'], bars['t'] = bars.ts.str[:10], bars.ts.str[11:16]
bars = bars.sort_values('ts')
groups = dict(iter(bars.groupby(['symbol', 'day0', 'strike'])))
qb = pd.read_csv(HERE / 'q1_upstox' / 'S1_v10_bandarmq12025_minutes.csv')
qb['d'], qb['t'] = qb.ts.str[:10], qb.ts.str[11:16]
qb = qb.sort_values('ts')
qgroups = dict(iter(qb.groupby(['symbol', 'day0', 'strike'])))
qt = pd.read_csv(HERE / 'q1_2025_daily_trades.csv')
qr = pd.read_csv(HERE / 'q1_exit_replay.csv')
qt = qt.merge(qr[['symbol', 'signal_date', 'entry', 'base_return']], on=['symbol', 'signal_date'], validate='1:1')
calendar = sorted(f.stem[-8:-4] + '-' + f.stem[-4:-2] + '-' + f.stem[-2:]
                  for f in (ROOT / 'data' / 'cache').glob('fo_bhavcopy_2*.csv'))
qrows = []
for r in qt.itertuples(index=False):
    rec = dict(symbol=r.symbol, signal_date=r.signal_date, entry_date=r.entry_date, strike=r.strike,
               entry=r.entry, exit_date=None, net_pct=r.base_return, net=None, cohort='2025 Q1 reconstructed')
    g = qgroups.get((r.symbol, r.signal_date, r.strike))
    if pd.notna(r.base_return) and g is not None:
        result, _ = run_one(dict(iter(g.groupby('d'))), calendar, r.entry_date, r.expiry, 'LIVE-CLOSE')
        if isinstance(result, dict): rec['exit_date'] = result['exit_date']
    qrows.append(rec)
base = pd.concat([base, pd.DataFrame(qrows)], ignore_index=True)
out = []
for r in base.itertuples(index=False):
    rec = dict(cohort=r.cohort, symbol=r.symbol, signal_date=r.signal_date, entry_date=r.entry_date,
               status='missing baseline', base_pct=r.net_pct, base_net=r.net)
    out.append(rec)
    if pd.isna(r.exit_date) or pd.isna(r.entry): continue
    g = (qgroups if r.cohort == '2025 Q1 reconstructed' else groups).get((r.symbol, r.signal_date, r.strike))
    if g is None: rec['status'] = 'missing path'; continue
    day = g[g.d == r.entry_date]
    entry = day[(day.t == '09:16') & (day.volume > 0) & (day.o > 0)]
    early = day[(day.t >= '09:16') & (day.t <= '09:45') & (day.volume > 0) & (day.c > 0)]
    check = day[(day.t == '09:46') & (day.volume > 0) & (day.o > 0)]
    if len(entry) != 1: rec['status'] = 'missing traded entry'; continue
    if len(early) < 10: rec['status'] = 'fewer than 10 traded early candles'; continue
    if len(check) != 1: rec['status'] = 'missing traded checkpoint'; continue
    threshold = r.entry * 1.5
    if early.h.ge(threshold).any() or check.o.iloc[0] >= threshold:
        rec['status'] = 'already hit +50%'; continue
    later = g[(g.volume > 0) & (g.h > 0) &
        ((g.d > r.entry_date) | ((g.d == r.entry_date) & (g.t >= '09:46'))) &
        ((g.d < r.exit_date) | ((g.d == r.exit_date) & (g.t <= '15:19')))]
    cutoff = g[(g.d == r.exit_date) & (g.t == '15:20') & (g.volume > 0) & (g.o > 0)]
    if later.empty and cutoff.empty: rec['status'] = 'missing later candles'; continue
    peak = max(later.h.max() if len(later) else -np.inf, cutoff.o.max() if len(cutoff) else -np.inf) / r.entry - 1
    prices = early.c.to_numpy(dtype=float)
    returns = log_returns(prices)
    ac = autocorrelation(returns, 1) if np.std(returns[:-1]) > 0 and np.std(returns[1:]) > 0 else np.nan
    rec.update(status='measured', peak_pct=100*peak, hit=bool(peak >= .5),
               above_vwap=bool(check.o.iloc[0] > vwap(prices, early.volume.to_numpy(dtype=float))),
               above_twap=bool(check.o.iloc[0] > twap(prices)),
               positive_autocorr=(bool(ac > 0) if np.isfinite(ac) else None),
               low_volatility=bool(np.std(returns, ddof=1) <= .05))

frame = pd.DataFrame(out)
frame.to_csv(HERE / 'qtmath_multi_results.csv', index=False)
summary = {}
for cohort in ['2024', '2025 Q1 reconstructed', '2025 Apr-Dec', '2026']:
    part = frame[frame.cohort == cohort]
    measured = part[part.status == 'measured']
    info = dict(coverage=dict(Counter(part.status)), signal_dates=int(measured.signal_date.nunique()), methods={})
    if len(measured):
        info['peak_hits'] = {str(n): int(measured.peak_pct.ge(n).sum()) for n in [50, 100, 200]}
        info['peak_mean'] = float(measured.peak_pct.mean()); info['peak_median'] = float(measured.peak_pct.median())
        info['baseline_mean'] = float(measured.base_pct.mean()); info['baseline_median'] = float(measured.base_pct.median())
    for method in ['above_vwap', 'above_twap', 'positive_autocorr', 'low_volatility']:
        d = measured[measured[method].notna()]
        a, b = d[d[method] == True], d[d[method] == False]
        yes, no = int(a.hit.sum()), int(b.hit.sum())
        p = float(fisher_exact([[yes, len(a)-yes], [no, len(b)-no]]).pvalue) if len(a) and len(b) else None
        info['methods'][method] = dict(yes_hits=yes, yes_n=len(a), no_hits=no, no_n=len(b), p=p)
    vals = [(v['p'], k) for k,v in info['methods'].items() if v['p'] is not None]
    running = 0
    for i, (p,k) in enumerate(sorted(vals)):
        running = max(running, min(1.0, p * (len(vals)-i)))
        info['methods'][k]['holm_p'] = running
    summary[cohort] = info
(HERE / 'qtmath_multi_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary, indent=2))
