"""Run unmodified qtmath-check CLI for each extension series and sensitivity."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
HERE=Path(__file__).resolve().parent
CLI=HERE.parents[2]/'qtmath-validation-env/Scripts/qtmath-check.exe'
prefixes=['arm_a_volume_screen','arm_b_volume_screen','index_b1_recorded','index_b2_recorded','index_b2_targeted_repair','index_g1_recorded','index_g1_targeted_repair','index_b1_volume_screen','index_b2_volume_screen','index_g1_volume_screen','index_p4_volume_screen','g1f_source_revision_raw','g1f_source_revision_volume']
jobs=[(p,c,n) for p in prefixes for c in (1,2) for n in (1,10,50)]
def run(job):
    p,c,n=job;source=HERE/f'{p}_{c}x_daily_returns.csv';dest=HERE/f'{p}_{c}x_trials_{n}.txt'
    if dest.exists() and dest.stat().st_mtime_ns >= source.stat().st_mtime_ns:return str(dest.name)+' (existing)'
    proc=subprocess.run([str(CLI),str(source),'--column','daily_return','--trials',str(n)],capture_output=True)
    if proc.returncode:raise RuntimeError(f'{job} returned {proc.returncode}: {proc.stderr.decode(errors="replace")}')
    dest.write_bytes(proc.stdout);return str(dest.name)
with ThreadPoolExecutor(max_workers=4) as pool:
    for name in pool.map(run,jobs):print(name,flush=True)
