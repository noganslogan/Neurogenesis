"""Review experiment E2: diagnostic power of the four p.11 vda targets.
For each perturbation, recompute the four equilibria and ask whether every
value still rounds to the printed value (i.e. lies inside the printed
rounding interval). Many 'passing' perturbations => weak replication test."""
import csv, numpy as np
from neurogenesis.model import BASE, Feedback, equilibrium, VDA, EDA, TYR
TARGET={1.5:(98.9,0.05),1.0:(81.0,0.5),0.5:(59.0,0.5),0.0:(11.4,0.05)}
def four(p=BASE,fb=Feedback()):
    out={}
    for f in TARGET:
        try: out[f]=equilibrium(p._replace(dat_v=p.dat_v*f),fb)[VDA]
        except Exception as e: out[f]=float('nan')
    return out
def passes(o): return all(abs(o[f]-TARGET[f][0])<=TARGET[f][1]+1e-12 for f in TARGET)
def maxdev(o): return max(abs(o[f]/TARGET[f][0]-1)*100 for f in TARGET)
rows=[]
base=four(); rows.append(("baseline","-",*[base[f] for f in TARGET],maxdev(base),passes(base)))
skip={"auto_ref"}  # rescaling invariance handled separately
for name in BASE._fields:
    for m in (0.5,0.9,1.1,2.0):
        p=BASE._replace(**{name:getattr(BASE,name)*m})
        o=four(p); rows.append((name,m,*[o[f] for f in TARGET],maxdev(o),passes(o)))
variants={
 "no autoreceptor feedback":(BASE,Feedback(autoreceptors=False)),
 "substrate factor fixed =1 (Best prose)":(BASE,Feedback(fixed_substrate_factor=1.0)),
 "substrate factor fixed at WT value (no inhibition dynamics)":(BASE,Feedback(fixed_substrate_factor=0.31361271323331436)),
 "no TH product inhibition (Ki,C x1e6)":(BASE,Feedback(th_ki_c=110e6)),
 "NADPH/NADP = 100/10":(BASE._replace(nadph=100,nadp=10),Feedback()),
 "NADPH/NADP = 1000/1":(BASE._replace(nadph=1000,nadp=1),Feedback()),
 "NADPH/NADP = 50/50":(BASE._replace(nadph=50,nadp=50),Feedback()),
}
for k,(p,fb) in variants.items():
    o=four(p,fb); rows.append((k,"variant",*[o[f] for f in TARGET],maxdev(o),passes(o)))
with open("/home/claude/runlogs/e2_diagnostic.csv","w",newline="") as fh:
    w=csv.writer(fh); w.writerow(["perturbation","factor","vda_1.5","vda_1.0","vda_0.5","vda_0.0","max_abs_rel_dev_pct","all_round_to_printed"]); w.writerows(rows)
single=[r for r in rows if r[1] in (0.5,0.9,1.1,2.0)]
for m in (0.9,1.1,0.5,2.0):
    sub=[r for r in single if r[1]==m]
    print("x%.1f: %d/%d single-parameter perturbations still round to all four printed values"%(m,sum(r[7] for r in sub),len(sub)))
    print("   passing:", ", ".join(r[0] for r in sub if r[7]))
for r in rows:
    if r[1]=="variant": print("%-62s %s  maxdev %.3f%% pass=%s"%(r[0],[round(x,3) for x in r[2:6]],r[6],r[7]))
