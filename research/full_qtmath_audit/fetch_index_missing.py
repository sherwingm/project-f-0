"""Retrieve newer index-data blobs separately; check previously missing B2/G1 entry prices."""
from pathlib import Path
import subprocess,sys,re,json,hashlib
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0,str(ROOT));from index_data.load import merge_sources
OUT=HERE/'fetched_index';OUT.mkdir(exist_ok=True)
INDEX_COMMIT='575595d5130aaee6d0fb60108a5b9375857381e1'
records=[]
for name in ('B2','G1'):
    report=(ROOT/f'data/results/S3_{name}_report.md').read_text(encoding='utf8')
    cell=re.search(r'^## Primary cell \((.+)\)',report,re.M).group(1)
    d=pd.read_csv(ROOT/f'data/results/S3_{name}_trades.csv');d=d[(d.cost_mult==1)&d.cell.eq(cell)&d['skip'].fillna('').str.contains('no price')]
    for r in d.itertuples(index=False):
        p=f'data/index/options_1m/NIFTY/{r.expiry}/{r.day}.parquet';dest=OUT/f'{r.expiry}_{r.day}.parquet'
        if not dest.exists():
            blob=subprocess.run(['git','show',INDEX_COMMIT+':'+p],capture_output=True,check=True).stdout;dest.write_bytes(blob)
        raw=pd.read_parquet(dest);raw=merge_sources(raw)
        match=re.search(r'no price (\d+) (CE|PE) at (\d\d:\d\d)',r.skip)
        strike,side,clock=match.groups();q=raw[(raw.strike==float(strike))&(raw.option_type==side)]
        before=q[q.timestamp.dt.strftime('%H:%M')<=clock];recent=before.tail(1)
        last=None if recent.empty else recent.timestamp.iloc[0].strftime('%H:%M')
        records.append(dict(strategy=name,day=r.day,expiry=r.expiry,skip=r.skip,remote_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
                            exact=bool((q.timestamp.dt.strftime('%H:%M')==clock).any()),last_before=last))
pd.DataFrame(records).to_csv(HERE/'fetched_index_gap_check.csv',index=False)
print(pd.DataFrame(records).to_string(index=False))
