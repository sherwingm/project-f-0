"""Retrospective exact-entry/exit volume filter for corrected 1x and 2x engine runs."""
import csv,json,sys
from pathlib import Path
from datetime import date,time
from collections import defaultdict,Counter
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT))
from scanner.s3_engine import _fill
from server import charges
orig=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows']
marks=json.loads((HERE/'g1f_liquidity_audit.json').read_text(encoding='utf8'))['records']
replay=pd.read_csv(HERE/'g1f_2x_replay_audit.csv');src={r['entry_day']:r for r in orig};old={r['entry_day']:r for r in marks}
sessions=pd.read_csv(HERE/'g1f_raw_1x_daily_returns.csv').date.tolist();store=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY');cache={}
def check(r,day,clock):
    key=(r['expiry'],day);path=store/key[0]/(key[1]+'.parquet')
    if not path.exists():return 'file_missing'
    if key not in cache:cache[key]=pd.read_parquet(path,columns=['strike','option_type','timestamp','volume'])
    x=cache[key];x=x[(x.strike==r['strike'])&(x.option_type=='PE')]
    x=x[x.timestamp.dt.strftime('%H:%M')==clock]
    if x.empty:return 'bar_missing'
    return 'traded' if x.volume.gt(0).any() else 'zero_volume'
all_records=[]
for scale in (1,2):
    changes=defaultdict(float);total=0.;included=0;counts=Counter()
    for r in replay.itertuples(index=False):
        x=src[r.entry_day];m=old[r.entry_day];exitday=getattr(r,f'exit_day_{scale}x');exitclock=getattr(r,f'exit_at_{scale}x')
        e=check(x,x['entry_day'],x['entry_time']);z=check(x,exitday,exitclock)
        state='included' if e=='traded' and z=='traded' else 'excluded';counts[state]+=1
        all_records.append({'scale':scale,'entry_day':x['entry_day'],'exit_day':exitday,'exit_time':exitclock,
                            'entry_bar':e,'exit_bar':z,'status':state})
        if state!='included':continue
        if exitday!=x['exit_day']:raise ValueError('different exit day; mark reconstruction required')
        net=float(getattr(r,f'net_rs_{scale}x'));qty=int(x['qty']);h,minute=map(int,x['entry_time'].split(':'))
        fill=_fill(x['entry_market_close'],'BUY',0,time(h,minute),float(scale));fee1=charges.leg('PE','BUY',qty,x['entry_model_fill'])['total']
        fee=scale*charges.leg('PE','BUY',qty,fill,on=date.fromisoformat(x['entry_day']))['total']
        adj=(x['entry_model_fill']-fill)*qty+fee1-fee;cumulative=prior=0.
        for d,pnl in sorted(m['pnl'].items()):
            if d==exitday:continue
            cumulative+=pnl;value=cumulative+adj;changes[d]+=value-prior;prior=value
        changes[exitday]+=net-prior;total+=net;included+=1
    equity=500000.;series=[]
    for d in sessions:
        prev=equity;equity+=changes[d];series.append((d,equity/prev-1))
    assert abs(equity-500000-total)<1e-6
    with (HERE/f'g1f_corrected_volume_{scale}x_daily_returns.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['date','daily_return']);w.writerows(series)
    print(scale,'counts',dict(counts),'net',round(total,2),'equity',round(equity,2))
pd.DataFrame(all_records).to_csv(HERE/'g1f_corrected_volume_audit.csv',index=False)
