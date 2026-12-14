"""qtmath CLI/report for the re-marked saved Arm A/B account series."""
from pathlib import Path
import sys,io,contextlib
import pandas as pd
HERE=Path(__file__).resolve().parent;sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import main,check_strategy
out=[]
for arm in ('a','b'):
 for screen in ('raw','volume'):
  row={'strategy':f'Arm {arm.upper()} {screen}, NSE session-close corrected','cost_method':'fixed-fill stress','notes':'15:39 mark on/after 2026-08-03; retrospective subset when screened'}
  for cost in (1,2):
   p=HERE/f'arm_{arm}_{screen}_session_corrected_{cost}x_daily_returns.csv';d=pd.read_csv(p)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(p),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI failed')
    (HERE/f'arm_{arm}_{screen}_session_corrected_{cost}x_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a=check_strategy(d.daily_return.to_numpy(),n_trials=1);b=check_strategy(d.daily_return.to_numpy(),n_trials=10);c=check_strategy(d.daily_return.to_numpy(),n_trials=50)
   for k,v in [('annual_return',a['ann_return']),('sharpe',a['sharpe']),('psr',a['psr']),('dsr10',b['dsr']),('dsr50',c['dsr']),('max_drawdown',a['max_drawdown']),('half_kelly',a['kelly_half'])]:row[f'{k}_{cost}x']=v
  out.append(row)
df=pd.DataFrame(out);df.to_csv(HERE/'arm_session_corrected_summary.csv',index=False);print(df[['strategy','annual_return_1x','sharpe_1x','annual_return_2x','sharpe_2x']].to_string(index=False))
