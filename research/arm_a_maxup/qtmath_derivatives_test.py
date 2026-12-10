"""Option IV/Greeks exploration, see S1_arm_a_qtmath_derivatives_PREREG.md."""
import json
import math
import sys
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\sherw\project-f-0')
sys.path.insert(0, r'C:\Users\sherw\Downloads\quant-trading-math-main\quant-trading-math-main')
from qtmath.level07_derivatives import implied_vol, delta, gamma, vega, theta, rho, breakeven_move, black_scholes_call

features = pd.read_csv(HERE/'qtmath_multi_results.csv')
features = features[features.status == 'measured']
historical = pd.read_csv(ROOT/'data/results/S1_armb_hold_and_nifty_trades.csv')
historical = historical[(historical.arm == 'A') & (historical.variant == 'LIVE') & historical.excluded.isna()]
q = pd.read_csv(HERE/'q1_2025_daily_trades.csv')
bars = pd.read_feather(ROOT/'data/results/S1_v10_bandarmab2_minutes.feather')
bars = bars[bars.side == 'CE']
qb = pd.read_csv(HERE/'q1_upstox/S1_v10_bandarmq12025_minutes.csv')
def groups(d):
    d = d.copy(); d['day'] = d.ts.str[:10]; d['minute'] = d.ts.str[11:16]
    return dict(iter(d.groupby(['symbol','day0','strike'])))
bg, qg = groups(bars), groups(qb)
ist = timezone(timedelta(hours=5, minutes=30))
rows = []
for f in features.itertuples(index=False):
    x = dict(cohort=f.cohort, symbol=f.symbol, signal_date=f.signal_date, entry_date=f.entry_date,
             hit=f.hit, status='missing matching contract')
    rows.append(x)
    candidates = q if f.cohort == '2025 Q1 reconstructed' else historical
    sel = candidates[(candidates.symbol == f.symbol) & (candidates.signal_date == f.signal_date) & (candidates.entry_date == f.entry_date)]
    if len(sel) != 1: continue
    t=sel.iloc[0]
    group=(qg if f.cohort == '2025 Q1 reconstructed' else bg).get((f.symbol,f.signal_date,t.strike))
    if group is None: x['status']='no option path'; continue
    opt=group[(group.day == f.entry_date) & (group.minute == '09:46') & (group.volume > 0) & (group.o > 0)]
    file=HERE/'stock_minutes'/f'{f.symbol}_{f.entry_date}.json'
    if len(opt) != 1 or not file.exists(): x['status']='missing option or stock data'; continue
    stock=json.loads(file.read_text(encoding='utf-8'))
    if stock.get('error'): x['status']='stock: '+stock['error']; continue
    available=[c for c in stock['candles'] if datetime.fromtimestamp(c['time'],ist).strftime('%H:%M') == '09:46'
               and c.get('volume') and c['volume'] > 0 and c['open'] > 0]
    if len(available) != 1: x['status']='missing traded stock 09:46'; continue
    spot=float(available[0]['open']); price=float(opt.o.iloc[0]); strike=float(t.strike)
    start=datetime.fromisoformat(f.entry_date+'T09:46:00+05:30')
    expiry=datetime.fromisoformat(t.expiry+'T15:30:00+05:30')
    years=(expiry-start).total_seconds()/(365*86400)
    if years <= 0: x['status']='expired'; continue
    try:
        iv=implied_vol(price,spot,strike,.06,years)
        x.update(status='measured', spot=spot, option=price, strike=strike, expiry=t.expiry, years=years,
                 iv=iv, delta=delta(spot,strike,.06,iv,years), gamma=gamma(spot,strike,.06,iv,years),
                 vega=vega(spot,strike,.06,iv,years), theta=theta(spot,strike,.06,iv,years),
                 rho=rho(spot,strike,.06,iv,years), model_price=black_scholes_call(spot,strike,.06,iv,years),
                 hedged_break_even_day=breakeven_move(iv,spot,1/252))
        for rate in (0,10):
            try: x[f'iv_rate_{rate}'] = implied_vol(price,spot,strike,rate/100,years)
            except ValueError: x[f'iv_rate_{rate}'] = None
    except (ValueError, OverflowError, ZeroDivisionError): x['status']='IV no solution in 0-500%'

df=pd.DataFrame(rows); df.to_csv(HERE/'qtmath_derivatives_results.csv',index=False)
summary={}
for cohort in ['2024','2025 Q1 reconstructed','2025 Apr-Dec','2026']:
    d=df[df.cohort == cohort]; good=d[d.status == 'measured']
    out=dict(coverage=dict(Counter(d.status)),signal_dates=int(good.signal_date.nunique()), indicators={})
    if len(good):
        out['median_iv']=float(good.iv.median()); out['median_delta']=float(good.delta.median())
        out['sensitivity_valid']={str(rate):int(good[f'iv_rate_{rate}'].notna().sum()) for rate in (0,10)}
    for name,flag in [('delta_ge_0.30',good.delta >= .30),('iv_le_1',good.iv <= 1)]:
        a,b=good[flag],good[~flag]
        ah,bh=int(a.hit.sum()),int(b.hit.sum())
        p=float(fisher_exact([[ah,len(a)-ah],[bh,len(b)-bh]]).pvalue) if len(a) and len(b) else None
        out['indicators'][name]=dict(yes_hits=ah,yes_n=len(a),no_hits=bh,no_n=len(b),p=p)
    pp=sorted((v['p'],k) for k,v in out['indicators'].items() if v['p'] is not None)
    prev=0
    for i,(p,k) in enumerate(pp):
        prev=max(prev,min(1,p*(len(pp)-i))); out['indicators'][k]['holm_p']=prev
    summary[cohort]=out
(HERE/'qtmath_derivatives_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
