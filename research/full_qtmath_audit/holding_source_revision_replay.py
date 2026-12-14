"""Recompute two existing holding-study dates on source-revised option files."""
import os,sys
from datetime import date,timedelta
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner import s3_b2 as B,s3_b2_hold as H,s3_put1_hold as P
from scanner.s3_engine import Leg,Spec,run_day,_fill
from server import charges
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache';old=L.options_day
def overlay(underlying,expiry,day):
 p=HERE/'fetched_index'/f'{expiry}_{day}.parquet'
 if underlying!='NIFTY' or not p.exists():return old(underlying,expiry,day)
 d=pd.read_parquet(p);d=d[(d.timestamp.dt.time>=L.OPEN)&(d.timestamp.dt.time<=L.CLOSE)]
 return L.merge_sources(d)
L.options_day=overlay
sp=L.spot_1m('2026-10-01','2026-11-10','NIFTY50');sp['d']=sp.timestamp.dt.date;groups={d:g for d,g in sp.groupby('d') if len(g)>=60};sessions=sorted(groups);nxt=dict(zip(sessions,sessions[1:]));out=[]
for name in ('S3_B2_hold','S3_B2_fail','S3_PUT1_hold'):
 data=pd.read_csv(ROOT/f'data/results/{name}_trades.csv');data=data[data.day.isin(['2026-10-19','2026-10-23'])&data['skip'].isna()]
 for r in data.itertuples(index=False):
  # Only the variants that can hold overnight are source-sensitive here.
  if name.startswith('S3_B2'):
   cfg=(H.VARIANTS|H.LOOSE).get(r.variant)
   if cfg is None or cfg[1]=='day':continue
  else:
   cfg=P.VARIANTS.get(r.variant)
   if cfg is None or cfg[1]=='day':continue
  day=date.fromisoformat(r.day);expiry=date.fromisoformat(r.expiry);nextday=nxt[day];g=groups[day];g2=groups[nextday]
  if name.startswith('S3_B2'):
   sg=B.signal(g,*B.PRIMARY[:2]);stop,hold,fail=cfg
   if sg is None or sg[1].strftime('%H:%M')!=r.signal:raise ValueError('B2 signal differs '+r.day)
   side,ts,hi,lo=sg;ent=ts+timedelta(minutes=1);ext,why=H.fail_exit(g,side,ent,hi,lo,fail);exitday=None
   if why=='time' and hold!='day':
    exitday=nextday
    if hold=='next 15:15':ext=L.at(nextday,15,15)
    else:ext,_,_=H.day2_exit(g2,side,fail)
   s=float(g.loc[g.timestamp<=ent,'close'].iloc[-1]);k=round(float(g.loc[g.timestamp==ts,'close'].iloc[0])/50)*50;off=int(round((k-round(s/50)*50)/50))
   spec=Spec('revision',[Leg('BUY',side,off)],entry=(ent.hour,ent.minute),exit=(ext.hour,ext.minute),stop=stop)
  else:
   sg=B.signal(g,15,None);stop,hold=cfg
   if sg is None or sg[0]!='PE':raise ValueError('PUT1 signal differs '+r.day)
   ent=sg[1]+timedelta(minutes=1)
   if ent.strftime('%H:%M')!=r.entry:raise ValueError('PUT1 entry differs '+r.day)
   gap=float(g2.open.iloc[0])/float(g.close.iloc[-1])-1;exitday=nextday
   if hold=='next 15:15':ext=L.at(nextday,15,15)
   elif hold=='next open' or (hold=='gap down hold' and gap>=0) or (hold=='gap down sell' and gap<0):ext=L.at(nextday,9,16)
   else:ext,_,_=P.day2_exit(g2)
   side='PE';off=0;spec=Spec('revision',[Leg('BUY','PE',0)],entry=(ent.hour,ent.minute),exit=(ext.hour,ext.minute),stop=stop)
  q=run_day(spec,day,expiry,exit_day=exitday);status=q.get('skip') or 'ok'
  rec={'study':name,'day':r.day,'variant':r.variant,'status':status,'old_net':r.net_rs,'old_exit_day':r.exit_day,'old_exit_at':r.exit_at}
  if status=='ok':
   strike=float(q['atm'])+off*50;entry=L.price_at(L.options_day('NIFTY',expiry,day),strike,side,L.at(day,ent.hour,ent.minute),stale=3)
   outday=q['exit_day'];hh,mm=map(int,q['exit_at'].split(':'));ex=L.price_at(L.options_day('NIFTY',expiry,outday),strike,side,L.at(outday,hh,mm),stale=30)
   if entry is None or ex is None:rec['status']='replay fill price missing'
   else:
    a=_fill(entry,'BUY',off,ent.time(),1);b=_fill(ex,'SELL',off,L.at(outday,hh,mm).time(),1);qty=int(q['qty'])
    fee=charges.leg(side,'BUY',qty,a)['total']+charges.leg(side,'SELL',qty,b)['total'];net=round((b-a)*qty-fee,2)
    rec.update(new_net=net,new_legs=q['legs'],new_exit_day=str(outday),new_exit_at=q['exit_at'],new_reason=q['reason'])
  out.append(rec);print(name,r.variant,r.day,rec['status'],rec.get('new_net'),flush=True)
pd.DataFrame(out).to_csv(HERE/'holding_source_revision_replay.csv',index=False)
