"""Export the calculated daily account return series; no trade or signal generation."""
import csv,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
data=json.loads((HERE/'daily_series_data.json').read_text(encoding='utf8'))
if data['errors']:raise ValueError('Missing account marks: cannot export')
for name in ('A','B','combined'):
    rows=data['daily'][name]
    with (HERE/f'arm_{name.lower()}_daily_returns.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['date','daily_return'])
        for row in rows:w.writerow([row['date'],format(row['daily_return'],'.17g')])
    print(name,len(rows),rows[0]['date'],rows[-1]['date'])
