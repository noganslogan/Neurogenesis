"""Operational cutoff bracketing and a deterministic refinement of the factorial grid."""
import pandas as pd
from .screen import *

def tables():
    return pd.concat([pd.read_csv(OUT/f"{s}_atlas.csv.gz") for s in ("isolated","factorial")])

def contrast(grid,t,d):
    y=grid.loc[t,d]; a=grid.loc[t,1]; b=grid.loc[1,d]; w=grid.loc[1,1]
    i=y-a-b+w
    return dict(th=t,dat=d,y=y,th_only=a,dat_only=b,wt=w,interaction=i,interaction_wt=i/w,
                multiplication=y*w/(a*b),joint_over_dat_only=y/b,th_only_over_wt=a/w)

def main():
    frame=tables().query("n==1000 and initial=='equilibrated' and interval_s==1")
    grid=frame.pivot(index="th",columns="dat",values="late_release")
    rows=[contrast(grid,t,d) for t in GRID_T for d in GRID_D]
    strong=max(rows,key=lambda r:abs(r["interaction_wt"]))
    if abs(strong["interaction_wt"])>=.05:
        t=(1+strong["th"])/2; d=(1+strong["dat"])/2
        jobs=[(Arm(x,y),False,False) for x,y in [(t,d),(t,1),(1,d)] if
              x not in grid.index or y not in grid.columns or pd.isna(grid.loc[x,y])]
        if jobs: execute("refined",jobs)
        frame=pd.concat([frame,pd.read_csv(OUT/"refined_atlas.csv.gz").query("n==1000")]) if jobs else frame
        grid=frame.pivot(index="th",columns="dat",values="late_release")
        rows.append(contrast(grid,t,d))
    csvout("interaction_analysis.csv",rows)
    rows=[]
    probes=[]
    iso=pd.read_csv(OUT/"isolated_atlas.csv.gz").query("n==1000")
    for ic in ["acute","equilibrated"]:
        for iv in [.5,1,3]:
            sub=iso[(iso.initial==ic)&(iso.interval_s==iv)].set_index("th").sort_index()
            for key,cut in [("rest_eda",.95),("rest_eda",1.05),("late_release",.8)]:
                wt=sub.loc[1,key]
                for (lo,a),(hi,b) in zip(sub.iterrows(),list(sub.iterrows())[1:]):
                    va=a[key]/wt-cut; vb=b[key]/wt-cut
                    if va*vb>=0:continue
                    while hi-lo>.01:
                        mid=(hi+lo)/2
                        q=params(Arm(mid)); y=WT if ic=="acute" else steady(q)
                        v=y[6] if key=="rest_eda" else train(y,q,1000,iv)[2][-1]
                        vm=v/wt-cut
                        probes.append(dict(th=mid,initial=ic,interval_s=iv,metric=key,value=v,ratio=v/wt,criterion=cut))
                        if vm*va<0: hi=mid;vb=vm
                        else: lo=mid;va=vm
                    rows.append(dict(initial=ic,interval_s=iv,metric=key,criterion=cut,
                                     lower_th=lo,upper_th=hi,lower_ratio=va+cut,upper_ratio=vb+cut))
    csvout("threshold_brackets.csv",rows)
    csvout("threshold_probes.csv",probes)

if __name__=="__main__": main()
