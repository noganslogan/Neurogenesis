"""Local derivatives, acute versus equilibrated sweeps and measurement ambiguity."""
import itertools
import numpy as np
from scipy.signal import lfilter

from neurogenesis.model import BASE, equilibrium
from .run import WT, pulse, measures, simulate, save


def outputs(p,y):
    chunks=pulse(p,y)
    m=measures(chunks)
    # Repeated and sustained outputs use their own forcing and recovery windows.
    train=simulate(p,y,[(.3,900),(.7,p.fire)]*4+[(.3,900),(60,p.fire)])
    sustained=simulate(p,y,[(60,3*p.fire),(600,p.fire)])
    return dict(rest_v=y[5],rest_e=y[6],onset=m['initial_release'],peak=m['excess_peak'],
                clearance=m['post_half_excess_s'],sustained=sustained[0][-1,4],
                last_pulse=train[-2][-1,4]-train[-2][0,4],
                recovery_fraction=(sustained[-1][-1,2]-sustained[0][-1,2])/
                                  (y[5]-sustained[0][-1,2]))


def run():
    rows=[]
    effects=[]
    for name in BASE._fields:
        for mode in ('acute','equilibrated'):
            plusminus=[]
            for sign in (-1,1):
                p=BASE._replace(**{name:getattr(BASE,name)*np.exp(.02*sign)})
                y=WT if mode=='acute' else equilibrium(p)
                plusminus.append(outputs(p,y))
                if mode=='equilibrated':
                    stim=pulse(p,y)[0]
                    effects.append(dict(parameter=name,sign=sign,**{
                        f'release_{t:g}s':np.interp(t,stim[:,0],stim[:,7]) for t in (0,.001,.01,.1,.3)}))
            for metric in plusminus[0]:
                a,b=[r[metric] for r in plusminus]
                rows.append(dict(parameter=name,mode=mode,metric=metric,minus=a,plus=b,
                    elasticity=np.log(b/a)/.04 if min(a,b)>0 else np.nan))
    save('local.csv',rows)
    save('early.csv',effects)
    sweep=[]
    for mat,dat in itertools.product((.5,1,2),repeat=2):
        p=BASE._replace(mat_v=BASE.mat_v*mat,dat_v=BASE.dat_v*dat)
        sweep.append(dict(mat=mat,dat=dat,**outputs(p,equilibrium(p))))
    save('interaction.csv',sweep)


def observation():
    rows=[]
    sensitivity=[]
    for hz,tau,kd,delay in [(100,0,np.inf,0),(10,.1,1.,.05),(60,.02,2.,.01)]:
        def observe(scale,capacity):
            p=BASE._replace(dat_v=BASE.dat_v*capacity)
            z=np.concatenate(pulse(p,WT,900*scale))
            t=np.arange(0,4.001,.001)
            e=np.interp(t-delay,z[:,0],z[:,3],left=WT[6])
            sig=e if np.isinf(kd) else e/(kd+e)
            sig=sig-sig[0]
            if tau:
                a=np.exp(-.001/tau)
                sig=lfilter([1-a],[1,-a],sig)
            sample=np.arange(0,4+1e-9,1/hz)
            return sample,np.interp(sample,t,sig)
        t,base=observe(1,1)
        J=np.array([(observe(np.exp(.01),1)[1]-observe(np.exp(-.01),1)[1])/.02,
                    (observe(1,np.exp(.01))[1]-observe(1,np.exp(-.01))[1])/.02]).T
        sv=np.linalg.svd(J/base.max(),compute_uv=False)
        sensitivity.append(dict(hz=hz,tau_s=tau,Kd_uM=kd,delay_s=delay,largest=sv[0],
                                smallest=sv[1],condition=sv[0]/sv[1],peak_only_rank=1))
        rng=np.random.default_rng(20261206)
        noisy=base+rng.normal(0,.01*base.max(),len(base))
        rows.extend(dict(hz=hz,tau_s=tau,Kd_uM=kd,delay_s=delay,s=time,signal=x,noisy=v)
                    for time,x,v in zip(t,base,noisy))
    save('detectors.csv',rows)
    save('identifiability.csv',sensitivity)


if __name__=='__main__':
    observation()
    run()
