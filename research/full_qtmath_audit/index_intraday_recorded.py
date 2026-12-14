"""Recorded S3 intraday primary cells on the original >=60 bar study sessions."""
from pathlib import Path
import sys,os,re,csv,json
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0,str(ROOT));os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index'
from index_data import load as L
from scanner.s3_regime import MIN_BARS
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
spot=L.spot_1m('2024-10-01','2026-10-28','NIFTY50');spot['day']=spot.timestamp.dt.strftime('%Y-%m-%d')
counts=spot.groupby('day').size();sessions=sorted(counts[counts>=MIN_BARS].index)
print('recorded market-session calendar',len(sessions),sessions[0],sessions[-1])
info=[]
for name in ('B1','B2','G1'):
    report=(ROOT/f'data/results/S3_{name}_report.md').read_text(encoding='utf8')
    primary=re.search(r'^## Primary cell \((.+)\)',report,re.M).group(1)
    data=pd.read_csv(ROOT/f'data/results/S3_{name}_trades.csv');data=data[data.cell.eq(primary)].copy()
    for scale in (1,2):
        d=data[data.cost_mult.eq(scale)].copy()
        if d.day.duplicated().any() or not set(d.day).issubset(sessions):raise ValueError(name+' date mismatch')
        traded=d[d.traded.eq(True)]
        if not traded.exit_day.eq(traded.day).all():raise ValueError(name+' overnight trade')
        if traded.net_rs.isna().any():raise ValueError(name+' missing trade pnl')
        p=traded.set_index('day').net_rs.to_dict();equity=500000.;out=[]
        for day in sessions:
            prev=equity;equity+=p.get(day,0);out.append((day,equity/prev-1))
        with (HERE/f'index_{name.lower()}_recorded_{scale}x_daily_returns.csv').open('w',encoding='utf8',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(['date','daily_return']);w.writerows(out)
        missing=d[d['skip'].fillna('').str.contains('no price|no expiry',case=False)]
        rec=dict(strategy=name,scale=scale,sessions=len(sessions),recorded_rows=len(d),trade_count=len(traded),
                 missing_price_or_expiry=len(missing),missing_details=missing[['day','skip']].to_dict('records'),
                 absent_rows=len(sessions)-len(d),net_rs=round(float(traded.net_rs.sum()),2),
                 special_sessions_omitted=['2024-11-01','2025-10-21'])
        info.append(rec);print(rec)
(HERE/'index_intraday_recorded_coverage.json').write_text(json.dumps(info,indent=2),encoding='utf8')
