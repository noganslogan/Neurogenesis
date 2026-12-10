"""Review experiment E4: Figure 7 dose-scaling discrimination.
H_dose: the B/C discrepancy is a single released-dose factor (pulse width x fire).
Prediction: one width fits all four genotypes in a panel, and the same scale fits B and C.
Also checks the qualitative ordering Best states for panel C (TG < WT < HET)."""
import numpy as np, csv
from scipy.integrate import solve_ivp
from neurogenesis.model import BASE, equilibrium, derivative, EDA
paper={("B","TG"):3.1528,("B","WT"):2.7361,("B","HET"):2.1389,("B","KO"):0.5,
       ("C","TG"):0.12049,("C","WT"):0.13852,("C","HET"):0.15082,("C","KO"):0.04754}
G={"TG":1.5,"WT":1.0,"HET":0.5,"KO":0.0}
eq={g:equilibrium(BASE._replace(dat_v=BASE.dat_v*f)) for g,f in G.items()}
def peak(g,fire,ms):
    p=BASE._replace(dat_v=BASE.dat_v*G[g]); d=ms/1000/3600
    s1=solve_ivp(derivative,(0,d),eq[g],args=(p._replace(fire=fire),),method="Radau",rtol=1e-10,atol=1e-13,dense_output=True)
    s2=solve_ivp(derivative,(0,2/3600),s1.y[:,-1],args=(p,),method="Radau",rtol=1e-10,atol=1e-13,dense_output=True)
    t1=np.linspace(0,d,400); t2=np.linspace(0,2/3600,4000)
    return max(s1.sol(t1)[EDA].max(), s2.sol(t2)[EDA].max())
rows=[]
widths=[25,50,75,100,125,150,175,200,250,300]
for panel,fire in (("B",900),("C",90)):
    for ms in widths:
        pk={g:peak(g,fire,ms) for g in G}
        err={g:100*(pk[g]/paper[(panel,g)]-1) for g in G}
        order = "TG<WT<HET" if pk["TG"]<pk["WT"]<pk["HET"] else ("TG>WT>HET" if pk["TG"]>pk["WT"]>pk["HET"] else "nonmonotone")
        rows.append((panel,fire,ms,*[round(pk[g],4) for g in G],*[round(err[g],1) for g in G],order,round(np.sqrt(np.mean([e*e for e in err.values()])),1)))
        print(panel,fire,"%3d ms"%ms,"peaks",[round(pk[g],4) for g in G],"err%",[round(err[g],1) for g in G],order,"rms %.1f"%rows[-1][-1])
with open("/home/claude/runlogs/e4_fig7.csv","w",newline="") as fh:
    w=csv.writer(fh); w.writerow(["panel","fire_per_h","width_ms"]+["peak_"+g for g in G]+["err_pct_"+g for g in G]+["order","rms_err_pct"]); w.writerows(rows)
