"""Gather observed candle marks and saved simulated trade fields, without fabricating returns."""
import hashlib,json,os,sys,tempfile
from datetime import date,time
from pathlib import Path
import pandas as pd

ROOT=Path(r'C:\Users\sherw\project-f-0'); HERE=Path(__file__).resolve().parent
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index'
sys.path.insert(0,str(ROOT))
from index_data import load as L
from scanner.s3_engine import _fill
L.FEATHER_CACHE=Path(tempfile.gettempdir())/'g1f_qtmath_readonly_cache'
f=ROOT/'g1_research/results/g1_live_replay_trades.csv'
g=ROOT/'index_context_research/regime_investigation/interim/agent2_anatomy/anatomy_dataset.csv'
a=pd.read_csv(f);a=a[a.g1f==1].copy();b=pd.read_csv(g)
df=a.merge(b,on='day',validate='1:1',suffixes=('_saved','_anatomy'))
assert len(df)==len(a)==len(b)==154 and not df.day.duplicated().any()
rows=[]
for r in df.itertuples(index=False):
    day=date.fromisoformat(r.day);expiry=date.fromisoformat(r.expiry)
    hour,minute=map(int,r.entry_time.split(':'));at=L.at(day,hour,minute)
    chain=L.options_day('NIFTY',expiry,day);raw=L.price_at(chain,r.strike_anatomy,'PE',at,stale=3)
    if raw is None:raise ValueError(f'Missing entry trade: {r.day}')
    model_fill=_fill(raw,'BUY',0,time(hour,minute),1.0)
    if abs(model_fill-r.paid_price)>.0051:raise ValueError(f'Entry fill mismatch: {r.day}')
    qty=L.lot_on(day,'NIFTY',expiry)
    mark=None
    if r.day!=r.exit_day:
        mark=L.price_at(chain,r.strike_anatomy,'PE',L.at(day,15,29),stale=30)
        if mark is None:raise ValueError(f'Missing overnight mark: {r.day}')
    rows.append(dict(entry_day=r.day,entry_time=r.entry_time,exit_day=r.exit_day,exit_time=r.exit_time,
        expiry=r.expiry,strike=r.strike_anatomy,qty=qty,entry_market_close=raw,entry_model_fill=model_fill,
        entry_day_market_close=mark,original_net_rs=r.net_rs_saved,stress_net_rs=r.net_rs_2x,
        engine_net_rs=r.engine_net_rs,engine_fees_rs=r.fees_rs_engine,vix_at_signal=r.vix_signal))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out={'description':'Recorded G1-F hypothetical historical trades and real-market candle marks, not live fills.',
     'source_sha256':{str(f):digest(f),str(g):digest(g)},'rows':rows}
(HERE/'g1f_input_audit.json').write_text(json.dumps(out,indent=2,allow_nan=False),encoding='utf-8')
print('Matched trades:',len(rows));print('Observed overnight marks:',sum(r['entry_day_market_close'] is not None for r in rows))
print('Trade entry dates:',min(r['entry_day'] for r in rows),'to',max(r['entry_day'] for r in rows))
print('Final recorded exit date:',max(r['exit_day'] for r in rows))
