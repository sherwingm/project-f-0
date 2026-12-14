"""Read-only Upstox expired-option request for documented missing primary entries."""
import json,re
from pathlib import Path
import pandas as pd
from index_data.upstox_common import Upstox,UNDERLYING_KEY
HERE=Path(__file__).resolve().parent;OUT=Path('targeted_upstox_artifact');OUT.mkdir(exist_ok=True)
rows=pd.read_csv(HERE/'fetched_index_gap_check.csv');rows=rows[~rows.exact]
u=Upstox();contract_cache={};result=[]
for r in rows.itertuples(index=False):
    m=re.fullmatch(r'no price (\d+) (CE|PE) at (\d\d:\d\d)',r.skip);strike,side,clock=m.groups()
    if r.expiry not in contract_cache:
        try:contract_cache[r.expiry]=(u.get('/v2/expired-instruments/option/contract',{'instrument_key':UNDERLYING_KEY['NIFTY'],'expiry_date':r.expiry}).get('data') or [])
        except Exception as exc:
            result.append(dict(day=r.day,expiry=r.expiry,strike=strike,side=side,status='contract API error '+type(exc).__name__));continue
    cs=[x for x in contract_cache[r.expiry] if x.get('instrument_type')==side and float(x.get('strike_price') or 0)==float(strike)]
    if len(cs)!=1:
        result.append(dict(day=r.day,expiry=r.expiry,strike=strike,side=side,status='contract not uniquely listed'));continue
    try:
        body=u.get(f"/v2/expired-instruments/historical-candle/{u.q(cs[0]['instrument_key'])}/1minute/{r.day}/{r.day}")
        candles=(body.get('data') or {}).get('candles') or []
        filename=f'{r.day}_{r.expiry}_{strike}{side}.json';(OUT/filename).write_text(json.dumps(candles),encoding='utf8')
        exact=[x for x in candles if len(x)>0 and str(x[0])[11:16]==clock]
        result.append(dict(day=r.day,expiry=r.expiry,strike=strike,side=side,status='ok',rows=len(candles),exact_rows=len(exact),file=filename))
    except Exception as exc:result.append(dict(day=r.day,expiry=r.expiry,strike=strike,side=side,status='candle API error '+type(exc).__name__))
(OUT/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result,indent=2));print('request count',u.calls)
