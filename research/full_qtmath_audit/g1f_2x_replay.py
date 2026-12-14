"""Re-run historical G1-F baseline with existing engine at 1x and 2x."""
import json,os,sys,tempfile
from pathlib import Path
from datetime import date,time
import pandas as pd
ROOT=Path(r'C:\Users\sherw\project-f-0');HERE=Path(__file__).resolve().parent
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner.s3_engine import Leg,Spec,run_day
from scanner.s3_regime import MIN_BARS
L.FEATHER_CACHE=Path(tempfile.gettempdir())/'g1f_qtmath_readonly_cache'
rows=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows']
sp=L.spot_1m(date(2024,10,1),date(2026,11,5),'NIFTY50');sp['day']=sp.timestamp.dt.date
sessions=sorted(day for day,g in sp.groupby('day') if len(g)>=MIN_BARS)
out=[]
for i,r in enumerate(rows):
    day=date.fromisoformat(r['entry_day']);expiry=date.fromisoformat(r['expiry'])
    following=[d for d in sessions if d>day and d<=expiry]
    if not following:
        out.append({'entry_day':r['entry_day'],'status':'missing next session'});continue
    end=following[0];h,m=map(int,r['entry_time'].split(':'))
    files=[L._store()/'options_1m'/'NIFTY'/expiry.isoformat()/(x.isoformat()+'.parquet') for x in (day,end)]
    if any(not p.exists() for p in files):
        out.append({'entry_day':r['entry_day'],'status':'missing option file','missing_files':[str(p) for p in files if not p.exists()]});continue
    rec={'entry_day':r['entry_day'],'scheduled_exit':end.isoformat(),'expiry':r['expiry'],'status':'ok'}
    for cost in (1,2):
        spec=Spec('G1F-existing',[Leg('BUY','PE',0)],entry=(h,m),exit=(15,29),stop=.5,cost_mult=cost)
        result=run_day(spec,day,expiry,exit_day=end)
        if result.get('skip'):
            rec['status']=f'skip_{cost}x: {result["skip"]}';break
        for col in ['net_rs','net_pct_premium','exit_day','exit_at','reason','premium_rs','fees_rs','legs']:
            rec[f'{col}_{cost}x']=str(result[col]) if col=='exit_day' else result[col]
        rec[f'recorded_net_rs_{cost}x']=r['original_net_rs'] if cost==1 else r['stress_net_rs']
        rec[f'diff_rs_{cost}x']=result['net_rs']-rec[f'recorded_net_rs_{cost}x']
    out.append(rec)
    if i%25==0:print('processed',i+1,'/',len(rows),flush=True)
pd.DataFrame(out).to_csv(HERE/'g1f_2x_replay_audit.csv',index=False)
df=pd.DataFrame(out);good=df[df.status=='ok'];print('coverage',df.status.value_counts().to_dict());
if len(good):
 print('different 1x/2x exit dates',int((good.exit_day_1x!=good.exit_day_2x).sum()))
 print('max absolute recorded net discrepancy',good[['diff_rs_1x','diff_rs_2x']].abs().max().to_dict())
