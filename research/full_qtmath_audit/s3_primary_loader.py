"""Select existing documented primary-cell rows, including legacy P1/P2 schema."""
from pathlib import Path
import pandas as pd
ROOT=Path(r'C:\Users\sherw\project-f-0')
def load(name,cell):
 d=pd.read_csv(ROOT/f'data/results/{name}_trades.csv',low_memory=False)
 if name=='S3_P1':
  d=d[d.structure.eq('fly')&d.entry.eq('11:15')&d.stop.eq(.30)].copy()
  d['cell']=cell;d['expiry']=d.day;d['traded']=d['skip'].isna()&~d.event&d.in_vix.fillna(False)
 elif name=='S3_P2':
  d=d[d.entry.eq('14:45')&d['exit'].eq('15:25')&d.target.isna()].copy()
  d['cell']=cell;d['expiry']=d.day;d['traded']=d['skip'].isna()
 else:d=d[d.cell.eq(cell)].copy()
 return d
