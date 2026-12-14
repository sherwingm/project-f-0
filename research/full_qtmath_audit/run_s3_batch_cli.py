"""Run upstream qtmath-check on existing S3 recorded daily series."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
import pandas as pd
HERE=Path(__file__).resolve().parent;CLI=HERE.parents[2]/'qtmath-validation-env/Scripts/qtmath-check.exe'
d=pd.read_csv(HERE/'s3_intraday_batch_summary.csv');d=d[d.status.eq('computed; observed spot sessions only')]
jobs=[(getattr(r,f'file_{cost}x'),n) for r in d.itertuples(index=False) for cost in (1,2) for n in (1,10,50)]
def run(job):
    fn,n=job;source=HERE/fn;dest=HERE/(fn.removesuffix('_daily_returns.csv')+f'_trials_{n}.txt')
    p=subprocess.run([str(CLI),str(source),'--column','daily_return','--trials',str(n)],capture_output=True)
    if p.returncode:raise RuntimeError(f'{job}: {p.stderr.decode(errors="replace")}')
    dest.write_bytes(p.stdout);return str(dest.name)
with ThreadPoolExecutor(max_workers=4) as pool:
    for i,name in enumerate(pool.map(run,jobs),1):
        if i%12==0:print('CLI reports',i,'/',len(jobs),flush=True)
