"""Exact endpoint-volume screen on saved intraday multi-leg index trades."""
import re,sys,io,contextlib
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m')
sys.path.insert(0,str(ROOT));from index_data.load import merge_sources
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
from s3_primary_loader import load
table=pd.read_csv(HERE/'s3_intraday_batch_summary.csv');table=table[table.status.eq('computed; observed spot sessions only')];requests=[]
for item in table.itertuples(index=False):
 d=load(item.name,item.cell);d=d[d.traded.eq(True)]
 for r in d.itertuples(index=False):
  legs=re.findall(r'[BS](\d+(?:\.\d+)?)(CE|PE)@',r.legs)
  if not legs or len(legs)!=len(r.legs.split(';')):raise ValueError('unparseable legs '+r.legs)
  if item.name=='S3_R2_B1':entry=(pd.Timestamp('2000-01-01 '+r.signal)+pd.Timedelta(minutes=1)).strftime('%H:%M')
  elif item.name=='S3_R2_G1':entry='09:30'
  else:
   t=re.search(r'(\d\d:\d\d)',item.cell)
   if not t:raise ValueError('entry minute missing '+item.name)
   entry=t.group(1)
  requests.append(dict(name=item.name,underlying='SENSEX' if item.instrument=='SENSEX' else 'NIFTY',day=r.day,expiry=r.expiry,
                       scale=int(r.cost_mult),entry=entry,exit=r.exit_at,legs=legs,net_rs=r.net_rs))
records=pd.DataFrame(requests);states={}
for i,((under,expiry,day),g) in enumerate(records.groupby(['underlying','expiry','day'])):
 path=STORE/under/expiry/(day+'.parquet');raw=pd.read_parquet(path) if path.exists() else None
 if raw is not None:
  strikes={float(k) for legs in g.legs for k,s in legs};raw=raw[raw.strike.isin(strikes)];raw=merge_sources(raw);raw['clock']=raw.timestamp.dt.strftime('%H:%M')
 for idx,r in g.iterrows():
  statuses=[]
  for strike,side in r.legs:
   for kind,clock in [('entry',r.entry),('exit',r['exit'])]:
    if raw is None:status='file_missing'
    else:
     x=raw[(raw.strike==float(strike))&(raw.option_type==side)&(raw.clock==clock)]
     status='bar_missing' if x.empty else ('positive' if x.volume.gt(0).any() else 'zero_volume')
    statuses.append(f'{strike}{side}:{kind}:{status}')
  states[idx]=statuses
 if i%100==0:print('contract-days checked',i,flush=True)
records['statuses']=[';'.join(states[i]) for i in records.index];records['included']=records.statuses.map(lambda x:all(y.endswith(':positive') for y in x.split(';')))
records.to_csv(HERE/'s3_multileg_volume_audit.csv',index=False);out=[]
for item in table.itertuples(index=False):
 rec={'name':item.name,'notes':'retrospective exact-volume screen; no bid/ask; observed-session calendar only'}
 for cost in (1,2):
  x=records[(records.name==item.name)&records.scale.eq(cost)];keep=x[x.included];rec[f'trades_{cost}x']=len(keep);rec[f'raw_{cost}x']=len(x)
  sessions=pd.read_csv(HERE/getattr(item,f'file_{cost}x')).date.tolist();p=keep.groupby('day').net_rs.sum().to_dict();equity=500000.;vals=[]
  for day in sessions:
   old=equity;equity+=p.get(day,0.)
   if equity<=0:break
   vals.append((day,equity/old-1))
  if len(vals)!=len(sessions):rec[f'status_{cost}x']='account exhausted';continue
  df=pd.DataFrame(vals,columns=['date','daily_return']);prefix=item.name.lower()+f'_volume_screen_{cost}x';file=HERE/f'{prefix}_daily_returns.csv';df.to_csv(file,index=False)
  for trials in (1,10,50):
   b=io.StringIO()
   with contextlib.redirect_stdout(b):rc=main([str(file),'--column','daily_return','--trials',str(trials)])
   if rc:raise ValueError('qtmath CLI failed')
   (HERE/f'{prefix}_trials_{trials}.txt').write_text(b.getvalue(),encoding='utf8')
  a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
  for k,v in [('net_rs',sum(p.values())),('annual_return',a['ann_return']),('sharpe',a['sharpe']),('psr',a['psr']),('dsr10',b['dsr']),('dsr50',c['dsr']),('max_drawdown',a['max_drawdown']),('half_kelly',a['kelly_half'])]:rec[f'{k}_{cost}x']=v
  rec[f'status_{cost}x']='computed'
 out.append(rec);print(item.name,'retained',rec.get('trades_1x'),'/',rec.get('raw_1x'),flush=True)
pd.DataFrame(out).to_csv(HERE/'s3_multileg_volume_summary.csv',index=False)
