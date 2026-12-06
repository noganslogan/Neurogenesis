"""Conditional external timing score, onset detectability and release-clamp controls."""
import numpy as np
from scipy.integrate import solve_ivp
from neurogenesis.model import BASE, EDA, equilibrium
from .run import WT, pulse, save, measures


def run():
    seg,post=pulse()
    m=measures([seg,post])
    rows=[]
    for metric,observed,sem,predicted in [
        ('time_to_peak',.190,.040,m['tpeak']),
        ('time_to_descending_half',.540,.080,.3+m['post_half_excess_s'])]:
        rows.append(dict(metric=metric,source_mean_s=observed,source_sem_s=sem,
                         model_s=predicted,difference_s=predicted-observed))
    save('external_timing.csv',rows)
    # Drive an extracellular compartment with exactly the stored WT source.
    clamp=[]
    for dat in (0.,.5,1.,1.5):
        def rate(s,e):
            release=np.interp(s,seg[:,0],seg[:,7])
            return release-(dat*BASE.dat_v*e/(BASE.dat_k+e)+BASE.cat_v*e/(BASE.cat_k+e)+BASE.remove*e)/3600
        def threshold(t,e):
            return e[0]-WT[EDA]-3.
        sol=solve_ivp(rate,(0,.3),[WT[EDA]],rtol=1e-10,atol=1e-12,events=threshold)
        clamp.append(dict(dat=dat,identical_source_integral_uM=np.trapezoid(seg[:,7],seg[:,0]),
                          threshold_3uM_s=sol.t_events[0][0],peak_uM=max(sol.y[0])))
    save('clamped_release.csv',clamp)
    early=[]
    for name in BASE._fields:
        p=BASE._replace(**{name:getattr(BASE,name)*1.25})
        for mode,y in [('acute',WT),('equilibrated',equilibrium(p))]:
            altered=pulse(p,y)[0]
            for col,label in [(7,'gross_release'),(3,'extracellular_excess')]:
                a,b=altered[:,col],seg[:,col]
                if col==3:
                    a,b=a-a[0],b-b[0]
                crossed=np.flatnonzero(abs(a-b)>=.01*max(abs(b)))
                early.append(dict(parameter=name,mode=mode,observable=label,
                                  first_sample_s=seg[crossed[0],0] if len(crossed) else np.nan))
    save('first_effect.csv',early)
    fractions=[]
    for width in (.03,.3,3):
        z=pulse(width=width)[0]
        for f in (.01,.05,.1):
            fractions.append(dict(width_s=width,fraction_initial_store=f,
                time_s=np.interp(f*WT[5],z[:,4],z[:,0]) if z[-1,4]>=f*WT[5] else np.nan))
    save('store_equivalents.csv',fractions)


if __name__=='__main__':
    run()
