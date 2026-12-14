"""Replay previously skipped SENSEX signals using isolated Upstox candle overlays."""
import json,os,sys
from pathlib import Path
from datetime import date
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from index_data.common import candles_frame
from scanner.s3_engine import Leg,Spec,run_day
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
summary=json.loads((HERE/'upstox_extra_artifact/summary.json').read_text());extras={}
for x in summary:
 if x['underlying']!='SENSEX' or not x.get('exact_rows'):continue
 p=HERE/'upstox_extra_artifact'/x['file'];df=candles_frame(json.loads(p.read_text()))
 df['strike']=float(x['strike']);df['option_type']=x['side'];df['source']='upstox';extras.setdefault((x['expiry'],x['day']),[]).append(df)
old=L.options_day
def overlay(underlying,expiry,day):
 key=(str(expiry),str(day))
 if underlying!='SENSEX' or key not in extras:return old(underlying,expiry,day)
 path=STORE/underlying/str(expiry)/(str(day)+'.parquet')
 raw=pd.read_parquet(path) if path.exists() else pd.DataFrame()
 return L.merge_sources(pd.concat([raw,*extras[key]],ignore_index=True))
L.options_day=overlay
cases=[('S3_R1d_1lot','2024-10-21','2024-10-31'),('S3_R1d_1lot','2024-10-22','2024-10-31'),
       ('S3_R1d_5lots','2024-10-21','2024-10-31'),('S3_R1d_5lots','2024-10-22','2024-10-31'),('S3_R2_G1','2026-07-29','2026-07-30')]
out=[]
for name,daystr,expirystr in cases:
 day=date.fromisoformat(daystr);expiry=date.fromisoformat(expirystr)
 for cost in (1,2):
  if name=='S3_R2_G1':spec=Spec(name,[Leg('BUY','CE',0)],entry=(9,30),exit=(15,15),stop=.25,trail=.25,cost_mult=cost);lot=20
  else:spec=Spec(name,[Leg('SELL','CE',0),Leg('SELL','PE',0)],entry=(14,30),exit=(15,15),lots=5 if '5lots' in name else 1,cost_mult=cost);lot=20
  r=run_day(spec,day,expiry,underlying='SENSEX',index='SENSEX',lot=lot)
  rec=dict(strategy=name,day=daystr,expiry=expirystr,scale=cost,status=r.get('skip') or 'ok',net_rs=r.get('net_rs'),legs=r.get('legs'),exit_at=r.get('exit_at'),exit_day=str(r.get('exit_day','')))
  out.append(rec);print(rec,flush=True)
pd.DataFrame(out).to_csv(HERE/'sensex_recovered_replays.csv',index=False)
