"""Staged deterministic screen. Persist rows at the end of each experimental stage."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import json
from multiprocessing import get_context
import pandas as pd
from .engine import *

MINUTES = np.array([1,5,15,30,60,120,360])
TIMES = np.unique(np.r_[0,.001,.01,.1,.3,1,5,15,30,MINUTES*60])
SEARCH = np.unique(np.r_[0,np.geomspace(.0001,21600,460),TIMES])
GRID_T = (.25,.5,.75,.9,1,1.25,1.5)
GRID_D = (.25,.5,.75,1,1.25,1.5)


@dataclass(frozen=True)
class Arm:
    th: float=1
    dat: float=1
    initial: str="equilibrated"
    interval: float=1
    variant: str="native"

    @property
    def key(self):
        return f"{self.variant}_T{self.th:g}_D{self.dat:g}_{self.initial}_{self.interval:g}s"


def params(a):
    p=BASE._replace(th_v=BASE.th_v*a.th,dat_v=BASE.dat_v*a.dat)
    if a.variant=="blood_half": p=p._replace(blood=p.blood*.5)
    if a.variant=="auto_double_weight": p=p._replace(auto_weight=p.auto_weight*2)
    if a.variant=="AADC_half": p=p._replace(aadc_v=p.aadc_v*.5)
    if a.variant=="AADC_double_Km": p=p._replace(aadc_k=p.aadc_k*2)
    if a.variant=="fixed_feedback": p=p._replace(auto_amp=0.,auto_floor=auto(WT,BASE))
    return p


def csvout(name,rows):
    pd.DataFrame(rows).to_csv(OUT/name,index=False,float_format="%.12g",
        compression={"method":"gzip","mtime":0} if name.endswith(".gz") else None)


def gate():
    if not pd.read_csv(OUT/"baseline.csv").passed.all():
        raise RuntimeError("Failed baseline gate")


def crossing(t,dist,threshold,fn):
    idx=np.flatnonzero(dist<=threshold)
    if not len(idx): return np.nan
    k=idx[0]
    return t[k] if k==0 else brentq(lambda s:fn(s)-threshold,t[k-1],t[k],xtol=1e-8)


def recovery(y,p,own,u,target):
    path=rest(y,p,21600,u,target)
    vv=path(SEARCH)[5]
    output={}
    for label,goal in [("own",own[5]),("reference",WT[5])]:
        d=np.abs(vv-goal)
        for pct in [50,90,95,99]:
            threshold=d[0]*(1-pct/100)
            output[f"{label}_t{pct}_s"]=(crossing(SEARCH,d,threshold,lambda s:abs(path(s)[5]-goal))
                                            if d[0]>1e-9 else np.nan)
    return path(TIMES),output


def setup(a):
    p=params(a); total=180. if a.variant=="pterin_half" else 360.
    own=steady(p,total)
    y=WT.copy() if a.initial=="acute" else own.copy()
    u=0.; target=False; treatment=[]
    if a.initial=="rescue":
        # From deficient equilibrium. Source calibration uses WT concentrations.
        u0=(1-a.th)*fluxes(WT)["TH"]
        if a.variant=="restore_TH": p=BASE
        if a.variant=="constant": u=u0
        if a.variant=="target":
            target=True
            bolus=TARGET-y[3]
            y[3]+=bolus
        else: bolus=0.
        for start,end,source in [(0,900,u0 if a.variant=="transient" else u),(900,3600,u)]:
            path=rest(y,p,end-start,source,target)
            for s in np.unique(np.r_[0,1,30,60,np.arange(300,end-start+1,300),end-start]):
                x=path(s)
                treatment.append(dict(arm=a.key,time_s=start+s,bolus_uM=bolus,
                    input_rate=rates(x,p,source,target)[-1],**describe(x,p)))
            y=path(end-start)
        if a.variant in ("constant","target"):
            # Continued source. Find its equilibrium by long integration on the same surface.
            own=rest(y,p,144*3600,u,target,method="Radau")(144*3600)
            if max(abs(rates(own,p,u,target)[:9]))>=1e-8: raise ValueError("rescue rest residual")
        elif a.variant=="restore_TH": own=WT
    return y,p,own,u,target,treatment


def evaluate(job):
    a,full,cycles=job
    y,p,own,u,target,treatment=setup(a)
    states,bud,gross,peaks,err,minimum=train(y,p,1000,a.interval,u=u,target=target)
    clear=rest(states[0],p,60,u,target)
    grid=np.r_[0,np.geomspace(.0001,60,220)]
    half=(states[0,6]-y[6])/2
    clearance=crossing(grid,clear(grid)[6]-y[6],half,lambda s:clear(s)[6]-y[6]) if half>1e-12 else np.nan
    rows=[]; recover=[]; cyc=[]; raw=[]
    for n in PREFIX if full else (1,100,1000):
        s=states[n-1]; b=bud[n-1]
        rec,times=recovery(s,p,own,u,target)
        raw.extend(dict(arm=a.key,n=n,epoch=epoch,**dict(zip(STATES,val))) for epoch,val in [("start",y),("offset",s)])
        for t,x in zip(TIMES,rec.T):
            recover.append(dict(arm=a.key,n=n,time_s=t,**dict(zip(STATES,x))))
        j=describe(y,p)
        amounts=dict(zip(BUDGET,b))
        match=rates(y,p,u,target)
        alterations={k:v for k,v in p._asdict().items() if v!=getattr(BASE,k)}
        if a.variant=="pterin_half": alterations["conserved_pterin_uM"]=180
        rows.append(dict(arm=a.key,variant=a.variant,th=a.th,dat=a.dat,initial=a.initial,
            interval_s=a.interval,n=n,modifications=json.dumps(alterations,sort_keys=True),
            u_constant=u,target_L=int(target),**{"rest_"+k:j[k] for k in STATES},
            initial_release=gross[0],peak_eda=peaks[n-1],clearance_half_s=clearance,
            cumulative_active_release=gross[:n].sum(),late_release=gross[n-1],
            **{"integral_"+k:v for k,v in amounts.items()},vda_depletion=y[5]-s[5],
            vda_after_15min=rec[5,np.where(TIMES==900)[0][0]],vda_own_eq=own[5],
            net_DA_loss=b[6]+b[7]+b[8],max_balance_error=err[n-1],min_state=minimum[n-1],
            sampled_L_min=min(y[3],states[:n,3].min()),sampled_L_max=max(y[3],states[:n,3].max()),
            recycling_efficiency=b[3]/b[0] if b[0]>0 else np.nan,
            compensation_flux=match[10]-a.th*fluxes(WT)["TH"],**times,
            numerical_status="segment checks passed",biological_status="exploratory; unvalidated"))
    if cycles:
        for delay in [1,15,60]:
            x=states[99]; g=gross[99]
            for cycle in (1,2,3):
                if cycle>1:
                    x=rest(x,p,60*delay)(60*delay)
                    tr=train(x,p,100,1)
                    x=tr[0][-1]; g=tr[2][-1]
                cyc.append(dict(arm=a.key,rest_min=delay,cycle=cycle,late_release=g,vda=x[5],eda=x[6]))
    return a.key,rows,recover,cyc,raw,treatment,gross


def execute(stage,jobs):
    compiled()
    fields=["atlas","recovery","cycles","states","treatment"]
    allrows=[[] for _ in fields]; curves={}
    with ProcessPoolExecutor(max_workers=5,mp_context=get_context("fork")) as pool:
        for key,*values in pool.map(evaluate,jobs):
            for buf,v in zip(allrows,values[:-1]): buf.extend(v)
            curves[key]=values[-1]
            print(stage,key,flush=True)
    for name,rows in zip(fields,allrows):
        if rows: csvout(f"{stage}_{name}.csv.gz",rows)
    np.savez_compressed(OUT/f"{stage}_pulse_release.npz",**curves)


def isolated():
    gate()
    resting=[]; acute=[]; derivatives=[]
    control=describe(WT,BASE)
    for t in CAP:
        a=Arm(th=t); p=params(a)
        for variant in ["native","fixed_feedback"]:
            q=params(Arm(th=t,variant=variant)); eq=steady(q)
            vals=describe(eq,q)
            resting.append(dict(th=t,variant=variant,residual=max(abs(np.array(derivative(0,eq,q)))),
                **vals,**{"delta_"+k:v-control[k] for k,v in vals.items()}))
        timeline=rest(WT,p,21600)
        for s in TIMES:
            x=timeline(s); vals=describe(x,p)
            acute.append(dict(th=t,time_s=s,**vals,**{"delta_"+k:v-control[k] for k,v in vals.items()}))
        derivatives.append(dict(th=t,**dict(zip(STATES,np.array(derivative(0,WT,p))-derivative(0,WT)))))
    csvout("parameter_sensitivity.csv",resting)
    csvout("acute_rest.csv.gz",acute); csvout("acute_onset.csv",derivatives)
    execute("isolated",[(Arm(t,1,ic,iv),True,iv==1) for t in CAP
                        for ic in ["acute","equilibrated"] for iv in [.5,1,3]])


def factorial():
    if not (OUT/"isolated_atlas.csv.gz").exists(): raise RuntimeError("complete A–D first")
    rows=[]
    for t in GRID_T:
        for d in GRID_D:
            p=params(Arm(t,d)); y=steady(p)
            rows.append(dict(th=t,dat=d,residual=max(abs(np.array(derivative(0,y,p)))),**describe(y,p)))
    csvout("factorial_equilibria.csv",rows)
    execute("factorial",[(Arm(t,d),False,False) for t in GRID_T for d in GRID_D if d!=1])


def alternatives():
    execute("alternative",[(Arm(variant=v),False,False) for v in
             ["blood_half","pterin_half","auto_double_weight","AADC_half","AADC_double_Km"]])
    execute("rescue",[(Arm(th=t,initial="rescue",variant=v),False,False)
         for t in [.25,.5] for v in ["untreated","constant","transient","target","restore_TH"]])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["isolated","factorial","alternatives"])
    args=parser.parse_args()
    {"isolated":isolated,"factorial":factorial,"alternatives":alternatives}[args.stage]()
