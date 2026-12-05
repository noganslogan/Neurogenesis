"""Recovery from sustained stimulation and controlled store deficits."""
from functools import lru_cache

import numpy as np

from neurogenesis.model import BASE, CDA, EDA, VDA, fluxes
from .common import save
from .h1 import effective, rhs, solve, steady

FRACTIONS = (.25,.5,.75,.9)


def crossing(idx, target, direction):
    def event(t, y, *_):
        return y[idx]-target
    event.direction = direction
    return event


def recover(y, p, k=0, hours=1., drive=3., deficit=None):
    if deficit is None:
        depleted = solve(y,hours,p._replace(fire=p.fire*drive),k).y[:,-1]
    else:
        depleted = y.copy()
        depleted[VDA] -= deficit
    delta = y[VDA]-depleted[VDA]
    ediff = y[EDA]-depleted[EDA]
    result = dict(baseline_vda=y[VDA],depleted_vda=depleted[VDA],deficit_uM=delta,
                  deficit_fraction=delta/y[VDA] if y[VDA]>1e-9 else np.nan)
    events = [crossing(VDA,depleted[VDA]+f*delta,1) for f in FRACTIONS]
    events.append(crossing(EDA,depleted[EDA]+.5*ediff,np.sign(ediff)))
    sol = solve(depleted,24,p,k,events=events,dense_output=True)
    for f,times in zip(FRACTIONS,sol.t_events):
        result[f't{int(100*f)}_h'] = times[0] if len(times) and delta>1e-8 else np.nan
    half = sol.t_events[-1]
    result['eda_t50_h'] = half[0] if len(half) and abs(ediff)>1e-10 else np.nan
    # Solver mesh plus geometric samples resolve rapid redistribution after the switch.
    times = np.unique(np.r_[sol.t,np.geomspace(1e-8,24,161)])
    states = sol.sol(times)
    rates = [rhs(t,s,p,k)[VDA] for t,s in zip(times,states.T)]
    result['max_sampled_refill_uM_h'] = max(rates)
    for t,label in [(0,'at_switch'),(.5,'at_30min'),(24,'at_24h')]:
        s = sol.sol(t)
        result.update({label+'_restored_uM':s[VDA]-depleted[VDA],
                       label+'_fraction':(s[VDA]-depleted[VDA])/delta if delta>1e-8 else np.nan,
                       label+'_eda_uM':s[EDA],label+'_cda_uM':s[CDA],
                       label+'_synthesis_uM_h':fluxes(s,effective(s,p,k))['TH']})
    return result


def run():
    rows, elastic = [], []
    @lru_cache(maxsize=None)
    def case(mat, leak, mode, hours=1., drive=3.):
        p = BASE._replace(mat_v=BASE.mat_v*mat,leak=BASE.leak*leak)
        y = steady(p,0)
        return recover(y,p,hours=hours,drive=drive,deficit=5. if mode=='fixed_5uM' else None)
    for key in ('mat','leak'):
        for step in (.005,.01,.025,.05,.1,.25,.5):
            for mode in ('stimulated','fixed_5uM'):
                pair = []
                for sign in (-1,1):
                    factor=np.exp(sign*step)
                    mat,leak = (factor,1.) if key=='mat' else (1.,factor)
                    r=case(mat,leak,mode)
                    rows.append(dict(design='log_step',mode=mode,mat=mat,leak=leak,hours=1,drive=3,**r))
                    pair.append(r)
                for metric in ('t25_h','t50_h','t75_h','t90_h','max_sampled_refill_uM_h','deficit_uM'):
                    elastic.append(dict(input=key,log_step=step,mode=mode,metric=metric,
                        elasticity=np.log(pair[1][metric]/pair[0][metric])/(2*step)))
    for factor in (.5,.8,1,1.2,2):
        # At the WT state, mat_v*c/(K+c)=(leak+fire)*v.
        # Scaling both mat_v and (leak+fire) preserves this equilibrium exactly.
        matched = (factor*(BASE.leak+BASE.fire)-BASE.fire)/BASE.leak
        for design,leak in [('fixed_baseline',matched),('fixed_loading_leak_ratio',factor),
                            ('loading_only',1.)]:
            for mode in ('stimulated','fixed_5uM'):
                rows.append(dict(design=design,mode=mode,mat=factor,leak=leak,hours=1,drive=3,
                                 **case(factor,leak,mode)))
    for hours in (.05,.25,1,2):
        for drive in (1.5,3,6):
            for mat,leak in ((1.,1.),(.8,1.),(1.2,1.),(1.,.8),(1.,1.2)):
                rows.append(dict(design='protocol',mode='stimulated',mat=mat,leak=leak,hours=hours,
                                 drive=drive,**case(mat,leak,'stimulated',hours,drive)))
    save('recovery.csv',rows)
    save('recovery_elasticities.csv',elastic)


if __name__ == '__main__':
    run()
