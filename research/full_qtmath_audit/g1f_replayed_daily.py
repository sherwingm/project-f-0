"""Daily equity of current-engine 1x/2x G1-F replay, using observed held marks."""
import csv,json,sys
from pathlib import Path
from datetime import date,time
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT))
from scanner.s3_engine import _fill
from server import charges
original=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows']
mark=json.loads((HERE/'g1f_liquidity_audit.json').read_text(encoding='utf8'))['records']
replay=pd.read_csv(HERE/'g1f_2x_replay_audit.csv')
if len(original)!=len(mark) or len(replay)!=len(mark) or not replay.status.eq('ok').all():raise ValueError('missing trade replay')
byday={r['entry_day']:r for r in original};bymark={r['entry_day']:r for r in mark}
sessions=pd.read_csv(HERE/'g1f_raw_1x_daily_returns.csv').date.tolist();outputs={}
for scale in (1,2):
    changes=defaultdict(float);total=0.0
    for r in replay.itertuples(index=False):
        src=byday[r.entry_day];m=bymark[r.entry_day]
        exitday=getattr(r,f'exit_day_{scale}x')
        if exitday!=src['exit_day']:raise ValueError('exit date differs; marks must be reconstructed')
        net=float(getattr(r,f'net_rs_{scale}x'));qty=int(src['qty']);h,minute=map(int,src['entry_time'].split(':'))
        entry2=_fill(src['entry_market_close'],'BUY',0,time(h,minute),float(scale))
        fee1=charges.leg('PE','BUY',qty,src['entry_model_fill'])['total']
        fee2=scale*charges.leg('PE','BUY',qty,entry2,on=date.fromisoformat(src['entry_day']))['total']
        adjustment=(src['entry_model_fill']-entry2)*qty+fee1-fee2
        cumulative_old=0.0;prior=0.0
        for d,pnl in sorted(m['pnl'].items()):
            if d==exitday:continue
            cumulative_old+=pnl;cumulative=cumulative_old+adjustment
            changes[d]+=cumulative-prior;prior=cumulative
        changes[exitday]+=net-prior;total+=net
    equity=500000.;series=[]
    for d in sessions:
        old=equity;equity+=changes[d];series.append({'date':d,'daily_return':equity/old-1})
    if abs(equity-500000-total)>1e-6:raise ValueError('reconciliation failed')
    with (HERE/f'g1f_current_engine_raw_{scale}x_daily_returns.csv').open('w',newline='',encoding='utf8') as h:
        w=csv.DictWriter(h,fieldnames=['date','daily_return'],lineterminator='\n');w.writeheader();w.writerows(series)
    outputs[scale]={'trades':len(replay),'net':total,'final_equity':equity,'sessions':len(series)}
print(json.dumps(outputs,indent=2))
