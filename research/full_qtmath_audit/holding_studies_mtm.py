"""Account saved descriptive holding-study trades; fixed-decision 2x stress."""
import sys,os,re,io,contextlib,warnings
warnings.filterwarnings('ignore',category=DeprecationWarning)
from datetime import date,time
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY');os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner.s3_engine import _fill
from server import charges
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache';sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
@lru_cache(maxsize=1200)
def contract(expiry,day,strike,side):
 new=HERE/'fetched_index'/f'{expiry}_{day}.parquet';p=new if new.exists() else STORE/expiry/(day+'.parquet')
 if not p.exists():return None
 d=pd.read_parquet(p);return L.merge_sources(d[(d.strike==strike)&(d.option_type==side)])
def price(expiry,day,strike,side,clock,stale):
 q=contract(expiry,day,strike,side)
 if q is None:return None,'file_missing'
 at=pd.Timestamp(day+' '+clock,tz='Asia/Kolkata');q=q[(q.timestamp<=at)&(q.volume>0)]
 if q.empty:return None,'no_traded_price'
 x=q.iloc[-1];age=(at-x.timestamp).total_seconds()/60
 return (None,'stale') if age>stale else (float(x.close),'ok')
def as_time(s):return time(*map(int,s.split(':')))
results=[];audit=[]
revision=pd.read_csv(HERE/'holding_source_revision_replay.csv')
if not revision.status.eq('ok').all():raise ValueError('source revision replay incomplete')
for name,lo,hi in [('S3_B2_hold','2025-10-01','2026-10-30'),('S3_B2_fail','2025-10-01','2026-10-30'),('S3_PUT1_hold','2024-10-01','2026-10-28')]:
 data=pd.read_csv(ROOT/f'data/results/{name}_trades.csv');data=data[data['skip'].isna()].copy()
 updates=revision[revision.study.eq(name)].set_index(['day','variant'])
 for ix,row in data.iterrows():
  key=(row['day'],row['variant'])
  if key in updates.index:
   new=updates.loc[key];data.loc[ix,['net_rs','legs','exit_day','exit_at']]=[new.new_net,new.new_legs,new.new_exit_day,new.new_exit_at]
 data=data.sort_values('day');spot=L.spot_1m(lo,hi,'NIFTY50');sessions=set(spot.timestamp.dt.strftime('%Y-%m-%d').unique())
 for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'):
  x=f.stem[-8:];day=f'{x[:4]}-{x[4:6]}-{x[6:]}'
  if lo<=day<=hi and f.stat().st_size>100:sessions.add(day)
 sessions=sorted(sessions);cohorts={}
 for i,r in enumerate(data.itertuples(index=False)):
  key=r.variant
  if key not in cohorts:cohorts[key]={'errors':[],'expected':0,'count':{(1,'raw'):0,(2,'raw'):0,(1,'volume'):0,(2,'volume'):0},'totals':defaultdict(float),'changes':defaultdict(lambda:defaultdict(float))}
  c=cohorts[key];c['expected']+=1
  parsed=re.fullmatch(r'B(\d+(?:\.\d+)?)(CE|PE)@([\d.]+)>([\d.]+)',r.legs)
  if parsed is None:c['errors'].append(r.day+': unsupported legs');continue
  strike,side,fi,fo=parsed.groups();strike=float(strike);offset=int(round((strike-float(r.atm))/50));entry=r.entry if name=='S3_PUT1_hold' else (pd.Timestamp('2000-01-01 '+r.signal)+pd.Timedelta(minutes=1)).strftime('%H:%M')
  inp,ins=price(r.expiry,r.day,strike,side,entry,3);outp,outs=price(r.expiry,r.exit_day,strike,side,r.exit_at,30)
  if ins!='ok' or outs!='ok':c['errors'].append(r.day+': entry '+ins+' / exit '+outs);continue
  in1=_fill(inp,'BUY',offset,as_time(entry),1);out1=_fill(outp,'SELL',offset,as_time(r.exit_at),1);qty=int(r.qty)
  fees1=charges.leg(side,'BUY',qty,in1)['total']+charges.leg(side,'SELL',qty,out1)['total'];net1=(out1-in1)*qty-fees1
  if abs(in1-float(fi))>.0051 or abs(out1-float(fo))>.0051 or abs(net1-float(r.net_rs))>.03:
   c['errors'].append(r.day+': saved fill/fee mismatch');continue
  _,ei=price(r.expiry,r.day,strike,side,entry,0);_,eo=price(r.expiry,r.exit_day,strike,side,r.exit_at,0);eligible=ei=='ok' and eo=='ok';audit.append(dict(study=name,variant=key,day=r.day,expiry=r.expiry,entry=entry,exit_day=r.exit_day,exit_time=r.exit_at,entry_status=ei,exit_status=eo,eligible=eligible))
  for cost in (1,2):
   infill=_fill(inp,'BUY',offset,as_time(entry),cost);outfill=_fill(outp,'SELL',offset,as_time(r.exit_at),cost)
   infee=cost*charges.leg(side,'BUY',qty,infill)['total'];outfee=cost*charges.leg(side,'SELL',qty,outfill)['total']
   net=float(r.net_rs) if cost==1 else (outfill-infill)*qty-infee-outfee;prev=0.;parts={};err=None
   for day in (d for d in sessions if r.day<=d<r.exit_day):
    clock='18:59' if day=='2024-11-01' else '14:44' if day=='2025-10-21' else '15:39' if day>='2026-08-03' else '15:29'
    px,state=price(r.expiry,day,strike,side,clock,30)
    if state!='ok':err=day+': held mark '+state;break
    value=(px-infill)*qty-infee;parts[day]=value-prev;prev=value
   if err:c['errors'].append(r.day+': '+err);break
   parts[r.exit_day]=net-prev
   for mode in ['raw']+(['volume'] if eligible else []):
    cohort=(cost,mode)
    for day,value in parts.items():c['changes'][cohort][day]+=value
    c['count'][cohort]+=1;c['totals'][cohort]+=net
  if i%250==0:print(name,'processed',i+1,'/',len(data),'errors',sum(len(x['errors']) for x in cohorts.values()),flush=True)
 for variant,c in cohorts.items():
  for cost in (1,2):
   for mode in ('raw','volume'):
    rec=dict(study=name,existing_cell=variant,scale=cost,mode=mode,trades=c['count'][(cost,mode)],expected_raw=c['expected'],missing=len(c['errors']),details=' | '.join(c['errors'][:8]),notes='in-sample saved variant; 2 source-revised dates; undated fees; fixed-decision 2x, not stop replay; volume screen retrospective')
    if c['errors']:rec['status']='incomplete: marks or source mismatch';results.append(rec);continue
    eq=500000.;vals=[]
    for day in sessions:
     old=eq;eq+=c['changes'][(cost,mode)][day]
     if eq<=0:rec['status']='equity exhausted';break
     vals.append((day,eq/old-1))
    if 'status' in rec:results.append(rec);continue
    if abs(eq-500000-c['totals'][(cost,mode)])>.01:raise ValueError('P&L reconciliation')
    slug=re.sub(r'[^A-Za-z0-9]+','_',variant).strip('_');prefix=f'{name.lower()}_{slug}_{mode}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
    for trials in (1,10,50):
     buf=io.StringIO()
     with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
     if rc:raise ValueError('CLI failure')
     (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
    a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);cc=check_strategy(df.daily_return.to_numpy(),n_trials=50)
    rec.update(status='computed',daily_file=path.name,net_rs=c['totals'][(cost,mode)],annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=cc['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);results.append(rec)
 print(name,'cohorts',len(cohorts),'errors',sum(len(x['errors']) for x in cohorts.values()),flush=True)
pd.DataFrame(results).to_csv(HERE/'holding_studies_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/'holding_studies_endpoint_audit.csv',index=False)
