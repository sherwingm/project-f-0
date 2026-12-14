from pathlib import Path
import pandas as pd
import sys
sys.path.insert(0, r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import check_strategy
P=Path('research/full_qtmath_audit'); x=pd.read_csv('data/results/S3_P4_trades.csv');x=x[x.cell.eq('OR 15 min · trail 25 % · stop 25 %')]
for cost in (1,2):
 d=x[x.cost_mult.eq(cost)].copy().sort_values('day');assert len(d)==248 and d.day.is_unique
 d['net_selected']=d.net_rs.where(d.traded.eq(True),0).fillna(0); equity=500000.;rows=[]
 for r in d.itertuples():
  prev=equity;equity+=r.net_selected;rows.append((r.day,equity/prev-1))
 pd.DataFrame(rows,columns=['date','daily_return']).to_csv(P/f'p4_recorded_sample_{cost}x_daily_returns.csv',index=False)
 m=check_strategy(pd.DataFrame(rows).iloc[:,1].to_numpy(),n_trials=10)
 print(cost,'n',len(d),'trades',d.traded.sum(),'net',d.net_selected.sum(),'metrics',m)

