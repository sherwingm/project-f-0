"""Exploratory Arm A VWAP classifier; see S1_arm_a_qtmath_vwap_PREREG.md."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

sys.path.insert(0, r'C:\Users\sherw\Downloads\quant-trading-math-main\quant-trading-math-main')
from qtmath.level09_microstructure import vwap

source = Path(r'C:\Users\sherw\project-f-0\data\results')
out = Path(__file__).resolve().parent
base = pd.read_csv(source / 'S1_armab_minutes_trades.csv')
base = base[(base.arm == 'A') & (base.variant == 'LIVE-CLOSE') & base.excluded.isna()]
base = base[base.entry_date.str[:4].isin(['2025', '2026'])]
details = pd.read_csv(source / 'S1_armb_hold_and_nifty_trades.csv')
details = details[(details.arm == 'A') & (details.variant == 'LIVE') & details.excluded.isna()]
base = base.merge(details[['symbol', 'entry_date', 'signal_date', 'strike', 'expiry']],
                  on=['symbol', 'entry_date'], validate='1:1')
contracts = pd.read_csv(source / 'S1_v10_bandarmab2_contracts.csv')
contracts = contracts[contracts.side == 'CE']
assert not contracts.duplicated(['symbol', 'day0', 'strike']).any()
base = base.merge(contracts, left_on=['symbol', 'signal_date', 'strike', 'expiry'],
                  right_on=['symbol', 'day0', 'strike', 'expiry'], validate='m:1')
bars = pd.read_feather(source / 'S1_v10_bandarmab2_minutes.feather')
bars = bars[bars.side == 'CE'].copy()
bars['date'] = bars.ts.str[:10]
bars['clock'] = bars.ts.str[11:16]
groups = dict(iter(bars.groupby(['symbol', 'day0', 'strike'])))
rows = []
for t in base.itertuples(index=False):
    rec = dict(symbol=t.symbol, signal_date=t.signal_date, entry_date=t.entry_date,
               exit_date=t.exit_date, status='missing path')
    rows.append(rec)
    g = groups.get((t.symbol, t.signal_date, t.strike))
    if g is None:
        continue
    day = g[g.date == t.entry_date]
    early = day[(day.clock >= '09:16') & (day.clock <= '09:45') & (day.volume > 0) & (day.c > 0)]
    entry = day[(day.clock == '09:16') & (day.volume > 0) & (day.o > 0)]
    check = day[(day.clock == '09:46') & (day.volume > 0) & (day.o > 0)]
    if len(entry) != 1:
        rec['status'] = 'missing traded entry'; continue
    if len(early) < 5:
        rec['status'] = 'fewer than five early bars'; continue
    if len(check) != 1:
        rec['status'] = 'missing traded checkpoint'; continue
    if early.h.ge(t.entry * 1.5).any():
        rec['status'] = 'already hit 50%'; continue
    future = g[(g.volume > 0) & ((g.date > t.entry_date) | ((g.date == t.entry_date) & (g.clock >= '09:46'))) &
               ((g.date < t.exit_date) | ((g.date == t.exit_date) & (g.clock <= '15:19')))]
    last = g[(g.date == t.exit_date) & (g.clock == '15:20') & (g.volume > 0)]
    if future.empty and last.empty:
        rec['status'] = 'missing later candles'; continue
    maximum = max(future.h.max() if len(future) else -np.inf, last.o.max() if len(last) else -np.inf)
    benchmark = vwap(early.c.to_numpy(), early.volume.to_numpy())
    rec.update(status='measured', above=bool(check.o.iloc[0] > benchmark),
               vwap=benchmark, checkpoint=check.o.iloc[0], checkpoint_already_50=bool(check.o.iloc[0] >= t.entry * 1.5),
               future_hit=bool(maximum >= t.entry * 1.5))

frame = pd.DataFrame(rows)
frame.to_csv(out / 'qtmath_vwap_results.csv', index=False)
for year in ['2025', '2026']:
    part = frame[frame.entry_date.str.startswith(year)]
    d = part[part.status == 'measured']
    print(year, 'coverage', dict(Counter(part.status)), 'unique signals', d.signal_date.nunique())
    print('already at 50% at checkpoint open', int(d.checkpoint_already_50.astype(bool).sum()))
    groups_ = []
    for above in [True, False]:
        s = d[d.above == above]
        hits = int(s.future_hit.astype(bool).sum())
        print('above' if above else 'at/below', hits, '/', len(s))
        groups_.append([hits, len(s) - hits])
    if all(sum(x) for x in groups_):
        print('Fisher two-sided', fisher_exact(groups_).pvalue)
