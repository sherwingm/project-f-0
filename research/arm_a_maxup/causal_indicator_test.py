"""Sensitivity of fixed indicators to the corrected causal exit, not a blind test."""
import json
from collections import Counter
from pathlib import Path
import pandas as pd
from scipy.stats import fisher_exact

HERE=Path(__file__).resolve().parent
ROOT=Path(r'C:\Users\sherw\project-f-0')
causal=pd.read_csv(HERE/'causal_replay_results.csv');causal=causal[causal.state=='closed']
keys=['cohort','symbol','signal_date','entry_date']
f=pd.read_csv(HERE/'qtmath_multi_results.csv');f=f[f.status=='measured']
d=pd.read_csv(HERE/'qtmath_derivatives_results.csv');d=d[d.status=='measured']
f=f[keys+['above_vwap','above_twap','positive_autocorr','low_volatility']]
d=d[keys+['delta','iv']]
rows=causal.merge(f,on=keys,how='left',validate='1:1').merge(d,on=keys,how='left',validate='1:1')
bars=pd.read_feather(ROOT/'data/results/S1_v10_bandarmab2_minutes.feather')
qb=pd.read_csv(HERE/'q1_upstox/S1_v10_bandarmq12025_minutes.csv')
def groups(x):
    x=x[x.side=='CE'].copy();x['day']=x.ts.str[:10];x['time']=x.ts.str[11:16]
    return dict(iter(x.groupby(['symbol','day0','strike'])))
bg,qg=groups(bars),groups(qb)
out=[]
for r in rows.itertuples(index=False):
    rec={k:getattr(r,k) for k in keys};rec['status']='measured';out.append(rec)
    for k in ['above_vwap','above_twap','positive_autocorr','low_volatility']:
        rec[k]=getattr(r,k)
    rec['delta_ge_030']=None if pd.isna(r.delta) else r.delta>=.3
    rec['iv_le_100']=None if pd.isna(r.iv) else r.iv<=1
    path=(qg if r.cohort=='2025 Q1 reconstructed' else bg)[(r.symbol,r.signal_date,r.strike)]
    first=path[(path.day==r.entry_date)&(path.time>='09:16')&(path.time<'09:46')&(path.volume>0)]
    check=path[(path.day==r.entry_date)&(path.time=='09:46')&(path.volume>0)]
    if len(check)!=1 or first.h.ge(r.entry*1.5).any() or check.o.iloc[0]>=r.entry*1.5:
        rec['status']='missing or already hit before checkpoint';continue
    if r.exit_date==r.entry_date and r.exit_time<='09:46':rec['status']='exited before checkpoint';continue
    later=path[(path.volume>0)&(path.h>0)&((path.day>r.entry_date)|((path.day==r.entry_date)&(path.time>='09:46')))&
               ((path.day<r.exit_date)|((path.day==r.exit_date)&(path.time<r.exit_time)))]
    exitbar=path[(path.day==r.exit_date)&(path.time==r.exit_time)&(path.volume>0)]
    rec['hit']=bool((not later.empty and later.h.max()>=r.entry*1.5) or
                    (not exitbar.empty and exitbar.o.iloc[0]>=r.entry*1.5))
frame=pd.DataFrame(out);frame.to_csv(HERE/'causal_indicator_results.csv',index=False)
summary={}
for cohort,part in frame.groupby('cohort'):
    valid=part[part.status=='measured'];entry={'coverage':dict(Counter(part.status)),'methods':{}}
    for method in ['above_vwap','above_twap','positive_autocorr','low_volatility','delta_ge_030','iv_le_100']:
        use=valid[valid[method].notna()];a=use[use[method]==True];b=use[use[method]==False]
        ah,bh=int(a.hit.sum()),int(b.hit.sum());p=float(fisher_exact([[ah,len(a)-ah],[bh,len(b)-bh]]).pvalue) if len(a) and len(b) else None
        entry['methods'][method]={'yes_hits':ah,'yes_n':len(a),'no_hits':bh,'no_n':len(b),'p':p}
    ps=sorted((v['p'],k) for k,v in entry['methods'].items() if v['p'] is not None);prev=0
    for i,(p,k) in enumerate(ps):prev=max(prev,min(1,p*(len(ps)-i)));entry['methods'][k]['holm_p']=prev
    summary[cohort]=entry
(HERE/'causal_indicator_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
