"""Preregistered NG-H1 scenarios, competing mechanisms and branch checks."""
from functools import lru_cache
from itertools import product

import numpy as np
from scipy.integrate import trapezoid
from scipy.optimize import brentq

from neurogenesis.model import BASE, CDA, EDA, LDOPA, VDA, equilibrium, fluxes, seed
from neurogenesis.protocols import SEC
from .common import save
from .h1 import bracket, effective, rhs, solve, spectral_abscissa, steady, wt_flux
from .recovery import crossing, recover

KS = (0,.05,.1,.25,.5,1.,2.,4.)
DAT = np.arange(0,3.01,.25)


@lru_cache(maxsize=None)
def nominal(dat,mat,leak,k):
    p=BASE._replace(dat_v=BASE.dat_v*dat,mat_v=BASE.mat_v*mat,leak=BASE.leak*leak)
    if k and not any(spectral_abscissa(z,p,k)<0 for z in roots(p,k)):
        raise RuntimeError('No locally stable equilibrium in physical scalar-root scan')
    return p,steady(p,k)


def metrics(y,p,k):
    q = effective(y,p,k)
    j = fluxes(y,q)
    t = np.linspace(0,.3/SEC,101)
    stim = solve(y,t[-1],p._replace(fire=900),k,t_eval=t)
    r = recover(y,p,k)
    return dict(cda_uM=y[CDA],eda_uM=y[EDA],vda_uM=y[VDA],synthesis_uM_h=j['TH'],
                dat_uM_h=j['DAT'],catabolic_uM_h=j['cda_loss'],mat_capacity_uM_h=q.mat_v,
                raw_bracket=bracket(y,p,k),release_uM=trapezoid(900*stim.y[VDA],t),
                peak_excess_uM=max(stim.y[EDA])-y[EDA],
                residual=max(abs(np.array(rhs(0,y,p,k)))),max_real_eigen_h=spectral_abscissa(y,p,k),
                **r)


def wt_bench(k):
    y = equilibrium()
    bolus = y.copy()
    bolus[EDA] *= 10
    ev = crossing(EDA,5.5*y[EDA],-1)
    b = solve(bolus,20/SEC,BASE,k,events=ev)
    # Stop at the EDA event. L-DOPA decays many orders of magnitude before it.
    from scipy.integrate import solve_ivp
    def block(t,z):
        state=z.copy()
        state[LDOPA]=np.exp(z[LDOPA])
        rates=rhs(t,state,BASE._replace(th_v=0),k)
        rates[LDOPA]=-BASE.aadc_v/(BASE.aadc_k+state[LDOPA])
        return rates
    z = y.copy()
    z[LDOPA] = np.log(z[LDOPA])
    block_event=crossing(EDA,.5*y[EDA],-1)
    block_event.terminal=True
    s=solve_ivp(block,(0,24),z,method='BDF',rtol=1e-9,atol=1e-12,events=block_event)
    if not s.success:
        raise RuntimeError(s.message)
    def first(sol,scale):
        times=sol.t_events[0]
        return times[0]*scale if len(times) else np.nan
    try:
        seed_displacement=max(abs(nominal(1,1,1,k)[1]-y))
    except RuntimeError:
        seed_displacement=np.nan
    row=dict(k=k,wt_fixed_residual=max(abs(np.array(rhs(0,y,BASE,k)))),
             wt_seed_displacement_uM=seed_displacement,
             fixed_max_real_eigen_h=spectral_abscissa(y,BASE,k),
             bolus_half_s=first(b,SEC),th_block_half_min=first(s,60))
    for name,drive in [('B',900),('C',90)]:
        stim=solve(y,.3/SEC,BASE._replace(fire=drive),k)
        post=solve(stim.y[:,-1],2/SEC,BASE,k)
        row['peak_'+name]=max(stim.y[EDA].max(),post.y[EDA].max())
    return row


def scalar_state(c,p,k):
    """Eliminate balances on BH2+BH4=360. Return state and TH mismatch."""
    capacity = p.mat_v*max(0,1-k*(p.loss_c*c/wt_flux()-1))
    v = capacity*c/((p.mat_k+c)*(p.fire+p.leak))
    def balance(e):
        return e*(p.dat_v/(p.dat_k+e)+p.cat_v/(p.cat_k+e)+p.remove)-p.fire*v
    e = brentq(balance,0,1+p.fire*v/p.remove,xtol=1e-16)
    cat = p.cat_v*e/(p.cat_k+e)
    demand = p.loss_c*c + cat + p.remove*e
    ratio = p.pool_in/(p.pool_out+p.loss_p)
    ty = (p.tyrin_v*p.blood/(p.tyrin_k+p.blood)-demand)/(p.loss_t+p.loss_p*ratio)
    def drr(b):
        return (p.drr_f*(b/(p.drr_k2+b))*p.nadph/(p.drr_kred+p.nadph)
                -p.drr_b*((360-b)/(p.drr_k4+360-b))*p.nadp/(p.drr_kox+p.nadp)-demand)
    if drr(360)<0 or ty<=0 or demand>=p.aadc_v:
        return None,np.nan
    b = brentq(drr,0,360)
    state = np.array([b,360-b,ty,p.aadc_k*demand/(p.aadc_v-demand),c,v,e,
                      (p.loss_c*c+cat)/p.loss_h,ratio*ty])
    return state,fluxes(state,p)['TH']-demand


@lru_cache(maxsize=None)
def roots(p,k):
    # Demand >= loss_c*c and DRR cannot exceed its maximal forward rate.
    upper=p.drr_f*p.nadph/(p.drr_kred+p.nadph)/p.loss_c
    grid=np.unique(np.r_[np.linspace(0,upper,501),wt_flux()/p.loss_c])
    vals=[scalar_state(c,p,k)[1] for c in grid]
    found=[]
    for a,b,va,vb in zip(grid,grid[1:],vals,vals[1:]):
        if np.isfinite(va+vb) and va*vb<=0:
            c=brentq(lambda x:scalar_state(x,p,k)[1],a,b,xtol=1e-13)
            if not found or abs(c-found[-1][CDA])>1e-7:
                found.append(scalar_state(c,p,k)[0])
    return found


def run():
    rows,branches,starts,bench,comp=[],[],[],[],[]
    failures=[]
    for k in KS:
        print('Beginning k',k,flush=True)
        bench.append(wt_bench(k))
        design = {(dat,1.,1.) for dat in DAT}
        design.update(product((.5,1.,1.5),(.8,1.,1.2),(.8,1.,1.2)))
        for dat,mat,leak in sorted(design):
            p=BASE._replace(dat_v=BASE.dat_v*dat,mat_v=BASE.mat_v*mat,leak=BASE.leak*leak)
            for state in roots(p,k):
                branches.append(dict(k=k,dat=dat,mat=mat,leak=leak,cda=state[CDA],vda=state[VDA],eda=state[EDA],
                    bracket=bracket(state,p,k),max_real_eigen_h=spectral_abscissa(state,p,k),
                    residual=max(abs(np.array(rhs(0,state,p,k))))))
            try:
                _,y=nominal(dat,mat,leak,k)
                rows.append(dict(k=k,dat=dat,mat=mat,leak=leak,**metrics(y,p,k)))
            except RuntimeError as exc:
                failures.append(dict(k=k,dat=dat,mat=mat,leak=leak,stage='nominal',detail=str(exc)))
                continue
            if mat==leak==1 and dat in (0.,1.,1.5,3.):
                for cf,vf,method in ((.5,2.,'BDF'),(4.,.1,'BDF'),(1.,1.,'Radau')):
                    z=seed(p)
                    z[CDA]*=cf
                    z[VDA]*=vf
                    try:
                        endpoint=steady(p,k,z,method)
                    except RuntimeError as exc:
                        failures.append(dict(k=k,dat=dat,mat=mat,leak=leak,stage=f'{method}-{cf}-{vf}',detail=str(exc)))
                        continue
                    starts.append(dict(k=k,dat=dat,cda_seed_factor=cf,vda_seed_factor=vf,
                        method=method,final_vda=endpoint[VDA],final_cda=endpoint[CDA],
                        max_delta_from_base_seed=max(abs(endpoint-y))))
            if mat==leak==1 and dat in (.5,1.,1.5):
                slow=metrics(y,effective(y,p,k),0.)
                comp.append(dict(scenario='capacity_frozen_during_stimulation',k=k,dat=dat,
                                 mat=effective(y,p,k).mat_v/BASE.mat_v,observation_gain=1.,**slow))
        save('h1_scenarios.csv',rows)
        save('h1_roots.csv',branches)
        save('h1_initial_conditions.csv',starts)
        save('h1_wt_dynamics.csv',bench)
        if failures:
            save('h1_failures.csv',failures)
    for mat,gain in ((.8,1.),(.5,1.),(1.,.6),(1.,.7)):
        p,y=nominal(1.5,mat,1.,0.)
        m=metrics(y,p,0.)
        comp.append(dict(scenario='static_TG_capacity' if gain==1 else 'terminal_observation',
                         k=0,dat=1.5,mat=mat,observation_gain=gain,**m))
    for row in comp:
        row['observed_peak_proxy_uM']=row['peak_excess_uM']*row['observation_gain']
    save('h1_scenarios.csv',rows)
    save('h1_roots.csv',branches)
    save('h1_initial_conditions.csv',starts)
    save('h1_wt_dynamics.csv',bench)
    save('h1_competitors.csv',comp)
    score(rows,bench)
    print('Scenarios',len(rows),'scalar roots',len(branches),'alternative starts',len(starts))


def score(rows,bench):
    verdicts=[]
    for b in bench:
        k=b['k']
        group={r['dat']:r for r in rows if r['k']==k and r['mat']==r['leak']==1}
        group={d:group.get(d,dict(vda_uM=np.nan,t50_h=np.nan,eda_uM=np.nan)) for d in DAT}
        wt=group[1.]['vda_uM']
        p1=wt>1e-6 and max(group[1.5]['vda_uM'],group[0]['vda_uM'])<.99*wt
        maxima=[d for d in DAT[1:-1] if all(np.isfinite(group[v]['vda_uM']) for v in (d,d-.25,d+.25,0,3)) and group[d]['vda_uM']-
                max(group[v]['vda_uM'] for v in (d-.25,d+.25,0,3))>.01*wt and wt>1e-6]
        p3=(b['wt_seed_displacement_uM']<1e-6 and b['fixed_max_real_eigen_h']<0
            and abs(b['th_block_half_min']-160)<.5 and abs(b['bolus_half_s']-.067)<.0005
            and all(abs(b['peak_'+panel]/bench[0]['peak_'+panel]-1)<.01 for panel in 'BC'))
        ratio=group[1.5]['t50_h']/group[.5]['t50_h']
        if k==0:
            ref_ratio=ratio
        verdicts.append(dict(k=k,P1=p1,P2_grid_maxima=' '.join(map(str,maxima)),
                             P3=p3,P4_ratio_relative_to_reference=ratio/ref_ratio,
                             high_low_half_ratio=ratio,TG_eda_nM=group[1.5]['eda_uM']*1000,
                             P4=ratio>=1.1*ref_ratio if np.isfinite(ratio) else 'undefined'))
    save('h1_predictions.csv',verdicts)
    for v in verdicts:
        print(v)


if __name__=='__main__':
    run()
