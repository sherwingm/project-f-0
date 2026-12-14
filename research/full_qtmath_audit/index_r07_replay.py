"""Recreate saved R07 discovery events at both costs to recover rupee fills."""
import os,sys
from datetime import date
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner.s3_engine import Leg,Spec,run_day
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
rows=pd.read_csv(ROOT/'index_research/results/R07_trades.csv');rows=rows[rows.period.eq('D')];expiries=L.expiries('NIFTY');out=[]
for i,r in enumerate(rows.itertuples(index=False)):
 day=date.fromisoformat(r.day);event=date.fromisoformat(r.event_day);expiry=next((x for x in expiries if x>=event),None)
 if expiry is None:out.append({'cell':r.cell,'day':r.day,'status':'expiry_missing'});continue
 struct=r.cell.split('_')[0];stop=.3 if r.cell.endswith('stop30') else None;offset=2 if struct=='strangle' else 0
 legs=[Leg('SELL','CE',offset),Leg('SELL','PE',-offset)];et={'RBI':(9,58),'Budget':(10,58),'FOMC':(15,25)}[r.event]
 rec={'cell':r.cell,'day':r.day,'event_day':r.event_day,'event':r.event,'expiry':expiry.isoformat(),'saved_1x_net':r.net_rs,'saved_2x_pct':r.net_pct_2x,'status':'ok'}
 for cost in (1,2):
  spec=Spec(r.cell,legs,entry=(15,15),exit=et,stop=stop,cost_mult=cost);q=run_day(spec,day,expiry,exit_day=event)
  if q.get('skip'):rec['status']=f'{cost}x skip {q["skip"]}';break
  for k in ('net_rs','net_pct_premium','reason','legs','qty','exit_day','exit_at'):rec[f'{k}_{cost}x']=str(q[k]) if k=='exit_day' else q[k]
 if rec['status']=='ok':
  if abs(rec['net_rs_1x']-r.net_rs)>.02 or (pd.notna(r.net_pct_2x) and abs(rec['net_pct_premium_2x']-r.net_pct_2x)>.011):rec['status']='source outcome mismatch'
 out.append(rec)
 if i%10==0:print('R07 replayed',i+1,'/',len(rows),flush=True)
df=pd.DataFrame(out);df.to_csv(HERE/'index_r07_replay_audit.csv',index=False);print(df.status.value_counts().to_string(),flush=True)
