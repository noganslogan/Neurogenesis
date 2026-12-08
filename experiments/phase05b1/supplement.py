"""Fingerprints for diagnostic challenges and raw directional snapshots, keyed to the atlas."""
from itertools import product
import pandas as pd
from .score import STAGES,frame
from .screen import *

def fingerprint(a,p,y,own,n,iv,role,u=0.,target=False,drive=900):
    st,b,g,peak,err,minimum=train(y,p,n,iv,u=u,target=target,drive=drive)
    times,stats=recovery(st[-1],p,own,u,target)
    cleared=rest(st[0],p,60,u,target)
    grid=np.r_[0,np.geomspace(.0001,60,220)]
    half=(st[0,6]-y[6])/2
    clear=crossing(grid,cleared(grid)[6]-y[6],half,lambda s:cleared(s)[6]-y[6]) if half>1e-12 else np.nan
    row=dict(arm=a.key,record_class=role,n=n,variant=a.variant,initial=a.initial,th=a.th,dat=a.dat,
        modifications=json.dumps({k:v for k,v in p._asdict().items() if v!=getattr(BASE,k)},sort_keys=True),
        interval_s=iv,drive_h=drive,target_L=int(target),u_constant=u,
        **{"rest_"+k:v for k,v in zip(STATES,y)},**{"offset_"+k:v for k,v in zip(STATES,st[-1])},
        initial_release=g[0],peak_eda=peak[-1],clearance_half_s=clear,cumulative_active_release=sum(g),
        late_release=g[-1],**{"integral_"+k:v for k,v in zip(BUDGET,b[-1])},
        recycling_efficiency=b[-1,3]/b[-1,0] if b[-1,0] else np.nan,vda_depletion=y[5]-st[-1,5],
        vda_own_eq=own[5],vda_after_15min=times[5,np.where(TIMES==900)[0][0]],
        compensation_flux=fluxes(y,p)["TH"]-a.th*fluxes(WT)["TH"],
        min_state=min(minimum),max_balance_error=max(err),numerical_status="segment checks passed",
        biological_status="exploratory; unvalidated",**stats)
    return row,st[-1],g

def cycle_series(args):
    t,ic,delay=args
    a=Arm(t,initial=ic);y,p,own,_,_,_=setup(a)
    rows=[];gross={}
    for cycle in [1,2,3]:
        key=f"{a.key}_rest{delay}m_cycle{cycle}"
        r,end,g=fingerprint(a,p,y,own,100,1,"repeated_cycle")
        r.update(arm=key,cycle=cycle,rest_min=delay)
        rows.append(r);gross[key]=g
        y=rest(end,p,60*delay)(60*delay)
    elapsed=2*(99.3+60*delay)
    start=WT if ic=="acute" else own
    y=rest(start,p,elapsed)(elapsed)
    r,end,g=fingerprint(a,p,y,own,100,1,"elapsed_sham")
    key=f"{a.key}_rest{delay}m_sham"
    r.update(arm=key,cycle=3,rest_min=delay)
    rows.append(r);gross[key]=g
    return rows,gross

def main():
    atlas=pd.read_csv(OUT/"phenotype_atlas.csv")
    atlas=atlas[atlas.record_class=="primary"] if "record_class" in atlas else atlas
    atlas=atlas.copy();atlas["record_class"]="primary";atlas["drive_h"]=900
    out=[];curves={}
    compiled()
    with ProcessPoolExecutor(max_workers=5,mp_context=get_context("fork")) as pool:
        for rows,g in pool.map(cycle_series,product(CAP,["acute","equilibrated"],[1,15,60])):
            out.extend(rows);curves.update(g)
    probes=pd.read_csv(OUT/"threshold_probes.csv")
    jobs={(Arm(r.th,initial=r.initial,interval=r.interval_s),"cutoff_refinement",1000,900) for r in probes.itertuples()}
    jobs.update((Arm(t,variant="fixed_feedback"),"feedback_control",1000,900) for t in CAP)
    jobs.add((Arm(.95,.5),"paired_DAT_sensitivity",1000,900))
    jobs.add((Arm(.5,interval=.5),"drive_sensitivity",1000,450))
    jobs.add((Arm(1,interval=.5),"drive_sensitivity",1000,450))
    jobs.update((Arm(t,initial="equilibrated",variant="target"),"settled_target",1000,900) for t in [.25,.5,1])
    jobs.update((Arm(t,d,"acute",variant=v),"acute_AADC_control",100,900)
            for t in [.5,1] for d in [.5,1] for v in ["native","AADC_half","AADC_double_Km"])
    for a,role,n,drive in sorted(jobs,key=lambda j:(j[1],j[0].key)):
        y,p,own,u,target,_=setup(a)
        if role=="settled_target":
            y[3]=TARGET;target=True
            y=rest(y,p,144*3600,target=True,method="Radau")(144*3600)
            own=y.copy()
        r,_,g=fingerprint(a,p,y,own,n,a.interval,role,u,target,drive)
        r["arm"]=role+"_"+a.key;out.append(r);curves[r["arm"]]=g
    # An auxiliary challenge is compared with its matched unmodified schedule where available.
    aux=pd.DataFrame(out)
    controls=atlas.query("variant=='native' and th==1 and dat==1 and initial=='equilibrated'")
    cw=aux.query("th==1 and dat==1 and variant=='native'")
    metrics=["rest_"+k for k in STATES]+["initial_release","late_release","peak_eda","vda_after_15min",
               "cumulative_active_release","integral_AADC","integral_DAT","recycling_efficiency","own_t50_s"]
    src=np.load(OUT/"isolated_pulse_release.npz")
    for idx,r in aux.iterrows():
        if r.record_class in ["repeated_cycle","elapsed_sham"]:
            base=cw[(cw.record_class==r.record_class)&(cw.initial==r.initial)&(cw.rest_min==r.rest_min)&(cw.cycle==r.cycle)].iloc[0]
        elif r.record_class=="drive_sensitivity":
            base=cw[cw.record_class=="drive_sensitivity"].iloc[0]
        else:
            base=controls[(controls.n==r.n)&(controls.interval_s==r.interval_s)].iloc[0]
        for k in metrics:
            aux.loc[idx,k+"_ratio"]=r[k]/base[k] if base[k] else np.nan
        ref=curves[base.arm] if base.arm in curves else src[base.arm]
        mask=np.flatnonzero(abs(curves[r.arm]/ref[:r.n]-1)>.05)
        aux.loc[idx,"first_abnormal_pulse"]=mask[0]+1 if len(mask) else np.nan
        diff=[k for k in STATES if abs(r["rest_"+k]-base["rest_"+k])>.01*max(abs(base["rest_"+k]),1e-9)]
        if diff:
            aux.loc[idx,"first_state_divergence_s"]=0.
            aux.loc[idx,"first_state"]=",".join(diff)
    aux["near_rest_initial"]=(abs(aux.rest_eda_ratio-1)<=.05)&(abs(aux.initial_release_ratio-1)<=.05)
    aux["impaired_recovery"]=aux.vda_after_15min_ratio<=.8
    aux["hidden_dynamic"]=aux.near_rest_initial&((aux.late_release_ratio<=.8)|aux.impaired_recovery)
    aux["initial_normal_late_low"]=(abs(aux.initial_release_ratio-1)<=.05)&(aux.late_release_ratio<=.8)
    aux["normal_E_abnormal_internal"]=(abs(aux.rest_eda_ratio-1)<=.05)&((aux[["rest_"+k+"_ratio" for k in ["bh2","bh4","tyr","ldopa","cda","vda"]]]-1).abs().max(axis=1)>=.2)
    aux["overcompensation"]=(aux.th<1)&(aux.late_release_ratio>=1.05)
    aux["opposed_peak_and_late"]=(aux.peak_eda_ratio-1)*(aux.late_release_ratio-1)<-1e-8
    aux["net_DA_loss"]=aux.integral_cda_loss+aux.integral_CATAB+aux.integral_removal
    aux["DA_balance_error"]=aux.offset_cda+aux.offset_vda+aux.offset_eda-aux.rest_cda-aux.rest_vda-aux.rest_eda-aux.integral_AADC+aux.net_DA_loss
    aux["V_balance_error"]=aux.offset_vda-aux.rest_vda-aux.integral_loading+aux.integral_leakage+aux.integral_gross
    aux["L_balance_error"]=aux.offset_ldopa-aux.rest_ldopa-aux.integral_TH-aux.integral_external+aux.integral_AADC
    assert aux[["DA_balance_error","V_balance_error","L_balance_error"]].abs().to_numpy().max()<1e-5
    csvout("phenotype_atlas.csv",pd.concat([atlas,aux],ignore_index=True))
    np.savez_compressed(OUT/"diagnostic_pulses.npz",**curves)
    # Directional rates at all primary start and offset states, including deviations vs WT.
    shifts=frame("states").merge(atlas[["arm","n","variant","th","dat","initial","interval_s","u_constant","target_L"]],
                                  on=["arm","n"],validate="many_to_one")
    logs=[]
    for r in shifts.itertuples():
        a=Arm(r.th,r.dat,r.initial,r.interval_s,r.variant)
        p=BASE if r.variant=="restore_TH" else params(a)
        if r.epoch=="offset":p=p._replace(fire=900)
        y=np.array([getattr(r,k) for k in STATES])
        j=describe(y,p);j["external"]=rates(y,p,r.u_constant,r.target_L)[-1];j["ldopa_rate"]+=j["external"]
        logs.append(dict(arm=r.arm,interval_s=r.interval_s,n=r.n,epoch=r.epoch,**j))
    log=pd.DataFrame(logs)
    columns=list(j.keys())
    ctl=log[log.arm.isin([Arm(interval=i).key for i in [.5,1,3]])]
    log=log.merge(ctl[["n","epoch","interval_s"]+columns],on=["n","epoch","interval_s"],suffixes=("","_wt"))
    for col in columns:log["delta_"+col]=log[col]-log.pop(col+"_wt")
    csvout("directional_snapshots.csv.gz",log)
    print(f"{len(atlas)} primary, {len(aux)} auxiliary fingerprints, {len(log)} directional snapshots")

if __name__=="__main__": main()
