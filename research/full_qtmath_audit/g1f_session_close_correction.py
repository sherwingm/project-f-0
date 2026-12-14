"""Re-mark all G1-F saved replays at the historically correct F&O close."""
import sys,json,io,contextlib
from datetime import date,time
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY');sys.path.insert(0,str(ROOT))
from index_data.load import merge_sources
from scanner.s3_engine import _fill
from server import charges
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
original=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows'];source={x['entry_day']:x for x in original}
replay=pd.read_csv(HERE/'g1f_2x_replay_audit.csv');revision=pd.read_csv(HERE/'g1f_source_revision_replay.csv');sessions=pd.read_csv(HERE/'g1f_current_engine_raw_1x_daily_returns.csv').date.tolist()
if len(replay)!=154 or not replay.status.eq('ok').all():raise ValueError('incomplete recorded replays')
@lru_cache(maxsize=512)
def contract(expiry,day,strike):
 updated=HERE/'fetched_index'/f'{expiry}_{day}.parquet';p=updated if updated.exists() and (expiry,day) in {('2026-10-27','2026-10-19'),('2026-10-27','2026-10-21'),('2026-10-27','2026-10-23')} else STORE/expiry/(day+'.parquet')
 if not p.exists():return None
 raw=pd.read_parquet(p);return merge_sources(raw[(raw.strike==strike)&(raw.option_type=='PE')])
out=[];audit=[]
for cost in (1,2):
 changes=defaultdict(float);total=0.;bad=[]
 for r in replay.itertuples(index=False):
  x=source[r.entry_day];end=getattr(r,f'exit_day_{cost}x');net=float(getattr(r,f'net_rs_{cost}x'))
  updated=revision[(revision.entry_day==r.entry_day)&(revision.scale==cost)]
  if len(updated):net=float(updated.iloc[0].new_net)
  qty=int(x['qty']);h,m=map(int,x['entry_time'].split(':'));fill=_fill(x['entry_market_close'],'BUY',0,time(h,m),float(cost));fee=cost*charges.leg('PE','BUY',qty,fill,on=date.fromisoformat(x['entry_day']))['total']
  prev=0.;parts={};err=None
  for day in (z for z in sessions if x['entry_day']<=z<end):
   clock='18:59' if day=='2024-11-01' else '14:44' if day=='2025-10-21' else '15:39' if day>='2026-08-03' else '15:29'
   d=contract(x['expiry'],day,x['strike']);target=pd.Timestamp(day+' '+clock,tz='Asia/Kolkata')
   if d is None:err=f'{day} file missing';break
   q=d[(d.timestamp<=target)&(d.volume>0)]
   if q.empty:err=f'{day} positive mark missing';break
   last=q.iloc[-1];age=(target-last.timestamp).total_seconds()/60
   if age>30:err=f'{day} mark stale {age} minutes';break
   cum=(float(last.close)-fill)*qty-fee;parts[day]=cum-prev;prev=cum
   audit.append(dict(entry_day=r.entry_day,scale=cost,mark_day=day,target=clock,used=last.timestamp.isoformat(),volume=int(last.volume),age_minutes=age))
  if err:bad.append({'entry_day':r.entry_day,'scale':cost,'error':err});continue
  parts[end]=net-prev
  for day,pnl in parts.items():changes[day]+=pnl
  total+=net
 if bad:
  pd.DataFrame(bad).to_csv(HERE/'g1f_session_close_missing.csv',index=False);print('missing/stale',len(bad));continue
 eq=500000.;vals=[]
 for day in sessions:
  before=eq;eq+=changes[day]
  if eq<=0:raise ValueError('equity exhausted')
  vals.append((day,eq/before-1))
 if abs(eq-500000-total)>.001:raise ValueError('net reconciliation')
 df=pd.DataFrame(vals,columns=['date','daily_return']);path=HERE/f'g1f_session_corrected_{cost}x_daily_returns.csv';df.to_csv(path,index=False)
 for trials in (1,10,50):
  b=io.StringIO()
  with contextlib.redirect_stdout(b):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
  if rc:raise ValueError('CLI error')
  (HERE/f'g1f_session_corrected_{cost}x_trials_{trials}.txt').write_text(b.getvalue(),encoding='utf8')
 a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
 out.append(dict(scale=cost,trades=154,net_rs=total,annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown']))
 print('G1-F',cost,'net',round(total,2),'Sharpe',round(a['sharpe'],4),flush=True)
pd.DataFrame(out).to_csv(HERE/'g1f_session_corrected_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'g1f_session_close_mark_audit.csv',index=False)
