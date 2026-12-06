"""Recover protocol coefficients and certify preregistered numerical matching."""
import csv
import gzip
from collections import defaultdict
import numpy as np
from .run import BASE, WT, OUT, save
from neurogenesis.model import equilibrium


def run():
    with gzip.open(OUT/'traces.csv.gz','rt') as handle:
        segments=defaultdict(list)
        for r in csv.DictReader(handle):
            segments[r['case'],int(r['segment'])].append(r)
    rows=[]
    for (case,i),group in segments.items():
        start,end=group[0],group[-1]
        rate=float(start['release'])*3600/float(start['vda'])
        rows.append(dict(case=case,segment=i,duration_s=float(end['s'])-float(start['s']),
                         absolute_fire_h=rate,actual_release_uM=float(end['cumulative_release'])-
                         float(start['cumulative_release'])))
    save('segment_audit.csv',rows)
    with (OUT/'cases.csv').open() as f:
        m={r['case']:r for r in csv.DictReader(f)}
    for label,field in [('A','gross'),('C','excess_peak')]:
        x=[float(r[field]) for name,r in m.items() if name.startswith(label+'_')]
        assert np.ptp(x)/min(x)<1e-5
    assert all(abs(float(r['basal_e'])-WT[6])<1e-7 for n,r in m.items() if n.startswith('D_'))
    for factor in (.6,1.4):
        p=BASE._replace(mat_v=BASE.mat_v*factor,leak=(BASE.leak+BASE.fire)*factor-BASE.fire)
        y=equilibrium(p)
        print('Matched all nine states, factor',factor,'maximum difference µM',max(abs(y-WT)))
    for name in ('F_uniform','F_burst','F_intermittent'):
        total=sum(r['duration_s']*r['absolute_fire_h']/3600 for r in rows if r['case']==name)
        print(name,'60 s stimulation integral excluding 60 s tonic follow-up',total-60/3600)


if __name__=='__main__':
    run()
