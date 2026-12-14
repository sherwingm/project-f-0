"""Combine recorded-sample qtmath diagnostics, keeping coverage limitations explicit."""
from pathlib import Path
import sys
import pandas as pd
HERE=Path(__file__).resolve().parent
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import check_strategy
replay=pd.read_csv(HERE/'index_recovered_targeted_replays.csv')
for strategy in ('B2','G1'):
    for cost in (1,2):
        d=pd.read_csv(HERE/f'index_{strategy.lower()}_recorded_{cost}x_daily_returns.csv')
        adds=replay[(replay.strategy==strategy)&(replay.cost==cost)&replay.status.eq('ok')].set_index('day').net_rs.to_dict()
        old=500000.;new=500000.;rows=[]
        for r in d.itertuples(index=False):
            old_next=old*(1+r.daily_return);increment=old_next-old;old=old_next
            prior=new;new+=increment+adds.get(r.date,0);rows.append((r.date,new/prior-1))
        pd.DataFrame(rows,columns=['date','daily_return']).to_csv(HERE/f'index_{strategy.lower()}_targeted_repair_{cost}x_daily_returns.csv',index=False)
        print(strategy,cost,'added',len(adds),'net',round(new-500000,2))
extra=[('Arm A retrospective endpoint volume screen',80,'arm_a_volume_screen','fixed-fill 2x; retrospective; look-ahead remains'),
       ('Arm B retrospective endpoint volume screen',31,'arm_b_volume_screen','fixed-fill 2x; retrospective; look-ahead remains'),
       ('G1-F revised source raw',154,'g1f_source_revision_raw','targeted two-trade source replay; unchanged old held marks verified'),
       ('G1-F revised source retrospective volume screen',154,'g1f_source_revision_volume','all retained; exit volume is retrospective'),
       ('NIFTY P4 retrospective volume screen',58,'index_p4_volume_screen','all retained; incomplete recorded sample'),
       ('NIFTY B1 recorded sample',488,'index_b1_recorded','saved fills; special sessions omitted'),
       ('NIFTY B1 retrospective volume screen',488,'index_b1_volume_screen','all recorded trades retained; special sessions omitted'),
       ('NIFTY B2 recorded sample',430,'index_b2_recorded','9 missing-price rows; special sessions omitted'),
       ('NIFTY B2 retrospective volume screen',430,'index_b2_volume_screen','all recorded trades retained; 9 missing-price rows'),
       ('NIFTY B2 targeted repair',435,'index_b2_targeted_repair','5 gaps recovered; 4 gaps and special sessions remain'),
       ('NIFTY G1 recorded sample',33,'index_g1_recorded','2 missing-price rows; special sessions omitted'),
       ('NIFTY G1 retrospective volume screen',33,'index_g1_volume_screen','all recorded trades retained; 2 missing-price rows'),
       ('NIFTY G1 targeted repair',34,'index_g1_targeted_repair','1 gap recovered; 1 gap and special sessions remain')]
base=pd.read_csv(HERE/'master_qtmath_partial.csv')
base=base[base.strategy.isin(['Arm A','Arm B','Arm A+B deduplicated','NIFTY P4 recorded sample (incomplete)','G1-F raw corrected','G1-F retrospective volume screen'])]
records=[]
for name,n,prefix,method in extra:
    row={'strategy':name,'trades':n,'cost_method':method}
    for cost in (1,2):
        d=pd.read_csv(HERE/f'{prefix}_{cost}x_daily_returns.csv')
        if cost==1:row.update(start=d.date.iloc[0],end=d.date.iloc[-1])
        one=check_strategy(d.daily_return.to_numpy(),n_trials=1);ten=check_strategy(d.daily_return.to_numpy(),n_trials=10);fifty=check_strategy(d.daily_return.to_numpy(),n_trials=50)
        for k,v in [('annual_return',one['ann_return']),('sharpe',one['sharpe']),('psr',one['psr']),('dsr10',ten['dsr']),('dsr50',fifty['dsr']),('max_drawdown',one['max_drawdown']),('historical_var',one['var_historical']),('historical_es',one['es_historical']),('half_kelly',one['kelly_half'])]:row[f'{k}_{cost}x']=v
    records.append(row)
allrows=pd.concat([base,pd.DataFrame(records)],ignore_index=True);allrows.to_csv(HERE/'master_qtmath_partial.csv',index=False)
print(allrows[['strategy','trades','annual_return_1x','sharpe_1x','annual_return_2x','sharpe_2x']].to_string(index=False))
