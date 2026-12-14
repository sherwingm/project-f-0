"""Patch the verified affected G1-F trade into the saved MTM account series."""
import json,sys
from datetime import date,time
from pathlib import Path
import numpy as np,pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0');sys.path.insert(0,str(ROOT))
from index_data.load import merge_sources
from scanner.s3_engine import _fill
from server import charges
src=next(x for x in json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text())['rows'] if x['entry_day']=='2026-10-19')
mark=next(x for x in json.loads((HERE/'g1f_liquidity_audit.json').read_text())['records'] if x['entry_day']=='2026-10-19')
rev=pd.read_csv(HERE/'g1f_source_revision_replay.csv')
local=Path(r'C:\Users\sherw\fo-index-data\data\index\options_1m\NIFTY\2026-10-27\2026-10-19.parquet')
remote=HERE/'fetched_index/2026-10-27_2026-10-19.parquet'
def candle(path,clock):
    d=merge_sources(pd.read_parquet(path));x=d[(d.strike==src['strike'])&(d.option_type=='PE')&(d.timestamp.dt.strftime('%H:%M')==clock)]
    if len(x)!=1:raise ValueError('ambiguous or absent candle '+str(path)+' '+clock)
    return x.iloc[0]
for clock in (src['entry_time'],'15:29'):
    a,b=candle(local,clock),candle(remote,clock)
    if a['close']!=b['close'] or a.volume!=b.volume or a['source']!=b['source']:raise ValueError('entry or held mark changed')
exitbar=candle(HERE/'fetched_index/2026-10-27_2026-10-21.parquet','15:29')
if exitbar.volume<=0:raise ValueError('updated exit has no volume')
other=next(x for x in json.loads((HERE.parent/'g1f_qtmath/g1f_input_audit.json').read_text())['rows'] if x['entry_day']=='2026-10-23')
updated=merge_sources(pd.read_parquet(HERE/'fetched_index/2026-10-27_2026-10-23.parquet'))
z=updated[(updated.strike==other['strike'])&(updated.option_type=='PE')&(updated.timestamp.dt.strftime('%H:%M')==other['entry_time'])]
if len(z)!=1 or z.volume.iloc[0]<=0:raise ValueError('updated 23 October entry volume missing')
for scale in (1,2):
    r=rev[(rev.entry_day==src['entry_day'])&(rev.scale==scale)].iloc[0]
    if r.old_exit!=r.new_exit:raise ValueError('exit time changed')
    qty=int(src['qty']);h,m=map(int,src['entry_time'].split(':'));fill=_fill(src['entry_market_close'],'BUY',0,time(h,m),float(scale))
    fee1=charges.leg('PE','BUY',qty,src['entry_model_fill'])['total'];fee=scale*charges.leg('PE','BUY',qty,fill,on=date.fromisoformat(src['entry_day']))['total']
    adj=(src['entry_model_fill']-fill)*qty+fee1-fee
    entry_pnl=float(mark['pnl'][src['entry_day']])+adj
    for mode in ('raw','volume'):
        name=f'g1f_current_engine_raw_{scale}x_daily_returns.csv' if mode=='raw' else f'g1f_corrected_volume_{scale}x_daily_returns.csv'
        d=pd.read_csv(HERE/name);old=new=500000.;result=[]
        for v in d.itertuples(index=False):
            nxt=old*(1+v.daily_return);increment=nxt-old;old=nxt
            if mode=='raw' and v.date==src['exit_day']:increment+=r.new_net-r.old_net
            if mode=='volume' and v.date==src['entry_day']:increment+=entry_pnl
            if mode=='volume' and v.date==src['exit_day']:increment+=r.new_net-entry_pnl
            before=new;new+=increment;result.append((v.date,new/before-1))
        pd.DataFrame(result,columns=['date','daily_return']).to_csv(HERE/f'g1f_source_revision_{mode}_{scale}x_daily_returns.csv',index=False)
        print(mode,scale,'net',round(new-500000,2))
    a=pd.read_csv(HERE/f'g1f_source_revision_raw_{scale}x_daily_returns.csv');b=pd.read_csv(HERE/f'g1f_source_revision_volume_{scale}x_daily_returns.csv')
    if not np.allclose(a.daily_return,b.daily_return,atol=1e-12):raise ValueError('raw/filter series unexpectedly differ')
