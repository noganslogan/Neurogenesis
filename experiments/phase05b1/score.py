"""Score the versioned prospective rules without fitting. Figures use the archived tables."""
from itertools import combinations, product
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .screen import *

STAGES=("isolated","factorial","refined","alternative","rescue")

def frame(name):
    files=[OUT/f"{s}_{name}.csv.gz" for s in STAGES]
    return pd.concat([pd.read_csv(f) for f in files if f.exists()],ignore_index=True)

def scores():
    a=frame("atlas")
    curves={}
    for s in STAGES:
        with np.load(OUT/f"{s}_pulse_release.npz") as f:
            curves.update({k:f[k] for k in f})
    compcols=["rest_"+k for k in STATES]+["initial_release","late_release","peak_eda",
        "vda_after_15min","cumulative_active_release","recycling_efficiency","integral_AADC","integral_DAT","own_t50_s"]
    ctrl=a[(a.th==1)&(a.dat==1)&(a.variant=="native")&(a.initial=="equilibrated")]
    a=a.merge(ctrl[["interval_s","n"]+compcols].rename(columns={c:"wt_"+c for c in compcols}),on=["interval_s","n"],validate="many_to_one")
    for c in compcols:
        a[c+"_ratio"]=a[c]/a["wt_"+c].replace(0,np.nan)
    firsts=pd.read_csv(OUT/"acute_first_divergence.csv").set_index("arm")
    def times(row):
        ref=curves[Arm(interval=row.interval_s).key][:row.n]
        fail=np.flatnonzero(abs(curves[row.arm][:row.n]/ref-1)>.05)
        states0=np.array([getattr(row,"rest_"+k) for k in STATES])
        changed=np.array(STATES)[abs(states0/WT-1)>.01]
        if len(changed): onset,who=0.,",".join(changed)
        elif row.arm in firsts.index:
            onset,who=firsts.loc[row.arm,["state_threshold_time_s","first_state"]]
            if onset>(row.n-1)*row.interval_s+.3: onset,who=np.nan,""
        else: onset,who=np.nan,""
        return (fail[0]+1 if len(fail) else np.nan,onset,who)
    a[["first_abnormal_pulse","first_state_divergence_s","first_state"]]=pd.DataFrame(
        [times(r) for r in a.itertuples()],index=a.index)
    a["near_rest_initial"]=(abs(a.rest_eda_ratio-1)<=.05)&(abs(a.initial_release_ratio-1)<=.05)
    a["impaired_recovery"]=a.vda_after_15min_ratio<=.8
    a["hidden_dynamic"]=a.near_rest_initial&((a.late_release_ratio<=.8)|a.impaired_recovery)
    a["initial_normal_late_low"]=(abs(a.initial_release_ratio-1)<=.05)&(a.late_release_ratio<=.8)
    internal=a[["rest_"+k+"_ratio" for k in ("bh2","bh4","tyr","ldopa","cda","vda")]]
    a["normal_E_abnormal_internal"]=(abs(a.rest_eda_ratio-1)<=.05)&((internal-1).abs().max(axis=1)>=.2)
    a["overcompensation"]=(a.th<1)&(a.late_release_ratio>=1.05)
    a["opposed_peak_and_late"]=(a.peak_eda_ratio-1)*(a.late_release_ratio-1)<-1e-8
    a["DAT_over_AADC"]=a.integral_DAT/a.integral_AADC.replace(0,np.nan)
    a["AADC_over_gross"]=a.integral_AADC/a.integral_gross.replace(0,np.nan)
    q=frame("states").query("epoch=='offset'")
    a=a.merge(q[["arm","n","cda","vda","eda","ldopa"]].rename(columns={k:"offset_"+k for k in ["cda","vda","eda","ldopa"]}),on=["arm","n"],validate="one_to_one")
    a["DA_balance_error"]=(a.offset_cda+a.offset_vda+a.offset_eda-a.rest_cda-a.rest_vda-a.rest_eda-a.integral_AADC+a.net_DA_loss)
    a["L_balance_error"]=a.offset_ldopa-a.rest_ldopa-a.integral_TH-a.integral_external+a.integral_AADC
    a["V_balance_error"]=a.offset_vda-a.rest_vda-a.integral_loading+a.integral_leakage+a.integral_gross
    assert a[["DA_balance_error","L_balance_error","V_balance_error"]].abs().to_numpy().max()<1e-5
    native=a.query("variant=='native' and dat==1 and n==1000 and th in @CAP")
    eq=native.query("initial=='equilibrated' and th<1")
    ac=native.query("initial=='acute' and th<=.5")
    intx=pd.read_csv(OUT/"interaction_analysis.csv"); low=intx.query("th<1 and dat<1")
    rescued=a.query("initial=='rescue' and n==1000")
    stable=rescued.query("variant=='target' and sampled_L_min>=.95*@TARGET and sampled_L_max<=1.05*@TARGET")
    sens=pd.read_csv(OUT/"parameter_sensitivity.csv")
    s=sens.pivot(index="th",columns="variant",values="eda")
    chord=(s.loc[.5]-(s.loc[0]+s.loc[1])/2)/s.loc[1]
    hidden=eq[eq.near_rest_initial]
    cycles=frame("cycles").merge(pd.read_csv(OUT/"cycle_time_controls.csv"),on=["arm","rest_min"])
    profile=native.query("interval_s==1")[["arm","th","initial"]]
    cycles=cycles.merge(profile,on="arm")
    cw=cycles.query("th==1").loc[:,["initial","rest_min","cycle","late_release","sham_third_late"]]
    cycles=cycles.merge(cw,on=["initial","rest_min","cycle"],suffixes=("","_wt"))
    cycles["late_ratio"]=cycles.late_release/cycles.late_release_wt
    cycles["sham_ratio"]=cycles.sham_third_late/cycles.sham_third_late_wt
    csvout("cycle_analysis.csv",cycles)
    piv=cycles.query("th<1").pivot(index=["arm","rest_min"],columns="cycle",values="late_ratio")
    v1=chord.native; v1b=1-chord.fixed_feedback/v1
    v2=(ac.initial_release_ratio-ac.late_release_ratio)[abs(ac.initial_release_ratio-1)<=.05].max()
    v3=hidden.vda_after_15min_ratio.min()
    valid4=low[(low.th_only>.1*low.wt)&(low.dat_only>.1*low.wt)]
    v4=((valid4.interaction_wt<=-.05)&(valid4.multiplication<=.95)).sum()
    alt=a.query("n==1000 and interval_s==1 and initial=='equilibrated' and (variant!='native' or (th==.5 and dat==1))")
    pairs=[]
    for r,b in combinations(alt.itertuples(),2):
        met={k:abs(getattr(r,k)-getattr(b,k))/max(getattr(r,k),getattr(b,k)) for k in ["rest_ldopa","integral_AADC","rest_vda","rest_eda","late_release"]}
        pairs.append(dict(arm_a=r.arm,arm_b=b.arm,**met))
    csvout("upstream_pairs.csv",pairs)
    # Rest L, V, E and late release are directly scored; integral AADC is a secondary diagnostic.
    v5=max(max(p[k] for k in ["rest_ldopa","rest_vda","rest_eda","late_release"]) for p in pairs)
    v6=(stable[["rest_eda_ratio","rest_cda_ratio","rest_vda_ratio","initial_release_ratio","late_release_ratio","recycling_efficiency_ratio","vda_after_15min_ratio"]]-1).abs().max().max()
    v7=(piv[1]-piv[3]).max()
    matched=eq.query("interval_s==1 and abs(initial_release_ratio-1)<=.05").copy()
    wt=ctrl.query("interval_s==1 and n==1000").iloc[0]
    matched["dependence"]=(matched.integral_DAT/matched.integral_AADC)/(wt.integral_DAT/wt.integral_AADC)
    # Only deficient THs with a measured paired DAT=0.5 arm can meet the rule.
    matched=matched.merge(intx.query("dat==.5"),on="th")
    matched["extra_DAT_deficit"]=matched.dat_only/matched.wt-matched.y/matched.th_only
    v8=((matched.dependence>=1.1)&(matched.extra_DAT_deficit>=.05)).sum()
    tests=[(v1>=.05 and v1b>=.25,f"chord departure {v1:.8f}; fraction removed {v1b:.8f}"),
        (v2>=.05,f"largest acute additional late deficit {v2:.8f}"),
        (v3<=.8,f"minimum eligible 15-min V / WT {v3:.8f} across {len(hidden)} schedules/arms"),
        (v4>0,f"{v4} of {len(valid4)} reduced/reduced cells meet both interaction scales"),
        (v5>=.2,f"largest pairwise fractional difference {v5:.8f}"),
        (v6>=.1,f"largest downstream deviation {v6:.8f} across {len(stable)} eligible targets"),
        (v7>=.05,f"largest increase in deficit {v7:.8f}"),
        (v8>0,f"{v8} of {len(matched)} eligible grid cells; extra DAT deficit max {matched.extra_DAT_deficit.max():.8f}")]
    csvout("hypothesis_verdicts.csv",[dict(hypothesis="P"+str(i),verdict="supported" if ok else "unsupported",evidence=why)
        for i,(ok,why) in enumerate(tests,1)])
    csvout("hidden_threshold_sensitivity.csv",[dict(near=near,impairment=imp,eligible=int(mask.sum()),
        recovery_hits=int((mask&(eq.vda_after_15min_ratio<=1-imp)).sum()),
        sustained_hits=int((mask&(eq.late_release_ratio<=1-imp)).sum()))
        for near,imp in product([.02,.05,.1],[.1,.2,.3])
        for mask in [(abs(eq.rest_eda_ratio-1)<=near)&(abs(eq.initial_release_ratio-1)<=near)]])
    pairs=[]
    grid=a.query("n==1000 and initial=='equilibrated' and interval_s==1")
    for r,b in combinations(grid.itertuples(),2):
        if abs(r.rest_eda-b.rest_eda)>.05*max(r.rest_eda,b.rest_eda): continue
        if max(r.late_release,b.late_release)==0:continue
        diff=abs(r.late_release-b.late_release)/max(r.late_release,b.late_release)
        pairs.append(dict(arm_a=r.arm,arm_b=b.arm,eda_a=r.rest_eda,eda_b=b.rest_eda,
                          late_a=r.late_release,late_b=b.late_release,late_gap=diff,dynamic_split=diff>=.2))
    csvout("matched_phenotypes.csv",pairs)
    similar={v for r in pairs if r["dynamic_split"] for v in (r["arm_a"],r["arm_b"])}
    a["matched_E_different_dynamics"]=a.arm.isin(similar)&(a.n==1000)
    cols=["arm","n","th","dat","initial","interval_s","compensation_flux","integral_TH","integral_AADC",
         "integral_DAT","integral_loading","integral_leakage","net_DA_loss","integral_gross","vda_depletion",
         "recycling_efficiency","DAT_over_AADC","AADC_over_gross","DA_balance_error","L_balance_error","V_balance_error"]
    csvout("compensation_analysis.csv",a[cols])
    csvout("recovery_analysis.csv",a[["arm","n","vda_after_15min","vda_after_15min_ratio","offset_vda","vda_own_eq"]+
        [f"{target}_t{pct}_s" for target in ["own","reference"] for pct in [50,90,95,99]]])
    csvout("rescue_analysis.csv",a.query("initial=='rescue'").drop(columns=[c for c in a if c.startswith("wt_")]))
    csvout("phenotype_atlas.csv",a.drop(columns=[c for c in a if c.startswith("wt_")]))
    corr=[]
    for (ic,iv),g in native.groupby(["initial","interval_s"]):
        for k in ["rest_eda","initial_release"]:
            # Numerical equality to <1e-6 relative is a practically constant predictor.
            c=g[k]
            corr.append(dict(initial=ic,interval_s=iv,predictor=k,n=len(g),
                relative_span=(c.max()-c.min())/c.max(),pearson=c.corr(g.late_release) if c.max()-c.min()>1e-6*c.max() else np.nan))
    csvout("prediction_correlations.csv",corr)
    print(pd.read_csv(OUT/"hypothesis_verdicts.csv").to_string(index=False))
    return a

def plots(a):
    fig,axes=plt.subplots(1,3,figsize=(13,4),layout="constrained")
    z=a.query("variant=='native' and dat==1 and initial=='equilibrated' and n==1000 and th in @CAP")
    for key,lab in [("rest_eda_ratio","Rest E"),("initial_release_ratio","First release"),("late_release_ratio","Pulse 1,000"),("vda_after_15min_ratio","Store after 15 min")]:
        g=z.query("interval_s==1").sort_values("th")
        axes[0].plot(g.th*100,g[key],marker=".",label=lab)
    axes[0].set(xlabel="TH capacity (% reference)",ylabel="Fraction of matched control",title="Equilibrated terminal")
    axes[0].legend(fontsize=8)
    for iv,g in z.groupby("interval_s"):
        axes[1].plot(g.th*100,g.late_release_ratio,marker=".",label=f"{iv:g} s")
    axes[1].axhline(.8,c="gray",ls=":")
    axes[1].set(xlabel="TH capacity (% reference)",ylabel="Pulse 1,000 / matched control",title="Spacing changes sensitivity")
    axes[1].legend()
    i=pd.read_csv(OUT/"interaction_analysis.csv")
    im=axes[2].imshow(i[i.th.isin(GRID_T)].pivot(index="th",columns="dat",values="interaction_wt"),origin="lower",cmap="RdBu_r",vmin=-.15,vmax=.15,aspect="auto")
    axes[2].set(xticks=range(6),xticklabels=GRID_D,yticks=range(7),yticklabels=GRID_T,xlabel="DAT fraction",ylabel="TH fraction",title="Raw interaction / WT release")
    fig.colorbar(im,ax=axes[2],shrink=.8)
    fig.savefig(OUT/"atlas.png",dpi=165);plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(9,3.8),layout="constrained")
    r=frame("recovery").query("n==1000 and time_s>=1")
    for t in [.25,.5,.9,1]:
        v=r[r.arm==Arm(t).key]
        ax[0].semilogx(v.time_s/60,v.vda,label=f"{100*t:g}% TH")
    ax[0].set(xlabel="Minutes after pulse 1,000",ylabel="Vesicular dopamine (µM)",title="Return of the vesicular store");ax[0].legend(fontsize=8)
    g=a.query("initial=='rescue' and th==.25 and n==1000")
    for k,label in [("rest_ldopa_ratio","L-DOPA before train"),("initial_release_ratio","First release"),("late_release_ratio","Late release"),("vda_after_15min_ratio","15-min store")]:
        ax[1].plot(g.variant,g[k],".-",label=label)
    ax[1].axhline(1,color="gray",ls=":");ax[1].tick_params(axis="x",rotation=20)
    ax[1].set(ylabel="Fraction of matched WT",title="Rescue from 25% TH");ax[1].legend(fontsize=7)
    fig.savefig(OUT/"recovery_rescue.png",dpi=165);plt.close(fig)

if __name__=="__main__": plots(scores())
