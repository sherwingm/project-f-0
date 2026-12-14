"""Check endpoint volume for the six targeted recovered trades."""
from pathlib import Path
import sys,re
import pandas as pd
HERE=Path(__file__).resolve().parent;sys.path.insert(0,r'C:\Users\sherw\project-f-0')
from index_data.load import merge_sources
d=pd.read_csv(HERE/'index_recovered_targeted_replays.csv');out=[]
for r in d.itertuples(index=False):
    if r.status!='ok':continue
    a=merge_sources(pd.read_parquet(HERE/'fetched_index'/f'{r.expiry}_{r.day}.parquet'))
    m=re.search(r'no price (\d+) (CE|PE) at (\d\d:\d\d)',r.old_skip);strike,side,entry=m.groups()
    rec={'strategy':r.strategy,'day':r.day,'scale':r.cost,'net_rs':r.net_rs}
    for label,clock in [('entry',entry),('exit',r.exit_at)]:
        q=a[(a.strike==float(strike))&(a.option_type==side)&(a.timestamp.dt.strftime('%H:%M')==clock)]
        rec[label+'_status']='bar_missing' if q.empty else ('positive' if q.volume.gt(0).any() else 'zero_volume')
    rec['included']=rec['entry_status']=='positive' and rec['exit_status']=='positive';out.append(rec)
pd.DataFrame(out).to_csv(HERE/'index_recovered_volume_screen_audit.csv',index=False)
print(pd.DataFrame(out).to_string(index=False))
