"""Render the computed master and gather verbatim positive-Sharpe CLI logs."""
from pathlib import Path
import pandas as pd
H=Path(__file__).resolve().parent
d=pd.read_csv(H/'master_qtmath_current_partial.csv');d.to_csv(H/'master_qtmath_summary.csv',index=False)
def fmt(v,pct=False):
 if pd.isna(v):return '—'
 return f'{100*v:.1f}%' if pct else f'{v:.2f}'
def cell(x):return str(x).replace('|','/').replace('\n',' ')
out=['# Full qtmath audit — detailed comparison','',f'{len(d)} existing strategy/cell and screening rows; {sum(d.status.str.startswith("computed"))} computed. A row has separate 1x and 2x results. ₹500,000 base. These are research backtests, not verified live fills.','', 'Liquidity screen is retrospective and requires exact positive-volume entry and exit marks; it is not a causal trading filter. Rows marked raw only have no valid liquidity comparison. Fees, exit execution and source coverage vary: see CSV notes and scripts. 2x on holding studies and Arms A/B is fixed-decision stress, not a changed-stop replay. PSR/DSR assume their statistical model and 10/50 are hypothetical trial counts, not established actual search size. Kelly is a mathematical output, not a sizing recommendation. Best regime is descriptive and may be based on limited data.','', '| Strategy | Existing cell | Mode | Trades 1x/2x | Annual 1x/2x | Sharpe 1x/2x | PSR 1x/2x | DSR10 1x/2x | DSR50 1x/2x | Max DD 1x/2x | Best regime 1x/2x | Half Kelly 1x/2x | Status |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|']
def pair(r,k,p=False):return fmt(r.get(k+'_1x'),p)+' / '+fmt(r.get(k+'_2x'),p)
for _,r in d.iterrows():
 out.append('| '+' | '.join([cell(r.strategy),cell(r.variant),cell(r['mode']),pair(r,'trades'),pair(r,'annual_return',True),pair(r,'sharpe'),pair(r,'psr',True),pair(r,'dsr10',True),pair(r,'dsr50',True),pair(r,'max_drawdown',True),cell(r.get('best_observed_regime_1x',''))+' / '+cell(r.get('best_observed_regime_2x','')),pair(r,'half_kelly',True),cell(r.status)])+' |')
(H/'MASTER_COMPARISON.md').write_text('\n'.join(out)+'\n',encoding='utf8')
blocks=[];missing=[];seen=set()
for _,r in d.iterrows():
 for scale in (1,2):
  if pd.isna(r.get(f'sharpe_{scale}x')) or r[f'sharpe_{scale}x']<=0:continue
  name=r.get(f'file_{scale}x')
  if not isinstance(name,str):continue
  for n in (1,10,50):
   log=H/name.replace('_daily_returns.csv',f'_trials_{n}.txt')
   if log in seen:continue
   seen.add(log)
   if not log.exists():missing.append(str(log.relative_to(H)));continue
   blocks.append(f'===== {log.relative_to(H)} =====\n'+log.read_text(encoding='utf8'))
(H/'positive_sharpe_qtmath_cli_outputs.txt').write_text('\n\n'.join(blocks),encoding='utf8')
(H/'positive_sharpe_missing_logs.txt').write_text('\n'.join(missing)+'\n',encoding='utf8')
print('table rows',len(d),'positive-Sharpe logs',len(blocks),'missing logs',len(missing))
