"""Exact original R14–R17 discovery rules with daily open-position marks."""
import os,sys,io,contextlib
from pathlib import Path
from collections import defaultdict
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
sys.path.insert(0,str(ROOT/'index_research/scripts'));os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';from lib import fut_trade
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
d=pd.read_csv(ROOT/'data/eod2/nifty 50.csv',parse_dates=['Date']).sort_values('Date');d=d[d.Date.dt.strftime('%Y-%m-%d')<='2017-12-31'].copy();d['day']=d.Date.dt.date;d=d.set_index('day');idx=list(d.index);c=d.Close;trades=[]
def emit(study,cell,day,entry,direction,exitday=None,exitprice=None,entry_kind='close',exit_kind='close'):
 trades.append(dict(study=study,cell=cell,day=day,entry=float(entry),direction=direction,exitday=exitday,exitprice=None if exitprice is None else float(exitprice),entry_kind=entry_kind,exit_kind=exit_kind))
def spells(sig,cell,ls=False):
 pos=0;entry=eday=None
 for i in range(len(idx)-1):
  want=int(sig.iloc[i]) if not np.isnan(sig.iloc[i]) else 0
  if not ls and want<0:want=0
  if want!=pos:
   nxt=idx[i+1];px=float(d.loc[nxt,'Open'])
   if pos:emit('R14',cell,eday,entry,pos,nxt,px,'open','open')
   pos,entry,eday=want,px,nxt
 if pos:emit('R14',cell,eday,entry,pos,entry_kind='open',exit_kind='open')
s200=c.rolling(200).mean();s50=c.rolling(50).mean()
spells(pd.Series(np.where(c>s200,1,0),index=d.index).where(s200.notna()),'sma200')
spells(pd.Series(np.where(s50>s200,1,0),index=d.index).where(s200.notna()),'cross')
spells(pd.Series(np.where(c>s200,1,-1),index=d.index).where(s200.notna()),'sma200_ls',True)
hi20=c.rolling(20).max().shift(1);lo10=c.rolling(10).min().shift(1);state=0;sig=[]
for x,h,l in zip(c,hi20,lo10):
 if np.isnan(h):sig.append(np.nan);continue
 if state==0 and x>h:state=1
 elif state==1 and x<l:state=0
 sig.append(state)
spells(pd.Series(sig,index=d.index),'donchian')
delta=c.diff();up=delta.clip(lower=0);down=-delta.clip(upper=0);rsi=100-100/(1+up.ewm(alpha=.5,adjust=False).mean()/down.ewm(alpha=.5,adjust=False).mean());s5=c.rolling(5).mean()
for cell,condin,condout,direction in [('rsi2',lambda i:rsi.iloc[i]<10 and c.iloc[i]>s200.iloc[i],lambda j:c.iloc[j]>s5.iloc[j],1),('rsi2_short',lambda i:rsi.iloc[i]>90 and c.iloc[i]<s200.iloc[i],lambda j:c.iloc[j]<s5.iloc[j],-1)]:
 i=200
 while i<len(idx)-1:
  if condin(i):
   j=i+1
   while j<len(idx)-1 and not condout(j):j+=1
   if j==len(idx)-1 and not condout(j):emit('R15',cell,idx[i],c.iloc[i],direction);break
   emit('R15',cell,idx[i],c.iloc[i],direction,idx[j],c.iloc[j]);i=j+1
  else:i+=1
dn=c.diff()<0;upc=c.diff()>0
for i in range(3,len(idx)-1):
 if dn.iloc[i] and dn.iloc[i-1] and dn.iloc[i-2]:emit('R15','down3',idx[i],c.iloc[i],1,idx[i+1],c.iloc[i+1])
 if upc.iloc[i] and upc.iloc[i-1] and upc.iloc[i-2]:emit('R15','up3_short',idx[i],c.iloc[i],-1,idx[i+1],c.iloc[i+1])
v=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\vix_daily.parquet');v['day']=pd.to_datetime(v.date).dt.date;vs=v.set_index('day')['close'].dropna().reindex(d.index).ffill();ma=vs.rolling(20).mean().shift(1)
for cell,cond,hold,direction in [('spike_h5',vs>=1.3*ma,5,1),('spike_h10',vs>=1.3*ma,10,1),('calm_short_h5',vs<=.8*ma,5,-1)]:
 armed=True;i=20
 while i<len(idx)-1:
  if cond.iloc[i] and armed:
   j=i+hold
   if j>=len(idx):emit('R16',cell,idx[i],c.iloc[i],direction);break
   emit('R16',cell,idx[i],c.iloc[i],direction,idx[j],c.iloc[j]);armed=False;i=j;continue
  if not cond.iloc[i]:armed=True
  i+=1
months={}
for i,day in enumerate(idx):months.setdefault(day.year*100+day.month,[]).append(i)
keys=sorted(months)
for a,b in zip(keys[:-1],keys[1:]):
 ia,ib=months[a],months[b]
 if len(ia)>=4 and len(ib)>=2:emit('R17','tom',idx[ia[-4]],c.iloc[ia[-4]],1,idx[ib[1]],c.iloc[ib[1]])
if len(months[keys[-1]])>=4:
 i=months[keys[-1]][-4];emit('R17','tom',idx[i],c.iloc[i],1)
for i,day in enumerate(idx):
 if day.weekday()==0 and i and idx[i-1].weekday()==4:emit('R17','weekend',idx[i-1],c.iloc[i-1],1,day,d.Open.iloc[i])
last=idx[-1]
if last.weekday()==4:emit('R17','weekend',last,c.loc[last],1)
ts=pd.DataFrame(trades);allout=[];aud=[]
for (study,cell),g in ts.groupby(['study','cell']):
 source=pd.read_csv(ROOT/f'index_research/results/{study}_trades.csv');source=source[(source.period=='D')&source.cell.eq(cell)].copy();source['day_d']=pd.to_datetime(source.day).dt.date
 if source.day_d.duplicated().any():raise ValueError('duplicate saved entry key')
 stored=source.set_index('day_d');closed=g[g.exitday.notna()];missing=[str(day) for day in g.day if day not in stored.index]
 if missing:raise ValueError(f'{study} {cell} reconstructed entries absent in source {missing[:3]}')
 for t in closed.itertuples(index=False):
  for cost in (1,2):
   n,_=fut_trade('NIFTY50',t.day,t.direction,t.entry,t.exitprice,cost_mult=cost);old=float(stored.loc[t.day,'net_rs' if cost==1 else 'net_rs_2x'])
   if abs(n-old)>.02:raise ValueError(f'{study} {cell} {t.day} source mismatch {n} {old}')
 for cost in (1,2):
  changes=defaultdict(float)
  for t in g.itertuples(index=False):
   fill=t.entry+t.direction*cost;side='BUY' if t.direction>0 else 'SELL';fee=cost*charges.leg('FUT',side,65,fill,on=t.day)['total'];prev=0.
   for day in (z for z in idx if t.day<=z and (pd.isna(t.exitday) or z<t.exitday)):
    cumulative=t.direction*(float(c.loc[day])-fill)*65-fee;changes[day]+=cumulative-prev;prev=cumulative
   if pd.notna(t.exitday):
    net=float(stored.loc[t.day,'net_rs' if cost==1 else 'net_rs_2x']);changes[t.exitday]+=net-prev
  equity=500000.;vals=[];status='computed'
  for day in idx:
   old=equity;equity+=changes[day]
   if equity<=0:status='equity exhausted';break
   vals.append((day.isoformat(),equity/old-1))
  rec=dict(study=study,existing_cell=cell,scale=cost,trades=len(g),closed_trades=len(closed),open_at_boundary=int(g.exitday.isna().sum()),status=status,notes='discovery only; index futures proxy; boundary positions unrealized')
  if status!='computed':allout.append(rec);continue
  prefix=f'{study.lower()}_{cell}_dailyproxy_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
  for trials in (1,10,50):
   buf=io.StringIO()
   with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
   if rc:raise ValueError('CLI failed')
   (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
  a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);cc=check_strategy(df.daily_return.to_numpy(),n_trials=50)
  rec.update(daily_file=path.name,sessions=len(vals),net_or_unrealized_rs=equity-500000,annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=cc['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);allout.append(rec)
 for t in g.itertuples(index=False):aud.append(t._asdict())
 print(study,cell,'trades',len(g),'open boundary',int(g.exitday.isna().sum()),flush=True)
pd.DataFrame(allout).to_csv(HERE/'index_daily_proxy_positions_summary.csv',index=False);pd.DataFrame(aud).to_csv(HERE/'index_daily_proxy_positions_audit.csv',index=False)
