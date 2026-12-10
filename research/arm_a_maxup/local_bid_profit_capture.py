"""Local one-second paper bid proxy; see S1_arm_a_profit_capture_local_bid_PREREG.md."""
import json,subprocess,sys
from collections import defaultdict, Counter
from datetime import datetime,timedelta
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from server import charges
from live_audit import read_positions

HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');DATA=ROOT/'data/candles_1s'
ledger=json.loads(subprocess.check_output(['git','show','origin/paper-state:data/paper_ledger.json'],cwd=ROOT))
reasons=defaultdict(set)
for trade in ledger['closed']:reasons[trade['id']].add(trade.get('reason','unknown'))
dates=sorted(p.stem for p in DATA.glob('*.jsonl'));positions=[]
for p in read_positions(ledger):
    if p['closed'] is None or p['opened'].date().isoformat() not in dates:continue
    p['records']=[];positions.append(p)
contracts=defaultdict(list)
for p in positions:contracts[p['contract']].append(p)
for date in dates:
    with (DATA/f'{date}.jsonl').open(encoding='utf-8') as h:
        for line in h:
            try:r=json.loads(line)
            except json.JSONDecodeError:continue
            ps=contracts.get(r.get('ts'));bid=r.get('bc')
            if not ps or not isinstance(bid,(int,float)) or bid<=0:continue
            try:t=datetime.fromisoformat(date+'T'+r['t']).replace(tzinfo=ps[0]['opened'].tzinfo)
            except (ValueError,KeyError):continue
            for p in ps:
                if p['opened']<=t<=p['closed']:p['records'].append((t,bid))
rows=[]
for p in positions:
    rec=sorted(set(p['records']))
    for mode in ('target','trail'):
        r={'symbol':p['symbol'],'signal_date':p['signal_date'],'entry_date':p['opened'].date().isoformat(),
           'mode':mode,'state':'not triggered, coverage incomplete','observations':len(rec),'reasons':','.join(sorted(reasons[p['id']])),
           'base_pct':100*p['net']/p['premium']}
        rows.append(r)
        if not rec:r['state']='no observed bids';continue
        armed=False;peak=0;trigger=None
        for t,bid in rec:
            if trigger is not None:
                elapsed=(t-trigger).total_seconds()
                if elapsed>120:r['state']='no next bid within 120s';break
                if elapsed<=0:continue
                gross=(bid-p['entry'])*p['qty'];cost=p['entry_costs']+charges.leg('CE','SELL',p['qty'],bid)['total']
                r.update(state='filled price proxy',trigger=trigger.isoformat(),fill_time=t.isoformat(),fill=bid,
                    alt_pct=100*(gross-cost)/p['premium'],delta_pct=100*((gross-cost)-p['net'])/p['premium'],
                    delta2_pct=100*((gross-2*cost)-(p['gross']-2*p['costs']))/p['premium'])
                break
            if mode=='target':hit=bid>=1.5*p['entry']
            elif not armed:
                hit=False
                if bid>=1.5*p['entry']:armed=True;peak=bid
            else:
                peak=max(peak,bid);hit=bid<=.8*peak
            if hit:trigger=t;r['state']='no next bid within 120s'
frame=pd.DataFrame(rows);frame.to_csv(HERE/'local_bid_profit_capture_results.csv',index=False)
out={}
for mode,group in frame.groupby('mode'):
    done=group[group.state=='filled price proxy']
    out[mode]={'coverage':dict(Counter(group.state)),'unique_signal_dates':int(done.signal_date.nunique()),
        'mean_delta_pp':float(done.delta_pct.mean()) if len(done) else None,
        'median_delta_pp':float(done.delta_pct.median()) if len(done) else None,
        'mean_delta_2x_pp':float(done.delta2_pct.mean()) if len(done) else None,
        'improved':int((done.delta_pct>0).sum()),'worsened':int((done.delta_pct<0).sum()),
        'base_wins':int((done.base_pct>0).sum()),'proxy_wins':int((done.alt_pct>0).sum())}
    for label, subset in [('manual',done[done.reasons.str.contains('manual')]),('nonmanual',done[~done.reasons.str.contains('manual')])]:
        out[mode][label]={'n':len(subset),'mean_delta_pp':float(subset.delta_pct.mean()) if len(subset) else None}
(HERE/'local_bid_profit_capture_summary.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print('ledger',ledger.get('saved_at'),'positions',len(positions),'files',dates)
print(json.dumps(out,indent=2))
