"""qtmath CLI entry point on previously saved intraday index-proxy research cells.

Reads only discovery rows (D); no new rule or parameter is constructed. CLI is
invoked in-process through qtmath.check.main; logs identify that execution method.
"""
import os,sys,re,hashlib,contextlib,io
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=Path(r'C:\Users\sherw\project-f-0')
os.environ['INDEX_STORE']=r'C:\Users\sherw\fo-index-data\data\index';sys.path.insert(0,str(ROOT))
from index_data import load as L
L.FEATHER_CACHE=Path(os.environ['TEMP'])/'qtmath_index_session_cache'
sys.path.insert(0,r'C:\Users\sherw\Documents\Codex\2026-12-07\i-want-the-chat-related-to\qtmath-upstream')
from qtmath.check import main,check_strategy
lo,hi='2021-10-20','2023-12-31';cal={}
for instr in ('NIFTY50','NIFTYBANK','SENSEX'):
    spot=L.spot_1m(lo,hi,instr);spot['day']=spot.timestamp.dt.strftime('%Y-%m-%d');n=spot.groupby('day').size()
    cal[instr]=sorted(n[n>=300].index);print(instr,'discovery sessions',len(cal[instr]),flush=True)
target=HERE/'index_research_intraday';target.mkdir(exist_ok=True);out=[]
for study in ('R01','R02','R03','R04','R05','R13'):
    data=pd.read_csv(ROOT/f'index_research/results/{study}_trades.csv',low_memory=False)
    data=data[data.period.eq('D')].copy()
    if study=='R02':data=data[data.cell.str.startswith('intraday_')]
    if study=='R13':data['index']=data.cell.str.split('|',n=1,regex=False).str[0]
    for (idx,cell),tr in data.groupby(['index','cell'],sort=True):
        rec={'study':study,'instrument':idx,'existing_cell':cell,'period':'discovery only','status':'','notes':'index is a futures price proxy; spot sessions >=300 bars; missing sessions and quote depth not resolved'}
        out.append(rec)
        if idx not in cal or not set(tr.day).issubset(cal[idx]):rec['status']='trade day outside observed calendar';continue
        slug=re.sub(r'[^A-Za-z0-9]+','_',str(cell)).strip('_')[:55];key=f'{study}_{idx}_{slug}_{hashlib.sha1(cell.encode()).hexdigest()[:8]}'
        for scale in (1,2):
            col='net_rs' if scale==1 else 'net_rs_2x'
            if col not in tr or tr[col].isna().any():rec['status']='missing rupee cost data';break
            byday=tr.groupby('day')[col].sum().to_dict();equity=500000.;values=[]
            for day in cal[idx]:
                prev=equity;equity+=byday.get(day,0.)
                if equity<=0:rec['status']='equity exhausted';break
                values.append((day,equity/prev-1))
            if rec['status']:break
            df=pd.DataFrame(values,columns=['date','daily_return']);path=target/f'{key}_{scale}x_daily_returns.csv';df.to_csv(path,index=False)
            for trials in (1,10,50):
                log=target/f'{key}_{scale}x_trials_{trials}.txt';buf=io.StringIO()
                with contextlib.redirect_stdout(buf):ret=main([str(path),'--column','daily_return','--trials',str(trials)])
                if ret!=0:raise RuntimeError(str(path)+' CLI failed')
                log.write_text(buf.getvalue(),encoding='utf8')
            a=check_strategy(df.daily_return.to_numpy(),n_trials=1);b=check_strategy(df.daily_return.to_numpy(),n_trials=10);c=check_strategy(df.daily_return.to_numpy(),n_trials=50)
            for k,v in [('trades',len(tr)),('sessions',len(df)),('net_rs',sum(byday.values())),('annual_return',a['ann_return']),('sharpe',a['sharpe']),('psr',a['psr']),('dsr10',b['dsr']),('dsr50',c['dsr']),('max_drawdown',a['max_drawdown']),('half_kelly',a['kelly_half']),('daily_file',str(path.relative_to(HERE)))]:rec[f'{k}_{scale}x']=v
        if not rec['status']:rec['status']='computed; in-process qtmath CLI; discovery sample only'
    print(study,'cells processed',sum(x['study']==study for x in out),flush=True)
pd.DataFrame(out).to_csv(HERE/'index_research_intraday_summary.csv',index=False)
print('total',len(out),'status',pd.DataFrame(out).status.value_counts().to_dict(),flush=True)
