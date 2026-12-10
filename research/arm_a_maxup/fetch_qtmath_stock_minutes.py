"""Read-only Upstox stock minute retrieval for Arm A; no server writes."""
import json
import sys
import time
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, r'C:\Users\sherw\project-f-0')
from server.upstox import UpstoxProvider

rows = pd.read_csv(HERE / 'qtmath_multi_results.csv')
keys = sorted(set(zip(rows.symbol, rows.entry_date)))
out = HERE / 'stock_minutes'
out.mkdir(exist_ok=True)
p = UpstoxProvider('')
for i, (symbol, day) in enumerate(keys, 1):
    dest = out / f'{symbol}_{day}.json'
    if dest.exists(): continue
    try:
        candles = p.history(f'NSE:{symbol}', 1, day)
        result = dict(symbol=symbol, day=day, candles=candles, error=None if candles else 'no candles')
    except Exception as e:
        result = dict(symbol=symbol, day=day, candles=[], error=type(e).__name__)
    dest.write_text(json.dumps(result), encoding='utf-8')
    if i % 25 == 0: print(f'processed {i}/{len(keys)}', flush=True)
    time.sleep(.25)
print('complete', len(keys), flush=True)
