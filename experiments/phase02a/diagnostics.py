"""Post-freeze diagnostics. No new biological fit or altered acceptance threshold."""
import numpy as np
from scipy.optimize import least_squares

from neurogenesis.model import BASE, CDA, VDA
from .common import OUT, read, save
from .figure7 import digitized, simulate
from .h1 import effective, solve, steady
from .scenarios import KS, nominal


def run():
    target=digitized()
    fit=[]
    def residual(x):
        return [np.log(simulate(panel,scale=np.exp(x[0]),volume=np.exp(x[1]))/
                       target[panel,'WT']['paper_peak']) for panel in 'BC']
    for pixel in (-1,0,1):
        # Move the C apex one pixel holding B fixed to diagnose conditioning.
        base=target['C','WT']['paper_peak']
        target['C','WT']['paper_peak']=base+pixel*target['C','WT']['paper_uM_per_px']
        sol=least_squares(residual,np.log([.56,1]),bounds=(np.log([.15,.25]),np.log([2.,5.])),
                          gtol=1e-11,xtol=1e-11,ftol=1e-11)
        fit.append(dict(C_pixel_offset=pixel,drive=np.exp(sol.x[0]),Ve_over_Vc=np.exp(sol.x[1]),
                        rms_log_residual=np.sqrt(np.mean(sol.fun**2)),
                        jacobian_condition=np.linalg.cond(sol.jac),optimizer_status=sol.status))
        target['C','WT']['paper_peak']=base
    save('drive_volume_conditioning.csv',fit)
    rows=read(OUT/'h1_scenarios.csv')
    by_key={(float(r['k']),float(r['dat']),float(r['mat']),float(r['leak'])):r for r in rows}
    interactions=[]
    for k in KS:
        for mat in (.8,1,1.2):
            for leak in (.8,1,1.2):
                def t(coeff,d):
                    return float(by_key.get((coeff,d,mat,leak),{}).get('t50_h',np.nan))
                low,high=t(k,.5),t(k,1.5)
                rel=(high/low)/(t(0,1.5)/t(0,.5))
                interactions.append(dict(k=k,mat=mat,leak=leak,low_t50_h=low,high_t50_h=high,
                                         high_low_vs_k0=rel))
    save('h1_recovery_interactions.csv',interactions)
    rows=[]
    for k in KS:
        for dat in (.5,1,1.5):
            p=BASE._replace(dat_v=BASE.dat_v*dat)
            try:
                _,y=nominal(dat,1.,1.,k)
            except RuntimeError:
                continue
            for label,duration,fire in [('pulse',.3/3600,900),('sustained',1.,3.)]:
                sol=solve(y,duration,p._replace(fire=fire),k)
                factors=np.array([effective(v,p,k).mat_v/p.mat_v for v in sol.y.T])
                rows.append(dict(k=k,dat=dat,stimulus=label,duration_s=duration*3600,
                         resting_factor=effective(y,p,k).mat_v/p.mat_v,min_factor=min(factors),
                         max_factor=max(factors),floor_seen=any(factors==0),
                         min_concentration=sol.y.min(),max_pterin_drift=max(abs(sol.y[0]+sol.y[1]-360))))
    save('instantaneous_capacity.csv',rows)


if __name__=='__main__':
    run()
