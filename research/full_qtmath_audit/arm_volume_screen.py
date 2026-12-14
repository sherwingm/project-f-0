"""Retrospective endpoint-volume screen; fixed saved fills, not a trading rule."""
import csv, json, sys
from pathlib import Path
from collections import defaultdict
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0,str(HERE.parents[1]))
from scanner.backtest_s1_v4 import net_of, SLIPPAGE
from server import charges

base=pd.read_csv(ROOT/'data/results/S1_armab_minutes_trades.csv')
base=base[(base.arm.isin(['A','B'])) & (base.variant=='LIVE-CLOSE') & base.excluded.isna()]
picks=pd.read_csv(ROOT/'data/results/S1_armb_hold_and_nifty_trades.csv')
picks=picks[(picks.arm.isin(['A','B'])) & (picks.variant=='LIVE') & picks.excluded.isna()]
d=base.merge(picks[['arm','symbol','entry_date','signal_date','strike','category']],on=['arm','symbol','entry_date'],validate='1:1')
m=pd.read_feather(ROOT/'data/results/S1_v10_bandarmab2_minutes.feather')
m=m[m.side.eq('CE')].copy(); m['date']=m.ts.str[:10];m['time']=m.ts.str[11:16]
if m.duplicated(['symbol','day0','strike','date','time']).any():raise ValueError('duplicate minute')
lookup={(r.symbol,r.day0,r.strike,r.date,r.time):(r.c,r.volume) for r in m.itertuples(index=False)}
last=m.sort_values('ts').drop_duplicates(['symbol','day0','strike','date'],keep='last')
lastclock={(r.symbol,r.day0,r.strike,r.date):r.time for r in last.itertuples(index=False)}
special={'2024-11-01':'18:59','2025-10-21':'14:44'}
audit=[]
for r in d.itertuples(index=False):
    rec={'arm':r.arm,'symbol':r.symbol,'entry_date':r.entry_date,'exit_date':r.exit_date,'signal_date':r.signal_date,'strike':r.strike}
    exitclock=lastclock.get((r.symbol,r.signal_date,r.strike,r.exit_date))
    for label,day,clock in [('entry',r.entry_date,'09:16'),('exit',r.exit_date,exitclock)]:
        q=lookup.get((r.symbol,r.signal_date,r.strike,day,clock))
        rec[label+'_time']=clock;rec[label+'_volume']=q[1] if q else None
        rec[label+'_status']='missing' if q is None else ('positive' if q[1]>0 else 'zero')
    rec['exit_after_1530']=bool(exitclock and exitclock>'15:30' and r.exit_date not in special)
    rec['included']=rec['entry_status']=='positive' and rec['exit_status']=='positive';audit.append(rec)
ad=pd.DataFrame(audit);ad.to_csv(HERE/'arm_volume_screen_audit.csv',index=False)
d=d.merge(ad[['arm','symbol','entry_date','included']],on=['arm','symbol','entry_date'],validate='1:1')
raw=json.loads((HERE.parent/'arm_ab_qtmath/daily_series_data.json').read_text(encoding='utf8'))
for arm in ['A','B']:
    trades=d[(d.arm==arm)&d.included]; print(arm, 'endpoint status',ad[ad.arm==arm].groupby(['entry_status','exit_status']).size().to_dict())
    for scale in (1,2):
        events=defaultdict(list)
        for r in trades.itertuples(index=False):
            qty=int(r.lot);slip=SLIPPAGE.get(r.category,SLIPPAGE['unknown'])
            cost,slippage,net=net_of(r.entry,r.exit_price,qty,slip)
            if abs(net-r.net)>.011:raise ValueError('original cost mismatch')
            feein=charges.leg('CE','BUY',qty,r.entry)['total']; slipin=slip*qty*r.entry
            item={'key':(r.symbol,r.signal_date,r.strike),'qty':qty,'cash_in':-r.entry*qty-scale*(feein+slipin),
                  'cash_out':r.exit_price*qty-scale*(cost-feein+slippage-slipin),'net':r.net-(scale-1)*(cost+slippage)}
            events[r.entry_date].append(('buy',item));events[r.exit_date].append(('sell',item))
        cash=prev=500000.;active={};rows=[]
        for daydata in raw['daily'][arm]:
            day=daydata['date']
            for side,item in events[day]:
                if side=='buy':active[item['key']]=item;cash+=item['cash_in']
                else:cash+=item['cash_out'];del active[item['key']]
            value=0
            for key,item in active.items():
                q=lookup.get((*key,day,special.get(day,'15:29')))
                if q is None or q[0]<=0:raise ValueError(f'missing mark {day} {key}')
                value+=q[0]*item['qty']
            equity=cash+value
            if equity<=0:raise ValueError('nonpositive equity')
            rows.append((day,equity/prev-1));prev=equity
        if active:raise ValueError('positions open at end')
        expected=sum(x['net'] for ev in events.values() for side,x in ev if side=='buy')
        if abs((cash-500000)-expected)>.05:raise ValueError('pnl reconciliation')
        with (HERE/f'arm_{arm.lower()}_volume_screen_{scale}x_daily_returns.csv').open('w',encoding='utf8',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(['date','daily_return']);w.writerows(rows)
        print(arm,scale,'trades',len(trades),'net',round(cash-500000,2))
