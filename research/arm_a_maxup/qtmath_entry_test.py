"""Exploratory fixed-exit delayed-entry proxy, see S1_arm_a_qtmath_entry_PREREG.md."""
import json
import sys
from collections import Counter
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scanner.armab_minutes import run_one
from scanner.backtest_s1_v4 import net_of, SLIPPAGE
from scanner.option_engine import TICK

data = ROOT / 'data' / 'results'
features = pd.read_csv(HERE / 'qtmath_multi_results.csv')
features = features[features.status == 'measured']
saved = pd.read_csv(data / 'S1_armab_minutes_trades.csv')
saved = saved[(saved.arm == 'A') & (saved.variant == 'LIVE-CLOSE') & saved.excluded.isna()]
details = pd.read_csv(data / 'S1_armb_hold_and_nifty_trades.csv')
details = details[(details.arm == 'A') & (details.variant == 'LIVE') & details.excluded.isna()]
saved = saved.merge(details[['symbol','entry_date','signal_date','strike','category']], on=['symbol','entry_date'], validate='1:1')
qb = pd.read_csv(HERE / 'q1_upstox' / 'S1_v10_bandarmq12025_minutes.csv')
bars = pd.read_feather(data / 'S1_v10_bandarmab2_minutes.feather')
bars = bars[bars.side == 'CE']
def grouped(frame):
    frame = frame.copy(); frame['d'] = frame.ts.str[:10]; frame['t'] = frame.ts.str[11:16]
    return dict(iter(frame.sort_values('ts').groupby(['symbol','day0','strike'])))
groups, qgroups = grouped(bars), grouped(qb)
qt = pd.read_csv(HERE / 'q1_2025_daily_trades.csv')
cal = sorted(f.stem[-8:-4]+'-'+f.stem[-4:-2]+'-'+f.stem[-2:] for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'))
rows = []
for f in features.itertuples(index=False):
    o = dict(cohort=f.cohort, symbol=f.symbol, signal_date=f.signal_date, entry_date=f.entry_date,
             above_vwap=f.above_vwap, status='missing trade')
    rows.append(o)
    if f.cohort == '2025 Q1 reconstructed':
        sel = qt[(qt.symbol == f.symbol) & (qt.signal_date == f.signal_date)]
        if len(sel) != 1: continue
        t = sel.iloc[0]; g = qgroups.get((f.symbol, f.signal_date, t.strike))
        if g is None: continue
        baseline, _ = run_one(dict(iter(g.groupby('d'))), cal, f.entry_date, t.expiry, 'LIVE-CLOSE')
        if not isinstance(baseline, dict): continue
        exitdate, exitprice = baseline['exit_date'], baseline['exit_price']
    else:
        sel = saved[(saved.symbol == f.symbol) & (saved.entry_date == f.entry_date)]
        if len(sel) != 1: continue
        t = sel.iloc[0]; g = groups.get((f.symbol, f.signal_date, t.strike))
        if g is None: continue
        exitdate, exitprice = t.exit_date, t.exit_price
    if exitdate <= f.entry_date: o['status']='baseline exited entry day'; continue
    fill = g[(g.d == f.entry_date) & (g.t == '09:47') & (g.volume > 0) & (g.o > 0)]
    if len(fill) != 1: o['status']='missing traded 09:47'; continue
    entry = round(float(fill.o.iloc[0]) + TICK, 2); qty = int(t.lot)
    if entry < 2 or not 600 <= entry * qty <= 8000:
        o['status']='outside budget or below price floor'; continue
    c,s,n = net_of(entry, float(exitprice), qty, SLIPPAGE.get(t.category, SLIPPAGE['unknown']))
    exitbars = g[g.d == exitdate]
    o.update(status='measured', entry=entry, exit_price=exitprice, qty=qty, net=n,
             return_pct=100*n/(entry*qty), net2=n-c-s, return2_pct=100*(n-c-s)/(entry*qty),
             baseline_last_volume=float(exitbars.iloc[-1].volume) if len(exitbars) else None)
df = pd.DataFrame(rows); df.to_csv(HERE/'qtmath_entry_results.csv', index=False)
summary = {}
for cohort in ['2024','2025 Q1 reconstructed','2025 Apr-Dec','2026']:
    part=df[df.cohort == cohort]; good=part[part.status == 'measured']
    result=dict(coverage=dict(Counter(part.status)), all={}, above={})
    for label, s in [('all',good),('above',good[good.above_vwap == True])]:
        result[label]=dict(n=len(s), wins=int((s.return_pct>0).sum()), mean=float(s.return_pct.mean()) if len(s) else None,
            median=float(s.return_pct.median()) if len(s) else None, net=float(s.net.sum()),
            mean_2x=float(s.return2_pct.mean()) if len(s) else None,
            zero_exit_volume=int((s.baseline_last_volume == 0).sum()))
    summary[cohort]=result
(HERE/'qtmath_entry_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
