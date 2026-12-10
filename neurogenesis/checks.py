"""Independent steady-state reduction and numerical benchmarks.

KNOWN LIMITATION (documentation only, 2026-12-10 audit; logic unchanged):
``reduced_equilibrium()`` below is an AUXILIARY, nominal-point cross-check
of the ODE equilibrium in ``model.py`` — it is NOT a general algebraic
solver. In the auditor's executed cross-check (docs/release/AUDIT_REPORT.md
section 3.2) it agreed with the ODE equilibrium at DAT fractions 1.5, 1.0
and 0.5 but FAILED at DAT fraction 0.0 (DAT-/-), raising
``ValueError: f(a) and f(b) must have different signs`` in the redox
``brentq`` bracket. It also hard-codes the pterin total (``total=360.``),
uses a cytosolic-DA bracket commented "valid for the nominal model checked
here", assumes ``remove > 0`` for the extracellular bracket, and contains
an unguarded singularity at ``q = aadc_v``. Do not cite it as covering
DAT 0.0 or non-nominal parameters; the separately transcribed
``experiments/phase03/independent_equilibrium.py`` covers all four
genotypes.
"""
import csv
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from .model import BASE, EDA, derivative, equilibrium, fluxes, integrate, seed
from .protocols import SEC, pulse


def reduced_equilibrium(p=BASE, total=360.):
    """Eliminate balances analytically. Only cDA and the cofactor partition need roots.

    Auxiliary nominal-point cross-check only — see the module docstring for
    its known limitations, including failure at DAT fraction 0.0.
    """
    v_in=p.tyrin_v*p.blood/(p.tyrin_k+p.blood)
    pool_ratio=p.pool_in/(p.pool_out+p.loss_p)
    def algebra(c):
        v=p.mat_v*c/((p.mat_k+c)*(p.leak+p.fire))
        release=p.fire*v
        def extracellular(e):
            return (p.dat_v*e/(p.dat_k+e) + p.cat_v*e/(p.cat_k+e) + p.remove*e - release)
        e=brentq(extracellular,0,1+release/p.remove,xtol=1e-16)
        cat=p.cat_v*e/(p.cat_k+e)
        q=p.loss_c*c+cat+p.remove*e
        tyr=(v_in-q)/(p.loss_t+p.loss_p*pool_ratio)
        def redox(b2):
            return (p.drr_f*b2/(p.drr_k2+b2)*p.nadph/(p.drr_kred+p.nadph)
                    - p.drr_b*(total-b2)/(p.drr_k4+total-b2)*p.nadp/(p.drr_kox+p.nadp))
        b2=brentq(lambda b:redox(b)-q,0,total)
        b4=total-b2
        ld=p.aadc_k*q/(p.aadc_v-q)
        y=np.array([b2,b4,tyr,ld,c,v,e,(p.loss_c*c+cat)/p.loss_h,pool_ratio*tyr])
        return y,fluxes(y,p)['TH']-q
    # Bracket valid for the nominal model checked here.
    c=brentq(lambda c:algebra(c)[1],.1,7.,xtol=1e-13)
    return algebra(c)[0]


def benchmarks():
    y=equilibrium()
    closed=reduced_equilibrium()
    rows=[('equilibrium','max difference vs independent balance reduction','uM',max(abs(y-closed))),
          ('equilibrium','max absolute derivative','uM/h',max(abs(np.array(derivative(0,y)))))]
    times=np.linspace(0,2,301)
    perturbed=seed()
    perturbed[EDA]*=50
    ref=integrate(perturbed,2.,method='Radau',rtol=1e-11,atol=1e-14,t_eval=times).y
    for tol in [1e-6,1e-8,1e-9,1e-10]:
        yy=integrate(perturbed,2.,rtol=tol,atol=tol*1e-3,t_eval=times).y
        rows.append((f'BDF rtol={tol:g}','max trajectory difference vs Radau','uM',np.abs(yy-ref).max()))
        rows.append((f'BDF rtol={tol:g}','max extracellular difference vs Radau','uM',np.abs(yy[EDA]-ref[EDA]).max()))
    hi,long=pulse(y,BASE,900,method='Radau',rtol=1e-11,atol=1e-14)
    t,yy=pulse(y,BASE,900)
    rows.extend([('Fig 7B WT','max pulse difference vs tight Radau','uM',abs(long-yy).max()),
                 ('Fig 7B WT','peak difference vs tight Radau','uM',abs(max(yy[EDA])-max(long[EDA]))),
                 ('Fig 7B WT','max pterin drift','uM',max(abs(yy[0]+yy[1]-360))),
                 ('Fig 7B WT','minimum sampled concentration','uM',np.min(yy))])
    # Record the untransformed result as a diagnostic; never clip its output.
    for name,scale in [('TG',1.5),('WT',1),('HET',.5),('KO',0)]:
        g=BASE._replace(dat_v=BASE.dat_v*scale)
        yy=integrate(equilibrium(g),4.,g._replace(th_v=0.),t_eval=np.linspace(0,4,401)).y
        rows.append(('linear L-DOPA, block '+name,'minimum L-DOPA','uM',yy[3].min()))
    # Vary each missing 2009 boundary condition by ±20%, a numerical sensitivity
    # probe. These alternatives are not biological uncertainty bounds.
    for key in ['nadph','nadp']:
        for factor in [.8,1.2]:
            h=BASE._replace(**{key:getattr(BASE,key)*factor})
            v=equilibrium(h)
            for state,value in [('bh2',v[0]),('eda',v[EDA])]:
                rows.append((f'{key} x{factor}',state,'uM',value))
    return rows


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('results'))
    out=parser.parse_args().out
    out.mkdir(exist_ok=True,parents=True)
    with (out/'numerics.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['case','metric','unit','value'])
        w.writerows(benchmarks())
