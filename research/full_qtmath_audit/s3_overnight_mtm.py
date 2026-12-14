"""Reconstruct saved S3 overnight primary-cell account marks; no strategy changes."""
import sys,os,re,io,contextlib
from datetime import date
from functools import lru_cache
from pathlib import Path
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from server import charges
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import main,check_strategy
special={'2024-11-01':'18:59','2025-10-21':'14:44'}
@lru_cache(maxsize=512)
def contract(under,expiry,day,strike,side):
 p=STORE/under/expiry/(day+'.parquet')
 if not p.exists():return None
 raw=pd.read_parquet(p);raw=raw[(raw.strike==strike)&(raw.option_type==side)];return L.merge_sources(raw)
def bar(under,expiry,day,strike,side,clock,exact):
 x=contract(under,expiry,day,strike,side)
 if x is None:return None,'file_missing'
 if x.empty:return None,'contract_missing'
 ts=pd.Timestamp(day+' '+clock,tz='Asia/Kolkata');x=x[(x.timestamp<=ts)&(x.volume>0)]
 if x.empty:return None,'positive_bar_missing'
 row=x.iloc[-1];age=(ts-row.timestamp).total_seconds()/60
 if exact and age!=0:return None,'exact_bar_missing'
 if not exact and age>30:return None,'stale_over_30_minutes'
 return float(row.close),'ok'
inventory=pd.read_csv(HERE/'s3_intraday_batch_summary.csv');inventory=inventory[inventory.status.eq('overnight trades; daily marks needed')]
result=[];errors=[];checks=[]
for item in inventory.itertuples(index=False):
 report=(ROOT/f'data/results/{item.name}_report.md').read_text(encoding='utf8');title=report.splitlines()[0]
 cell=re.search(r'^## Primary cell \((.+)\)',report,re.M).group(1);window=re.search(r'test window (\d{4}-\d\d-\d\d)\s*→\s*(\d{4}-\d\d-\d\d)',title)
 if not window:result.append({'name':item.name,'status':'no declared window'});continue
 lo,hi=window.groups();under='SENSEX' if 'SENSEX' in title.upper() else 'NIFTY';index='SENSEX' if under=='SENSEX' else 'NIFTY50'
 data=pd.read_csv(ROOT/f'data/results/{item.name}_trades.csv');data=data[data.cell.eq(cell)&data.traded.eq(True)]
 if not data.empty:lo=min(lo,data.day.min());hi=max(hi,data.exit_day.max())
 spot=L.spot_1m(lo,hi,index);sessions=set(spot.timestamp.dt.strftime('%Y-%m-%d').unique())
 for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'):
  s=f.stem[-8:];day=f'{s[:4]}-{s[4:6]}-{s[6:]}'
  if lo<=day<=hi and f.stat().st_size>100:sessions.add(day)
 sessions=sorted(sessions)
 for scale in (1,2):
  tr=data[data.cost_mult.eq(scale)];changes={'raw':defaultdict(float),'volume':defaultdict(float)};nets={'raw':0.,'volume':0.};counts={'raw':0,'volume':0};failed={'raw':[],'volume':[]}
  for r in tr.itertuples(index=False):
   legs=re.findall(r'([BS])(\d+(?:\.\d+)?)(CE|PE)@([\d.]+)>([\d.]+)',r.legs)
   if len(legs)!=len(r.legs.split(';')) or not legs:raise ValueError('cannot parse legs '+r.legs)
   entry='15:00' if item.name=='S3_P3' else '14:45';exact=[]
   for direction,strike,side,fi,fo in legs:
    for kind,day,clock in [('entry',r.day,entry),('exit',r.exit_day,r.exit_at)]:
     _,state=bar(under,r.expiry,day,float(strike),side,clock,True);exact.append(state)
   included=all(x=='ok' for x in exact);checks.append({'name':item.name,'scale':scale,'entry_day':r.day,'exit_day':r.exit_day,'included':included,'endpoint_states':';'.join(exact)})
   modes=['raw']+(['volume'] if included else [])
   if r.day not in sessions or r.exit_day not in sessions:
    for mode in modes:failed[mode].append(f'calendar {r.day} {r.exit_day}')
    continue
   legin=sum(scale*charges.leg(side,'BUY' if direction=='B' else 'SELL',int(r.qty),float(fi),on=date.fromisoformat(r.day))['total'] for direction,strike,side,fi,fo in legs)
   prev=0.;parts={};bad=None
   for day in (x for x in sessions if r.day<=x<r.exit_day):
    clock=special.get(day,'15:39' if day>='2026-08-03' else '15:29');cumulative=-legin
    for direction,strike,side,fi,fo in legs:
     px,state=bar(under,r.expiry,day,float(strike),side,clock,False)
     if state!='ok':bad=f'{day} {strike}{side} {state}';break
     cumulative+=(1 if direction=='B' else -1)*(px-float(fi))*int(r.qty)
    if bad:break
    parts[day]=cumulative-prev;prev=cumulative
   if bad:
    for mode in modes:failed[mode].append(f'{r.day}: {bad}')
    continue
   parts[r.exit_day]=float(r.net_rs)-prev
   for mode in modes:
    for day,p in parts.items():changes[mode][day]+=p
    counts[mode]+=1;nets[mode]+=float(r.net_rs)
  for mode in ('raw','volume'):
   rec={'name':item.name,'cost':scale,'mode':mode,'expected_trades':len(tr) if mode=='raw' else sum(1 for c in checks if c['name']==item.name and c['scale']==scale and c['included']),
        'reconstructed_trades':counts[mode],'missing_mark_trades':len(failed[mode]),'sessions':len(sessions),'net_rs':nets[mode],
        'notes':'recorded rounded entry fills; source-merged last positive-volume close <=30m old; no bid/ask'}
   errors += [{'name':item.name,'scale':scale,'mode':mode,'detail':e} for e in failed[mode]]
   if failed[mode]:rec['status']='incomplete: missing held marks';result.append(rec);continue
   equity=500000.;daily=[]
   for day in sessions:
    old=equity;equity+=changes[mode][day]
    if equity<=0:rec['status']='equity exhausted';break
    daily.append((day,equity/old-1))
   if len(daily)!=len(sessions):result.append(rec);continue
   if abs(equity-500000-nets[mode])>.001:raise ValueError('pnl reconciliation')
   prefix=item.name.lower()+f'_overnight_{mode}_{scale}x';file=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(daily,columns=['date','daily_return']);df.to_csv(file,index=False)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(file),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI failed')
    (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
   rec.update(status='computed',daily_file=str(file.relative_to(HERE)),annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);result.append(rec)
  print(item.name,scale,'raw/filtered',counts,'missing marks', {k:len(v) for k,v in failed.items()},flush=True)
pd.DataFrame(result).to_csv(HERE/'s3_overnight_mtm_summary.csv',index=False)
pd.DataFrame(errors,columns=['name','scale','mode','detail']).to_csv(HERE/'s3_overnight_mtm_missing.csv',index=False)
pd.DataFrame(checks).to_csv(HERE/'s3_overnight_endpoint_audit.csv',index=False)
