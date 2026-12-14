"""Inspect recorded G1-F positions for stops missed by the 15:30 loader cutoff."""
import json,sys
from pathlib import Path
from datetime import time
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');STORE=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY');sys.path.insert(0,str(ROOT))
from index_data.load import merge_sources
from scanner.s3_engine import _fill
rows=json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows'];source={r['entry_day']:r for r in rows}
marks=pd.read_csv(HERE/'g1f_session_close_mark_audit.csv');marks=marks[marks.mark_day.ge('2026-08-03')];out=[]
for r in marks.itertuples(index=False):
 x=source[r.entry_day];exp=x['expiry'];day=r.mark_day;updated=HERE/'fetched_index'/f'{exp}_{day}.parquet';p=updated if updated.exists() and (exp,day) in {('2026-10-27','2026-10-19'),('2026-10-27','2026-10-21'),('2026-10-27','2026-10-23')} else STORE/exp/(day+'.parquet')
 if not p.exists():out.append(dict(entry_day=r.entry_day,scale=r.scale,day=day,status='missing contract file'));continue
 d=pd.read_parquet(p);d=merge_sources(d[(d.strike==x['strike'])&(d.option_type=='PE')]);d=d[(d.timestamp.dt.strftime('%H:%M').between('15:31','15:39'))&(d.volume>0)].sort_values('timestamp')
 h,m=map(int,x['entry_time'].split(':'));fill=_fill(x['entry_market_close'],'BUY',0,time(h,m),float(r.scale));hit=d[d.close<=fill*.5]
 out.append(dict(entry_day=r.entry_day,scale=r.scale,day=day,strike=x['strike'],expiry=exp,entry_fill=fill,stop_threshold=fill*.5,positive_minutes=len(d),first_stop=hit.iloc[0].timestamp.isoformat() if len(hit) else '',min_close=d.close.min() if len(d) else None,status='stop observed' if len(hit) else ('no positive-volume bars' if d.empty else 'no stop observed')))
pd.DataFrame(out).to_csv(HERE/'g1f_extended_session_stop_check.csv',index=False)
print(pd.DataFrame(out).groupby(['scale','status']).size().to_string())
