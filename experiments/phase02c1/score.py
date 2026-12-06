"""Predeclared scores; first crossings on sampled grids are resolution limited."""
from scipy.stats import norm
from matplotlib import pyplot as plt
from .trains import *

THRESH=(.1,1,5,10,20)


def table(name):
    return np.genfromtxt(OUT/name,names=True,delimiter=',',encoding='utf-8',dtype=None)


def first(mask,n):
    return n[mask][0] if np.any(mask) else np.nan


def flux_channels(y,q):
    j=fluxes(y.T,q)
    return dict(cda=y[:,CDA],vda=y[:,VDA],eda=y[:,EDA],
        gross=j['release']/3600,loading=q.mat_v*y[:,CDA]/(q.mat_k+y[:,CDA])/3600,
        leak=q.leak*y[:,VDA]/3600,recycling=j['DAT']/3600,synthesis=j['TH']/3600,
        cyt_loss=j['cda_loss']/3600,extra_cat=j['CATAB']/3600,removal=j['removal']/3600,
        feedback=q.auto_amp/(1+q.auto_weight*(y[:,EDA]/q.auto_ref)**q.auto_power)+q.auto_floor)


def chronology():
    arrays=[]
    starts=np.arange(1000)[:,None]
    t=(starts+GRID*.3).ravel()
    for f in (.6,1.4):
        y=np.load(OUT/f'states_control_{f}.npz')['states'][:,0].reshape(-1,9)
        # Additional early times are shared across both trajectories.
        fine=np.geomspace(1e-5,.00299,40)
        q=params(f)._replace(fire=900)
        dense=step(WT,q,.3,dense=True)[-1]
        arrays.append(flux_channels(np.vstack([y[:1],dense(fine)[:9].T,y[1:]]),q))
    t=np.r_[0,fine,t[1:]]
    rows=[]
    series={'time_s':t}
    for key,a in arrays[0].items():
        b=arrays[1][key]
        denominator={'cda':WT[CDA],'vda':WT[VDA],'eda':WT[EDA]}.get(key,abs(a))
        delta=b-a
        pct=100*delta/denominator
        series[key+'_low']=a
        series[key+'_high']=b
        series[key+'_delta']=delta
        series[key+'_pct']=pct
        for level in THRESH:
            rows.append(dict(channel=key,threshold_pct=level,first_sample_s=first(abs(pct)>=level,t)))
    np.savez_compressed(OUT/'chronology.npz',**series)
    save('chronology_thresholds.csv',rows)


def run():
    thresholds=[]
    summaries=[]
    fig,axes=plt.subplots(1,2,figsize=(11,4),constrained_layout=True)
    for label in SCHEDULE:
        a,b=[table(f'pulses_{label}_{f}.csv') for f in (.6,1.4)]
        n=a['pulse']
        delta=b['gross']-a['gross']
        pct=100*delta/a['gross']
        axes[0].plot(n,pct,label=label)
        summaries.append(dict(case=label,max_pct=max(pct),max_at=n[pct.argmax()],max_abs_uM=max(abs(delta)),
            max_abs_at=n[abs(delta).argmax()],end_pct=pct[-1],span_last100=np.ptp(pct[-100:]),
            first_negative=first(pct<0,n),local_maxima=sum(np.diff(np.sign(np.diff(pct)))<0),
            local_minima=sum(np.diff(np.sign(np.diff(pct)))>0)))
        for level in THRESH:
            thresholds.append(dict(case=label,observable='gross',threshold_pct=level,
                                   first_pulse=first(abs(pct)>=level,n)))
    detectors=[]
    for hz in (100,60,10):
        a,b=[table(f'detector_{f}.csv') for f in (.6,1.4)]
        n=a['n'][a['hz']==hz]
        lo,hi=[r['signal'][r['hz']==hz] for r in (a,b)]
        delta=hi-lo
        pct=100*delta/lo
        sd=.01*np.hypot(max(lo),max(hi))
        power=norm.cdf(abs(delta)/sd-norm.ppf(.95))
        rng=np.random.default_rng(20261206+hz)
        noisy=delta+rng.normal(0,sd,len(n))
        detectors.extend(dict(hz=hz,n=i,delta=d,relative_pct=r,noisy_delta=x,power=p)
                         for i,d,r,x,p in zip(n,delta,pct,noisy,power))
        for level in THRESH:
            thresholds.append(dict(case=str(hz),observable='detector',threshold_pct=level,
                                   first_pulse=first(abs(pct)>=level,n)))
            thresholds.append(dict(case=str(hz),observable='detector_and_power95',threshold_pct=level,
                                   first_pulse=first((abs(pct)>=level)&(power>=.95),n)))
    a,b=[table(f'recovery_{f}.csv') for f in (.6,1.4)]
    rr=[]
    for x,y in zip(a,b):
        ep=100*(y['eda']/x['eda']-1)
        gp=100*(y['challenge']/x['challenge']-1)
        rr.append(dict(prefix=x['n'],rest_s=x['rest_s'],eda_diff_pct=ep,challenge_diff_pct=gp,
                       matched_measured_but_different_challenge=abs(ep)<=1 and abs(gp)>=1))
    for n in (1,10,100,1000):
        z=[r for r in rr if r['prefix']==n]
        axes[1].semilogx(REST,[r['challenge_diff_pct'] for r in z],marker='o',label=str(n))
    axes[0].set(xlabel='Pulse number',ylabel='Gross release difference (% of low)')
    axes[0].legend()
    axes[1].set(xlabel='Rest before challenge (s)',ylabel='Challenge difference (% of low)')
    axes[1].legend(title='Prior pulses')
    fig.savefig(OUT/'divergence.png',dpi=150)
    save('schedule_summary.csv',summaries)
    save('thresholds.csv',thresholds)
    save('detector_power.csv',detectors)
    save('recovery_scores.csv',rr)
    chronology()


if __name__=='__main__':
    run()
