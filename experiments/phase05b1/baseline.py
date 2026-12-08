"""Gate Phase 0.5B-1 against publication and archive before changing any capacity."""
import pandas as pd
from .engine import *
from neurogenesis.checks import reduced_equilibrium
from neurogenesis.model import table
from neurogenesis.protocols import decay

def main():
    rows=[]
    def check(label,value,expected,tolerance,unit):
        ok=abs(value-expected)<=tolerance
        rows.append(dict(check=label,observed=value,expected=expected,tolerance=tolerance,unit=unit,passed=ok))
    check("nine-state algebra",max(abs(WT-reduced_equilibrium())),0,2e-7,"uM")
    check("rest residual",max(abs(np.array(derivative(0,WT)))),0,1e-8,"uM/h")
    for s,v in zip(table("states.tsv"),WT):
        t=s["figure1_uM"]
        if t:
            digits=len(t.split(".")[1]) if "." in t else 0
            check("Figure 1 "+s["id"],v,float(t),.5*10**-digits,"uM")
    check("WT 300ms peak",step(WT,BASE,.3,900)[2][0],5.177505,1e-5,"uM")
    for f in [.6,1.4]:
        p=BASE._replace(mat_v=BASE.mat_v*f,leak=f*(BASE.leak+BASE.fire)-BASE.fire)
        tr=train(WT,p,1000,1)
        archived=pd.read_csv(f"results/phase-0.2C-1/pulses_control_{f}.csv")
        check(f"1000 active releases f={f}",max(abs(tr[2]-archived.gross)),0,1e-5,"uM-equiv")
    for dat,minutes in [(1,160),(0,37)]:
        p=BASE._replace(dat_v=dat*BASE.dat_v)
        check(f"Figure 5 DAT {dat}",decay(equilibrium(p),p)[1][0]*60,minutes,1,"min")
    traces=pd.read_csv("results/phase-0.1/reproduction/traces.csv")
    readings=pd.read_csv("evidence/figure_readings.csv")
    for mode in ["on","off"]:
        fb=Feedback(autoreceptors=(mode=="on"))
        arc=traces[(traces.figure=="Fig 9 TH")&(traces.series==mode)]
        assert len(arc)==31
        vals=[]
        for x in arc.x:
            p=BASE._replace(th_v=BASE.th_v*x/100)
            vals.append(fluxes(equilibrium(p,fb),p,fb)["TH"])
        check("Figure 9A archived "+mode,max(abs(vals-arc.y)),0,1e-5,"uM/h")
        pts=readings[readings.iloc[:,0]=="9_TH_"+mode]
        raster_err=np.interp(pts.x_axis_value,arc.x,vals)-pts.read_value
        print("Figure 9A raster RMSE",mode,np.sqrt(np.mean(raster_err**2)), "uM/h",flush=True)
        print("Figure 9A",mode,"recomputed",min(vals),max(vals),flush=True)
    pd.DataFrame(rows).to_csv(OUT/"baseline.csv",index=False)
    print(pd.DataFrame(rows).to_string(index=False),flush=True)
    assert all(r["passed"] for r in rows)

if __name__=="__main__":
    main()
