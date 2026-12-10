"""Review experiment E3: dependence on inferred initial conditions / pterin total."""
import numpy as np
from neurogenesis.model import BASE, equilibrium, seed, VDA
from neurogenesis import checks
rng=np.random.default_rng(20261210)
s=seed()
print("seed pterin total", s[0]+s[1])
for f in (1.5,1.0,0.5,0.0):
    p=BASE._replace(dat_v=BASE.dat_v*f); vals=[]
    for k in range(20):
        y=s*rng.uniform(0.2,5,9); tot=y[0]+y[1]; y[0]*=360/tot; y[1]*=360/tot
        vals.append(equilibrium(p,initial=y)[VDA])
    print("DAT %.1f: 20 random seeds on pterin=360 surface -> vda range %.9f..%.9f"%(f,min(vals),max(vals)))
for tot in (180,300,340,360,380,450,720):
    y=s.copy(); y[0]=s[0]*tot/360; y[1]=s[1]*tot/360
    o=[equilibrium(BASE._replace(dat_v=BASE.dat_v*f),initial=y)[VDA] for f in (1.5,1.0,0.5,0.0)]
    print("pterin total %4d -> vda %s"%(tot,[round(v,3) for v in o]))
for f in (1.5,1.0,0.5,0.0):
    try:
        r=checks.reduced_equilibrium(BASE._replace(dat_v=BASE.dat_v*f)); print("reduced_equilibrium DAT",f,"ok")
    except Exception as e: print("reduced_equilibrium DAT",f,"->",type(e).__name__,str(e)[:80])
