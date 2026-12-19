"""Post-freeze descriptive checks only, against read-only Phase 0.9 archives."""
import csv
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE.parents[3]
prior=ROOT/'evidence/phase09'
cfg=json.loads((prior/'regions.json').read_text())
with (prior/'parameters.tsv').open() as f:
    p={r['name']:float(r['value']) for r in csv.DictReader(f,delimiter='\t')}
with (HERE/'measurements.csv').open() as f:
    values={(r['id'],r['group'],r['observable']):float(r['mean']) for r in csv.DictReader(f)}
wt=json.loads((ROOT/'results/phase-0.9/atlas/striatum_single.json').read_text())['wt']
s,c=cfg['striatum'],cfg['pfc']
# Phase 0.9 uses a shared probe substrate and common baseline DAT Km.
ratio=s['uptake']*s['dat_share']/(c['uptake']*c['dat_share'])
vr=values['ZHU16','striatum','DAT Vmax']/values['ZHU16','PFC','DAT Vmax']
sl=vr*values['ZHU16','PFC','DAT Km']/values['ZHU16','striatum','DAT Km']
k=p['d_dat_k']
print('F344 assay conditional striatal-to-PFC DAT Vmax and low-substrate slope ratios',vr,sl)
print('CA-R0 DAT striatal-to-PFC Vmax and low-substrate slope ratios',ratio,ratio)
print('Nominal CA-R0 DAT Km / assay fit for PFC and striatum',
      *[1000*k/values['ZHU16',reg,'DAT Km'] for reg in ['PFC','striatum']])
print('DAT Vmax per litre ECS in µM/s (striatum)',p['str_slope']*k)
cargo=values['OMI13','control','DA cargo']/6.02214076e23
d_store=wt['vd']*s['da_fraction']*1e-6 # mol DA per litre tissue
print('Striatal model DA store (mol/L tissue)',d_store)
print('Conditional vesicles per µm³ tissue assuming uniform measured cargo',d_store/cargo/1e15)
print('WT striatal store recovery time in s, None means censored',wt['recovery_d_s'])
print('WT striatal final store / rest',wt['end_d']/wt['vd'])
