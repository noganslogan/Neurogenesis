"""Combine the historical assay points used by the frozen model."""
import csv
from pathlib import Path

here=Path(__file__).resolve().parent
evidence=here.parents[3]/'evidence'
with (evidence/'phase07/measurements.tsv').open() as f:
    j=list(csv.DictReader(f,delimiter='\t'))[:6]
with (evidence/'phase09/parameters.tsv').open() as f:
    p={r['name']:float(r['value']) for r in csv.DictReader(f,delimiter='\t')}
assert (p['kn'],p['kx'],p['ecs'],p['str_slope'])==(.0395,.06,.21,16)
with (here/'measurements.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['id','locator','group','measure','value','unit','uncertainty'])
    for r in j:
        w.writerow(['J98',r['id'],r['group'],r['quantity'],r['value'],r['unit'],r['error']+' '+r['error_type']])
    w.writerow(['Q1','abstract','cortex','NE Km',1000*p['kn'],'nM','±7.5 type unknown'])
    w.writerow(['Q2','abstract','mPFC','DA apparent Km',1000*p['kx'],'nM','approximate'])
    w.writerow(['Q2','abstract','mPFC','DA apparent Vmax',6.5,'pmol/min/mg','approximate'])
    w.writerow(['Q4','abstract point 2','normoxic','ECS',p['ecs'],'fraction','0.18–0.24 range'])
