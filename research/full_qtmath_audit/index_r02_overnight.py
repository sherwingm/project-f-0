"""MTM saved R02 overnight discovery proxy futures: original signal/costs."""
import os,sys,io,contextlib,re
from datetime import date
from pathlib import Path
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from server import charges
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
lot={'NIFTY50':65,'NIFTYBANK':30,'SENSEX':20};slip={'NIFTY50':1.,'NIFTYBANK':3.,'SENSEX':3.};cal={};close={}
for ix in lot:
 s=L.spot_1m('2021-10-20','2024-01-15',ix);s['day']=s.timestamp.dt.strftime('%Y-%m-%d');n=s.groupby('day').size();cal[ix]=sorted(n[n>=300].index)
 mark=s[s.timestamp.dt.strftime('%H:%M').eq('15:29')];close[ix]=mark.set_index('day')['close'].to_dict()
d=pd.read_csv(ROOT/'index_research/results/R02_trades.csv');d=d[d.period.eq('D') & d.cell.str.startswith('overnight_')];out=[]
for (ix,cell),tr in d.groupby(['index','cell']):
 rec={'study':'R02','instrument':ix,'existing_cell':cell,'period':'discovery only','status':'','notes':'index proxy, no basis or order-book quotes; recorded next >=300-bar session'};out.append(rec)
 sessions=cal[ix];nextday=dict(zip(sessions,sessions[1:]));last=max(tr.day)
 if not set(tr.day).issubset(nextday) or any(x not in close[ix] for x in tr.day):rec['status']='missing mark or next session';continue
 stop=max('2023-12-31',nextday[last]);used=[x for x in sessions if x<=stop and x>='2021-10-20']
 for cost in (1,2):
  events=defaultdict(float);total=0.
  for r in tr.itertuples(index=False):
   direction=int(r.dir);fill=r.entry+direction*slip[ix]*cost;side='BUY' if direction>0 else 'SELL'
   fee=cost*charges.leg('FUT',side,lot[ix],fill,on=date.fromisoformat(r.day))['total']
   entry_pnl=direction*(close[ix][r.day]-fill)*lot[ix]-fee
   net=float(r.net_rs if cost==1 else r.net_rs_2x);events[r.day]+=entry_pnl;events[nextday[r.day]]+=net-entry_pnl;total+=net
  equity=500000.;vals=[]
  for day in used:
   prev=equity;equity+=events[day]
   if equity<=0:rec['status']='equity exhausted';break
   vals.append((day,equity/prev-1))
  if rec['status']:break
  if abs(equity-500000-total)>.01:raise ValueError('pnl reconciliation')
  name=f'r02_{ix}_{cell}_{cost}x';path=HERE/f'{name}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
  for trials in (1,10,50):
   buf=io.StringIO()
   with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
   if rc:raise ValueError('CLI failed')
   (HERE/f'{name}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
  a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
  for k,v in [('trades',len(tr)),('sessions',len(df)),('net_rs',total),('annual_return',a['ann_return']),('sharpe',a['sharpe']),('psr',a['psr']),('dsr10',b['dsr']),('dsr50',c['dsr']),('max_drawdown',a['max_drawdown']),('half_kelly',a['kelly_half']),('daily_file',str(path.relative_to(HERE)))]:rec[f'{k}_{cost}x']=v
 if not rec['status']:rec['status']='computed; in-process qtmath CLI; discovery sample only'
 print(ix,cell,rec['status'],flush=True)
pd.DataFrame(out).to_csv(HERE/'index_r02_overnight_summary.csv',index=False)
