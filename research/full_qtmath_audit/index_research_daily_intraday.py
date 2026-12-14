"""R11 next-day ML and R17 Monday intraday saved discovery cells."""
import sys,io,contextlib
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import main,check_strategy
eod=pd.read_csv(ROOT/'data/eod2/nifty 50.csv',parse_dates=['Date']).sort_values('Date');eod['day']=eod.Date.dt.strftime('%Y-%m-%d');days=eod.day.tolist()
vix=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\vix_daily.parquet');vix['day']=pd.to_datetime(vix.date).dt.strftime('%Y-%m-%d');valid=set(vix.dropna(subset=['close']).day)
joined=[d for d in days if d in valid];nxt=dict(zip(joined,joined[1:]));out=[]
for study in ('R11','R17'):
 d=pd.read_csv(ROOT/f'index_research/results/{study}_trades.csv');d=d[d.period.eq('D')].copy()
 if study=='R17':d=d[d.cell.eq('mon_short')];lo,hi='2012-02-21','2017-12-31';d['realized_day']=d.day
 else:
  lo='2018-01-01';d['realized_day']=d.day.map(nxt)
  if d.realized_day.isna().any():raise ValueError('missing next daily/VIX session')
  hi=d.realized_day.max()
 sessions=[x for x in days if lo<=x<=hi]
 for cell,tr in d.groupby('cell'):
  rec={'study':study,'instrument':'NIFTY50','existing_cell':cell,'period':'discovery only',
       'notes':'index futures price proxy; R11 P&L shifted to following joined daily/VIX session' if study=='R11' else 'index futures price proxy; Monday intraday',
       'status':''};out.append(rec)
  if not set(tr.realized_day).issubset(sessions):rec['status']='realized day outside calendar';continue
  for cost in (1,2):
   col='net_rs' if cost==1 else 'net_rs_2x';byday=tr.groupby('realized_day')[col].sum().to_dict();equity=500000.;vals=[]
   for day in sessions:
    old=equity;equity+=byday.get(day,0)
    if equity<=0:rec['status']='equity exhausted';break
    vals.append((day,equity/old-1))
   if rec['status']:break
   path=HERE/f'{study.lower()}_{cell}_{cost}x_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI failed')
    (HERE/f'{study.lower()}_{cell}_{cost}x_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
   for k,v in [('trades',len(tr)),('sessions',len(df)),('net_rs',sum(byday.values())),('annual_return',a['ann_return']),('sharpe',a['sharpe']),('psr',a['psr']),('dsr10',b['dsr']),('dsr50',c['dsr']),('max_drawdown',a['max_drawdown']),('half_kelly',a['kelly_half']),('daily_file',str(path.relative_to(HERE)))]:rec[f'{k}_{cost}x']=v
  if not rec['status']:rec['status']='computed; in-process qtmath CLI; discovery sample only'
  print(study,cell,rec['status'],flush=True)
pd.DataFrame(out).to_csv(HERE/'index_research_daily_intraday_summary.csv',index=False)
