"""Identify saved-trade option files whose local and fetched-branch sizes differ."""
import json,subprocess
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data')
commit='575595d5130aaee6d0fb60108a5b9375857381e1'
output=subprocess.run(['git','ls-tree','-rl',commit,'--','data/index/options_1m/NIFTY'],capture_output=True,text=True,check=True).stdout
sizes={}
for line in output.splitlines():
    meta,path=line.split('\t',1);sizes[path]=int(meta.split()[-1])
items=[]
for name in ('B1','B2','G1'):
    import re
    title=(ROOT/f'data/results/S3_{name}_report.md').read_text(encoding='utf8');cell=re.search(r'^## Primary cell \((.+)\)',title,re.M).group(1)
    d=pd.read_csv(ROOT/f'data/results/S3_{name}_trades.csv');d=d[d.cell.eq(cell)&d.cost_mult.eq(1)&d.traded.eq(True)]
    for r in d.itertuples():items.append((name,f'data/index/options_1m/NIFTY/{r.expiry}/{r.day}.parquet'))
rows=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text())['rows']
for r in rows:
    for day in (r['entry_day'],r['exit_day']):items.append(('G1-F',f'data/index/options_1m/NIFTY/{r["expiry"]}/{day}.parquet'))
out=[]
for name,path in sorted(set(items)):
    p=STORE/path;local=p.stat().st_size if p.exists() else None;remote=sizes.get(path)
    if local!=remote:out.append({'strategy':name,'path':path,'local_bytes':local,'remote_bytes':remote,'remote_commit':commit})
pd.DataFrame(out).to_csv(HERE/'source_revision_inventory.csv',index=False)
print(pd.DataFrame(out).to_string(index=False))
print('Size mismatch is a candidate content change, not a complete cryptographic identity comparison.')
