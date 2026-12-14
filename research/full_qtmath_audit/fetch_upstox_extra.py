"""Read-only Upstox expired candles for deduplicated saved primary gaps."""
import csv,json
from pathlib import Path
from index_data.upstox_common import Upstox,UNDERLYING_KEY
HERE=Path(__file__).resolve().parent;OUT=Path('additional_upstox_artifact');OUT.mkdir(exist_ok=True)
rows=list(csv.DictReader((HERE/'upstox_additional_gap_requests.csv').open(encoding='utf8')));u=Upstox();cache={};results=[]
for r in rows:
 key=(r['underlying'],r['expiry'])
 if key not in cache:
  try:cache[key]=(u.get('/v2/expired-instruments/option/contract',{'instrument_key':UNDERLYING_KEY[r['underlying']],'expiry_date':r['expiry']}).get('data') or [])
  except Exception as e:cache[key]=[];print('contract request error',key,type(e).__name__)
 cs=[x for x in cache[key] if x.get('instrument_type')==r['side'] and float(x.get('strike_price') or 0)==float(r['strike'])]
 if len(cs)!=1:results.append({**r,'status':'contract_not_uniquely_listed'});continue
 try:
  body=u.get(f"/v2/expired-instruments/historical-candle/{u.q(cs[0]['instrument_key'])}/1minute/{r['day']}/{r['day']}")
  candles=(body.get('data') or {}).get('candles') or [];filename=f"{r['underlying']}_{r['expiry']}_{r['day']}_{r['strike']}{r['side']}.json"
  (OUT/filename).write_text(json.dumps(candles),encoding='utf8');exact=[x for x in candles if len(x)>0 and str(x[0])[11:16]==r['clock']]
  results.append({**r,'status':'ok','rows':len(candles),'exact_rows':len(exact),'file':filename})
 except Exception as e:results.append({**r,'status':'candle_error_'+type(e).__name__})
(OUT/'summary.json').write_text(json.dumps(results,indent=2),encoding='utf8')
print('requested',len(rows),'exact bars recovered',sum(x.get('exact_rows',0)>0 for x in results),'API calls',u.calls)
