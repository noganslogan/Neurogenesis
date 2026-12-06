"""Full train records, recovery branches and detector series."""
import gzip
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
from scipy.signal import lfilter

from .engine import *


SCHEDULE={'control':(900,1.),'weak':(450,1.),'short_gap':(900,.5),'long_gap':(900,3.)}
GRID=np.array([0,.01,.1,.5,1.])


def train(item):
    label,f=item
    drive,interval=SCHEDULE[label]
    p=params(f)
    y=WT.copy()
    records=[]
    traces=[]
    branches=[]
    millisecond=[]
    for n in range(1,1001):
        for active,duration in [(True,.3),(False,interval-.3)]:
            q=p._replace(fire=drive) if active else p
            y,total,err,minimum,dense=step(y,q,duration,dense=True)
            samples=dense(GRID*duration)
            traces.append(samples[:9].T)
            if label=='control':
                millisecond.append(dense(np.arange(round(duration*1000))*.001)[EDA])
            if active:
                records.append(dict(pulse=n,gross=total,eda_offset=y[EDA],cda_offset=y[CDA],
                                    vda_offset=y[VDA],onset_release=q.fire*samples[VDA,0]/3600,
                                    pulse_balance_error=err,min_pulse_state=minimum))
                if label=='control' and n in PREFIX:
                    origin=y.copy()
                    for t in REST:
                        rested=step(origin,p,t)[0]
                        challenged,amount,*_=step(rested,p._replace(fire=900),.3)
                        branches.append(dict(factor=f,n=n,rest_s=t,eda=rested[EDA],cda=rested[CDA],
                            vda=rested[VDA],max_relative_state_error=max(abs(rested/WT-1)),
                            challenge=amount,relative_challenge_error=amount/records[0]['gross']-1))
            else:
                records[-1].update(gap_balance_error=err,min_gap_state=minimum)
    tag=f'{label}_{f}'
    save('pulses_'+tag+'.csv',records)
    # Shape (pulse, phase, sample within phase, state). Lossless float64.
    np.savez_compressed(OUT/('states_'+tag+'.npz'),states=np.array(traces).reshape(1000,2,len(GRID),9),
                        fractional_times=GRID,phase_seconds=[.3,interval-.3])
    if branches:
        save('recovery_'+str(f)+'.csv',branches)
        e=np.concatenate(millisecond)
        t=np.arange(len(e))*.001
        readings=[]
        for hz,tau,kd,delay in [(100,0,np.inf,0),(60,.02,2,.01),(10,.1,1,.05)]:
            x=np.interp(t-delay,t,e,left=WT[EDA])
            x=x if np.isinf(kd) else x/(kd+x)
            x-=x[0]
            if tau:
                a=np.exp(-.001/tau)
                x=lfilter([1-a],[1,-a],x)
            # Fixed scheduled sample nearest to pulse offset (0.3 s at all three rates).
            scheduled=np.arange(1000)+round(.3*hz)/hz
            readings.extend(dict(hz=hz,n=n,signal=v) for n,v in enumerate(np.interp(scheduled,t,x),1))
        save('detector_'+str(f)+'.csv',readings)
    return tag


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        for key in pool.map(train,product(SCHEDULE,(.6,1.4))):
            print(key,flush=True)
