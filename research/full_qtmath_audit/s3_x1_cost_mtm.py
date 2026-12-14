"""Existing X1 primary put, exact daily stop-before-target and 2x cost replay."""
import sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
src=pd.read_csv(ROOT/'data/results/S3_X1_trades.csv');label='overnight · PE · 0 out · target 200 % · stop 50 %';src=src[src.cell.eq(label)&src['skip'].isna()].copy()
if len(src)!=142:raise ValueError('X1 primary cohort mismatch')
for col in ('day','entry_day'):src[col+'_d']=pd.to_datetime(src[col]).dt.date
idx=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\index_close_daily.parquet');idx=idx[idx['index'].eq('NIFTY50')];idx['day']=pd.to_datetime(idx.date).dt.date;sessions=sorted(x for x in idx.day.unique() if date(2022,1,3)<=x<=date(2024,9,30))
b=pd.read_parquet(ROOT/'index_research/data/bhav_NIFTY.parquet',columns=['TradDt','XpryDt','FinInstrmTp','StrkPric','OptnTp','OpnPric','HghPric','LwPric','ClsPric','TtlTradgVol'])
b=b[(b.FinInstrmTp=='IDO')&(b.OptnTp=='PE')&b.TradDt.isin(set(src.day_d)|set(src.entry_day_d))&b.XpryDt.isin(src.day_d)&b.StrkPric.isin(src.strike)]
lookup={(r.TradDt,r.XpryDt,float(r.StrkPric)):(float(r.OpnPric),float(r.HghPric),float(r.LwPric),float(r.ClsPric),int(r.TtlTradgVol)) for r in b.itertuples(index=False)}
def model(px0,bar,qty,cost):
 slip=.01*cost;fill=px0*(1+slip);op,hi,lo,cl,vol=bar;target=fill*3.;stop=fill*.5
 if op>=target:out=max(target,op*(1-slip));reason='gap target'
 elif op<=stop:out=op*(1-slip);reason='gap stop'
 elif lo<=stop:out=stop*(1-slip);reason='stop'
 elif hi>=target:out=target;reason='target'
 else:out=cl*(1-slip);reason='close'
 feein=cost*charges.leg('PE','BUY',qty,fill)['total'];feeout=cost*charges.leg('PE','SELL',qty,out)['total'];net=(out-fill)*qty-feein-feeout
 return fill,out,feein,net,reason
out=[];audit=[]
for cost in (1,2):
 changes={'raw':defaultdict(float),'volume':defaultdict(float)};totals={'raw':0.,'volume':0.};counts={'raw':0,'volume':0};bad={'raw':[],'volume':[]}
 for r in src.itertuples(index=False):
  entry=lookup.get((r.entry_day_d,r.day_d,float(r.strike)));exitbar=lookup.get((r.day_d,r.day_d,float(r.strike)))
  if entry is None or exitbar is None:
   for mode in ('raw','volume'):bad[mode].append(r.day+': missing bhavcopy row')
   continue
  fill,exitpx,feein,net,reason=model(entry[3],exitbar,int(r.lot),cost)
  if cost==1 and (abs(net-r.net_rs)>.03 or reason!=r.why):
   for mode in ('raw','volume'):bad[mode].append(r.day+': source mismatch')
   continue
  eligible=entry[4]>0 and exitbar[4]>0;net=round(net,2);entry_pnl=(entry[3]-fill)*int(r.lot)-feein
  audit.append(dict(day=r.day,entry_day=r.entry_day,cost=cost,entry_volume=entry[4],exit_volume=exitbar[4],eligible=eligible,exit_reason=reason,net_rs=net))
  for mode in ['raw']+(['volume'] if eligible else []):
   changes[mode][r.entry_day_d]+=entry_pnl;changes[mode][r.day_d]+=net-entry_pnl;counts[mode]+=1;totals[mode]+=net
 for mode in ('raw','volume'):
  rec=dict(name='S3_X1',cost=cost,mode=mode,trades=counts[mode],missing_mark_trades=len(bad[mode]),notes='daily OHLC stop-before-target; 2x modeled costs; no intraday order or bid/ask')
  if bad[mode]:rec.update(status='incomplete',details=' | '.join(bad[mode][:20]));out.append(rec);continue
  eq=500000.;vals=[]
  for day in sessions:
   old=eq;eq+=changes[mode][day]
   if eq<=0:rec['status']='equity exhausted';break
   vals.append((day.isoformat(),eq/old-1))
  if 'status' in rec:out.append(rec);continue
  if abs(eq-500000-totals[mode])>.01:raise ValueError('net reconciliation')
  prefix=f's3_x1_{mode}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
  for trials in (1,10,50):
   b1=io.StringIO()
   with contextlib.redirect_stdout(b1):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
   if rc:raise ValueError('CLI failed')
   (HERE/f'{prefix}_trials_{trials}.txt').write_text(b1.getvalue(),encoding='utf8')
  a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b1=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
  rec.update(status='computed',daily_file=path.name,net_rs=totals[mode],annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b1['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);out.append(rec)
 print('X1',cost,'counts',counts,'errors',{k:len(v) for k,v in bad.items()},flush=True)
pd.DataFrame(out).to_csv(HERE/'s3_x1_cost_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'s3_x1_cost_mtm_audit.csv',index=False)
