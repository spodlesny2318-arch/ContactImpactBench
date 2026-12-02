import csv,json
from pathlib import Path
from .solver import FIELDS

def write_trace(path,rows):
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
def read_trace(path):
    with open(path,newline='',encoding='utf-8-sig') as f:
        r=csv.DictReader(f)
        if not set(FIELDS)<=set(r.fieldnames or []):raise ValueError('missing columns')
        return [{k:(x[k] if k in ('mode','event') else float(x[k])) for k in FIELDS} for x in r]
def dump(path,x):Path(path).write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf-8')
