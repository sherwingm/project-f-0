"""Account for the original R12 saved combination cells, with overnight MTM."""
import os,sys,io,contextlib
from datetime import date
from pathlib import Path
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT));from server import charges
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';from index_data import load as L
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache';sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
spot=L.spot_1m('2021-10-20','2024-01-15','NIFTY50');spot['day']=spot.timestamp.dt.strftime('%Y-%m-%d');counts=spot.groupby('day').size();sessions=sorted(counts[counts>=300].index);nextday=dict(zip(sessions,sessions[1:]));close=spot[spot.timestamp.dt.strftime('%H:%M').eq('15:29')].set_index('day').close.to_dict()
c=pd.read_csv(ROOT/'index_research/results/C_trades.csv');c=c[c.period.eq('D')];r02=pd.read_csv(ROOT/'index_research/results/R02_trades.csv');r02=r02[(r02.period=='D')&(r02['index']=='NIFTY50')]
r01=pd.read_csv(ROOT/'index_research/results/R01_trades.csv');r01=r01[(r01.period=='D')&(r01['index']=='NIFTY50')&(r01.cell=='gap1.0_stop0_skip0')]
def lookup(df,cell):return df[df.cell.eq(cell)].set_index('day')
A=lookup(r02,'overnight_prevup');O=lookup(r02,'overnight_all');I=lookup(r02,'intraday_vixlow');G=r01.set_index('day');C8=lookup(c,'C8_gap_trend')
out=[]
for cell,g in c.groupby('cell'):
 errors=[];events={1:defaultdict(float),2:defaultdict(float)};totals={1:0.,2:0.};last=max(g.day)
 for r in g.itertuples(index=False):
  if r.day not in nextday or r.day not in close:errors.append(r.day+': no calendar/mark');continue
  if cell.startswith(('C1_','C2_','C3_','C4_')):kind='A';mandatory=True
  elif cell.startswith(('C5_','C6_','C7_','C10_')):kind='O';mandatory=True
  elif cell.startswith('P'):kind='A';mandatory=False
  else:kind=None;mandatory=False
  overnight=(A if kind=='A' else O if kind=='O' else None);has=overnight is not None and r.day in overnight.index
  if mandatory and not has:errors.append(r.day+': missing overnight component');continue
  for cost in (1,2):
   col='net_rs' if cost==1 else 'net_rs_2x';total=float(getattr(r,col));on=float(overnight.loc[r.day,col]) if has else 0.;rest=total-on
   if cell.startswith('P'):
    expected=0.
    if r.day in I.index:expected+=float(I.loc[r.day,col])
    if not cell.startswith('P1_') and r.day in G.index:expected+=float(G.loc[r.day,col])
    if cell.startswith('P3_') and r.day in C8.index:expected+=float(C8.loc[r.day,col])
    if abs(rest-expected)>.03:errors.append(r.day+f': component mismatch {cost}x');continue
   elif kind and abs(rest)>.03:errors.append(r.day+f': unexpected intraday {cost}x');continue
   events[cost][r.day]+=rest
   if has:
    t=overnight.loc[r.day];direction=int(t['dir']);fill=float(t['entry'])+direction*cost;side='BUY' if direction>0 else 'SELL';fee=cost*charges.leg('FUT',side,65,fill,on=date.fromisoformat(r.day))['total']
    entry=direction*(float(close[r.day])-fill)*65-fee;events[cost][r.day]+=entry;events[cost][nextday[r.day]]+=on-entry
   totals[cost]+=total
 for cost in (1,2):
  rec=dict(study='R12',existing_cell=cell,scale=cost,trades=len(g),notes='recorded combination, index-futures proxy, original VIX/selection limitations')
  if errors:rec.update(status='incomplete: component mismatch',details=' | '.join(errors[:8]));out.append(rec);continue
  end=max('2023-12-31',nextday[last] if last in nextday else last);days=[d for d in sessions if d<=end];eq=500000.;vals=[]
  for day in days:
   before=eq;eq+=events[cost][day]
   if eq<=0:rec['status']='equity exhausted';break
   vals.append((day,eq/before-1))
  if 'status' in rec:out.append(rec);continue
  if abs(eq-500000-totals[cost])>.02:raise ValueError('cash reconciliation '+cell)
  prefix=f'r12_{cell.replace("+","_")}_{cost}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
  for trials in (1,10,50):
   buf=io.StringIO()
   with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
   if rc:raise ValueError('CLI error')
   (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
  a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);cc=check_strategy(df.daily_return.to_numpy(),n_trials=50)
  rec.update(status='computed',daily_file=path.name,annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=cc['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half']);out.append(rec)
 print(cell,'rows',len(g),'errors',len(errors),flush=True)
pd.DataFrame(out).to_csv(HERE/'index_r12_combinations_mtm_summary.csv',index=False)
