"""Daily marks and retrospective endpoint screen of existing R07 replay."""
import sys,os,re,io,contextlib
from datetime import date
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from server import charges
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream');from qtmath.check import main,check_strategy
@lru_cache(maxsize=512)
def contract(expiry,day,strike,side):
 p=STORE/expiry/(day+'.parquet')
 if not p.exists():return None
 raw=pd.read_parquet(p);return L.merge_sources(raw[(raw.strike==strike)&(raw.option_type==side)])
def bar(expiry,day,strike,side,clock,exact):
 x=contract(expiry,day,strike,side)
 if x is None:return None,'file_missing'
 if x.empty:return None,'contract_missing'
 ts=pd.Timestamp(day+' '+clock,tz='Asia/Kolkata');x=x[(x.timestamp<=ts)&(x.volume>0)]
 if x.empty:return None,'positive_bar_missing'
 q=x.iloc[-1];age=(ts-q.timestamp).total_seconds()/60
 if (exact and age!=0) or (not exact and age>30):return None,'bar_missing_or_stale'
 return float(q.close),'ok'
study=sys.argv[1] if len(sys.argv)>1 else 'R07'
if study not in ('R06','R07','R08','R21'):raise ValueError('unsupported study')
saved=pd.read_csv(ROOT/f'index_research/results/{study}_trades.csv');saved=saved[saved.period.eq('D')].copy()
replay=pd.read_csv(HERE/f'index_{"r08" if study=="R21" else study.lower()}_replay_audit.csv')
if study=='R06':
 saved['structure']=saved.cell.map(lambda x:'short_fly' if x.startswith('short_fly_') else ('short_straddle' if x.startswith('short_straddle_') else 'long_straddle'))
 r=saved[['day','cell','structure']].merge(replay,on=['day','structure'],how='left',validate='many_to_one');r['entry_time']='15:15'
elif study=='R08':r=saved[['day','cell']].merge(replay,on=['day','cell'],how='left',validate='one_to_one')
elif study=='R21':
 saved['base_cell']=saved.cell.map(lambda x:('CE' if x.startswith('G1C') else 'PE')+'_near_atm')
 r=saved[['day','cell','base_cell','net_rs','net_pct_2x']].merge(replay.rename(columns={'cell':'base_cell'}),on=['day','base_cell'],how='left',validate='many_to_one')
 g=pd.read_csv(ROOT/'g1_research/results/g1_live_replay_trades.csv').rename(columns={'net_rs_2x':'g1_saved2','net_pct_2x':'g1_saved2_pct','reason':'g1_reason'})
 c=pd.read_csv(ROOT/'g1_research/data/g1c_opt_trades.csv')
 r=r.merge(g[['day','g1_saved2','g1_saved2_pct','g1_reason']],on='day',how='left',validate='many_to_one').merge(c[['day','B_2_rs','B_2_net','B_1_reason','B_2_reason']],on='day',how='left',validate='many_to_one')
 is_c=r.cell.str.startswith('G1C');oldreason=r.B_1_reason.where(is_c,r.g1_reason);saved2=r.B_2_rs.where(is_c,r.g1_saved2);saved2pct=r.B_2_net.where(is_c,r.g1_saved2_pct)
 if saved2.isna().any() or not oldreason.eq(r.reason_1x).all() or ((saved2pct-r.net_pct_2x).abs()>.011).any():raise ValueError('saved R21 entry/reason/2x attribution mismatch')
 if not r.loc[is_c,'B_2_reason'].eq(r.loc[is_c,'reason_2x']).all():raise ValueError('G1C 2x exit reason mismatch')
 r['engine_net_1x']=r.net_rs_1x;r['engine_net_2x']=r.net_rs_2x;r['net_rs_1x']=r.net_rs;r['net_rs_2x']=saved2
 r[['cell','day','net_rs_1x','engine_net_1x','net_rs_2x','engine_net_2x','reason_1x','reason_2x']].to_csv(HERE/'index_r21_baseline_replay_comparison.csv',index=False)
else:r=replay.copy();r['entry_time']='15:15'
if r.status.isna().any():raise ValueError('replay incomplete: '+str(int(r.status.isna().sum()))+' rows')
spot=L.spot_1m('2024-10-01','2025-10-15','NIFTY50');sessions=set(spot.timestamp.dt.strftime('%Y-%m-%d').unique())
for f in (ROOT/'data/cache').glob('fo_bhavcopy_2*.csv'):
 x=f.stem[-8:];day=f'{x[:4]}-{x[4:6]}-{x[6:]}'
 if '2024-10-01'<=day<='2025-10-15' and f.stat().st_size>100:sessions.add(day)
sessions=sorted(sessions);out=[];audit=[]
for cell,g in r.groupby('cell'):
 for scale in (1,2):
  allchanges={'raw':defaultdict(float),'volume':defaultdict(float)};count={'raw':0,'volume':0};net={'raw':0.,'volume':0.};bad={'raw':[],'volume':[]}
  for x in g.itertuples(index=False):
   if x.status!='ok':bad['raw'].append(x.day+': '+x.status);bad['volume'].append(x.day+': '+x.status);continue
   legs=re.findall(r'([BS])(\d+(?:\.\d+)?)(CE|PE)@([\d.]+)>([\d.]+)',getattr(x,f'legs_{scale}x'))
   qty=int(getattr(x,f'qty_{scale}x'));exitday=getattr(x,f'exit_day_{scale}x');exitclock=getattr(x,f'exit_at_{scale}x');pnl=float(getattr(x,f'net_rs_{scale}x'))
   if not legs:raise ValueError('unparsed legs')
   endpoint=[]
   for direction,strike,side,fi,fo in legs:
    for day,clock in [(x.day,x.entry_time),(exitday,exitclock)]:endpoint.append(bar(x.expiry,day,float(strike),side,clock,True)[1])
   eligible=all(z=='ok' for z in endpoint);audit.append(dict(cell=cell,day=x.day,scale=scale,eligible=eligible,status=';'.join(endpoint)))
   modes=['raw']+(['volume'] if eligible else []);prior=0.;parts={};err=None
   use_dated=not (study=='R21' and not cell.startswith('G1C'))
   fees=sum(scale*charges.leg(side,'BUY' if direct=='B' else 'SELL',qty,float(fi),**({'on':date.fromisoformat(x.day)} if use_dated else {}))['total'] for direct,strike,side,fi,fo in legs)
   for day in (v for v in sessions if x.day<=v<exitday):
    clock='18:59' if day=='2024-11-01' else '15:29';cum=-fees
    for direct,strike,side,fi,fo in legs:
     px,state=bar(x.expiry,day,float(strike),side,clock,False)
     if state!='ok':err=f'{day} {strike}{side} {state}';break
     cum+=(1 if direct=='B' else -1)*(px-float(fi))*qty
    if err:break
    parts[day]=cum-prior;prior=cum
   if err or x.day not in sessions or exitday not in sessions:
    for mode in modes:bad[mode].append(x.day+': '+str(err or 'missing calendar'))
    continue
   parts[exitday]=pnl-prior
   for mode in modes:
    for day,value in parts.items():allchanges[mode][day]+=value
    count[mode]+=1;net[mode]+=pnl
  for mode in ('raw','volume'):
   rec={'study':study,'existing_cell':cell,'scale':scale,'mode':mode,'expected_source':len(g),'trades':count[mode],'missing_marks':len(bad[mode]),'missing_details':' | '.join(bad[mode]),'net_rs':net[mode],
        'notes':'discovery only; rounded entry fills; exit volume retrospective; R21 G1 uses saved undated-fee net and replayed exit timing' if study=='R21' else 'discovery sample only; rounded saved fills; 30-minute staleness; filtered subset uses future exit volume'}
   if bad[mode]:rec['status']='incomplete';out.append(rec);continue
   last=max('2025-09-30',max(getattr(x,f'exit_day_{scale}x') for x in g.itertuples(index=False)));days=[day for day in sessions if day<=last];equity=500000.;vals=[]
   for day in days:
    prev=equity;equity+=allchanges[mode][day]
    if equity<=0:rec['status']='equity exhausted';break
    vals.append((day,equity/prev-1))
   if len(vals)!=len(days):out.append(rec);continue
   if abs(equity-500000-net[mode])>.001:raise ValueError('net mismatch')
   prefix=f'{study.lower()}_{cell}_{mode}_{scale}x';path=HERE/f'{prefix}_daily_returns.csv';df=pd.DataFrame(vals,columns=['date','daily_return']);df.to_csv(path,index=False)
   for trials in (1,10,50):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):rc=main([str(path),'--column','daily_return','--trials',str(trials)])
    if rc:raise ValueError('CLI failure')
    (HERE/f'{prefix}_trials_{trials}.txt').write_text(buf.getvalue(),encoding='utf8')
   a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
   rec.update(status='computed',annual_return=a['ann_return'],sharpe=a['sharpe'],psr=a['psr'],dsr10=b['dsr'],dsr50=c['dsr'],max_drawdown=a['max_drawdown'],half_kelly=a['kelly_half'],daily_file=path.name,sessions=len(days));out.append(rec)
 print(cell,'processed',flush=True)
pd.DataFrame(out).to_csv(HERE/f'index_{study.lower()}_mtm_summary.csv',index=False);pd.DataFrame(audit).to_csv(HERE/f'index_{study.lower()}_endpoint_audit.csv',index=False)
