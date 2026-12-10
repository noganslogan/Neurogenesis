"""Review experiment E1: score the reconstruction against every numerical
steady-state / kinetic statement printed in Best et al. 2009 (not just p.11)."""
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from neurogenesis.model import BASE, equilibrium, fluxes, derivative, EDA, VDA, CDA, TYR
names=["bh2","bh4","tyr","ldopa","cda","vda","eda","hva","pool"]
wt=equilibrium(); j=fluxes(wt)
print("WT state:", {n:round(float(v),5) for n,v in zip(names,wt)})
print("WT fluxes:", {k:round(float(v),4) for k,v in j.items()})
print("sub factor at WT:", BASE.sub_gain/(1+wt[TYR]/BASE.th_ki_t))
auto=BASE.auto_amp/(1+BASE.auto_weight*(wt[EDA]/BASE.auto_ref)**BASE.auto_power)+BASE.auto_floor
print("auto factor at WT:", auto)
tin=j["TYRin"]; print("tyr partition: TH %.3f, pool-net %.3f, loss %.3f"%(j["TH"]/tin, j["exchange"]/tin, j["tyr_loss"]/tin))
res={}
for f in (1.5,1.0,0.5,0.0):
    y=equilibrium(BASE._replace(dat_v=BASE.dat_v*f)); res[f]=y
print("DAT+/- eda ratio %.4f (Best ~1.5), vda decline %.2f%% (Best 27%%)"%(res[.5][EDA]/wt[EDA],100*(1-res[.5][VDA]/wt[VDA])))
print("DAT-/- eda ratio %.4f (Best 'factor of 10')"%(res[0][EDA]/wt[EDA]))
# analytic: eda forced by printed vda=11.4 and printed removal/catab, independent of rest of model
g=lambda e: 400*e+30*e/(3+e)-11.4*1.0
e_ko=brentq(g,1e-6,1); print("analytic eda_KO from printed vda 11.4: %.5f; ratio vs 0.002024 = %.2f, vs 0.002 = %.2f"%(e_ko,e_ko/0.002024,e_ko/0.002))
# half-lives after alpha-MT (TH velocity -> 0) : Best 2h40m WT, 37 min KO
def amt_half(p,y0):
    def rhs(t,y):
        d=np.array(derivative(t,y,p)); jj=fluxes(y,p)
        th=jj["TH"]; # remove TH flux
        d[0]-=th; d[1]+=th; d[2]+=th; d[3]-=th
        return d
    s=solve_ivp(rhs,(0,20),y0,method="BDF",rtol=1e-9,atol=1e-12,dense_output=True)
    t=np.linspace(0,20,200001); e=s.sol(t)[EDA]; return t[np.argmax(e<=y0[EDA]/2)]
for lab,f in (("WT",1.0),("KO",0.0)):
    p=BASE._replace(dat_v=BASE.dat_v*f)
    print("alpha-MT eda half-life %s: %.3f h = %.1f min"%(lab,amt_half(p,res[f]),60*amt_half(p,res[f])))
# bolus: eda x10 at t=0; Best .067 s WT, ~6 s KO
def bolus(p,y0):
    y=y0.copy(); y[EDA]*=10; base=y0[EDA]
    s=solve_ivp(lambda t,z: derivative(t,z,p),(0,0.01),y,method="BDF",rtol=1e-10,atol=1e-14,dense_output=True)
    t=np.linspace(0,0.01,1000001); e=s.sol(t)[EDA]; ex=e-base
    return 3600*t[np.argmax(ex<=ex[0]/2)], 3600*t[np.argmax(e<=5*base)]
for lab,f in (("WT",1.0),("KO",0.0)):
    p=BASE._replace(dat_v=BASE.dat_v*f); a,b=bolus(p,res[f])
    print("bolus %s: excess half-life %.4f s ; time to 50%% of total (5x) %.4f s"%(lab,a,b))
