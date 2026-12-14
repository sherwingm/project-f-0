"""Partial 1x/2x baseline summary; deliberately omit unsupported strategies."""
import sys
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import check_strategy
series=[('Arm A',140,'arm_a_daily_returns.csv','arm_a_fixedfill_2x_daily_returns.csv','fixed-fill cost stress'),
        ('Arm B',55,'arm_b_daily_returns.csv','arm_b_fixedfill_2x_daily_returns.csv','fixed-fill cost stress'),
        ('Arm A+B deduplicated',140,'arm_combined_daily_returns.csv','arm_combined_fixedfill_2x_daily_returns.csv','fixed-fill cost stress'),
        ('NIFTY P4 recorded sample (incomplete)',58,'p4_recorded_sample_1x_daily_returns.csv','p4_recorded_sample_2x_daily_returns.csv','saved 1x/2x outcomes; incomplete sessions and price coverage'),
        ('G1-F raw corrected',154,'g1f_current_engine_raw_1x_daily_returns.csv','g1f_current_engine_raw_2x_daily_returns.csv','engine rerun'),
        ('G1-F retrospective volume screen',153,'g1f_corrected_volume_1x_daily_returns.csv','g1f_corrected_volume_2x_daily_returns.csv','engine rerun; exit screen is retrospective')]
out=[]
for name,count,f1,f2,method in series:
    d1=pd.read_csv(HERE/f1);d2=pd.read_csv(HERE/f2)
    if not d1.date.equals(d2.date):raise ValueError('date mismatch')
    row={'strategy':name,'trades':count,'start':d1.date.iloc[0],'end':d1.date.iloc[-1], 'cost_method':method}
    for scale,d in [(1,d1),(2,d2)]:
        x=d.daily_return.to_numpy();one=check_strategy(x,n_trials=1);ten=check_strategy(x,n_trials=10);fifty=check_strategy(x,n_trials=50)
        for label,val in [('annual_return',one['ann_return']),('sharpe',one['sharpe']),('psr',one['psr']),
                          ('dsr10',ten['dsr']),('dsr50',fifty['dsr']),('max_drawdown',one['max_drawdown']),
                          ('historical_var',one['var_historical']),('historical_es',one['es_historical']),('half_kelly',one['kelly_half'])]:row[f'{label}_{scale}x']=val
    out.append(row)
d=pd.DataFrame(out);d.to_csv(HERE/'master_qtmath_partial.csv',index=False)
print(d[['strategy','trades','annual_return_1x','sharpe_1x','annual_return_2x','sharpe_2x','dsr10_2x','dsr50_2x']].to_string(index=False))

