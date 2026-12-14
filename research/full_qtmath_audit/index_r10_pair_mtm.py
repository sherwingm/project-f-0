"""Mark existing R10 discovery stock-pair positions at daily closes."""
import sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
saved=pd.read_csv(ROOT/'index_research/results/R10_trades.csv');saved=saved[saved.period.eq('D')].copy();out=[];audit=[]
for pair,g in saved.groupby(saved.cell.str.split('|',regex=False).str[0]):
 y,x=pair.split('-');a=pd.read_csv(ROOT/f'data/eod2/{y}.csv',parse_dates=['Date']);b=pd.read_csv(ROOT/f'data/eod2/{x}.csv',parse_dates=['Date'])
 for q in (a,b):q['d']=q.Date.dt.date;q.set_index('d',inplace=True)
 j=a[['Open','Close']].join(b[['Open','Close']],lsuffix='_y',rsuffix='_x',how='inner').sort_index();j=j[[(date(2011,1,1)<=day<=date(2018,12,31)) for day in j.index]]
 ly,lx=np.log(j.Close_y),np.log(j.Close_x);beta=(ly.rolling(60).cov(lx)/lx.rolling(60).var()).shift(1);spread=ly-beta*lx;z=(spread-spread.rolling(20).mean())/spread.rolling(20).std();idx=list(j.index);pos={d:i for i,d in enumerate(idx)}
 for cell,tr in g.groupby('cell'):
  events={1:defaultdict(float),2:defaultdict(float)};boundary=0;err=[]
  for r in tr.itertuples(index=False):
   entry=pd.Timestamp(r.day).date();exitday=pd.Timestamp(r.exit_day).date()
   if entry not in pos or pos[entry]<1:err.append(r.day+': missing entry/signal');continue
   k=pos[entry];signal=k-1;zz=z.iloc[signal];sgn=-1 if zz>2 else 1 if zz< -2 else 0;hedge=float(np.clip(beta.iloc[signal],.2,3))
   if sgn==0 or not np.isfinite(hedge):err.append(r.day+': signal/beta mismatch');continue
   py=float(j.Open_y.iloc[k]);px=float(j.Open_x.iloc[k]);closed=exitday<=idx[-1]
   if closed:
    if exitday not in pos:err.append(r.day+': missing exit');continue
    e=pos[exitday];gross=sgn*((float(j.Open_y.iloc[e])/py-1)-hedge*(float(j.Open_x.iloc[e])/px-1))/(1+hedge)*100
    if abs((gross-.2)-r.net_pct)>1e-7 or abs((gross-.4)-r.net_pct_2x)>1e-7:err.append(r.day+': saved outcome mismatch');continue
   else:e=len(idx);boundary+=1
   audit.append(dict(cell=cell,entry=r.day,exit=r.exit_day,direction=sgn,beta=hedge,open_at_boundary=not closed))
   for cost in (1,2):
    prev=0.
    for i in range(k,e):
     ret=sgn*((float(j.Close_y.iloc[i])/py-1)-hedge*(float(j.Close_x.iloc[i])/px-1))/(1+hedge)
     cum=ret*1000000-1000*cost;events[cost][idx[i]]+=cum-prev;prev=cum
    if closed:
     net=float(r.net_rs) if cost==1 else float(r.net_pct_2x)/100*1000000;events[cost][exitday]+=net-prev
  for cost in (1,2):
   rec=dict(study='R10',existing_cell=cell,scale=cost,trades=len(tr),open_at_boundary=boundary,missing=len(err),notes='stock pair; 1m modeled gross notional on 500k; daily prices, no bid/ask')
   if err:rec.update(status='incomplete',details=' | '.join(err[:10]));out.append(rec);continue
   equity=500000.;vals=[]
   for day in (d for d in idx if d>=date(2012,1,1)):
    old=equity;equity+=events[cost][day]
    if equity<=0:rec['status']='equity exhausted';break
    vals.append((day.isoformat(),equity/old-1))
   if 'status' in rec:out.append(rec);continue
   prefix=f'r10_{pair}_{cell.split("|")[-1]}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI error')
    (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a1=check_strategy(df.daily_return.to_numpy(),n_trials=1);b1=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
   rec.update(status='computed',daily_file=path.name,annual_return=a1['ann_return'],sharpe=a1['sharpe'],psr=a1['psr'],dsr10=b1['dsr'],dsr50=c['dsr'],max_drawdown=a1['max_drawdown'],half_kelly=a1['kelly_half']);out.append(rec)
  print(cell,'trades',len(tr),'boundary',boundary,'errors',len(err),flush=True)
pd.DataFrame(out).to_csv(HERE/'index_r10_pair_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'index_r10_pair_mtm_audit.csv',index=False)
