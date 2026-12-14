"""Reconstruct recorded R09 discovery straddles with actual daily bhav marks."""
import sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
saved=pd.read_csv(ROOT/'index_research/results/R09_trades.csv');saved=saved[saved.period.eq('D')].copy()
ic=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\index_close_daily.parquet');ic['day']=pd.to_datetime(ic.date).dt.date
allresults=[];allaudit=[]
for under,idx,qty in [('NIFTY','NIFTY50',65),('BANKNIFTY','NIFTYBANK',30)]:
 rows=saved[saved['index'].eq(under)].copy();rows['day_d']=pd.to_datetime(rows.day).dt.date;rows['exp_d']=pd.to_datetime(rows.expiry).dt.date
 index=ic[ic['index'].eq(idx)].set_index('day')['close'];start=date(2018,1,1);end=max(rows.exp_d);sessions=sorted(d for d in index.index.unique() if start<=d<=end)
 b=pd.read_parquet(ROOT/f'index_research/data/bhav_{under}.parquet',columns=['TradDt','XpryDt','FinInstrmTp','StrkPric','OptnTp','ClsPric','TtlTradgVol'])
 b=b[(b.FinInstrmTp=='IDO')&(b.TradDt>=start)&(b.TradDt<=end)&b.XpryDt.isin(rows.exp_d.unique())]
 byexp={e:g for e,g in b.groupby('XpryDt')};events={}
 for (d,e),_ in rows.groupby(['day_d','exp_d']):
  g=byexp.get(e);err=None;meta={}
  if g is None or d not in index.index or e not in index.index:err='missing source/spot'
  else:
   chain=g[g.TradDt.eq(d)];strikes=np.array(sorted(chain.StrkPric.unique()))
   if not len(strikes):err='entry chain missing'
   else:
    k=float(strikes[np.argmin(abs(strikes-float(index.loc[d])))]);meta['strike']=k
    leg=g[g.StrkPric.eq(k) & g.OptnTp.isin(['CE','PE'])];lookup={(r.TradDt,r.OptnTp):(float(r.ClsPric),int(r.TtlTradgVol)) for r in leg.itertuples(index=False)}
    entry=[lookup.get((d,side)) for side in ('CE','PE')]
    if any(x is None or x[0]<=0 or x[1]<=0 for x in entry):err='entry leg missing/nontrading'
    else:
     marks={};missing=[]
     for day in (x for x in sessions if d<=x<e):
      q=[lookup.get((day,side)) for side in ('CE','PE')]
      if any(x is None or x[0]<=0 or x[1]<=0 for x in q):missing.append(str(day));continue
      marks[day]=sum(x[0] for x in q)
     exitlegs=[lookup.get((e,side)) for side in ('CE','PE')]
     meta.update(entry=entry,marks=marks,missing=missing,exit_volume_ok=all(x is not None and x[1]>0 for x in exitlegs),intrinsic=max(0,float(index.loc[e])-k)+max(0,k-float(index.loc[e])))
  meta['error']=err;events[(d,e)]=meta
 for cell,tr in rows.groupby('cell'):
  direction=-1 if '|short_' in cell else 1
  for cost in (1,2):
   changes={'raw':defaultdict(float),'volume':defaultdict(float)};count={'raw':0,'volume':0};total={'raw':0.,'volume':0.};bad={'raw':[],'volume':[]}
   for r in tr.itertuples(index=False):
    m=events[(r.day_d,r.exp_d)];eligible=not m.get('error') and m.get('exit_volume_ok',False);modes=['raw']+(['volume'] if eligible else [])
    allaudit.append(dict(cell=cell,day=r.day,expiry=r.expiry,scale=cost,entry_error=m.get('error'),missing_marks=';'.join(m.get('missing',[])),exit_volume_ok=m.get('exit_volume_ok',False)))
    if m.get('error') or m.get('missing'):
     for mode in (['raw','volume'] if m.get('error') else modes):bad[mode].append(r.day+': '+str(m.get('error') or 'missing '+','.join(m['missing'])))
     continue
    entries=[x[0] for x in m['entry']];slip=.01*cost;filled=[px*(1+direction*slip) for px in entries]
    side='BUY' if direction==1 else 'SELL';fees=sum(charges.leg(opt,side,qty,px,on=r.day_d)['total'] for opt,px in zip(('CE','PE'),filled))*cost
    expected=direction*(m['intrinsic']-sum(filled))*qty-fees;net=float(r.net_rs if cost==1 else r.net_rs_2x)
    if abs(expected-net)>.03:
     for mode in modes:bad[mode].append(r.day+': saved outcome mismatch')
     continue
    previous=0.;parts={}
    for day in (x for x in sessions if r.day_d<=x<r.exp_d):
     cumulative=direction*(m['marks'][day]-sum(filled))*qty-fees;parts[day]=cumulative-previous;previous=cumulative
    parts[r.exp_d]=net-previous
    for mode in modes:
     for day,pnl in parts.items():changes[mode][day]+=pnl
     count[mode]+=1;total[mode]+=net
   for mode in ('raw','volume'):
    rec=dict(study='R09',instrument=under,existing_cell=cell,scale=cost,mode=mode,expected_source=len(tr),trades=count[mode],missing_marks=len(bad[mode]),missing_details=' | '.join(bad[mode][:20]),net_rs=total[mode],notes='discovery only; daily close marks; expiry settled intrinsic; no bid/ask')
    if bad[mode]:rec['status']='incomplete: missing marks/outcome mismatch';allresults.append(rec);continue
    endcell=max(date(2021,12,31),max(tr.exp_d));days=[x for x in sessions if x<=endcell];equity=500000.;daily=[]
    for day in days:
     old=equity;equity+=changes[mode][day]
     if equity<=0:rec['status']='equity exhausted';break
     daily.append((day.isoformat(),equity/old-1))
    if len(daily)!=len(days):allresults.append(rec);continue
    if abs(equity-500000-total[mode])>.01:raise ValueError('pnl reconciliation')
    prefix=f'r09_{cell.replace("|","_")}_{mode}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(daily,columns=['date','daily_return']);df.to_csv(path,index=False)
    for trials in (1,10,50):
     buf=io.StringIO()
     with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
     if rc:raise ValueError('CLI error')
     (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
    a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b1=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
    rec.update(status='computed',daily_file=path.name,sessions=len(days),annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b1['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);allresults.append(rec)
  print('R09',under,cell,'done',flush=True)
pd.DataFrame(allresults).to_csv(HERE/'index_r09_mtm_summary.csv',index=False);pd.DataFrame(allaudit).to_csv(HERE/'index_r09_mark_audit.csv',index=False)
