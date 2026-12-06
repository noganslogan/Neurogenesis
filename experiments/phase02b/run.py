"""Best terminal trajectories, with gross and net flux integrals on separate channels."""
import csv
import gzip
import os
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from neurogenesis.model import BASE, CDA, VDA, EDA, derivative, equilibrium, fluxes
from neurogenesis.discrepancy import volume_derivative, volume_equilibrium

OUT = Path(os.getenv("NG02B_OUT", "results/phase-0.2B"))
OUT.mkdir(parents=True, exist_ok=True)
WT = equilibrium()
KEYS = ("release","DAT","CATAB","removal","TH","cda_loss","MAT")


def save(name, rows):
    with (OUT/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def simulate(p, y, segments, volume=1., method="LSODA"):
    """Segments are (seconds, absolute firing coefficient per hour). Vv=Vc=1."""
    state=np.r_[y,0.,0.,0.]
    chunks=[]
    start=0.
    for duration,fire in segments:
        q=p._replace(fire=fire)
        def rates(t,z):
            j=fluxes(z[:9],q)
            d=derivative(t,z[:9],q) if volume==1 else volume_derivative(t,z[:9],q,1,volume)
            sinks=j["DAT"]+j["CATAB"]+j["removal"]
            return np.r_[d,j["release"],sinks,(z[EDA]-y[EDA])*3600]/3600
        times=np.unique(np.r_[0,np.geomspace(min(1e-5,duration),duration,45),
                              np.linspace(0,duration,81)])
        sol=solve_ivp(rates,(0,duration),state,t_eval=times,method=method,rtol=1e-8,atol=1e-12)
        if not sol.success:
            raise RuntimeError(sol.message)
        states=sol.y.T
        j=fluxes(sol.y[:9],q)
        cols=[np.broadcast_to(j[key],len(times))/3600 for key in KEYS]
        chunks.append(np.column_stack((start+times,states[:,[CDA,VDA,EDA,9,10,11]],*cols)))
        state=states[-1]
        start+=duration
    return chunks


HEADER="s cda vda eda cumulative_release cumulative_sinks excess_auc release DAT CATAB removal TH cda_loss MAT".split()


def measures(chunks,volume=1):
    stim=np.concatenate(chunks[:-1])
    post=chunks[-1]
    t,c,v,e,gross,sinks,auc,release,dat,cat,rem,*_=stim.T
    baseline=e[0]
    i=e.argmax()
    peak=e[i]-baseline
    slope=release/volume-dat-cat-rem
    allrows=np.concatenate(chunks)
    residual=allrows[:,3]-baseline-allrows[:,4]/volume+allrows[:,5]
    result=dict(basal_e=baseline,basal_v=v[0],initial_release=release[0],initial_slope=slope[0],
                max_release=max(release),max_slope=max(slope),gross=gross[-1],excess_peak=peak,
                tpeak=t[i],auc_stim=auc[-1],auc_full=post[-1,6],depletion=v[0]-v[-1],
                recovery_deficit_end=v[0]-post[-1,2],max_balance_error=max(abs(residual)))
    for f in (.1,.5,.9):
        idx=np.flatnonzero(e>=baseline+f*peak)[0]
        result[f'rise{int(f*100)}_s']=np.interp(baseline+f*peak,e[max(0,idx-1):idx+1],t[max(0,idx-1):idx+1])
    half=(post[0,3]+baseline)/2
    ix=np.flatnonzero(post[:,3]<=half)
    result['post_half_excess_s']=np.nan
    if len(ix) and ix[0]>0:
        pair=post[ix[0]-1:ix[0]+1][::-1]
        result['post_half_excess_s']=np.interp(half,pair[:,3],pair[:,0])-post[0,0]
    return result


def pulse(p=BASE,y=WT,fire=900,width=.3,volume=1,method="LSODA"):
    return simulate(p,y,[(width,fire),(30,p.fire)],volume,method)


def run():
    cases={}
    def add(label,chunks,vol=1):
        cases[label]=(chunks,vol)
    ref=measures(pulse())
    for d in (.03,.3,3):
        strength=brentq(lambda f:measures(pulse(fire=f,width=d))['gross']-ref['gross'],1,20000)
        add(f'A_{d}',pulse(fire=strength,width=d))
    for f in (90,450,900):
        add(f'B_{f}',pulse(fire=f))
    for scale in (0,.5,1,1.5):
        p=BASE._replace(dat_v=BASE.dat_v*scale)
        add(f'DATacute_{scale}',pulse(p))
        f=brentq(lambda f:measures(pulse(p,fire=f))['excess_peak']-ref['excess_peak'],10,2000)
        add(f'C_{scale}',pulse(p,fire=f))
    for scale in (.6,1.,1.4):
        # Modify synthesis capacity and DAT, solve loading capacity for the EDA constraint.
        p=BASE._replace(dat_v=BASE.dat_v*scale,th_v=BASE.th_v*scale)
        mat=brentq(lambda m:equilibrium(p._replace(mat_v=m))[EDA]-WT[EDA],500,25000)
        p=p._replace(mat_v=mat)
        add(f'D_{scale}',pulse(p,equilibrium(p)))
        p=BASE._replace(mat_v=BASE.mat_v*scale,leak=(BASE.leak+BASE.fire)*scale-BASE.fire)
        schedule=[(.3,900),(.7,1)]*9+[(.3,900),(30,1)]
        add(f'E_{scale}',simulate(p,equilibrium(p),schedule))
    for name,segments in [('uniform',[(60,10)]),('burst',[(6,91),(54,1)]),
                          ('intermittent',[(1,91),(9,1)]*6)]:
        add('F_'+name,simulate(BASE,WT,segments+[(60,1)]))
    for vol in (.5,2.):
        y,_=volume_equilibrium(BASE,1,vol)
        add(f'volume_{vol}',pulse(y=y,volume=vol),vol)
    rows=[]
    with gzip.open(OUT/'traces.csv.gz','wt',newline='') as handle:
        writer=csv.writer(handle)
        writer.writerow(['case','segment',*HEADER])
        for label,(chunks,vol) in cases.items():
            rows.append(dict(case=label,**measures(chunks,vol)))
            for seg,chunk in enumerate(chunks):
                writer.writerows([label,seg,*[format(v,'.9g') for v in row]] for row in chunk)
    save('cases.csv',rows)
    print('Cases',len(rows),'largest extracellular balance error',max(r['max_balance_error'] for r in rows))
    from matplotlib import pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(11,3.4),constrained_layout=True)
    for label in ('C_0','C_0.5','C_1','C_1.5'):
        z=np.concatenate(cases[label][0])
        for ax,i,title in zip(axes,(7,3,8),('Gross release (µM/s)','Extracellular DA (µM)','DAT uptake (µM/s)')):
            ax.plot(z[:,0],z[:,i],label=label)
            ax.set(xlim=(0,1.5),xlabel='Time (s)',ylabel=title)
    axes[0].legend(fontsize=8)
    fig.savefig(OUT/'fluxes.png',dpi=140)


if __name__=='__main__':
    run()
