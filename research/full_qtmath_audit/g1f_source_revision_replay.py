"""Replay two G1-F entries affected by newer upstream option blobs."""
import os,sys,json,subprocess
from datetime import date
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner.s3_engine import Leg,Spec,run_day
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache';out=HERE/'fetched_index';out.mkdir(exist_ok=True)
INDEX_COMMIT='575595d5130aaee6d0fb60108a5b9375857381e1'
for day in ('2026-10-19','2026-10-21','2026-10-23'):
    dest=out/f'2026-10-27_{day}.parquet';gitpath=f'data/index/options_1m/NIFTY/2026-10-27/{day}.parquet'
    if not dest.exists():dest.write_bytes(subprocess.run(['git','show',INDEX_COMMIT+':'+gitpath],capture_output=True,check=True).stdout)
old=L.options_day
def overlay(underlying,expiry,day):
    path=out/f'{expiry}_{day}.parquet'
    return L.merge_sources(pd.read_parquet(path)) if underlying=='NIFTY' and path.exists() else old(underlying,expiry,day)
L.options_day=overlay
src=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows']
prior=pd.read_csv(HERE/'g1f_2x_replay_audit.csv').set_index('entry_day');results=[]
for x in src:
    if x['entry_day'] not in ('2026-10-19','2026-10-23'):continue
    day=date.fromisoformat(x['entry_day']);expiry=date.fromisoformat(x['expiry']);exitday=date.fromisoformat(x['exit_day']);h,m=map(int,x['entry_time'].split(':'))
    for scale in (1,2):
        s=Spec('G1F-existing',[Leg('BUY','PE',0)],entry=(h,m),exit=(15,29),stop=.5,cost_mult=scale)
        r=run_day(s,day,expiry,exit_day=exitday)
        if r.get('skip'):raise ValueError(r['skip'])
        rec=dict(entry_day=x['entry_day'],scale=scale,old_net=prior.loc[x['entry_day'],f'net_rs_{scale}x'],new_net=r['net_rs'],
                 old_exit=prior.loc[x['entry_day'],f'exit_at_{scale}x'],new_exit=r['exit_at'],new_legs=r['legs'])
        results.append(rec);print(rec)
pd.DataFrame(results).to_csv(HERE/'g1f_source_revision_replay.csv',index=False)
