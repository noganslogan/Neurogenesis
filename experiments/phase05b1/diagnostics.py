"""Diagnostic controls for elapsed time, recovery sampling, feedback and AADC ambiguity."""
from .screen import *

def first_state(a):
    y,p,_,u,target,_=setup(a)
    prior=np.abs(y-WT)/np.maximum(abs(WT),1e-9)>.01
    if np.any(prior): return 0.,",".join(np.array(STATES)[prior])
    if a.initial!="acute" or a.th==1:return np.nan,""
    # Track the earliest threshold event in a continuous matched pulse, then gap.
    z=y.copy(); w=WT.copy(); offset=0.
    for i in range(1000):
        for drive,dur in [(900,.3),(1,a.interval-.3)]:
            m=rest(z,p._replace(fire=drive),dur,method="DOP853")
            ref=rest(w,BASE._replace(fire=drive),dur,method="DOP853")
            times=np.r_[0,np.geomspace(.000001,dur,31)]
            relative=lambda t:np.abs(m(t)-ref(t))/np.maximum(np.abs(ref(t)),1e-9)
            vals=relative(times)
            roots=[]
            for k in range(9):
                ix=np.flatnonzero(vals[k]>=.01)
                if len(ix):
                    j=ix[0]
                    roots.append((brentq(lambda t:relative(t)[k]-.01,times[j-1],times[j]) if j else 0,k))
            if roots:
                first=min(roots)[0]
                return offset+first,",".join(STATES[k] for t,k in roots if abs(t-first)<1e-7)
            z=m(dur);w=ref(dur);offset+=dur
    return np.nan,""


def main():
    rows=[]; cycle=[]
    for t in CAP:
        for iv in [.5,1,3]:
            a=Arm(t,initial="acute",interval=iv)
            sec,what=first_state(a)
            rows.append(dict(arm=a.key,state_threshold_time_s=sec,first_state=what))
        for ic in ["acute","equilibrated"]:
            a=Arm(t,initial=ic); y,p,_,_,_,_=setup(a)
            for minutes in [1,15,60]:
                # First two train slots replaced by tonic rest, retain elapsed time.
                elapsed=2*(99+.3+60*minutes)
                x=rest(y,p,elapsed)(elapsed)
                tr=train(x,p,100,1)
                cycle.append(dict(arm=a.key,rest_min=minutes,elapsed_s=elapsed,sham_third_late=tr[2][-1]))
    csvout("acute_first_divergence.csv",rows)
    csvout("cycle_time_controls.csv",cycle)
    rows=[]
    for t in [.25,.5,1]:
        p=params(Arm(t));y=steady(p)
        for target in [False,True]:
            if target:
                y[3]=TARGET
                y=rest(y,p,144*3600,target=True,method="Radau")(144*3600)
            tr=train(y,p,1000,1,target=target)
            for idx in [0,99,999]:
                rows.append(dict(th=t,continued_target=target,pulse=idx+1,
                    initial_L=y[3],initial_V=y[5],initial_E=y[6],L=tr[0][idx,3],V=tr[0][idx,5],
                    release=tr[2][idx],TH=tr[1][idx,1],AADC=tr[1][idx,2],DAT=tr[1][idx,3],
                    precursor_input=tr[1][idx,-1]))
    csvout("settled_rescue_controls.csv",rows)
    rows=[]
    for t in [1,.5]:
        for d in [.5,1]:
            p=params(Arm(t,d)); y=WT.copy()
            for v in ["native","AADC_half","AADC_double_Km"]:
                q=params(Arm(t,d,variant=v))
                tr=train(y,q,100,1)
                rows.append(dict(th=t,dat=d,variant=v,start="WT acute",AADC_onset=fluxes(y,q)["AADC"],
                     L_100=tr[0][-1,3],AADC_100=fluxes(tr[0][-1],q)["AADC"],gross_100=tr[2][-1]))
    csvout("acute_aadc_controls.csv",rows)
    rows=[]
    for t in [.25,.5,1]:
        p=params(Arm(t));y=steady(p)
        for iv in [.5,1,3]:
            tr=train(y,p,1000,iv)
            for n in [int(498/iv)+1,1000]:
                rows.append(dict(th=t,interval_s=iv,n=n,elapsed_s=(n-1)*iv+.3,
                    late_release=tr[2][n-1],**dict(zip(BUDGET,tr[1][n-1]))))
    csvout("schedule_controls.csv",rows)

if __name__=="__main__": main()
