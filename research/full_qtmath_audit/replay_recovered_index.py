"""Targeted old-signal replays with separately downloaded index-data option blobs."""
import os,sys,re
from pathlib import Path
from datetime import date,timedelta
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner import s3_b2 as B
from scanner import s3_buy4 as G
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
original=L.options_day
def overlay(underlying,expiry,day):
    file=HERE/'fetched_index'/f'{expiry}_{day}.parquet'
    if underlying=='NIFTY' and file.exists():return L.merge_sources(pd.read_parquet(file))
    return original(underlying,expiry,day)
L.options_day=overlay
gaps=pd.read_csv(HERE/'fetched_index_gap_check.csv');gaps=gaps[gaps.exact.eq(True)]
results=[]
for item in gaps.itertuples(index=False):
    day=date.fromisoformat(item.day);expiry=date.fromisoformat(item.expiry)
    allrows=pd.read_csv(ROOT/f'data/results/S3_{item.strategy}_trades.csv')
    cell=B.label(B.PRIMARY) if item.strategy=='B2' else G.g1_label(G.G1_PRIMARY)
    row=allrows[(allrows.cell==cell)&(allrows.day==item.day)&(allrows.cost_mult==1)].iloc[0]
    assert row['skip']==item.skip
    expected=re.search(r'no price (\d+) (CE|PE) at (\d\d):(\d\d)',item.skip)
    strike,side,h,m=expected.groups();entryhour,entrymin=int(h),int(m)
    for cost in (1,2):
        if item.strategy=='B2':
            sp=L.spot_1m(day,day,'NIFTY50');sg=B.signal(sp,*B.PRIMARY[:2])
            if sg is None:raise ValueError('signal disappeared')
            actual_side,ts,hi,lo=sg;ent=ts+timedelta(minutes=1)
            k=round(float(sp.loc[sp.timestamp==ts,'close'].iloc[0])/G.U['step'])*G.U['step']
            if (actual_side,ent.hour,ent.minute,int(k))!=(side,entryhour,entrymin,int(strike)):raise ValueError('signal/strike mismatch')
            ext,why=B.exit_minute(sp,side,ent,hi,lo)
            r=B._long(cell,day,expiry,side,k,ent,ext,B.PRIMARY[2],cost)
        else:
            ent=pd.Timestamp(f'{day} {entryhour:02}:{entrymin:02}',tz='Asia/Kolkata')
            r=G._long_one(cell,day,expiry,side,None,ent,G.G1_PRIMARY[2],cost)
        rec={'strategy':item.strategy,'day':item.day,'expiry':item.expiry,'cost':cost,'old_skip':item.skip,
             'status':r.get('skip') or 'ok','legs':r.get('legs'),'exit_at':r.get('exit_at'),
             'exit_day':str(r.get('exit_day','')),'net_rs':r.get('net_rs'),'reason':r.get('reason')}
        if rec['status']=='ok' and not str(rec['legs']).startswith('B'+strike+side+'@'):raise ValueError('result strike mismatch '+str(rec))
        results.append(rec);print(rec,flush=True)
pd.DataFrame(results).to_csv(HERE/'index_recovered_targeted_replays.csv',index=False)
