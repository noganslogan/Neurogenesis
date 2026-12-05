"""Experimental NG-H1. All concentrations µM, time h. No fitted k."""
from functools import lru_cache

import numpy as np
from scipy.integrate import solve_ivp

from neurogenesis.model import BASE, CDA, derivative, equilibrium, seed


@lru_cache(maxsize=1)
def wt_flux():
    return BASE.loss_c * equilibrium()[CDA]


def bracket(y, p, k):
    return 1 - k * (p.loss_c*y[CDA]-wt_flux())/wt_flux()


def effective(y, p, k):
    if k == 0:
        return p
    return p._replace(mat_v=p.mat_v*max(0.,bracket(y,p,k)))


def rhs(t, y, p, k):
    return derivative(t, y, effective(y,p,k))


def solve(y, hours, p, k=0., method='BDF', **kwargs):
    options = dict(rtol=1e-9,atol=1e-12)
    options.update(kwargs)
    sol = solve_ivp(rhs,(0,hours),y,args=(p,k),method=method,**options)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def steady(p, k, initial=None, method='BDF'):
    y = seed(p) if initial is None else np.array(initial)
    # Screen sustained macroscopic oscillations before taking a long settling
    # segment. A censored trajectory supplies no equilibrium measurement.
    from scipy.signal import find_peaks
    from neurogenesis.model import VDA
    oscillatory_windows=0
    for duration in (2.,4.,8.,144.,144.,144.,144.,130.):
        sol=solve(y,duration,p,k,method)
        y=sol.y[:,-1]
        tail=sol.y[VDA,sol.t>duration/2]
        if len(find_peaks(tail,prominence=.05)[0])>=3:
            oscillatory_windows+=1
            if oscillatory_windows>=2:
                raise RuntimeError('Repeated >0.05 µM oscillations in two settling windows')
        else:
            oscillatory_windows=0
        if max(abs(np.array(rhs(0,y,p,k)))) < 1e-8:
            return y
    raise RuntimeError(f'After 720 h residual={max(abs(np.array(rhs(0,y,p,k)))):.9g} µM/h')


def spectral_abscissa(y, p, k):
    """Jacobian on the fixed total pterin plane. Largest real part, /h."""
    columns = []
    for idx in (0,2,3,4,5,6,7,8):
        step = np.zeros(9)
        step[idx] = max(abs(y[idx]),.001)*1e-5
        if idx==0:
            step[1] = -step[0]
        dif = np.subtract(rhs(0,y+step,p,k),rhs(0,y-step,p,k))/(2*step[idx])
        columns.append(np.delete(dif,1))
    return max(np.linalg.eigvals(np.array(columns).T).real)
