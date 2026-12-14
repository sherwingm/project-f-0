"""Reconstruct discovery R19 calendar-straddle daily marks from bhavcopy."""
import sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
saved=pd.read_csv(ROOT/'index_research/results/R19_trades.csv');saved=saved[saved.period.eq('D')].copy();saved['day_d']=pd.to_datetime(saved.day).dt.date;saved['exp_d']=pd.to_datetime(saved.expiry).dt.date
ic=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\index_close_daily.parquet');ic=ic[ic['index'].eq('NIFTY50')];ic['day']=pd.to_datetime(ic.date).dt.date;spot=ic.set_index('day')['close']
lo=date(2018,1,1);hi=max(saved.exp_d);sessions=sorted(d for d in spot.index.unique() if lo<=d<=hi)
o=pd.read_parquet(ROOT/'index_research/data/bhav_NIFTY.parquet',columns=['TradDt','XpryDt','FinInstrmTp','StrkPric','OptnTp','ClsPric','TtlTradgVol']);o=o[(o.FinInstrmTp=='IDO')&(o.TradDt>=lo)&(o.TradDt<=hi)]
byexp=dict(iter(o.groupby('XpryDt')));exps=sorted(byexp);next_exp=dict(zip(exps,exps[1:]));events={};audit=[];results=[]
for (day,e),_ in saved.groupby(['day_d','exp_d']):
 e2=next_exp.get(e);meta={'error':None,'missing':[]}
 if e2 is None or day not in spot.index or e not in spot.index:meta['error']='expiry or spot missing';events[(day,e)]=meta;continue
 nraw=byexp[e];fraw=byexp[e2];near=nraw[(nraw.TradDt==day)&(nraw.TtlTradgVol>0)];far=fraw[(fraw.TradDt==day)&(fraw.TtlTradgVol>0)];start=pd.concat([near,far])
 ks=np.array(sorted(set(near.StrkPric)&set(far.StrkPric)))
 if len(ks)==0:meta['error']='no common traded strike';events[(day,e)]=meta;continue
 k=float(ks[np.argmin(abs(ks-float(spot.loc[day])))]);legs=[]
 for expiry,direction in [(e,-1),(e2,1)]:
  for side in ('CE','PE'):
   x=start[(start.XpryDt==expiry)&(start.StrkPric==k)&(start.OptnTp==side)]
   if x.empty:meta['error']='entry leg missing';break
   legs.append((expiry,direction,side,float(x.ClsPric.iloc[0])))
  if meta['error']:break
 if meta['error']:events[(day,e)]=meta;continue
 q=pd.concat([nraw[nraw.StrkPric.eq(k)],fraw[fraw.StrkPric.eq(k)]]);q=q[q.OptnTp.isin(['CE','PE'])];lookup={(r.TradDt,r.XpryDt,r.OptnTp):(float(r.ClsPric),int(r.TtlTradgVol)) for r in q.itertuples(index=False)}
 held={}
 for dd in (x for x in sessions if day<=x<e):
  marks=[lookup.get((dd,expiry,side)) for expiry,direction,side,price in legs]
  if any(z is None or z[0]<=0 or z[1]<=0 for z in marks):meta['missing'].append(str(dd));continue
  held[dd]=sum(direction*z[0] for (expiry,direction,side,price),z in zip(legs,marks))
 exits=[lookup.get((e,expiry,side)) for expiry,direction,side,price in legs]
 if any(exits[i] is None or exits[i][1]<=0 for i in (2,3)):meta['error']='far expiry close missing'
 meta.update(expiry2=e2,strike=k,legs=legs,held=held,exit_volume_ok=all(z is not None and z[1]>0 for z in exits),exits=exits,intrinsic=max(0,float(spot.loc[e])-k)+max(0,k-float(spot.loc[e])))
 events[(day,e)]=meta
for cell,tr in saved.groupby('cell'):
 for cost in (1,2):
  changes={'raw':defaultdict(float),'volume':defaultdict(float)};counts={'raw':0,'volume':0};totals={'raw':0.,'volume':0.};bad={'raw':[],'volume':[]}
  for r in tr.itertuples(index=False):
   m=events[(r.day_d,r.exp_d)];eligible=not m.get('error') and m.get('exit_volume_ok',False);modes=['raw']+(['volume'] if eligible else [])
   audit.append(dict(cell=cell,day=r.day,expiry=r.expiry,scale=cost,entry_error=m.get('error'),missing_marks=';'.join(m['missing']),exit_volume_ok=m.get('exit_volume_ok',False)))
   if m.get('error') or m['missing']:
    for mode in (['raw','volume'] if m.get('error') else modes):bad[mode].append(r.day+': '+str(m.get('error') or 'missing '+','.join(m['missing'])))
    continue
   legs=m['legs'];slip=.01*cost;filled=[price*(1+direction*slip) for expiry,direction,side,price in legs]
   fees=sum(charges.leg(side,'BUY' if direction==1 else 'SELL',65,price,on=r.day_d)['total'] for expiry,direction,side,price in legs)*cost
   farout=[z[0] for z in m['exits'][2:]];feesout=sum(charges.leg(side,'SELL',65,px,on=r.exp_d)['total'] for side,px in zip(('CE','PE'),farout))*cost
   near=sum(price for expiry,direction,side,price in legs[:2]);far=sum(price for expiry,direction,side,price in legs[2:]);net=((near*(1-slip)-m['intrinsic'])+(sum(farout)*(1-slip)-far*(1+slip)))*65-fees-feesout
   savednet=float(r.net_rs if cost==1 else r.net_rs_2x)
   if abs(net-savednet)>.03:
    for mode in modes:bad[mode].append(r.day+': saved outcome mismatch')
    continue
   entry_value=sum(direction*px for (expiry,direction,side,price),px in zip(legs,filled));prev=0.;parts={}
   for dd in (x for x in sessions if r.day_d<=x<r.exp_d):
    cum=(m['held'][dd]-entry_value)*65-fees;parts[dd]=cum-prev;prev=cum
   parts[r.exp_d]=savednet-prev
   for mode in modes:
    for dd,value in parts.items():changes[mode][dd]+=value
    counts[mode]+=1;totals[mode]+=savednet
  for mode in ('raw','volume'):
   rec=dict(study='R19',existing_cell=cell,scale=cost,mode=mode,trades=counts[mode],missing_marks=len(bad[mode]),missing_details=' | '.join(bad[mode][:20]),notes='daily bhavcopy marks; expiry intrinsic; no bid/ask')
   if bad[mode]:rec['status']='incomplete: missing marks/outcome mismatch';results.append(rec);continue
   end=max(date(2021,12,31),max(tr.exp_d));days=[x for x in sessions if x<=end];equity=500000.;vals=[]
   for day in days:
    old=equity;equity+=changes[mode][day]
    if equity<=0:rec['status']='equity exhausted';break
    vals.append((day.isoformat(),equity/old-1))
   if len(vals)!=len(days):results.append(rec);continue
   if abs(equity-500000-totals[mode])>.01:raise ValueError('net reconciliation')
   prefix=f'r19_{cell.replace("|","_")}_{mode}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI failed')
    (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
   rec.update(status='computed',daily_file=path.name,annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);results.append(rec)
 print('R19',cell,'completed',flush=True)
pd.DataFrame(results).to_csv(HERE/'index_r19_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'index_r19_mark_audit.csv',index=False)
