"""Independent adaptive integration of the Python RHS, compared with code-generated RK4."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from scipy.integrate import solve_ivp
from .screen import *

def replay(job):
    a,drive,n=job
    y,p,own,u,target,_=setup(a)
    tr=train(y,p,n,a.interval,u=u,target=target,drive=drive)
    fine=train(y,p,n,a.interval,dt=DT/2,u=u,target=target,drive=drive)
    budget=0.; worst=0.; state_err=0.; minstate=min(y)
    for i in range(n):
        for on,duration in ([(False,a.interval-.3)] if i else [])+[(True,.3)]:
            q=p._replace(fire=drive) if on else p
            def rhs(t,z):
                x=z[:9]
                dy=derivative(t,x,q)
                if target: dy[3]+=max(0.,-dy[3]+TARGET_GAIN*(TARGET-x[3]))
                else: dy[3]+=u
                return [*(v/3600 for v in dy),q.fire*x[5]/3600]
            sol=solve_ivp(rhs,(0,duration),np.r_[y,0.],method="DOP853",rtol=2e-10,atol=2e-13)
            if not sol.success: raise RuntimeError(sol.message)
            minstate=min(minstate,sol.y[:9].min())
            y=sol.y[:9,-1]
            if on:
                worst=max(worst,abs(tr[2][i]-sol.y[9,-1]))
                state_err=max(state_err,max(abs(y-tr[0][i])))
    delta=max(abs(tr[2]-fine[2]))
    row=dict(arm=a.key,drive_h=drive,n=n,method="reference DOP853 and half-step RK4",
             max_release_error=worst,max_state_error=state_err,half_step_release_error=delta,
             max_balance_error=max(tr[4]),min_state=minstate,passed=bool(worst<1e-5 and delta<1e-5 and minstate>=0 and max(tr[4])<1e-5))
    print(row,flush=True)
    return row


def main():
    compiled()
    jobs=[(Arm(),900,1000),(Arm(.25,.25),900,1000),(Arm(.25,1.5),900,1000),
          (Arm(.25,initial="rescue",variant="target"),900,1000),
          (Arm(.5,initial="acute",interval=3),900,1000),(Arm(.5,interval=.5),450,1000),
          (Arm(variant="AADC_half"),900,100),(Arm(variant="AADC_double_Km"),900,100)]
    with ProcessPoolExecutor(max_workers=5,mp_context=get_context("fork")) as pool:
        rows=list(pool.map(replay,jobs))
    csvout("verification.csv",rows)
    assert all(r["passed"] for r in rows)
if __name__=="__main__": main()
