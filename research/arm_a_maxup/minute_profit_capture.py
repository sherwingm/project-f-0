"""Fixed +50% minute-close alternatives; see S1_arm_a_minute_profit_capture_PREREG.md."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from causal_replay import ROOT, HERE, tick
from scanner.backtest_s1_v4 import SLIPPAGE, net_of

def decision(path, entry_date, baseline_exit_date, entry, mode):
    """Do not use the triggering minute's open/high as its own executable price."""
    frame=path.sort_values('ts').copy()
    frame=frame[(frame.ts.str[:10]>=entry_date)&(frame.ts.str[:10]<=baseline_exit_date)].copy()
    clock=frame.ts.str[11:16]; day=frame.ts.str[:10]
    frame=frame[((day>entry_date)|(clock>='09:16')) & ((day<baseline_exit_date)|(clock<'15:20'))]
    by_timestamp={pd.Timestamp(x.ts):x for x in path.itertuples(index=False)}
    armed=False;peak=0.0
    for bar in frame.itertuples(index=False):
        if not (bar.volume>0 and bar.c>0): continue
        close=float(bar.c)
        if not armed and close>=entry*1.5:
            armed=True; peak=close
            trigger=mode=='target'
        elif armed:
            peak=max(peak,close)
            trigger=mode=='trail' and close<=peak*.8
        else: trigger=False
        if not trigger: continue
        ts=pd.Timestamp(bar.ts); nxt=ts+pd.Timedelta(minutes=1)
        execution=by_timestamp.get(nxt)
        if nxt.date()!=ts.date() or nxt.strftime('%H:%M')>'15:20' or execution is None or not (execution.volume>0 and execution.o>0):
            return {'state':'missing next traded minute','trigger':ts.isoformat()}
        return {'state':'triggered','trigger':ts.isoformat(),'fill_ts':nxt.isoformat(),
                'exit':max(0,round(float(execution.o)-tick(nxt.strftime('%Y-%m-%d')),2))}
    return {'state':'baseline','armed':armed}

def main():
    baseline=pd.read_csv(HERE/'causal_replay_results.csv');baseline=baseline[baseline.state=='closed']
    source=pd.read_csv(ROOT/'data/results/S1_armb_hold_and_nifty_trades.csv')
    source=source[(source.arm=='A')&(source.variant=='LIVE')&source.excluded.isna()]
    q=pd.read_csv(HERE/'q1_2025_daily_trades.csv')
    bars=pd.read_feather(ROOT/'data/results/S1_v10_bandarmab2_minutes.feather')
    qb=pd.read_csv(HERE/'q1_upstox/S1_v10_bandarmq12025_minutes.csv')
    def group(d):
        d=d[d.side=='CE'];return dict(iter(d.groupby(['symbol','day0','strike'])))
    groups,qgroups=group(bars),group(qb)
    rows=[]
    for b in baseline.itertuples(index=False):
        q1=b.cohort=='2025 Q1 reconstructed'; table=q if q1 else source
        s=table[(table.symbol==b.symbol)&(table.signal_date==b.signal_date)&(table.entry_date==b.entry_date)&(table.expiry==b.expiry)&(table.strike==b.strike)]
        if len(s)!=1: raise ValueError('ambiguous source '+b.symbol)
        s=s.iloc[0];path=(qgroups if q1 else groups)[(b.symbol,b.signal_date,b.strike)]
        qty=int(s.lot);slip=SLIPPAGE.get(s.category,SLIPPAGE['unknown']);premium=b.entry*qty
        bc,bs,bnet=net_of(b.entry,b.exit,qty,slip)
        for mode in ('target','trail'):
            alt=decision(path,b.entry_date,b.exit_date,b.entry,mode)
            row=dict(cohort=b.cohort,period='discovery' if b.entry_date<'2026-01-01' else 'validation',
                     symbol=b.symbol,signal_date=b.signal_date,entry_date=b.entry_date,mode=mode,
                     peak_pct=b.peak_pct,base_pct=b.net_pct,base_net=bnet,base_pct2=100*(bnet-bc-bs)/premium,**alt)
            if alt['state']!='missing next traded minute':
                chosen=alt.get('exit',b.exit);c,sp,net=net_of(b.entry,chosen,qty,slip)
                row.update(alt_pct=100*net/premium,alt_pct2=100*(net-c-sp)/premium,
                           alt_net=net,delta_pct=100*(net-bnet)/premium,
                           delta_pct2=100*((net-c-sp)-(bnet-bc-bs))/premium)
            rows.append(row)
    result=pd.DataFrame(rows);result.to_csv(HERE/'minute_profit_capture_results.csv',index=False)
    summary={}
    for period,allrows in result.groupby('period'):
        summary[period]={}
        for mode,part in allrows.groupby('mode'):
            paired=part[part.state.ne('missing next traded minute')];tr=part[part.state.eq('triggered')]
            perdate=tr.groupby('signal_date').delta_pct.sum();sigdates=len(perdate)
            n=len(tr);base={'coverage':part.state.value_counts().to_dict(),'n_baseline':len(part),
                'peak_hits':{str(k):int(part.peak_pct.ge(k).sum()) for k in (50,100,200)},
                'peak_mean':float(part.peak_pct.mean()),'peak_median':float(part.peak_pct.median()),
                'triggered_dates':sigdates,'baseline_wins':int(paired.base_pct.gt(0).sum()),
                'baseline_mean':float(paired.base_pct.mean()) if len(paired) else None,
                'baseline_median':float(paired.base_pct.median()) if len(paired) else None,
                'baseline_net':float(paired.base_net.sum()),'alternative_wins':int(paired.alt_pct.gt(0).sum()),
                'alternative_mean':float(paired.alt_pct.mean()) if len(paired) else None,
                'alternative_median':float(paired.alt_pct.median()) if len(paired) else None,
                'alternative_net':float(paired.alt_net.sum()),'delta_triggered_mean':float(tr.delta_pct.mean()) if n else None,
                'delta_triggered_mean_2x':float(tr.delta_pct2.mean()) if n else None}
            if sigdates:
                arr=perdate.to_numpy();codes=np.arange(1<<sigdates);sgn=2*((codes[:,None]>>np.arange(sigdates))&1)-1
                base['signflip_one_sided']=float(np.mean(sgn@arr>=arr.sum()-1e-10))
                date=perdate.idxmax();remainder=tr[tr.signal_date!=date]
                base['largest_positive_date']=date;base['mean_without_largest_date']=float(remainder.delta_pct.mean()) if len(remainder) else None
            summary[period][mode]=base
    (HERE/'minute_profit_capture_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
