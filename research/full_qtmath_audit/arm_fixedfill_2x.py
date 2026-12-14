"""Double modeled costs at the existing fills; this is not a full price/stop replay."""
import sys,json,csv
from collections import defaultdict
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(HERE.parents[1]))
from scanner.backtest_s1_v4 import net_of,SLIPPAGE
from server import charges
d=pd.read_csv(ROOT/'data/results/S1_armab_minutes_trades.csv');d=d[(d.arm.isin(['A','B']))&(d.variant=='LIVE-CLOSE')&d.excluded.isna()]
s=pd.read_csv(ROOT/'data/results/S1_armb_hold_and_nifty_trades.csv');s=s[(s.arm.isin(['A','B']))&(s.variant=='LIVE')&s.excluded.isna()]
d=d.merge(s[['arm','symbol','entry_date','category']],on=['arm','symbol','entry_date'],validate='1:1')
data=json.loads((HERE.parent/'arm_ab_qtmath/daily_series_data.json').read_text(encoding='utf8'))
for name in ['A','B','combined']:
    trades=d[d.arm==('B' if name=='B' else 'A')];extra=defaultdict(float)
    for r in trades.itertuples(index=False):
        slip=SLIPPAGE.get(r.category,SLIPPAGE['unknown']);c,s,n=net_of(r.entry,r.exit_price,int(r.lot),slip)
        fee=charges.leg('CE','BUY',int(r.lot),r.entry)['total'];entry=fee+slip*r.lot*r.entry
        extra[r.entry_date]+=entry;extra[r.exit_date]+=c+s-entry
    prev=500000.;accum=0.;out=[]
    for r in data['daily'][name]:
        accum+=extra[r['date']];equity=r['equity']-accum;out.append([r['date'],equity/prev-1]);prev=equity
    with (HERE/f'arm_{name.lower()}_fixedfill_2x_daily_returns.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['date','daily_return']);w.writerows(out)
    print(name,'trades',len(trades),'net',round(prev-500000,2),'extra costs',round(accum,2))
