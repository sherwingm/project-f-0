"""Reconstruct existing discovery-period R18 paired-index proxy holdings."""
import sys,io,contextlib
from pathlib import Path
from collections import defaultdict
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
raw=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\index_close_daily.parquet');raw['day']=pd.to_datetime(raw.date).dt.date
pivot=raw[raw['index'].isin(['NIFTY50','NIFTYBANK'])].pivot(index='day',columns='index',values='close').dropna();pivot=pivot[[str(d)<='2021-12-31' for d in pivot.index]]
j=pivot.rename(columns={'NIFTYBANK':'y','NIFTY50':'x'});ly,lx=np.log(j.y),np.log(j.x);beta=(ly.rolling(60).cov(lx)/lx.rolling(60).var()).shift(1);sp=ly-beta*lx;z=(sp-sp.rolling(20).mean())/sp.rolling(20).std();idx=list(j.index)
trades=[];pos=None
for i in range(80,len(idx)):
 zz,day=z.iloc[i],idx[i]
 if pos is None and abs(zz)>2:pos={'i':i,'sgn':-1 if zz>0 else 1,'b':float(np.clip(beta.iloc[i],.2,3))}
 elif pos is not None and ((pos['sgn']<0 and zz<=0) or (pos['sgn']>0 and zz>=0) or abs(zz)>3.5):
  trades.append({**pos,'exit':i});pos=None
if pos is not None:trades.append({**pos,'exit':None})
saved=pd.read_csv(ROOT/'index_research/results/R18_trades.csv');saved=saved[saved.period.eq('D')].copy();saved['day_d']=pd.to_datetime(saved.day).dt.date
if saved.day_d.duplicated().any():raise ValueError('duplicate saved entries')
saved=saved.set_index('day_d');out=[];audit=[]
for t in trades:
 day=idx[t['i']]
 if day not in saved.index:raise ValueError('reconstructed entry absent '+str(day))
 if t['exit'] is not None:
  k=t['i'];e=t['exit'];g=t['sgn']*((j.y.iloc[e]/j.y.iloc[k]-1)-t['b']*(j.x.iloc[e]/j.x.iloc[k]-1))/(1+t['b'])*100
  if abs((g-.06)-float(saved.loc[day,'net_pct']))>1e-7 or abs((g-.12)-float(saved.loc[day,'net_pct_2x']))>1e-7:raise ValueError('saved outcome mismatch '+str(day))
 audit.append(dict(entry_day=day,exit_day=None if t['exit'] is None else idx[t['exit']],direction=t['sgn'],beta=t['b']))
for cost in (1,2):
 changes=defaultdict(float)
 for t in trades:
  k=t['i'];end=t['exit'] if t['exit'] is not None else len(idx);prev=0.
  for i in range(k,end):
   ry=j.y.iloc[i]/j.y.iloc[k]-1;rx=j.x.iloc[i]/j.x.iloc[k]-1;cum=t['sgn']*(ry-t['b']*rx)/(1+t['b'])*1000000-300*cost;changes[idx[i]]+=cum-prev;prev=cum
  if t['exit'] is not None:
   day=idx[k];net=float(saved.loc[day,'net_rs']) if cost==1 else float(saved.loc[day,'net_pct_2x'])/100*1000000;changes[idx[t['exit']]]+=net-prev
 equity=500000.;vals=[];status='computed'
 for day in idx:
  old=equity;equity+=changes[day]
  if equity<=0:status='equity exhausted';break
  vals.append((day.isoformat(),equity/old-1))
 rec=dict(study='R18',existing_cell='ratio',scale=cost,trades=len(trades),open_at_boundary=sum(t['exit'] is None for t in trades),status=status,notes='1m gross index-proxy notional on 500k account; symmetric fixed costs; no bid/ask')
 if status!='computed':out.append(rec);continue
 prefix=f'r18_ratio_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
 for trials in (1,10,50):
  buf=io.StringIO()
  with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
  if rc:raise ValueError('CLI failed')
  (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
 a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
 rec.update(daily_file=path.name,annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);out.append(rec)
 print('R18',cost,status,'trades',len(trades),'open',rec['open_at_boundary'],flush=True)
pd.DataFrame(out).to_csv(HERE/'index_r18_pair_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'index_r18_pair_mtm_audit.csv',index=False)
