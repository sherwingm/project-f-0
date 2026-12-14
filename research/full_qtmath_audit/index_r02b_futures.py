"""Account daily MTM for existing R02b discovery trades in real futures."""
import sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
d=pd.read_csv(ROOT/'index_research/results/R02b_trades.csv');d=d[d.period.eq('D')];out=[]
for ix,lot in [('NIFTY',65),('BANKNIFTY',30)]:
 b=pd.read_parquet(ROOT/f'index_research/data/bhav_{ix}.parquet',columns=['TradDt','XpryDt','FinInstrmTp','ClsPric','OpnPric'])
 b=b[(b.FinInstrmTp=='IDF')&(b.TradDt>=pd.Timestamp('2018-01-01').date())&(b.TradDt<=pd.Timestamp('2022-01-15').date())]
 b=b[b.XpryDt>b.TradDt];near=b.sort_values('XpryDt').groupby('TradDt').first();dates=list(near.index);nxt=dict(zip(dates,dates[1:]))
 for cell,tr in d[d['index'].eq(ix)].groupby('cell'):
  rec={'study':'R02b','instrument':ix,'existing_cell':cell,'period':'discovery only','status':'',
       'notes':'real daily futures; fixed lots; cash allocation models entry costs; no bid/ask'};out.append(rec)
  events={1:defaultdict(float),2:defaultdict(float)};totals={1:0.,2:0.};bad=[]
  for r in tr.itertuples(index=False):
   day=pd.Timestamp(r.day).date()
   if day not in near.index or day not in nxt:bad.append(r.day);continue
   row=near.loc[day];nx=nxt[day];match=b[(b.TradDt==nx)&(b.XpryDt==row.XpryDt)]
   if match.empty:bad.append(r.day);continue
   close=float(row.ClsPric);op=float(match.OpnPric.iloc[0]);qty=lot
   for cost in (1,2):
    buy=charges.leg('FUT','BUY',qty,close,on=day)['total']*cost;sell=charges.leg('FUT','SELL',qty,close,on=day)['total']*cost
    predicted=(op*(1-.0002*cost)-close*(1+.0002*cost))*qty-buy-sell;net=float(r.net_rs if cost==1 else r.net_rs_2x)
    if abs(predicted-net)>.02:raise ValueError(f'saved outcome mismatch {ix} {day}: {predicted} vs {net}')
    entry=-close*.0002*cost*qty-buy;events[cost][day]+=entry;events[cost][nx]+=net-entry;totals[cost]+=net
  if bad:rec['status']=f'missing futures prices for {len(bad)} entries';continue
  end=max(date(2021,12,31),max(nxt[pd.Timestamp(x).date()] for x in tr.day));sessions=[x for x in dates if x<=end]
  for cost in (1,2):
   equity=500000.;vals=[]
   for day in sessions:
    prev=equity;equity+=events[cost][day]
    if equity<=0:rec['status']='equity exhausted';break
    vals.append((day.isoformat(),equity/prev-1))
   if rec['status']:break
   if abs(equity-500000-totals[cost])>.01:raise ValueError('net reconciliation')
   name=f'r02b_{ix}_{cell.split("|")[-1]}_{cost}x';path=HERE/f'{name}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI failed')
    (HERE/f'{name}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b1=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
   for k,v in [('trades',len(tr)),('sessions',len(df)),('net_rs',totals[cost]),('annual_return',a['ann_return']),('sharpe',a['sharpe']),('psr',a['psr']),('dsr10',b1['dsr']),('dsr50',c['dsr']),('max_drawdown',a['max_drawdown']),('half_kelly',a['kelly_half']),('daily_file',str(path.relative_to(HERE)))]:rec[f'{k}_{cost}x']=v
  if not rec['status']:rec['status']='computed; in-process qtmath CLI; discovery sample only'
  print(ix,cell,rec['status'],flush=True)
pd.DataFrame(out).to_csv(HERE/'index_r02b_futures_summary.csv',index=False)
