"""Review experiment E6: re-test NG-006 independently and extend to all genotypes.
H_amp: a single release-amplitude scale s (fire_pulse -> s*fire_pulse, 300 ms as printed)
fitted on WT panel B predicts all genotypes in B and C, including Best's stated C ordering."""
import numpy as np
from scipy.optimize import brentq
exec(open('/home/claude/review_exps/e4_fig7.py').read().split("rows=[]")[0])
s=brentq(lambda s: peak("WT",900*s,300)-paper[("B","WT")],0.2,1.0)
print("fitted amplitude scale on WT-B: s=%.6f"%s)
for panel,fire in (("B",900),("C",90)):
    pk={g:peak(g,fire*s,300) for g in G}
    err={g:100*(pk[g]/paper[(panel,g)]-1) for g in G}
    order = "TG<WT<HET" if pk["TG"]<pk["WT"]<pk["HET"] else ("TG>WT>HET" if pk["TG"]>pk["WT"]>pk["HET"] else "nonmonotone")
    print(panel,"peaks",{g:round(v,4) for g,v in pk.items()},"err%",{g:round(v,1) for g,v in err.items()},order)
# also excess-over-baseline convention
for panel,fire in (("B",900),("C",90)):
    ex={g:peak(g,fire*s,300)-eq[g][EDA] for g in G}
    print(panel,"excess",{g:round(v,4) for g,v in ex.items()})
