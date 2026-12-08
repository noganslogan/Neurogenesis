"""Independent recovery and cycle checks and sensitivity of the target controller."""
from scipy.integrate import solve_ivp
from .screen import *
from .verify import replay
from . import engine

def main():
    rows=[]
    for a in [Arm(.9,.75),Arm(1.5),Arm(.9),Arm(.25,initial="rescue",variant="target")]:
        row=replay((a,900,1000))
        rows.append(dict(test="independent full train",arm=a.key,error=row["max_release_error"],
             tolerance=1e-5,unit="uM-equiv",passed=row["passed"]))
    for a in [Arm(.9),Arm(.5),Arm(.25),Arm(.25,initial="rescue",variant="target")]:
        y,p,own,u,tar,_=setup(a)
        end=train(y,p,1000,1,u=u,target=tar)[0][-1]
        x=rest(end,p,21600,u,tar)(TIMES)
        other=rest(end,p,21600,u,tar,method="Radau")(TIMES)
        err=np.abs(x-other).max()
        rows.append(dict(test="Radau vs LSODA full recovery",arm=a.key,error=err,tolerance=1e-5,unit="uM",passed=err<1e-5))
    a=Arm(.1);y,p,_,_,_,_=setup(a)
    log=pd.read_csv(OUT/"cycle_analysis.csv")
    for i in range(1,4):
        cur=train(y,p,100,1,dt=DT/2);y=cur[0][-1]
        expected=log.query("arm==@a.key and rest_min==15 and cycle==@i").late_release.iloc[0]
        err=abs(cur[2][-1]-expected)
        rows.append(dict(test=f"half step and Radau cycle {i}",arm=a.key,error=err,tolerance=1e-5,unit="uM-equiv",passed=err<1e-5))
        y=rest(y,p,900,method="Radau")(900)
    csvout("independent_checks.csv",rows)
    assert all(r["passed"] for r in rows)
    gains=[]
    for gain in [0.,360.,3600.,36000.]:
        engine.TARGET_GAIN=gain
        compiled.cache_clear()
        for t in [.25,.5]:
            a=Arm(t,initial="rescue",variant="target")
            y,p,own,u,tar,_=setup(a)
            st,b,g,*_=train(y,p,1000,1,u=u,target=tar)
            gains.append(dict(th=t,gain_h=gain,L_min=st[:,3].min(),L_max=st[:,3].max(),
                              first=g[0],late=g[-1],input=b[-1,-1],
                              vda_after_15min=rest(st[-1],p,900,u,tar)(900)[5]))
    csvout("controller_sensitivity.csv",gains)
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=="__main__":main()
