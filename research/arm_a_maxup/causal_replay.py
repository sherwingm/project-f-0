"""Censored next-minute Arm A replay; see S1_arm_a_causal_replay_PREREG.md."""
import json
import sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0, str(HERE.parents[1]))
from scanner.backtest_s1_v7 import exit_step
from scanner.backtest_s1_v4 import net_of, SLIPPAGE

def tick(day): return .05 if day < '2025-11-03' else .01

def traded(day, minute):
    b=day[(day.t==minute)&(day.volume>0)&(day.o>0)]
    return float(b.o.iloc[0]) if len(b)==1 else None

def replay(days, calendar, entry_date, expiry, lot, category):
    """Return an observable outcome or a specific censorship reason, never invent a missing fill."""
    if entry_date not in calendar or expiry not in calendar: return {'state':'missing calendar'}
    if entry_date not in days: return {'state':'missing entry session'}
    opened=traded(days[entry_date],'09:16')
    if opened is None: return {'state':'missing traded entry'}
    entry=round(opened+tick(entry_date),2)
    if entry<2 or not 600<=entry*lot<=8000: return {'state':'entry budget or floor'}
    best,stall=entry,0
    start,end=calendar.index(entry_date),calendar.index(expiry)
    if end<start: return {'state':'expiry before entry'}
    max_up=-np.inf
    for idx in range(start,end+1):
        date=calendar[idx]; left=end-idx
        if date not in days: return {'state':'missing held session'}
        day=days[date]
        decision, execution='15:20','15:21'
        mark=traded(day,decision)
        if mark is None: return {'state':'missing '+decision+' decision'}
        pre=day[(day.t>=('09:16' if idx==start else '09:15')) & (day.t<execution) & (day.volume>0) & (day.h>0)]
        if len(pre): max_up=max(max_up,float(pre.h.max())/entry-1)
        best,stall,reason=exit_step(mark,entry,best,stall,left)
        if reason:
            price=traded(day,execution)
            if price is None: return {'state':'missing '+execution+' execution'}
            fill=max(0,round(price-tick(date),2))
            c,s,net=net_of(entry,fill,lot,SLIPPAGE.get(category,SLIPPAGE['unknown']))
            return {'state':'closed','entry':entry,'exit':fill,'exit_date':date,'exit_time':execution,'reason':reason,
                    'peak_pct':100*max_up if np.isfinite(max_up) else None,'net':net,
                    'net_pct':100*net/(entry*lot),'net2_pct':100*(net-c-s)/(entry*lot)}
    return {'state':'no exit by expiry'}

def main():
    results=ROOT/'data/results'
    picks=pd.read_csv(results/'S1_armb_hold_and_nifty_trades.csv')
    picks=picks[(picks.arm=='A')&(picks.variant=='LIVE')&picks.excluded.isna()&(picks.expiry>='2024-10-01')].copy()
    picks['cohort']=picks.entry_date.str[:4];picks.loc[picks.cohort=='2025','cohort']='2025 Apr-Dec'
    q=pd.read_csv(HERE/'q1_2025_daily_trades.csv');q['cohort']='2025 Q1 reconstructed'
    picks=pd.concat([picks,q],ignore_index=True)
    manifest=pd.read_csv(results/'S1_v10_bandarmab2_contracts.csv');manifest=manifest[manifest.side=='CE']
    assert not manifest.duplicated(['symbol','day0','strike']).any()
    manifest_keys=set(zip(manifest.symbol,manifest.day0,manifest.strike,manifest.expiry))
    qmanifest=pd.read_csv(HERE/'q1_manifest.csv')
    assert not qmanifest.duplicated(['symbol','day0','strike']).any()
    qkeys=set(zip(qmanifest.symbol,qmanifest.day0,qmanifest.strike,qmanifest.expiry))
    def load(frame):
        frame=frame[frame.side=='CE'].copy();frame['d']=frame.ts.str[:10];frame['t']=frame.ts.str[11:16]
        frame=frame.sort_values('ts');assert not frame.duplicated(['symbol','day0','strike','ts']).any()
        return {k:dict(iter(v.groupby('d'))) for k,v in frame.groupby(['symbol','day0','strike'])}
    paths=load(pd.read_feather(results/'S1_v10_bandarmab2_minutes.feather'))
    qpaths=load(pd.read_csv(HERE/'q1_upstox/S1_v10_bandarmq12025_minutes.csv'))
    cal=sorted(f.stem[-8:-4]+'-'+f.stem[-4:-2]+'-'+f.stem[-2:] for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'))
    rows=[]
    for r in picks.itertuples(index=False):
        output={'cohort':r.cohort,'symbol':r.symbol,'signal_date':r.signal_date,'entry_date':r.entry_date,
                'expiry':r.expiry,'strike':r.strike}
        q1=r.cohort=='2025 Q1 reconstructed';key=(r.symbol,r.signal_date,r.strike,r.expiry)
        if key not in (qkeys if q1 else manifest_keys): output['state']='missing manifest'
        else:
            path=(qpaths if q1 else paths).get(key[:3])
            if path is None: output['state']='missing path'
            else: output.update(replay(path,cal,r.entry_date,r.expiry,int(r.lot),r.category))
        rows.append(output)
    frame=pd.DataFrame(rows);frame.to_csv(HERE/'causal_replay_results.csv',index=False)
    out={}
    for name,part in frame.groupby('cohort'):
        good=part[part.state=='closed']; item={'coverage':dict(Counter(part.state)),'closed':len(good)}
        if len(good):
            item.update(signal_dates=int(good.signal_date.nunique()),hits={str(t):int((good.peak_pct>=t).sum()) for t in (50,100,200)},
                mean_peak=float(good.peak_pct.mean()),median_peak=float(good.peak_pct.median()),
                wins=int((good.net_pct>0).sum()),mean_pct=float(good.net_pct.mean()),median_pct=float(good.net_pct.median()),
                total_net=float(good.net.sum()),mean_double_cost=float(good.net2_pct.mean()))
        out[name]=item
    (HERE/'causal_replay_summary.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))

if __name__=='__main__': main()
