"""Rebuild saved S1 accounts with NSE's August 2026 15:40 derivatives close."""
import sys,json
from pathlib import Path
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(HERE.parents[1]))
from scanner.backtest_s1_v4 import net_of,SLIPPAGE
from server import charges
base=pd.read_csv(ROOT/'data/results/S1_armab_minutes_trades.csv');base=base[base.arm.isin(['A','B']) & base.variant.eq('LIVE-CLOSE') & base.excluded.isna()]
pick=pd.read_csv(ROOT/'data/results/S1_armb_hold_and_nifty_trades.csv');pick=pick[pick.arm.isin(['A','B']) & pick.variant.eq('LIVE') & pick.excluded.isna()]
d=base.merge(pick[['arm','symbol','entry_date','signal_date','strike','category']],on=['arm','symbol','entry_date'],validate='1:1')
aud=pd.read_csv(HERE/'arm_volume_screen_audit.csv');d=d.merge(aud[['arm','symbol','entry_date','included']],on=['arm','symbol','entry_date'],validate='1:1')
m=pd.read_feather(ROOT/'data/results/S1_v10_bandarmab2_minutes.feather');m=m[m.side.eq('CE')].copy();m['date']=m.ts.str[:10];m['time']=m.ts.str[11:16]
if m.duplicated(['symbol','day0','strike','date','time']).any():raise ValueError('duplicate minute')
marks={(r.symbol,r.day0,r.strike,r.date,r.time):(r.c,r.volume) for r in m.itertuples(index=False)}
daily=json.loads((HERE.parent/'arm_ab_qtmath/daily_series_data.json').read_text(encoding='utf8'))['daily']
special={'2024-11-01':'18:59','2025-10-21':'14:44'};summary=[];missing=[]
for arm in ('A','B'):
 for screen in ('raw','volume'):
  selected=d[d.arm.eq(arm) & (d.included if screen=='volume' else True)]
  for scale in (1,2):
   events=defaultdict(list)
   for r in selected.itertuples(index=False):
    qty=int(r.lot);slip=SLIPPAGE.get(r.category,SLIPPAGE['unknown']);cost,slippage,net=net_of(r.entry,r.exit_price,qty,slip)
    if abs(net-r.net)>.011:raise ValueError('trade net mismatch')
    feein=charges.leg('CE','BUY',qty,r.entry)['total'];slipin=slip*qty*r.entry
    item={'key':(r.symbol,r.signal_date,r.strike),'qty':qty,'in':-r.entry*qty-scale*(feein+slipin),
          'out':r.exit_price*qty-scale*(cost-feein+slippage-slipin),'net':r.net-(scale-1)*(cost+slippage)}
    events[r.entry_date].append(('buy',item));events[r.exit_date].append(('sell',item))
   cash=prev=500000.;active={};rows=[];zero=0
   for dd in daily[arm]:
    day=dd['date']
    for side,item in events[day]:
     if side=='buy':active[item['key']]=item;cash+=item['in']
     else:cash+=item['out'];del active[item['key']]
    val=0.;clock=special.get(day,'15:39' if day>='2026-08-03' else '15:29')
    for key,item in active.items():
     q=marks.get((*key,day,clock))
     if q is None or q[0]<=0:missing.append((arm,screen,scale,day,*key,clock));continue
     zero+=int(q[1]<=0);val+=q[0]*item['qty']
    if missing:raise ValueError('missing marks '+str(missing[:5]))
    equity=cash+val
    if equity<=0:raise ValueError('equity nonpositive')
    rows.append((day,equity/prev-1));prev=equity
   if active:raise ValueError('open positions')
   total=sum(item['net'] for e in events.values() for side,item in e if side=='buy')
   if abs(cash-500000-total)>.05:raise ValueError('net reconciliation')
   name=f'arm_{arm.lower()}_{screen}_session_corrected_{scale}x_daily_returns.csv'
   pd.DataFrame(rows,columns=['date','daily_return']).to_csv(HERE/name,index=False)
   summary.append(dict(arm=arm,screen=screen,scale=scale,trades=len(selected),net_rs=round(total,2),zero_volume_open_marks=zero))
pd.DataFrame(summary).to_csv(HERE/'arm_session_close_correction_audit.csv',index=False)
print(pd.DataFrame(summary).to_string(index=False))
