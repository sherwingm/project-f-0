"""Descriptive subset summary; blanks are unavailable rather than zero."""
import sys
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import check_strategy
vix=pd.read_parquet(r'C:\Users\sherw\fo-index-data\data\index\vix_daily.parquet')[['date','close']]
vix['date']=pd.to_datetime(vix.date);vix=vix.dropna(subset=['close']).sort_values('date');vix['vix_date']=vix.date
out=[]
for name,file in [('Arm A','arm_a_daily_returns.csv'),('Arm B','arm_b_daily_returns.csv'),
                  ('Arm A+B deduplicated','arm_combined_daily_returns.csv'),('G1-F raw','g1f_raw_1x_daily_returns.csv'),
                  ('G1-F retrospective volume filter','g1f_volume_filtered_1x_daily_returns.csv')]:
    d=pd.read_csv(HERE/file);d['date']=pd.to_datetime(d.date);d=d.sort_values('date')
    z=pd.merge_asof(d,vix,on='date',direction='backward',allow_exact_matches=False)
    z.loc[(z.date-z.vix_date).dt.days>3,'close']=float('nan')
    vals=d.daily_return.to_numpy();one=check_strategy(vals,n_trials=1);ten=check_strategy(vals,n_trials=10);fifty=check_strategy(vals,n_trials=50)
    z['regime']=z.close.map(lambda x:None if pd.isna(x) else ('low' if x<12.565 else 'high'))
    means=z.groupby('regime').daily_return.mean()
    out.append({'strategy':name,'sessions':len(d),'ann_return_1x':one['ann_return'],
        'ann_vol_1x':one['ann_vol'],'sharpe_1x':one['sharpe'],'t_1x':one['sharpe_t'],
        'psr_1x':one['psr'],'dsr_10_1x':ten['dsr'],'dsr_50_1x':fifty['dsr'],
        'max_drawdown_1x':one['max_drawdown'],'hist_var_1x':one['var_historical'],
        'hist_es_1x':one['es_historical'],'half_kelly_1x':one['kelly_half'],
        'low_regime_mean_daily':means.get('low'),'high_regime_mean_daily':means.get('high'),
        'regime_higher_observed_mean':means.idxmax(),'regime_missing_sessions':int(z.regime.isna().sum()),'ann_return_2x':None,'sharpe_2x':None,
        'inverse_vol_weight':None})
pd.DataFrame(out).to_csv(HERE/'partial_qtmath_summary.csv',index=False)
print(pd.DataFrame(out)[['strategy','sessions','ann_return_1x','sharpe_1x','psr_1x','dsr_10_1x','dsr_50_1x','max_drawdown_1x','regime_higher_observed_mean']].to_string(index=False))
