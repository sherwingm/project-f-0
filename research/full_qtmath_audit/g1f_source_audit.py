"""Check volume screen against the engine's contract-day source preference."""
import json,sys
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent
sys.path.insert(0,r'C:\Users\sherw\project-f-0')
from index_data.load import merge_sources
src={r['entry_day']:r for r in json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text(encoding='utf8'))['rows']}
d=pd.read_csv(HERE/'g1f_corrected_volume_audit.csv'); store=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY');cache={};out=[]
for r in d.itertuples(index=False):
    s=src[r.entry_day]
    for label,day,clock,previous in [('entry',r.entry_day,s['entry_time'],r.entry_bar),('exit',r.exit_day,r.exit_time,r.exit_bar)]:
        path=store/s['expiry']/(day+'.parquet')
        if not path.exists():actual='file_missing'
        else:
            key=(str(path),s['strike'])
            if key not in cache:
                raw=pd.read_parquet(path); raw=raw[(raw.strike==s['strike'])&(raw.option_type=='PE')]
                cache[key]=merge_sources(raw)
            a=cache[key];a=a[a.timestamp.dt.strftime('%H:%M')==clock]
            actual='bar_missing' if a.empty else ('traded' if a.volume.gt(0).any() else 'zero_volume')
        out.append(dict(scale=r.scale,entry_day=r.entry_day,point=label,previous=previous,engine_preferred=actual,disagrees=(actual!=previous)))
pd.DataFrame(out).to_csv(HERE/'g1f_source_audit.csv',index=False)
print('comparisons',len(out),'disagreements',sum(x['disagrees'] for x in out))
for x in out:
    if x['disagrees']:print(x)
