"""Existing LIVE-CLOSE A/B trades: account mark-to-market; no rule simulation."""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(r'C:\Users\sherw\project-f-0');HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from scanner.backtest_s1_v4 import net_of,SLIPPAGE
from server import charges
DATA=ROOT/'data/results';STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\spot_1m\NIFTY50')
CAPITAL=500000.0
baseline=pd.read_csv(DATA/'S1_armab_minutes_trades.csv')
baseline=baseline[(baseline.arm.isin(['A','B']))&(baseline.variant=='LIVE-CLOSE')&baseline.excluded.isna()].copy()
picks=pd.read_csv(DATA/'S1_armb_hold_and_nifty_trades.csv')
picks=picks[(picks.arm.isin(['A','B']))&(picks.variant=='LIVE')&picks.excluded.isna()]
tr=baseline.merge(picks[['arm','symbol','entry_date','signal_date','expiry','strike','category']],
                  on=['arm','symbol','entry_date'],how='left',validate='1:1')
if tr.signal_date.isna().any():raise ValueError('baseline lacks contract identity')
keys=['symbol','signal_date','entry_date','expiry','strike']
a=tr[tr.arm=='A'].copy();b=tr[tr.arm=='B'].copy()
overlap=a.merge(b,on=keys,suffixes=('_a','_b'),validate='1:1')
for col in ['entry','exit_date','exit_price','lot','net']:
    if not overlap[col+'_a'].eq(overlap[col+'_b']).all():raise ValueError('A/B overlap differs in '+col)
combined=pd.concat([a,b],ignore_index=True).drop_duplicates(keys)
mins=pd.read_feather(DATA/'S1_v10_bandarmab2_minutes.feather');mins=mins[mins.side=='CE'].copy()
mins['date']=mins.ts.str[:10];mins['time']=mins.ts.str[11:16]
if mins.duplicated(['symbol','day0','strike','ts']).any():raise ValueError('duplicate option minute')
special={'2024-11-01':'18:59','2025-10-21':'14:44'}
closing=mins.date.map(special).fillna('15:29')
marks=mins[(mins.time==closing)&(mins.c>0)][['symbol','day0','strike','date','c','volume']]
groups={(r.symbol,r.day0,r.strike,r.date):(float(r.c),float(r.volume)) for r in marks.itertuples(index=False)}
start=tr.entry_date.min();end=tr.exit_date.max();sessions=set();market_files=[]
for path in sorted(STORE.glob('*.parquet')):
    if path.stem<start[:7] or path.stem>end[:7]:continue
    dt=pd.read_parquet(path,columns=['timestamp']);days=pd.to_datetime(dt.timestamp).dt.strftime('%Y-%m-%d')
    sessions.update(x for x in days.unique() if start<=x<=end);market_files.append(path.name)
for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'):
    s=f.stem[-8:];day=f'{s[:4]}-{s[4:6]}-{s[6:]}'
    if start<=day<=end and f.stat().st_size>100:sessions.add(day)
sessions=sorted(sessions)
if not sessions or sessions[0]!=start or sessions[-1]!=end:raise ValueError('NIFTY session boundaries missing')
for name,df in [('A',a),('B',b),('combined',combined)]:
    missing=(set(df.entry_date)|set(df.exit_date))-set(sessions)
    if missing:raise ValueError(f'{name} dates absent from market calendar: {sorted(missing)}')

summary={};daily={};all_errors=[]
for name,df in [('A',a),('B',b),('combined',combined)]:
    entries={};exits={};zero_volume=0;open_marks=0;missing_marks=[];saved_net_error=[]
    for r in df.itertuples(index=False):
        qty=int(r.lot);slip=SLIPPAGE.get(r.category,SLIPPAGE['unknown'])
        c,s,net=net_of(r.entry,r.exit_price,qty,slip)
        saved_net_error.append(abs(net-float(r.net)))
        feein=charges.leg('CE','BUY',qty,r.entry)['total']; feeout=c-feein
        slipin=slip*qty*r.entry;slipout=s-slipin
        item=dict(key=(r.symbol,r.signal_date,r.strike),qty=qty,entry=r.entry,exit=r.exit_price,
                  cash_in=-r.entry*qty-feein-slipin,cash_out=r.exit_price*qty-feeout-slipout,
                  saved_net=float(r.net),symbol=r.symbol)
        entries.setdefault(r.entry_date,[]).append(item);exits.setdefault(r.exit_date,[]).append(item)
    if max(saved_net_error,default=0)>.011:raise ValueError(f'{name}: saved net mismatch max={max(saved_net_error)}')
    active={};cash=CAPITAL;prev=CAPITAL;series=[];mincash=cash;peak_capital=0
    for date in sessions:
        for r in entries.get(date,[]):
            if r['key'] in active:raise ValueError('duplicate open position')
            active[r['key']]=r;cash+=r['cash_in'];mincash=min(mincash,cash)
        peak_capital=max(peak_capital,sum(r['entry']*r['qty'] for r in active.values()))
        for r in exits.get(date,[]):
            if r['key'] not in active:raise ValueError('exit without entry')
            cash+=r['cash_out'];del active[r['key']]
        value=0.0
        for k,r in active.items():
            quote=groups.get((*k,date))
            if quote is None:missing_marks.append((date,*k));continue
            px,vol=quote;value+=px*r['qty'];open_marks+=1;zero_volume+=int(vol<=0)
        if missing_marks:break
        equity=cash+value
        if equity<=0 or prev<=0:raise ValueError('nonpositive account equity')
        series.append({'date':date,'daily_return':equity/prev-1,'equity':equity,'cash':cash,
                       'open_value':value,'open_positions':len(active)})
        prev=equity
    if missing_marks:
        all_errors.append({'portfolio':name,'missing_marks_first_20':missing_marks[:20],'count':len(missing_marks)});continue
    if active:raise ValueError('open positions after final exit')
    saved=float(df.net.sum());difference=(cash-CAPITAL)-saved
    if abs(difference)>.05:raise ValueError(f'{name} P&L reconciliation difference {difference}')
    daily[name]=series
    summary[name]={'trades':len(df),'sessions':len(series),'start':start,'end':end,'initial_capital':CAPITAL,
       'saved_net_rs':saved,'final_equity':cash,'equity_minus_saved_rs':difference,'min_cash':mincash,
       'peak_open_entry_premium':peak_capital,'mark_count':open_marks,'zero_volume_close_marks':zero_volume,
       'max_saved_trade_net_difference':max(saved_net_error,default=0)}
out={'source':'Historical LIVE-CLOSE simulated trades; no synthetic trades; not live fills.',
 'capital_basis':'₹500000 documented default paper capital per illustrative account',
 'overlap':{'A':len(a),'B':len(b),'A_B_matching':len(overlap),'combined_unique':len(combined)},
 'market_session_files':market_files,'summary':summary,'errors':all_errors,'daily':daily}
(HERE/'daily_series_data.json').write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf8')
print(json.dumps({k:v for k,v in out.items() if k!='daily'},indent=2))
if all_errors:raise SystemExit('Missing marks: no return CSV generated')
