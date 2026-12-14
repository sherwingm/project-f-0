"""Mark existing L1 long straddles using dated daily bhavcopy."""
import sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
tr=pd.read_csv(ROOT/'data/results/S3_L1_trades.csv');
for col in ('day','exit_day','expiry'):tr[col+'_d']=pd.to_datetime(tr[col]).dt.date
ic=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\index_close_daily.parquet');ic=ic[ic['index'].eq('NIFTY50')];ic['day']=pd.to_datetime(ic.date).dt.date;sessions=sorted(x for x in ic.day.unique() if date(2018,1,1)<=x<=date(2021,12,31))
b=pd.read_parquet(ROOT/'index_research/data/bhav_NIFTY.parquet',columns=['TradDt','XpryDt','FinInstrmTp','StrkPric','OptnTp','ClsPric','TtlTradgVol']);b=b[(b.FinInstrmTp=='IDO')&b.XpryDt.isin(tr.expiry_d)&(b.TradDt>=min(sessions))&(b.TradDt<=max(sessions))]
lookup={(r.TradDt,r.XpryDt,float(r.StrkPric),r.OptnTp):(float(r.ClsPric),int(r.TtlTradgVol)) for r in b.itertuples(index=False)};out=[];audit=[]
for cost in (1,2):
 changes={'raw':defaultdict(float),'volume':defaultdict(float)};counts={'raw':0,'volume':0};totals={'raw':0.,'volume':0.};bad={'raw':[],'volume':[]}
 for r in tr.itertuples(index=False):
  entry=[lookup.get((r.day_d,r.expiry_d,float(r.strike),side)) for side in ('CE','PE')];exitq=[lookup.get((r.exit_day_d,r.expiry_d,float(r.strike),side)) for side in ('CE','PE')]
  eligible=all(x is not None and x[1]>0 for x in entry+exitq);modes=['raw']+(['volume'] if eligible else [])
  audit.append(dict(day=r.day,scale=cost,exit_day=r.exit_day,eligible=eligible,entry_volume=';'.join(str(x[1]) if x else 'missing' for x in entry),exit_volume=';'.join(str(x[1]) if x else 'missing' for x in exitq)))
  if r.exit_fallback:
   for mode in modes:bad[mode].append(r.day+': unequal exit leg dates cannot be inferred')
   continue
  slip=.01*cost;buy=[r.ce_in*(1+slip),r.pe_in*(1+slip)];sell=[r.ce_out*(1-slip),r.pe_out*(1-slip)];qty=int(r.lot)
  buyfee=sum(charges.leg(side,'BUY',qty,px)['total'] for side,px in zip(('CE','PE'),buy))*cost
  sellfee=sum(charges.leg(side,'SELL',qty,px)['total'] for side,px in zip(('CE','PE'),sell))*cost
  net=round((sum(sell)-sum(buy))*qty-buyfee-sellfee,2)
  if cost==1 and abs(net-r.net_rs)>.02:
   for mode in modes:bad[mode].append(r.day+': saved net mismatch')
   continue
  parts={};prev=0.;err=None
  for day in (x for x in sessions if r.day_d<=x<r.exit_day_d):
   q=[lookup.get((day,r.expiry_d,float(r.strike),side)) for side in ('CE','PE')]
   if any(x is None or x[0]<=0 or x[1]<=0 for x in q):err=f'{day} missing/nontrading leg';break
   cum=(sum(x[0] for x in q)-sum(buy))*qty-buyfee;parts[day]=cum-prev;prev=cum
  if err:
   for mode in modes:bad[mode].append(r.day+': '+err)
   continue
  parts[r.exit_day_d]=net-prev
  for mode in modes:
   for day,value in parts.items():changes[mode][day]+=value
   counts[mode]+=1;totals[mode]+=net
 for mode in ('raw','volume'):
  rec=dict(name='S3_L1',cost=cost,mode=mode,trades=counts[mode],missing_mark_trades=len(bad[mode]),net_rs=totals[mode],notes='daily bhavcopy marks, original current-rate cost formula, no bid/ask')
  if bad[mode]:rec.update(status='incomplete',details=' | '.join(bad[mode][:20]));out.append(rec);continue
  equity=500000.;vals=[]
  for day in sessions:
   prev=equity;equity+=changes[mode][day]
   if equity<=0:rec['status']='equity exhausted';break
   vals.append((day.isoformat(),equity/prev-1))
  if 'status' in rec:out.append(rec);continue
  if abs(equity-500000-totals[mode])>.01:raise ValueError('reconciliation')
  prefix=f's3_l1_{mode}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
  for trials in (1,10,50):
   b1=io.StringIO()
   with contextlib.redirect_stdout(b1):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
   if rc:raise ValueError('CLI failure')
   (HERE/f'{prefix}_trials_{trials}.txt').write_text(b1.getvalue(),encoding='utf8')
  a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b1=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
  rec.update(status='computed',daily_file=path.name,annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b1['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);out.append(rec)
 print('L1',cost,counts,'missing', {k:len(v) for k,v in bad.items()},flush=True)
pd.DataFrame(out).to_csv(HERE/'s3_l1_daily_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'s3_l1_daily_endpoint_audit.csv',index=False)
