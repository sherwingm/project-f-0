"""List named research reports and families; do not open holdout files."""
from pathlib import Path
import re
import pandas as pd
ROOT=Path(r'C:\Users\sherw\project-f-0');HERE=Path(__file__).resolve().parent
rows=[]
for p in sorted((ROOT/'data/results').glob('S3*_report.md')):
    name=p.stem.removesuffix('_report')
    if 'holdout' in name.lower():
        rows.append(dict(name=name,source=str(p),status='protected holdout: not opened',instrument='unknown'));continue
    content=p.read_text(encoding='utf8');title=content.splitlines()[0] if content else ''
    instr='SENSEX' if 'SENSEX' in title.upper() else ('NIFTY' if 'NIFTY' in title.upper() else 'unverified')
    m=re.search(r'^## Primary cell \((.+)\)',content,re.M)
    status='qtmath recorded sample computed' if name in {'S3_B1','S3_B2','S3_G1','S3_P4'} else 'qtmath not yet computed'
    rows.append(dict(name=name,source=str(p),instrument=instr,primary=m.group(1) if m else '',status=status))
program=(ROOT/'index_research/PROGRAM.md').read_text(encoding='utf8')
seen=set()
for num,desc in re.findall(r'^- \*\*(R\d{2}[a-z]?) ([^*]+)\*\*',program,re.M):
    if num in seen:continue
    seen.add(num);rows.append(dict(name='index_research/'+num,source=str(ROOT/'index_research/PROGRAM.md'),instrument='see program',primary=desc,status='qtmath not yet computed; preserve splits and sealed periods'))
out=pd.DataFrame(rows);out.to_csv(HERE/'index_strategy_inventory.csv',index=False)
print('named report/family entries',len(out));print(out.status.value_counts().to_string())
