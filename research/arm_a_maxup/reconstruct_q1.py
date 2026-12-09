import os,sys,json
from pathlib import Path
from datetime import date
from collections import Counter
import pandas as pd
root=Path(r'C:\Users\sherw\project-f-0');out=Path.cwd()/'research/arm_a_maxup'
os.environ['EVENTS_DB']=str(root/'data/events.sqlite')
from scanner import backtest_s1_v8 as v8,backtest_s1_v7 as v7,backtest_s1_v4 as v4,equity,universe
from scanner.backtest_s1_v2 import option_universe,load_inputs,Market
from scanner.nse_fo import download_fo_prices
load=equity.load_symbol
def only_local(sym,local_dir):
 if not (local_dir/(equity.eod2_filename(sym)+'.csv')).exists():raise FileNotFoundError(sym)
 return load(sym,local_dir)
equity.load_symbol=only_local
universe.fetch_fo_lots=lambda **kw:{}
cache=root/'data/cache'; end='2025-04-30'
u=option_universe(cache,'2024-12-01',end)
print('CACHED_DAYS',len(u),flush=True)
inp=load_inputs(root/'data/eod2',cache,set().union(*u.values()))
m=Market(inp)
idx=max(i for i,d in enumerate(m.cal) if d<=end)
stats=Counter()
signals=v8.signals_any(m,inp.results,u,'2025-01-01',idx,stats)
chosen=[s for s,k in signals if v8.in_arm('A',k,v4.strong_sector(s.state)) and m.cal[s.i0]<='2025-03-31']
print('INPUT',len(signals),'chosen',len(chosen),'funnel',dict(stats),flush=True)
missing=set()
def prices(d):
 p=cache/('fo_prices_'+d.replace('-','')+'.csv')
 if p.exists():return pd.read_csv(p)
 try:
  return download_fo_prices(date.fromisoformat(d),out/'q1_daily_cache',timeout=20)
 except Exception as exc:
  missing.add(d)
  print('UNAVAILABLE',d,str(exc),flush=True)
  return None
days=v4.Days(cache,prices)
funnel=Counter()
result=v7.simulate(m,chosen,'A',v7.Variant('old_expiry',near_expiry=False),days,inp.ban,u,inp.category,funnel,end)
out.mkdir(parents=True,exist_ok=True)
result.to_csv(out/'q1_2025_daily_trades.csv',index=False)
print('TRADES',len(result),'missing price days',sorted(missing),'funnel',dict(funnel),flush=True)
print(result[['signal_date','entry_date','symbol','expiry','strike','excluded']].to_string(index=False),flush=True)
if len(result):
 man=result[['symbol','signal_date','expiry','strike','entry_date']].copy()
 man['side']='CE';man['from']=man.entry_date;man['to']=man.expiry
 man=man.rename(columns={'signal_date':'day0'})[['symbol','day0','side','expiry','strike','from','to']]
 man.to_csv(out/'q1_manifest.csv',index=False)

