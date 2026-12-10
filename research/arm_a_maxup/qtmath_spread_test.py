"""Audit one-second bid/ask estimates; see S1_arm_a_qtmath_spread_PREREG.md."""
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
sys.path.insert(0, r'C:\Users\sherw\Downloads\quant-trading-math-main\quant-trading-math-main')
from qtmath.level09_microstructure import spread_bps, mid_price
from live_audit import read_positions

HERE=Path(__file__).resolve().parent
DATA=Path(r'C:\Users\sherw\project-f-0\data\candles_1s')
ledger=json.loads(subprocess.check_output(['git','show','origin/paper-state:data/paper_ledger.json'],cwd=r'C:\Users\sherw\project-f-0'))
records=read_positions(ledger)
positions=pd.DataFrame([dict(symbol=p['symbol'],contract=p['contract'],signal_date=p['signal_date'],
    opened=p['opened'].isoformat(),peak_bid=p['peak_bid'],maxup_bid_pct=100*(p['peak_bid']/p['entry']-1),
    booked_pct=100*p['net']/p['premium']) for p in records if p['closed'] and p['peak_bid'] and p['net'] is not None])
positions['day']=positions.opened.str[:10]
positions=positions[positions.day.isin([p.stem for p in DATA.glob('*.jsonl')])]
out=[]
for day, group in positions.groupby('day'):
    wanted=set(group.contract)
    found={x:[] for x in wanted}
    with (DATA/f'{day}.jsonl').open(encoding='utf-8') as h:
        for line in h:
            r=json.loads(line)
            if r.get('ts') in wanted: found[r['ts']].append(r)
    for p in group.itertuples(index=False):
        rec=dict(symbol=p.symbol,contract=p.contract,signal_date=p.signal_date,opened=p.opened,
                 maxup_bid_pct=p.maxup_bid_pct,booked_pct=p.booked_pct,status='no eligible quote')
        out.append(rec)
        opened=datetime.fromisoformat(p.opened).replace(tzinfo=None)
        for v in sorted(found[p.contract],key=lambda r:r['t']):
            timestamp=datetime.fromisoformat(day+'T'+v['t'])
            if not opened <= timestamp <= opened+timedelta(seconds=120): continue
            bid,ask=v.get('bc'),v.get('a')
            if not isinstance(bid,(int,float)) or not isinstance(ask,(int,float)) or not 0<bid<=ask: continue
            s=float(spread_bps(bid,ask)); rec.update(status='measured',quote_time=v['t'],bid=bid,ask=ask,
                midpoint=float(mid_price(bid,ask)),spread_bps=s,low_spread=bool(s<=1000)); break
df=pd.DataFrame(out);df.to_csv(HERE/'qtmath_spread_results.csv',index=False)
print('eligible positions',len(df),'measured',sum(df.status=='measured'))
good=df[df.status=='measured'];print('signal dates',good.signal_date.nunique())
for label,g in [('<=10%',good[good.low_spread == True]),('>10%',good[good.low_spread == False])]:
    print(label,'n',len(g),'bid +50%',int((g.maxup_bid_pct>=50).sum()),'mean booked %',float(g.booked_pct.mean()) if len(g) else None)
