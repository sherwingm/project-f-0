"""Build G1-F baseline equity using recorded backtest and traded candle marks."""
import json,sys,csv
from pathlib import Path
from datetime import date
from collections import defaultdict,Counter
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
STORE=Path(r'C:\Users\sherw\fo-index-data\data\index');sys.path.insert(0,str(ROOT))
from server import charges
rows=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows']
lo=min(r['entry_day'] for r in rows);hi=max(r['exit_day'] for r in rows)
sessions=set()
for p in (STORE/'spot_1m/NIFTY50').glob('*.parquet'):
    if lo[:7]<=p.stem<=hi[:7]:
        d=pd.read_parquet(p,columns=['timestamp']);sessions.update(x for x in pd.to_datetime(d.timestamp).dt.strftime('%Y-%m-%d').unique() if lo<=x<=hi)
for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'):
    s=f.stem[-8:];d=f'{s[:4]}-{s[4:6]}-{s[6:]}'
    if lo<=d<=hi and f.stat().st_size>100:sessions.add(d)
sessions=sorted(sessions); assert all(r['entry_day'] in sessions and r['exit_day'] in sessions for r in rows)
cache={}
def option(r,day):
    key=(r['expiry'],day)
    if key not in cache:
        p=STORE/'options_1m/NIFTY'/r['expiry']/(day+'.parquet')
        if not p.exists():raise ValueError('missing file '+str(p))
        cache[key]=pd.read_parquet(p).sort_values('timestamp')
    x=cache[key];return x[(x.strike==r['strike'])&(x.option_type=='PE')]
def bar(r,day,hhmm):
    try:x=option(r,day)
    except ValueError:return None
    z=x[x.timestamp.dt.strftime('%H:%M')==hhmm]
    if z.empty:return None
    z=z[z.volume>0]
    return None if z.empty else z.iloc[-1]

out=[]
for r in rows:
    entry=bar(r,r['entry_day'],r['entry_time']);exitbar=bar(r,r['exit_day'],r['exit_time'])
    rec={'entry_day':r['entry_day'],'exit_day':r['exit_day'],'entry_time':r['entry_time'],
         'exit_time':r['exit_time'],'expiry':r['expiry'],'strike':r['strike'],
         'entry_volume':None if entry is None else int(entry.volume),
         'exit_volume':None if exitbar is None else int(exitbar.volume),
         'entry_vwap_proxy':None if entry is None else float((entry.high+entry.low+entry.close)/3),
         'eligibility':'observed_volume_both' if entry is not None and exitbar is not None else 'unobserved_or_zero',
         'pnl':{}}
    between=[d for d in sessions if r['entry_day']<=d<r['exit_day']]
    prior=0.0
    for d in between:
        hhmm='18:59' if d=='2024-11-01' else '14:44' if d=='2025-10-21' else '15:29'
        x=option(r,d);x=x[(x.timestamp.dt.strftime('%H:%M')<=hhmm)&(x.volume>0)]
        if x.empty:raise ValueError(f'missing traded close mark {d} {r["strike"]}')
        last=x.iloc[-1];age=(pd.Timestamp(d+' '+hhmm,tz='Asia/Kolkata')-last.timestamp).total_seconds()/60
        if age>30:raise ValueError(f'stale close mark {d} age={age}')
        entry_fee=charges.leg('PE','BUY',int(r['qty']),r['entry_model_fill'])['total']
        cumulative=(float(last.close)-r['entry_model_fill'])*r['qty']-entry_fee
        rec['pnl'][d]=cumulative-prior;prior=cumulative
    rec['pnl'][r['exit_day']]=r['original_net_rs']-prior
    out.append(rec)

summary={}
for mode in ['raw','volume_filtered']:
    use=[r for r in out if mode=='raw' or r['eligibility']=='observed_volume_both']
    changes=defaultdict(float)
    for r in use:
        for d,v in r['pnl'].items():changes[d]+=v
    equity=500000.;path=[]
    for d in sessions:
        old=equity;equity+=changes[d];path.append({'date':d,'daily_return':equity/old-1})
    if abs((equity-500000)-sum(sum(r['pnl'].values()) for r in use))>1e-6:raise ValueError('P&L does not reconcile')
    with (HERE/f'g1f_{mode}_1x_daily_returns.csv').open('w',newline='',encoding='utf8') as h:
        w=csv.DictWriter(h,fieldnames=['date','daily_return'],lineterminator='\n');w.writeheader();w.writerows(path)
    summary[mode]={'selected':len(use),'sessions':len(path),'start':lo,'end':hi,'final_equity':equity}
(HERE/'g1f_liquidity_audit.json').write_text(json.dumps({'records':out,'summary':summary},indent=2,allow_nan=False),encoding='utf8')
print(json.dumps(summary,indent=2));print('liquidity',dict(Counter(r['eligibility'] for r in out)))
