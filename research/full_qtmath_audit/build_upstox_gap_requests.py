"""Prepare deduplicated public-instrument requests from saved primary missing-price rows."""
from pathlib import Path
import re
import pandas as pd
from s3_primary_loader import load
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');rows=[]
names=['S3_B1','S3_B2','S3_G1','S3_P4']+pd.read_csv(HERE/'s3_intraday_batch_summary.csv').name.tolist()
for name in names:
 report=(ROOT/f'data/results/{name}_report.md').read_text(encoding='utf8');m=re.search(r'^## Primary cell \((.+)\)',report,re.M)
 if not m:continue
 d=load(name,m.group(1));d=d[d.cost_mult.eq(1)&d['skip'].notna()]
 under='SENSEX' if 'SENSEX' in report.splitlines()[0].upper() else 'NIFTY'
 for r in d.itertuples(index=False):
  p=re.search(r'no price (\d+(?:\.\d+)?) (CE|PE) at (\d\d:\d\d)',str(r.skip))
  expiry=getattr(r,'expiry',None)
  if p and pd.notna(expiry):
   strike,side,clock=p.groups();rows.append(dict(strategy=name,underlying=under,expiry=str(expiry),day=r.day,strike=strike,side=side,clock=clock))
out=pd.DataFrame(rows)
if len(out):out=out.drop_duplicates(['underlying','expiry','day','strike','side','clock'])
out.to_csv(HERE/'upstox_additional_gap_requests.csv',index=False);print('unique requests',len(out));print(out.groupby('underlying').size().to_string())
