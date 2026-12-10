"""Independent candidate paths from 2024; see S1_arm_a_full_cohort_2024_profit_PREREG.md."""
import json
from collections import Counter
import numpy as np
import pandas as pd
from causal_replay import ROOT,HERE,tick,traded
from scanner.backtest_s1_v7 import exit_step
from scanner.backtest_s1_v4 import SLIPPAGE,net_of

def replay(days,cal,start,expiry,lot,category,mode):
    if start not in cal or expiry not in cal:return {'state':'missing calendar'}
    if start not in days:return {'state':'missing entry session'}
    px=traded(days[start],'09:16')
    if px is None:return {'state':'missing traded entry'}
    entry=round(px+tick(start),2)
    if entry<2 or not 600<=entry*lot<=8000:return {'state':'entry budget or floor'}
    first,last=cal.index(start),cal.index(expiry)
    if last<first:return {'state':'expiry before entry'}
    peak=-np.inf;best=entry;stall=0;armed=False;trailpeak=0.0
    def finish(day,price,reason,minute):
        c,s,net=net_of(entry,price,lot,SLIPPAGE.get(category,SLIPPAGE['unknown']))
        return {'state':'closed','entry':entry,'exit':price,'exit_date':day,'exit_time':minute,
                'reason':reason,'peak_pct':100*peak if np.isfinite(peak) else None,
                'net':net,'net_pct':100*net/(entry*lot),'net2_pct':100*(net-c-s)/(entry*lot)}
    for idx in range(first,last+1):
        day=cal[idx]
        if day not in days:return {'state':'missing held session'}
        d=days[day].sort_values('t'); bars={r.t:r for r in d.itertuples(index=False)}
        for i in range(9*60+16 if idx==first else 9*60+15,15*60+30):
            minute=f'{i//60:02d}:{i%60:02d}';bar=bars.get(minute)
            if minute=='15:20':
                mark=traded(d,minute)
                if mark is None:return {'state':'missing 15:20 decision'}
                best,stall,reason=exit_step(mark,entry,best,stall,last-idx)
                if reason:
                    exitbar=traded(d,'15:21')
                    if exitbar is None:return {'state':'missing 15:21 execution'}
                    if bar is not None and bar.volume>0 and bar.h>0:peak=max(peak,float(bar.h)/entry-1)
                    return finish(day,max(0,round(exitbar-tick(day),2)),reason,'15:21')
            if bar is None or not (bar.volume>0 and bar.c>0):continue
            if bar.h>0:peak=max(peak,float(bar.h)/entry-1)
            if mode=='baseline':continue
            close=float(bar.c);trigger=False
            if not armed and close>=1.5*entry:
                armed=True;trailpeak=close;trigger=mode=='target'
            elif armed:
                trailpeak=max(trailpeak,close);trigger=mode=='trail' and close<=.8*trailpeak
            if not trigger:continue
            nxt=f'{(i+1)//60:02d}:{(i+1)%60:02d}';execution=traded(d,nxt) if i+1<15*60+30 else None
            if execution is None:return {'state':'missing next candidate execution','trigger_date':day,'trigger_time':minute}
            result=finish(day,max(0,round(execution-tick(day),2)),mode,nxt)
            result.update(trigger_date=day,trigger_time=minute)
            return result
    return {'state':'no exit by expiry'}

def main():
    src=pd.read_csv(ROOT/'data/results/S1_armb_hold_and_nifty_trades.csv')
    src=src[(src.arm=='A')&(src.variant=='LIVE')&src.excluded.isna()&(src.expiry>='2024-10-01')].copy()
    src['cohort']=src.entry_date.str[:4];src.loc[src.cohort=='2025','cohort']='2025 Apr-Dec'
    q=pd.read_csv(HERE/'q1_2025_daily_trades.csv');q['cohort']='2025 Q1 reconstructed'
    picks=pd.concat([src,q],ignore_index=True)
    def groups(d):
        d=d[d.side=='CE'].copy();d['d']=d.ts.str[:10];d['t']=d.ts.str[11:16]
        d=d.sort_values('ts');assert not d.duplicated(['symbol','day0','strike','ts']).any()
        return {key:dict(iter(group.groupby('d'))) for key,group in d.groupby(['symbol','day0','strike'])}
    paths=groups(pd.read_feather(ROOT/'data/results/S1_v10_bandarmab2_minutes.feather'))
    qp=groups(pd.read_csv(HERE/'q1_upstox/S1_v10_bandarmq12025_minutes.csv'))
    m=pd.read_csv(ROOT/'data/results/S1_v10_bandarmab2_contracts.csv');m=m[m.side=='CE']
    qm=pd.read_csv(HERE/'q1_manifest.csv')
    assert not m.duplicated(['symbol','day0','strike']).any() and not qm.duplicated(['symbol','day0','strike']).any()
    keys=set(zip(m.symbol,m.day0,m.strike,m.expiry));qkeys=set(zip(qm.symbol,qm.day0,qm.strike,qm.expiry))
    cal=sorted(f.stem[-8:-4]+'-'+f.stem[-4:-2]+'-'+f.stem[-2:] for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'))
    rows=[]
    for p in picks.itertuples(index=False):
        isq=p.cohort=='2025 Q1 reconstructed';key=(p.symbol,p.signal_date,p.strike,p.expiry)
        path=(qp if isq else paths).get(key[:3])
        for mode in ('baseline','target','trail'):
            row={'cohort':p.cohort,'symbol':p.symbol,'signal_date':p.signal_date,'entry_date':p.entry_date,
                 'expiry':p.expiry,'strike':p.strike,'mode':mode};rows.append(row)
            if key not in (qkeys if isq else keys):row['state']='missing manifest'
            elif path is None:row['state']='missing path'
            else:row.update(replay(path,cal,p.entry_date,p.expiry,int(p.lot),p.category,mode))
    d=pd.DataFrame(rows);d.to_csv(HERE/'full_2024_profit_results.csv',index=False)
    summary={};columns=['cohort','symbol','signal_date','entry_date','expiry','strike']
    for cohort,g in d.groupby('cohort'):
        info={};base=g[g['mode']=='baseline']
        for mode in ('baseline','target','trail'):
            z=g[g['mode']==mode];closed=z[z.state=='closed'];s={'coverage':dict(Counter(z.state)),'n':len(z),'closed':len(closed)}
            if len(closed):
                s.update(signal_dates=int(closed.signal_date.nunique()),wins=int(closed.net_pct.gt(0).sum()),
                  mean=float(closed.net_pct.mean()),median=float(closed.net_pct.median()),net=float(closed.net.sum()),
                  mean2=float(closed.net2_pct.mean()),hits={str(n):int(closed.peak_pct.ge(n).sum()) for n in (50,100,200)},
                  mean_peak=float(closed.peak_pct.mean()),median_peak=float(closed.peak_pct.median()),
                  candidates=int(closed.reason.eq(mode).sum()))
            if mode!='baseline':
                paired=base.merge(z,on=columns,suffixes=('_b','_c'),validate='1:1')
                paired=paired[(paired.state_b=='closed')&(paired.state_c=='closed')]
                s['paired_n']=len(paired);s['candidate_only']=int(((base.state.to_numpy()!='closed')&(z.state.to_numpy()=='closed')).sum())
                if len(paired):
                    delta=paired.net_pct_c-paired.net_pct_b
                    s.update(paired_delta=float(delta.mean()),paired_delta2=float((paired.net2_pct_c-paired.net2_pct_b).mean()),
                             paired_baseline_mean=float(paired.net_pct_b.mean()),paired_candidate_mean=float(paired.net_pct_c.mean()))
            info[mode]=s
        summary[cohort]=info
    (HERE/'full_2024_profit_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
