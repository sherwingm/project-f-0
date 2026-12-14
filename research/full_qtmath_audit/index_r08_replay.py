"""Resume-safe replay of saved R08 discovery rows, recovering 2x cash outcomes."""
import os,sys,csv
from datetime import date,timedelta
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner.s3_engine import Leg,Spec,simulate,chain_between
from scanner.s3_buy4 import expiry_after
from scanner.s3_b2 import signal
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
saved=pd.read_csv(ROOT/'index_research/results/R08_trades.csv');saved=saved[saved.period.eq('D')].copy();spot=L.spot_1m('2024-10-01','2025-10-15','NIFTY50');spot['day']=spot.timestamp.dt.date
groups={d:g for d,g in spot.groupby('day') if len(g)>=60};sessions=sorted(groups);nextday=dict(zip(sessions,sessions[1:]));exps=L.expiries('NIFTY')
file=HERE/'index_r08_replay_audit.csv';done=set()
if file.exists():
 old=pd.read_csv(file);done=set(zip(old.day,old.cell))
cols=['day','cell','expiry','entry_time','scheduled_exit','saved_1x_net','saved_2x_pct','status']+[f'{k}_{c}x' for c in (1,2) for k in ('net_rs','net_pct_premium','reason','legs','qty','exit_day','exit_at')]
with file.open('a',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n')
 if f.tell()==0:w.writeheader()
 for i,r in enumerate(saved.itertuples(index=False)):
  if (r.day,r.cell) in done:continue
  day=date.fromisoformat(r.day);rec={'day':r.day,'cell':r.cell,'saved_1x_net':r.net_rs,'saved_2x_pct':r.net_pct_2x,'status':'ok'}
  try:
   side,expname,kname=r.cell.split('_');sg=signal(groups[day],15,None)
   if sg is None or sg[0]!=side:raise ValueError('signal_mismatch')
   ent=sg[1]+timedelta(minutes=1);end=nextday.get(day);near=expiry_after(day)
   expiry=near if expname=='near' else next((x for x in exps if x>near),None)
   if end is None or expiry is None:raise ValueError('expiry_or_next_session_missing')
   rec.update(expiry=expiry.isoformat(),entry_time=ent.strftime('%H:%M'),scheduled_exit=end.isoformat())
   marks=groups[day][groups[day].timestamp<=ent]
   if marks.empty or (ent-marks.timestamp.iloc[-1]).total_seconds()>180:raise ValueError('spot_missing')
   offset=0 if kname=='atm' else (1 if side=='PE' else -1)
   chain=chain_between('NIFTY',expiry,day,end);lot=L.lot_on(day,'NIFTY',expiry)
   for cost in (1,2):
    spec=Spec(r.cell,[Leg('BUY',side,offset)],entry=(ent.hour,ent.minute),exit=(15,29),stop=.5,cost_mult=cost)
    q=simulate(chain,float(marks.close.iloc[-1]),day,spec,lot,'NIFTY',end)
    if q.get('skip'):raise ValueError(str(q['skip']))
    for k in ('net_rs','net_pct_premium','reason','legs','qty','exit_day','exit_at'):rec[f'{k}_{cost}x']=q[k]
   if abs(rec['net_rs_1x']-r.net_rs)>.02 or (pd.notna(r.net_pct_2x) and abs(rec['net_pct_premium_2x']-r.net_pct_2x)>.011):rec['status']='source outcome mismatch'
  except Exception as e:rec['status']='ERROR '+type(e).__name__+': '+str(e)[:100]
  w.writerow(rec);f.flush()
  if i%25==0:print('R08 row',i+1,'/',len(saved),'latest',rec['status'],flush=True)
