"""Retrospective exact-volume screen on saved intraday primary trades."""
import re,sys,json
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT))
from index_data.load import merge_sources
store=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY')
requests=[]
for name in ('B1','B2','G1','P4'):
    report=(ROOT/f'data/results/S3_{name}_report.md').read_text(encoding='utf8');cell=re.search(r'^## Primary cell \((.+)\)',report,re.M).group(1)
    d=pd.read_csv(ROOT/f'data/results/S3_{name}_trades.csv');d=d[d.cell.eq(cell)&d.traded.eq(True)]
    for r in d.itertuples(index=False):
        leg=re.fullmatch(r'B(\d+(?:\.\d+)?)(CE|PE)@[^;]+',r.legs)
        if not leg:raise ValueError('unexpected legs '+str(r.legs))
        strike,side=leg.groups();entry='09:30' if name=='G1' else (pd.Timestamp('2000-01-01 '+r.signal)+pd.Timedelta(minutes=1)).strftime('%H:%M')
        requests.append(dict(strategy=name,scale=int(r.cost_mult),day=r.day,expiry=r.expiry,exit_day=r.exit_day,
                             entry_time=entry,exit_time=r.exit_at,strike=float(strike),side=side,net_rs=r.net_rs))
records=pd.DataFrame(requests); states={}
for i,((expiry,day),g) in enumerate(records.groupby(['expiry','day'])):
    path=store/expiry/(day+'.parquet')
    raw=pd.read_parquet(path) if path.exists() else None
    if raw is not None:
        raw=raw[raw.strike.isin(g.strike.unique()) & raw.option_type.isin(g.side.unique())]
        raw=merge_sources(raw);raw['clock']=raw.timestamp.dt.strftime('%H:%M')
    for idx,r in g.iterrows():
        states[idx]={}
        for kind,clock in [('entry',r.entry_time),('exit',r.exit_time)]:
            if kind=='exit' and r.exit_day!=day:raise ValueError('unexpected overnight trade')
            if raw is None:status='file_missing'
            else:
                a=raw[(raw.strike==r.strike)&(raw.option_type==r.side)&(raw.clock==clock)]
                status='bar_missing' if a.empty else ('positive' if a.volume.gt(0).any() else 'zero_volume')
            states[idx][kind]=status
    if i%100==0:print('processed contract-days',i,flush=True)
records['entry_status']=[states[i]['entry'] for i in records.index]
records['exit_status']=[states[i]['exit'] for i in records.index]
records['included']=records.entry_status.eq('positive')&records.exit_status.eq('positive')
records.to_csv(HERE/'index_volume_screen_audit.csv',index=False)
for name in ('B1','B2','G1','P4'):
    for scale in (1,2):
        d=records[(records.strategy==name)&(records.scale==scale)]
        selected=d[d.included];print(name,scale,'kept',len(selected),'of',len(d),'statuses',d.groupby(['entry_status','exit_status']).size().to_dict(),flush=True)
        filename=f'p4_recorded_sample_{scale}x_daily_returns.csv' if name=='P4' else f'index_{name.lower()}_recorded_{scale}x_daily_returns.csv'
        original=pd.read_csv(HERE/filename);p=selected.set_index('day').net_rs.to_dict();eq=500000.;out=[]
        for day in original.date:
            prev=eq;eq+=p.get(day,0);out.append((day,eq/prev-1))
        pd.DataFrame(out,columns=['date','daily_return']).to_csv(HERE/f'index_{name.lower()}_volume_screen_{scale}x_daily_returns.csv',index=False)
