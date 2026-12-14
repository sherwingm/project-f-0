"""Compare saved primary index outcomes with replays on revised source files."""
import os,sys,re,subprocess
from datetime import date,timedelta
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner import s3_b2 as B
from scanner import s3_buy4 as G
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache';out=HERE/'fetched_index';commit='575595d5130aaee6d0fb60108a5b9375857381e1'
old=L.options_day
def overlay(underlying,expiry,day):
    dest=out/f'{expiry}_{day}.parquet'
    return L.merge_sources(pd.read_parquet(dest)) if underlying=='NIFTY' and dest.exists() else old(underlying,expiry,day)
L.options_day=overlay
inv=pd.read_csv(HERE/'source_revision_inventory.csv');inv=inv[inv.strategy.isin(['B1','B2','G1'])]
results=[]
for item in inv.itertuples(index=False):
    path=Path(item.path);expiry=path.parent.name;day=path.stem;dest=out/f'{expiry}_{day}.parquet'
    if not dest.exists():dest.write_bytes(subprocess.run(['git','show',commit+':'+item.path],capture_output=True,check=True).stdout)
    name=item.strategy;report=(ROOT/f'data/results/S3_{name}_report.md').read_text(encoding='utf8');cell=re.search(r'^## Primary cell \((.+)\)',report,re.M).group(1)
    data=pd.read_csv(ROOT/f'data/results/S3_{name}_trades.csv');rows=data[data.cell.eq(cell)&data.day.eq(day)&data.traded.eq(True)]
    d=date.fromisoformat(day);e=date.fromisoformat(expiry);spot=L.spot_1m(d,d,'NIFTY50')
    for rr in rows.itertuples(index=False):
        scale=float(rr.cost_mult)
        if name=='B1':
            sg=G.b1_signal(spot,L.options_day('NIFTY',e,d),*G.B1_PRIMARY[:2])
            if sg is None:r={'skip':'no confirmed breakout'}
            else:
                side,ts,k=sg;r=G._long_one(cell,d,e,side,k,ts+timedelta(minutes=1),G.B1_PRIMARY[2],scale)
        elif name=='B2':
            sg=B.signal(spot,*B.PRIMARY[:2]);side,ts,hi,lo=sg;ent=ts+timedelta(minutes=1)
            ext,why=B.exit_minute(spot,side,ent,hi,lo);k=round(float(spot.loc[spot.timestamp==ts,'close'].iloc[0])/G.U['step'])*G.U['step']
            r=B._long(cell,d,e,side,k,ent,ext,B.PRIMARY[2],scale)
        else:
            ent=pd.Timestamp(day+' 09:30',tz='Asia/Kolkata');r=G._long_one(cell,d,e,rr.side,None,ent,G.G1_PRIMARY[2],scale)
        rec={'strategy':name,'day':day,'scale':scale,'old_legs':rr.legs,'new_legs':r.get('legs'),
             'old_exit':rr.exit_at,'new_exit':r.get('exit_at'),'old_net':rr.net_rs,'new_net':r.get('net_rs'),
             'status':r.get('skip') or 'ok'}
        results.append(rec);print(rec,flush=True)
pd.DataFrame(results).to_csv(HERE/'index_source_revision_replays.csv',index=False)
