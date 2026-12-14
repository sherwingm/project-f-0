"""Build an explicitly scoped master: actual computed series plus uncompleted inventory."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import check_strategy
v=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\vix_daily.parquet')[['date','close']].dropna();v['date']=pd.to_datetime(v.date);v=v.sort_values('date').drop_duplicates('date',keep='last')
v['previous_252_median']=v.close.shift(1).rolling(252,min_periods=60).median();v['vix_date']=v.date
v['regime']=np.where(v.previous_252_median.isna(),None,np.where(v.close>=v.previous_252_median,'high','low'))
v.to_csv(HERE/'causal_vix_regime_labels.csv',index=False)
items=[]
def add(strategy,variant,mode,p1,p2,n1,n2,notes,status='computed'):
 items.append(dict(strategy=strategy,variant=variant,mode=mode,file_1x=p1,file_2x=p2,trades_1x=n1,trades_2x=n2,notes=notes,status=status))
for arm,nraw,nfiltered in [('A',140,80),('B',55,31),('A+B deduplicated',140,80)]:
 key='a' if arm.startswith('A') else 'b'
 for mode,n in [('raw',nraw),('volume',nfiltered)]:
  p=f'arm_{key}_{mode}_session_corrected_';add('Arm '+arm,'LIVE-CLOSE',mode,p+'1x_daily_returns.csv',p+'2x_daily_returns.csv',n,n,'2x fixed fills; screened uses future exit volume; selection look-ahead remains')
for mode in ('raw','volume'):
 p='g1f_session_corrected_';add('G1-F','existing baseline',mode,p+'1x_daily_returns.csv',p+'2x_daily_returns.csv',154,154,'updated source; 15:39 mark from 3 August 2026; all 154 pass retrospective endpoint screen')
for name,prefix,nraw in [('NIFTY B1','index_b1_recorded_',488),('NIFTY B2','index_b2_targeted_repair_',435),('NIFTY G1','index_g1_targeted_repair_',34),('NIFTY P4','p4_recorded_sample_',58)]:
 for mode in ('raw','volume'):
  p=prefix if mode=='raw' or name in ('NIFTY B2','NIFTY G1') else ('index_b1_volume_screen_' if name=='NIFTY B1' else 'index_p4_volume_screen_')
  add(name,'primary recorded',mode,p+'1x_daily_returns.csv',p+'2x_daily_returns.csv',nraw,nraw,'recorded sample; missing prices/special sessions; exit-volume screen is retrospective')
s=pd.read_csv(HERE/'s3_intraday_batch_summary.csv');flt=pd.read_csv(HERE/'s3_multileg_volume_summary.csv').set_index('name')
for r in s[s.status.eq('computed; observed spot sessions only')].itertuples(index=False):
 add(r.name,'primary','raw',r.file_1x,r.file_2x,int(r.trades_1x),int(r.trades_2x),r.notes)
 if r.name in flt.index:
  z=flt.loc[r.name];p=r.name.lower()+'_volume_screen_'
  add(r.name,'primary','volume',p+'1x_daily_returns.csv',p+'2x_daily_returns.csv',int(z.trades_1x),int(z.trades_2x),z.notes,status='computed' if z.status_1x=='computed' and z.status_2x=='computed' else 'incomplete')
o=pd.read_csv(HERE/'s3_overnight_mtm_summary.csv')
for (name,mode),g in o.groupby(['name','mode']):
 a=g[g.cost.eq(1)].iloc[0];b=g[g.cost.eq(2)].iloc[0]
 add(name,'primary',mode,a.get('daily_file'),b.get('daily_file'),int(a.reconstructed_trades),int(b.reconstructed_trades),a.notes,status='computed' if a.status=='computed' and b.status=='computed' else 'incomplete: missing marks')
for fn,name in [('s3_v1_mtm_summary.csv','S3_V1'),('s3_l1_daily_mtm_summary.csv','S3_L1'),('s3_x1_cost_mtm_summary.csv','S3_X1')]:
 f=HERE/fn
 if not f.exists():continue
 v1=pd.read_csv(f)
 for mode,g in v1.groupby('mode'):
  a=g[g.cost.eq(1)].iloc[0];b=g[g.cost.eq(2)].iloc[0]
  add(name,'primary',mode,a.get('daily_file'),b.get('daily_file'),int(a.trades),int(b.trades),a.notes,status='computed' if a.status=='computed' and b.status=='computed' else 'incomplete: missing marks')
for filename in ('index_research_intraday_summary.csv','index_research_daily_intraday_summary.csv','index_r02_overnight_summary.csv','index_r02b_futures_summary.csv'):
 q=pd.read_csv(HERE/filename)
 for r in q.to_dict('records'):
  add(r['study'],str(r['existing_cell']),'raw',r.get('daily_file_1x'),r.get('daily_file_2x'),r.get('trades_1x'),r.get('trades_2x'),r.get('notes',''),r['status'])
for study in ('R06','R07','R08','R09','R19','R21'):
 path=HERE/f'index_{study.lower()}_mtm_summary.csv'
 if not path.exists():continue
 q=pd.read_csv(path)
 for (cell,mode),g in q.groupby(['existing_cell','mode']):
  a=g[g.scale.eq(1)].iloc[0];b=g[g.scale.eq(2)].iloc[0]
  add(study,cell,mode,a.get('daily_file'),b.get('daily_file'),a.trades,b.trades,a.notes,status='computed' if a.status=='computed' and b.status=='computed' else 'incomplete: missing marks')
path=HERE/'holding_studies_mtm_summary.csv'
if path.exists():
 q=pd.read_csv(path)
 for (study,cell,mode),g in q.groupby(['study','existing_cell','mode']):
  a=g[g.scale.eq(1)].iloc[0];b=g[g.scale.eq(2)].iloc[0]
  add(study,cell,mode,a.get('daily_file'),b.get('daily_file'),a.trades,b.trades,a.notes,status='computed' if a.status=='computed' and b.status=='computed' else 'incomplete: '+str(a.get('details','missing marks')))
for fname in ('index_daily_proxy_positions_summary.csv','index_r18_pair_mtm_summary.csv','index_r10_pair_mtm_summary.csv','index_r20_swing_mtm_summary.csv','index_r12_combinations_mtm_summary.csv'):
 p=HERE/fname
 if not p.exists():continue
 q=pd.read_csv(p)
 for (study,cell),g in q.groupby(['study','existing_cell']):
  a=g[g.scale.eq(1)].iloc[0];b=g[g.scale.eq(2)].iloc[0]
  add(study,cell,'raw',a.get('daily_file'),b.get('daily_file'),a.trades,b.trades,a.notes,status='computed' if a.status=='computed' and b.status=='computed' else 'equity exhausted')
out=[]
for i,item in enumerate(items):
 rec=item.copy()
 for scale in (1,2):
  fn=item.get(f'file_{scale}x')
  if not isinstance(fn,str) or not (HERE/fn).exists():continue
  d=pd.read_csv(HERE/fn);d['date']=pd.to_datetime(d.date);x=d.daily_return.to_numpy();a=check_strategy(x,n_trials=1);b=check_strategy(x,n_trials=10);c=check_strategy(x,n_trials=50)
  rec[f'start_{scale}x']=d.date.iloc[0].strftime('%Y-%m-%d');rec[f'end_{scale}x']=d.date.iloc[-1].strftime('%Y-%m-%d');rec[f'sessions_{scale}x']=len(d)
  rec[f'net_rs_{scale}x']=(np.prod(1+x)-1)*500000
  for k,value in [('annual_return',a['ann_return']),('annual_vol',a['ann_vol']),('sharpe',a['sharpe']),('t_stat',a['sharpe_t']),('psr',a['psr']),('dsr10',b['dsr']),('dsr50',c['dsr']),('max_drawdown',a['max_drawdown']),('historical_var95',a['var_historical']),('historical_es95',a['es_historical']),('half_kelly',a['kelly_half'])]:rec[f'{k}_{scale}x']=value
  rec[f'inverse_annual_vol_{scale}x']=1/a['ann_vol'] if a['ann_vol']>0 else None
  z=pd.merge_asof(d.sort_values('date'),v[['date','vix_date','regime']],on='date',direction='backward',allow_exact_matches=False)
  z.loc[(z.date-z.vix_date).dt.days>7,'regime']=None
  means=z.groupby('regime').daily_return.agg(['mean','count'])
  rec[f'best_observed_regime_{scale}x']=means['mean'].idxmax() if len(means) else None
  for regime in ('low','high'):
   rec[f'{regime}_sessions_{scale}x']=int(means.loc[regime,'count']) if regime in means.index else 0
   rec[f'{regime}_mean_daily_{scale}x']=float(means.loc[regime,'mean']) if regime in means.index else None
  rec[f'unknown_regime_sessions_{scale}x']=int(z.regime.isna().sum())
 out.append(rec)
 if i%50==0:print('summary rows',i+1,'/',len(items),flush=True)
master=pd.DataFrame(out);master.to_csv(HERE/'master_qtmath_current_partial.csv',index=False)
inv=pd.read_csv(HERE/'index_strategy_inventory.csv');coverage=[]
for r in inv.itertuples(index=False):
 name=r.name;key=name.split('/')[-1] if name.startswith('index_research/') else name
 if key in ('S3_B1','S3_B2','S3_G1','S3_P4'):key={'S3_B1':'NIFTY B1','S3_B2':'NIFTY B2','S3_G1':'NIFTY G1','S3_P4':'NIFTY P4'}[key]
 matched=master[master.strategy.eq(key)];computed=matched.status.str.startswith('computed').sum() if len(matched) else 0
 status='computed: stated recorded/discovery scope only' if computed else ('protected holdout not opened' if 'protected holdout' in r.status else 'not yet computed or not a standalone strategy')
 if key in ('S3_B2_stageA','S3_F3a_gap_spot','S3_PUT1'):status='spot-move study: no executable option P&L or cost model'
 if key=='S3_F4_maxup':status='descriptive maximum-excursion report, not a separate strategy'
 if key=='S3_L1':status='incomplete: missing 2021-03-30 option marks'
 coverage.append({'inventory_name':name,'primary':r.primary,'instrument':r.instrument,'computed_rows':int(computed),'status':status,'source':r.source})
pd.DataFrame(coverage).to_csv(HERE/'master_inventory_coverage.csv',index=False)
print('computed rows',int(master.status.str.startswith('computed').sum()),'of',len(master),'inventory entries with computations',sum(x['computed_rows']>0 for x in coverage),flush=True)
