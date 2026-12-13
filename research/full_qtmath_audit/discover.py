"""Inventory available trade tables without assuming each file or parameter cell is a strategy."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(r'C:\Users\sherw\project-f-0');HERE=Path(__file__).resolve().parent
rows=[]
for p in sorted(ROOT.rglob('*trades*.csv')):
    if any(x in p.parts for x in ('.claude','.git','node_modules')):continue
    try:
        d=pd.read_csv(p,low_memory=False)
        start=next((c for c in ('entry_date','day','trade_date','day0','signal_date') if c in d),None)
        end=next((c for c in ('exit_date','exit_day','closed','sold_day') if c in d),None)
        groups=[c for c in ('arm','variant','index','cell','pod','tset','strategy') if c in d]
        if groups:
            sub=d.groupby(groups,dropna=False,sort=True)
        else:sub=[((),d)]
        for key,g in sub:
            if not isinstance(key,tuple):key=(key,)
            label='; '.join(f'{k}={v}' for k,v in zip(groups,key)) or '(not specified in file)'
            rows.append(dict(file=str(p.relative_to(ROOT)),group=label,raw_rows=len(g),
                entry_min=str(g[start].dropna().astype(str).min()) if start and g[start].notna().any() else None,
                entry_max=str(g[start].dropna().astype(str).max()) if start and g[start].notna().any() else None,
                exit_min=str(g[end].dropna().astype(str).min()) if end and g[end].notna().any() else None,
                exit_max=str(g[end].dropna().astype(str).max()) if end and g[end].notna().any() else None,
                columns=','.join(d.columns)))
    except Exception as e:rows.append(dict(file=str(p.relative_to(ROOT)),group='READ ERROR',error=type(e).__name__))
out=pd.DataFrame(rows);out.to_csv(HERE/'trade_table_inventory.csv',index=False)
print('trade tables',out.file.nunique(),'groups',len(out),'read errors',int((out.group=='READ ERROR').sum()))
print('Inventory groups are file labels/parameter cells; duplicate, skipped and non-trade records are not deduplicated.')
