"""Reconstruct recorded V1 primary straddles' daily equity and endpoint screen."""
import sys,os,re,io,contextlib
from datetime import date
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from server import charges
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
@lru_cache(maxsize=512)
def contract(expiry,day,strike,side):
 p=STORE/expiry/(day+'.parquet')
 if not p.exists():return None
 d=pd.read_parquet(p);return L.merge_sources(d[(d.strike==strike)&(d.option_type==side)])
def bar(expiry,day,strike,side,clock,exact):
 x=contract(expiry,day,strike,side)
 if x is None:return None,'file_missing'
 if x.empty:return None,'contract_missing'
 ts=pd.Timestamp(day+' '+clock,tz='Asia/Kolkata');x=x[(x.timestamp<=ts)&(x.volume>0)]
 if x.empty:return None,'positive_bar_missing'
 r=x.iloc[-1];age=(ts-r.timestamp).total_seconds()/60
 if (exact and age!=0) or (not exact and age>30):return None,'bar_missing_or_stale'
 return float(r.close),'ok'
d=pd.read_csv(ROOT/'data/results/S3_V1_trades.csv');first=d[(d.cost=='1x')&d.entry.eq('14:45')&d.hold.eq('expiry')&d['skip'].isna()&(d.ratio10<1)]
second=d[(d.cost=='2x')&d.day.isin(first.day)];
if len(first)!=51 or len(second)!=51 or set(first.day)!=set(second.day):raise ValueError('primary cohort mismatch')
hi=max('2026-10-30',first.out_day.max(),second.out_day.max());lo='2025-10-01';spot=L.spot_1m(lo,hi,'NIFTY50');sessions=set(spot.timestamp.dt.strftime('%Y-%m-%d').unique())
for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'):
 s=f.stem[-8:];day=f'{s[:4]}-{s[4:6]}-{s[6:]}'
 if lo<=day<=hi and f.stat().st_size>100:sessions.add(day)
sessions=sorted(sessions);out=[];audit=[];errors=[]
for scale,tr in [(1,first),(2,second)]:
 changes={'raw':defaultdict(float),'volume':defaultdict(float)};counts={'raw':0,'volume':0};totals={'raw':0.,'volume':0.};bad={'raw':[],'volume':[]}
 for x in tr.itertuples(index=False):
  legs=re.findall(r'([BS])(\d+(?:\.\d+)?)(CE|PE)@([\d.]+)>([\d.]+)',x.legs)
  if len(legs)!=2:raise ValueError('bad legs')
  qty=L.lot_on(date.fromisoformat(x.day),'NIFTY',date.fromisoformat(x.expiry));states=[]
  for direct,strike,side,fi,fo in legs:
   for day,clock in [(x.day,'14:45'),(x.out_day,'15:15')]:states.append(bar(x.expiry,day,float(strike),side,clock,True)[1])
  eligible=all(s=='ok' for s in states);audit.append(dict(day=x.day,scale=scale,eligible=eligible,endpoint_states=';'.join(states)))
  modes=['raw']+(['volume'] if eligible else []);fees=sum(scale*charges.leg(side,'BUY' if direct=='B' else 'SELL',qty,float(fi),on=date.fromisoformat(x.day))['total'] for direct,strike,side,fi,fo in legs)
  prior=0.;parts={};err=None
  for day in (z for z in sessions if x.day<=z<x.out_day):
   clock='14:44' if day=='2025-10-21' else '15:39' if day>='2026-08-03' else '15:29';cum=-fees
   for direct,strike,side,fi,fo in legs:
    px,state=bar(x.expiry,day,float(strike),side,clock,False)
    if state!='ok':err=f'{day} {strike}{side} {state}';break
    cum+=(1 if direct=='B' else -1)*(px-float(fi))*qty
   if err:break
   parts[day]=cum-prior;prior=cum
  if err or x.day not in sessions or x.out_day not in sessions:
   for mode in modes:bad[mode].append(x.day+': '+str(err or 'calendar missing'))
   continue
  parts[x.out_day]=float(x.net_rs)-prior
  for mode in modes:
   for day,p in parts.items():changes[mode][day]+=p
   counts[mode]+=1;totals[mode]+=float(x.net_rs)
 for mode in ('raw','volume'):
  rec=dict(name='S3_V1',cost=scale,mode=mode,trades=counts[mode],missing_mark_trades=len(bad[mode]),net_rs=totals[mode],notes='saved 1x/2x primary; rounded fills; retrospective volume screen; no bid/ask')
  errors += [dict(cost=scale,mode=mode,detail=x) for x in bad[mode]]
  if bad[mode]:rec['status']='incomplete: missing held marks';out.append(rec);continue
  equity=500000.;vals=[]
  for day in sessions:
   old=equity;equity+=changes[mode][day]
   if equity<=0:rec['status']='equity exhausted';break
   vals.append((day,equity/old-1))
  if len(vals)!=len(sessions):out.append(rec);continue
  if abs(equity-500000-totals[mode])>.001:raise ValueError('pnl reconciliation')
  prefix=f's3_v1_{mode}_{scale}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
  for trials in (1,10,50):
   b=io.StringIO()
   with contextlib.redirect_stdout(b):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
   if rc:raise ValueError('CLI failure')
   (HERE/f'{prefix}_trials_{trials}.txt').write_text(b.getvalue(),encoding='utf8')
  a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
  rec.update(status='computed',daily_file=path.name,sessions=len(sessions),annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);out.append(rec)
 print('V1',scale,'raw/screen',counts,'missing', {k:len(v) for k,v in bad.items()},flush=True)
pd.DataFrame(out).to_csv(HERE/'s3_v1_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'s3_v1_endpoint_audit.csv',index=False);pd.DataFrame(errors,columns=['cost','mode','detail']).to_csv(HERE/'s3_v1_missing.csv',index=False)
