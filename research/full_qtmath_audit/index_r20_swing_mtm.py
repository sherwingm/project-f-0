"""Reconstruct R20 discovery swing positions and their two half exits."""
import os,sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT/'index_research/scripts'));from lib import fut_trade
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
saved=pd.read_csv(ROOT/'index_research/results/R20_trades.csv');saved=saved[saved.period.eq('D')].copy();v=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\vix_daily.parquet');v['day']=pd.to_datetime(v.date).dt.date;vix=v.set_index('day')['close'].dropna()
out=[];audit=[]
for ix,cutoff,lot,slip in [('NIFTY50',date(2017,12,31),65,1.),('NIFTYBANK',date(2021,12,31),30,3.)]:
 if ix=='NIFTY50':
  d=pd.read_csv(ROOT/'data/eod2/nifty 50.csv',parse_dates=['Date']);d['day']=d.Date.dt.date;d=d.set_index('day')[['Open','High','Low','Close']]
 else:
  d=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\index_close_daily.parquet');d=d[d['index'].eq('NIFTYBANK')].copy();d['day']=pd.to_datetime(d.date).dt.date;d=d.set_index('day')[['open','high','low','close']];d.columns=['Open','High','Low','Close']
 d=d[d.index<=cutoff].sort_index().astype(float);idx=list(d.index);O,H,Lo,C=(d[k].to_numpy() for k in ('Open','High','Low','Close'));s50=d.Close.rolling(50).mean().to_numpy();e10=d.Close.ewm(span=10,adjust=False).mean().to_numpy();e20=d.Close.ewm(span=20,adjust=False).mean().to_numpy();rng=H-Lo
 for cell in ('all','vix15','nocontr'):
  full=f'{ix}|{cell}';src=saved[saved.cell.eq(full)].copy();src['day_d']=pd.to_datetime(src.day).dt.date
  if src.day_d.duplicated().any():raise ValueError('duplicate source day')
  src=src.set_index('day_d');trades=[];i=60
  while i<len(idx)-2:
   s=i;trend=C[s]>s50[s] and e10[s]>e10[s-5] and e20[s]>e20[s-5];contr=(H[s]<=H[s-1] and Lo[s]>=Lo[s-1]) or rng[s]<=rng[s-6:s+1].min();ok=trend and (contr or cell=='nocontr')
   if cell=='vix15':ok=ok and vix.get(idx[s],np.nan)<15
   ent=s+1
   if not ok or H[ent]<=H[s]:i+=1;continue
   entry=max(O[ent],H[s]);stop=Lo[s];risk=entry-stop
   if risk<=0:i+=1;continue
   target=entry+risk;exits=[None,None];exitdays=[None,None];j=ent
   while j<len(idx) and (exits[0] is None or exits[1] is None):
    first=j==ent
    if Lo[j]<=stop:
     px=stop if first or O[j]>stop else O[j]
     for k in (0,1):
      if exits[k] is None:exits[k]=px;exitdays[k]=j
     break
    if exits[0] is None and H[j]>=target:exits[0]=target if first or O[j]<target else O[j];exitdays[0]=j
    if exits[1] is None and (C[j]<e20[j] or j-ent>=29):exits[1]=C[j];exitdays[1]=j
    j+=1
   trades.append(dict(entry_i=ent,entry=entry,exits=exits,exitdays=exitdays))
   if any(x is None for x in exits):break
   i=j+1
  errs=[];events={1:defaultdict(float),2:defaultdict(float)}
  for t in trades:
   day=idx[t['entry_i']]
   if day not in src.index:errs.append(str(day)+': absent source');continue
   closed=all(x is not None for x in t['exits'])
   for cost in (1,2):
    subnets=[fut_trade(ix,day,1,t['entry'],px,cost_mult=cost)[0]/2 if px is not None else None for px in t['exits']]
    if closed:
     net=sum(subnets);old=float(src.loc[day,'net_rs' if cost==1 else 'net_rs_2x'])
     if abs(net-old)>.03:errs.append(f'{day}: outcome mismatch');continue
    fill=t['entry']+slip*cost;fee=cost*charges.leg('FUT','BUY',lot,fill,on=day)['total']/2
    for leg in (0,1):
     e=t['exitdays'][leg] if t['exitdays'][leg] is not None else len(idx);prev=0.
     for j in range(t['entry_i'],e):
      cum=(C[j]-fill)*lot/2-fee;events[cost][idx[j]]+=cum-prev;prev=cum
     if t['exitdays'][leg] is not None:events[cost][idx[e]]+=subnets[leg]-prev
   audit.append(dict(cell=full,entry_day=day,exit1=None if t['exitdays'][0] is None else idx[t['exitdays'][0]],exit2=None if t['exitdays'][1] is None else idx[t['exitdays'][1]],entry=t['entry'],price1=t['exits'][0],price2=t['exits'][1]))
  for cost in (1,2):
   rec=dict(study='R20',existing_cell=full,scale=cost,trades=len(trades),open_halves=sum(sum(x is None for x in t['exits']) for t in trades),notes='discovery only; fractional half lots; index futures proxy; no bid/ask')
   if errs:rec.update(status='incomplete: source mismatch',details=' | '.join(errs[:10]));out.append(rec);continue
   equity=500000.;vals=[]
   for day in idx:
    prev=equity;equity+=events[cost][day]
    if equity<=0:rec['status']='equity exhausted';break
    vals.append((day.isoformat(),equity/prev-1))
   if 'status' in rec:out.append(rec);continue
   prefix=f'r20_{ix}_{cell}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI failed')
    (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);cc=check_strategy(df.daily_return.to_numpy(),n_trials=50)
   rec.update(status='computed',daily_file=path.name,annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=cc['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);out.append(rec)
  print(full,'trades',len(trades),'mismatches',len(errs),flush=True)
pd.DataFrame(out).to_csv(HERE/'index_r20_swing_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'index_r20_swing_mtm_audit.csv',index=False)
