"""Resume-safe replay of saved R06 discovery structure/day combinations."""
import os,sys,csv
from datetime import date,timedelta
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner.s3_engine import Leg,Spec,simulate,chain_between
from scanner.s3_buy4 import expiry_after
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
saved=pd.read_csv(ROOT/'index_research/results/R06_trades.csv');saved=saved[saved.period.eq('D')].copy()
saved['structure']=saved.cell.map(lambda x:'short_fly' if x.startswith('short_fly_') else ('short_straddle' if x.startswith('short_straddle_') else 'long_straddle'))
spot=L.spot_1m('2024-10-01','2025-10-15','NIFTY50');spot['day']=spot.timestamp.dt.date;n=spot.groupby('day').size();sessions=sorted(n[n>=60].index);nextday=dict(zip(sessions,sessions[1:]))
structs={'short_fly':[Leg('SELL','CE',0),Leg('SELL','PE',0),Leg('BUY','CE',10),Leg('BUY','PE',-10)],'short_straddle':[Leg('SELL','CE',0),Leg('SELL','PE',0)],'long_straddle':[Leg('BUY','CE',0),Leg('BUY','PE',0)]}
file=HERE/'index_r06_replay_audit.csv';done=set()
if file.exists():
 existing=pd.read_csv(file);done=set(zip(existing.day,existing.structure))
cols=['day','structure','expiry','scheduled_exit','saved_1x_net','saved_2x_pct','status']+[f'{k}_{c}x' for c in (1,2) for k in ('net_rs','net_pct_premium','reason','legs','qty','exit_day','exit_at')]
with file.open('a',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n')
 if f.tell()==0:w.writeheader()
 for i,((daystr,structure),g) in enumerate(saved.groupby(['day','structure'],sort=True)):
  if (daystr,structure) in done:continue
  day=date.fromisoformat(daystr);rec={'day':daystr,'structure':structure,'saved_1x_net':g.net_rs.iloc[0],'saved_2x_pct':g.net_pct_2x.iloc[0],'status':'ok'}
  try:
   end=nextday.get(day);expiry=expiry_after(day)
   if end is None or expiry is None:raise ValueError('next_session_or_expiry_missing')
   rec.update(expiry=expiry.isoformat(),scheduled_exit=end.isoformat());mark=spot[(spot.day==day)&(spot.timestamp<=L.at(day,15,15))]
   if mark.empty or (L.at(day,15,15)-mark.timestamp.iloc[-1]).total_seconds()>180:raise ValueError('spot_missing')
   chain=chain_between('NIFTY',expiry,day,end);qty=L.lot_on(day,'NIFTY',expiry)
   for cost in (1,2):
    spec=Spec(structure,structs[structure],entry=(15,15),exit=(9,16),cost_mult=cost)
    r=simulate(chain,float(mark.close.iloc[-1]),day,spec,qty,'NIFTY',end)
    if r.get('skip'):raise ValueError(str(r['skip']))
    for k in ('net_rs','net_pct_premium','reason','legs','qty','exit_day','exit_at'):rec[f'{k}_{cost}x']=r[k]
   if abs(rec['net_rs_1x']-g.net_rs.iloc[0])>.02 or (pd.notna(g.net_pct_2x.iloc[0]) and abs(rec['net_pct_premium_2x']-g.net_pct_2x.iloc[0])>.011):rec['status']='source outcome mismatch'
  except Exception as e:rec['status']='ERROR '+type(e).__name__+': '+str(e)[:100]
  w.writerow(rec);f.flush()
  if i%25==0:print('R06 structure/day',i+1,'/',len(saved.groupby(['day','structure'])),'latest',rec['status'],flush=True)
