"""Check unambiguous saved same-day S3 primary cells; missing inputs stay explicit."""
import os,re,sys,json
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import check_strategy
from s3_primary_loader import load
names=['S3_D3_1lot','S3_D3_5lot','S3_E1','S3_P1','S3_P2','S3_P2s','S3_P3','S3_P6','S3_P7','S3_Q1','S3_R1a_1lot','S3_R1a_5lots','S3_R1b','S3_R1c','S3_R1d_1lot','S3_R1d_5lots','S3_R2_B1','S3_R2_E1','S3_R2_G1','S3_R2_Q1']
out=[]
for name in names:
    rec={'name':name,'status':'','notes':''};out.append(rec)
    report=(ROOT/f'data/results/{name}_report.md').read_text(encoding='utf8');title=report.splitlines()[0]
    primary=re.search(r'^## Primary cell \((.+)\)',report,re.M);window=re.search(r'test window (\d{4}-\d\d-\d\d)\s*→\s*(\d{4}-\d\d-\d\d)',title)
    if not primary or not window:rec['status']='unverified primary or window';continue
    cell=primary.group(1);lo,hi=window.groups();instr='SENSEX' if 'SENSEX' in title.upper() else 'NIFTY50'
    data=load(name,cell)
    if not {'cell','cost_mult','traded','day','exit_day','net_rs'}.issubset(data.columns):rec['status']='missing required columns';continue
    good=data[data.traded.eq(True)]
    if good.empty:rec['status']='no saved trades';continue
    if not good.exit_day.eq(good.day).all():rec['status']='overnight trades; daily marks needed';continue
    try:spot=L.spot_1m(lo,hi,instr)
    except Exception as e:rec['status']='calendar error: '+type(e).__name__;continue
    if spot.empty:rec['status']='no underlying session data';continue
    sessions=sorted(spot.timestamp.dt.strftime('%Y-%m-%d').unique());result=[]
    for cost in (1,2):
        x=data[data.cost_mult.eq(cost)];tr=x[x.traded.eq(True)]
        if x.empty or tr.day.duplicated().any() or tr.net_rs.isna().any():rec['status']='missing/duplicate cost records';break
        if not set(tr.day).issubset(sessions):rec['status']='trade dates missing from session calendar';break
        cash=500000.;pnl=tr.set_index('day').net_rs.to_dict();daily=[]
        for day in sessions:
            prev=cash;cash+=pnl.get(day,0)
            if cash<=0:rec['status']='account equity exhausted; no valid return series';break
            daily.append((day,cash/prev-1))
        if rec['status']:break
        df=pd.DataFrame(daily,columns=['date','daily_return']);filename=f'{name.lower()}_recorded_{cost}x_daily_returns.csv';df.to_csv(HERE/filename,index=False)
        a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
        result.append({'scale':cost,'file':filename,'trades':len(tr),'net_rs':float(tr.net_rs.sum()),'sessions':len(df),'annual_return':a['ann_return'],
                       'sharpe':a['sharpe'],'psr':a['psr'],'dsr10':b['dsr'],'dsr50':c['dsr'],'max_drawdown':a['max_drawdown'],
                       'half_kelly':a['kelly_half'],'missing_price_rows':int(x['skip'].fillna('').str.contains('no price|no expiry',case=False).sum())})
    if len(result)!=2:continue
    rec.update(status='computed; observed spot sessions only',instrument=instr,cell=cell,start=lo,end=hi,
               notes='calendar gaps and skipped missing prices are not proven flat; simulated fills; liquidity not assessed',
               **{f'{k}_{j["scale"]}x':v for j in result for k,v in j.items() if k!='scale'})
    print(name,'1x trades',result[0]['trades'],'net',round(result[0]['net_rs'],2),'2x net',round(result[1]['net_rs'],2),flush=True)
pd.DataFrame(out).to_csv(HERE/'s3_intraday_batch_summary.csv',index=False)
print(pd.DataFrame(out).groupby('status').size().to_string(),flush=True)
