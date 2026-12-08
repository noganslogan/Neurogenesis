"""Add full fingerprints for the named post-screen sensitivity protocols."""
from . import engine
from .supplement import fingerprint
from .screen import *

def main():
    atlas=pd.read_csv(OUT/"phenotype_atlas.csv")
    labels=["pair_robustness","matched_time","controller_gain","probe_control"]
    atlas=atlas[~atlas.record_class.isin(labels)]
    rows=[]; curves={};controls={}
    def measure(a,n,drive,role,gain=3600.):
        y,p,own,u,tar,_=setup(a)
        r,end,g=fingerprint(a,p,y,own,n,a.interval,role,u,tar,drive)
        r.update(arm=f"{role}_{a.key}_n{n}_drive{drive}_k{gain:g}",controller_gain_h=gain if tar else np.nan)
        curves[r["arm"]]=g
        return r,g
    def add(a,n,drive,role,gain=3600.):
        k=(a.interval,n,drive)
        if k not in controls:
            control,baseline=measure(Arm(interval=a.interval),n,drive,"probe_control")
            controls[k]=(control,baseline);rows.append(control)
        base,ref=controls[k]
        r,g=measure(a,n,drive,role,gain)
        for name in ["rest_"+s for s in STATES]+["initial_release","late_release","peak_eda","vda_after_15min",
             "cumulative_active_release","integral_AADC","integral_DAT","recycling_efficiency","own_t50_s"]:
            r[name+"_ratio"]=r[name]/base[name] if base[name] else np.nan
        bad=np.flatnonzero(abs(g/ref-1)>.05)
        r["first_abnormal_pulse"]=bad[0]+1 if len(bad) else np.nan
        changed=[s for s in STATES if abs(r["rest_"+s]-base["rest_"+s])>.01*base["rest_"+s]]
        if changed:r.update(first_state_divergence_s=0.,first_state=",".join(changed))
        rows.append(r)
    for j in pd.read_csv(OUT/"matched_pair_sensitivity.csv").itertuples():
        add(Arm(j.th*j.th_multiplier,j.dat,interval=j.interval_s),1000,j.drive_h,"pair_robustness")
    for j in pd.read_csv(OUT/"schedule_controls.csv").itertuples():
        if j.n!=1000:add(Arm(j.th,interval=j.interval_s),j.n,900,"matched_time")
    for gain in [0.,360.,3600.,36000.]:
        engine.TARGET_GAIN=gain;compiled.cache_clear()
        for t in [.25,.5]:
            add(Arm(t,initial="rescue",variant="target"),1000,900,"controller_gain",gain)
    q=pd.DataFrame(rows)
    q["net_DA_loss"]=q.integral_cda_loss+q.integral_CATAB+q.integral_removal
    q["DA_balance_error"]=q.offset_cda+q.offset_vda+q.offset_eda-q.rest_cda-q.rest_vda-q.rest_eda-q.integral_AADC+q.net_DA_loss
    q["V_balance_error"]=q.offset_vda-q.rest_vda-q.integral_loading+q.integral_leakage+q.integral_gross
    q["L_balance_error"]=q.offset_ldopa-q.rest_ldopa-q.integral_TH-q.integral_external+q.integral_AADC
    allrows=pd.concat([atlas,q],ignore_index=True)
    allrows["DAT_over_AADC"]=allrows.integral_DAT/allrows.integral_AADC.replace(0,np.nan)
    allrows["AADC_over_gross"]=allrows.integral_AADC/allrows.integral_gross.replace(0,np.nan)
    assert allrows[["DA_balance_error","V_balance_error","L_balance_error"]].abs().to_numpy().max()<1e-5
    csvout("phenotype_atlas.csv",allrows)
    np.savez_compressed(OUT/"probe_pulses.npz",**curves)
    print(allrows.record_class.value_counts().to_string())
if __name__=="__main__":main()
