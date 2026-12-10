"""Phase 0.6 engine: the four-stimulation schedule on the unchanged reference model, the exocytotic
extension C4 as a wrapper, and the two-state subsystem that carries the extension's calibrations.

Every reference arm is the Best (2009) model of `neurogenesis.model` with some printed `Params` values
replaced, so no reference equation is added or changed. Time is in seconds, amounts in uM-equivalent of
the model's normalized common volume with equal compartment weights (a change of concentration equals a
change of amount); `derivative` returns per-hour rates and is divided by 3600 here.

Algebra of the wrapper (experiments/phase06/PROTOCOL.md)::

    R_rest = fire0 V                                 reference, unchanged
    R_ev   = s h rho f V          [uM/s]             events/s = N rho h s;  per event f V/N
    fire(t) [1/h] = fire0 + 3600 s h rho f
    d rho/dt = -q s h rho + (1 - rho)/tau_p          availability, rho(0) = 1
    d x/dt   = eps s - (x - x0)/tau_s                pore state,   f = 1/(1 + exp(-x)), x(0) = x0
    h        = (m - 1) fire0 / (3600 F1C)  x kappa   [1/s], F1C = 0.56, fire0 in 1/h

R_ev moves amount from V to E at equal weights, so d(C + V + E)/dt = AADC - cda_loss - CATAB - removal
holds as printed and rho, x carry no dopamine. rho and x do not depend on V, C or E, so the event
quantities are properties of the two-state subsystem alone.
"""
import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from experiments.phase05.engine import NumericalFailure
from experiments.phase06 import protocol_constants as K
from experiments.phase06.arms import lesion_params
from neurogenesis.model import BASE, CDA, EDA, VDA, derivative, equilibrium, fluxes

__all__ = ['NumericalFailure', 'Unreachable', 'ExtCond', 'hazard', 'logit', 'sigmoid', 'rest_state',
           'run_schedule', 'subsystem_closed', 'subsystem_ode', 'solve_x0', 'solve_pore', 'rest_integrate']

HOUR = 3600.
FIRE0 = BASE.fire                    # printed resting fire rate, per hour
F1C = K.FRACTION_1['C']
SOLVER = dict(K.SOLVER)
GL_X, GL_W = np.polynomial.legendre.leggauss(48)


class Unreachable(RuntimeError):
    """A calibration target lies outside its bounds."""


def logit(f):
    return math.log(f / (1. - f))


def sigmoid(x):
    return 1. / (1. + math.exp(-x))


@dataclass(frozen=True)
class ExtCond:
    """Extension parameters of one condition. q = 0 switches availability off, eps = 0 the pore dynamics."""
    q: float
    tau_p: float
    tau_s: float
    eps: float
    x0: float
    kappa: float = 1.


def hazard(m, kappa=1., fire0=FIRE0):
    """Fusion hazard per available vesicle, 1/s, so that the initial evoked rate is (m - 1) fire0 V."""
    return (m - 1.) * fire0 * kappa / (HOUR * F1C)


# ------------------------------------------------------------------------------------ resting states

@lru_cache(maxsize=None)
def _rest(lesion_items):
    p = lesion_params(dict(lesion_items))
    y = equilibrium(p)
    residual = float(np.max(np.abs(derivative(0., y, p))))
    return y, residual


def rest_state(lesion):
    """(equilibrium, absolute rate residual) of a lesion dict, cached."""
    return _rest(tuple(sorted((k, float(v)) for k, v in lesion.items())))


# ------------------------------------------------------------------------------------ right-hand sides

def _external(j):
    return j['AADC'] - j['cda_loss'] - j['CATAB'] - j['removal']


def rhs_ref(t, z, p, fire_hr):
    """Nine states, evoked gross release, external flux. fire_hr replaces the printed fire."""
    y = z[:9]
    q = p._replace(fire=fire_hr)
    dy = np.asarray(derivative(t, y, q)) / HOUR
    out = np.empty(11)
    out[:9] = dy
    out[9] = (fire_hr - p.fire) * y[VDA] / HOUR
    out[10] = _external(fluxes(y, q)) / HOUR
    return out


def rhs_ext(t, z, p, s, ext, h):
    """Nine states, rho, x, then accumulators G, Ebar, W, external; s is the window indicator."""
    y = z[:9]
    rho, x = z[9], z[10]
    f = 1. / (1. + math.exp(-x))
    rate = s * h * rho
    q = p._replace(fire=p.fire + HOUR * rate * f)
    out = np.empty(15)
    out[:9] = np.asarray(derivative(t, y, q)) / HOUR
    out[9] = -ext.q * rate + (1. - rho) / ext.tau_p
    out[10] = ext.eps * s - (x - ext.x0) / ext.tau_s
    out[11] = rate * f * y[VDA]
    out[12] = rate
    out[13] = rate * f
    out[14] = _external(fluxes(y, q)) / HOUR
    return out


def _check(sol, y_start, ext_index, rho_index=None):
    """Balance and positivity of one segment; raises NumericalFailure."""
    balance = (np.sum(sol.y[[CDA, VDA, EDA]], axis=0) - np.sum(y_start[[CDA, VDA, EDA]]) - sol.y[ext_index])
    err = float(np.max(np.abs(balance)))
    minimum = float(sol.y[:9].min())
    bad = err > K.BALANCE_TOL or minimum < K.STATE_MIN_TOL
    if rho_index is not None:
        rho = sol.y[rho_index]
        bad = bad or rho.min() < -1e-9 or rho.max() > 1. + 1e-9
    if bad:
        raise NumericalFailure(f'balance {err:.3g} minimum {minimum:.3g}')
    return err, minimum


def _segment_ref(y, p, fire_hr, duration, method, rtol, atol):
    z0 = np.r_[y, 0., 0.]
    sol = solve_ivp(rhs_ref, (0., duration), z0, args=(p, fire_hr), method=method, rtol=rtol, atol=atol)
    if not sol.success:
        raise NumericalFailure(sol.message)
    err, minimum = _check(sol, y, 10)
    return sol.y[:9, -1], float(sol.y[9, -1]), err, minimum


def run_schedule(y0, p, m, ext=None, kappa=1., period=K.PERIOD_PRIMARY, n_stim=K.N_STIM, stim=K.STIM_S,
                 method=None, rtol=None, atol=None):
    """n_stim stimulations of `stim` s every `period` s, from the resting state y0.

    ext None: reference arm, fire = m fire0 in the windows. ext given: the wrapper with hazard h(m, kappa).
    Returns arrays over stimulations: V_pre (store at onset), G (evoked gross release), V_end, and for the
    wrapper Ebar, W, F = W/Ebar (event-weighted per-event fraction), rho_pre, x_pre. For reference arms
    F is the pool fraction G/V_pre (mapping F) and Ebar, W are None. A segment that breaks balance or
    positivity raises NumericalFailure naming the stimulation.
    """
    method = method or SOLVER['method']
    rtol = rtol or SOLVER['rtol']
    atol = atol or SOLVER['atol']
    out = {k: np.zeros(n_stim) for k in ('V_pre', 'G', 'V_end', 'err', 'minimum')}
    if ext is not None:
        for k in ('Ebar', 'W', 'rho_pre', 'x_pre'):
            out[k] = np.zeros(n_stim)
        h = hazard(m, kappa)
        z = np.r_[y0, 1., ext.x0]
    y = np.array(y0, float)
    for n in range(n_stim):
        out['V_pre'][n] = z[VDA] if ext is not None else y[VDA]
        try:
            if ext is None:
                y, g, e1, m1 = _segment_ref(y, p, m * p.fire, stim, method, rtol, atol)
                out['G'][n] = g
                out['V_end'][n] = y[VDA]
                e2 = m2 = None
                if n < n_stim - 1:
                    y, _, e2, m2 = _segment_ref(y, p, p.fire, period - stim, method, rtol, atol)
            else:
                out['rho_pre'][n], out['x_pre'][n] = z[9], z[10]
                z, acc, e1, m1 = _segment_ext(z, p, 1., ext, h, stim, method, rtol, atol)
                out['G'][n], out['Ebar'][n], out['W'][n] = acc
                out['V_end'][n] = z[VDA]
                e2 = m2 = None
                if n < n_stim - 1:
                    z, _, e2, m2 = _segment_ext(z, p, 0., ext, h, period - stim, method, rtol, atol)
        except NumericalFailure as err:
            raise NumericalFailure(f'stimulation {n + 1}: {err}') from err
        out['err'][n] = max(e for e in (e1, e2) if e is not None)
        out['minimum'][n] = min(v for v in (m1, m2) if v is not None)
    if ext is None:
        out['F'] = out['G'] / out['V_pre']
        out['Ebar'] = out['W'] = None
    else:
        with np.errstate(invalid='ignore', divide='ignore'):
            out['F'] = out['W'] / out['Ebar']
    return out


def _segment_ext(z, p, s, ext, h, duration, method, rtol, atol):
    z0 = np.r_[z[:11], 0., 0., 0., 0.]
    sol = solve_ivp(rhs_ext, (0., duration), z0, args=(p, s, ext, h), method=method, rtol=rtol, atol=atol)
    if not sol.success:
        raise NumericalFailure(sol.message)
    err, minimum = _check(sol, z[:9], 14, rho_index=9)
    zf = sol.y[:, -1]
    return zf[:11].copy(), (float(zf[11]), float(zf[12]), float(zf[13])), err, minimum


# ------------------------------------------------------------------------------------ two-state subsystem

def _window(rho_s, x_s, ext, h, T):
    lam = ext.q * h + 1. / ext.tau_p
    rho_inf = (1. / ext.tau_p) / lam
    ebar = h * (rho_inf * T + (rho_s - rho_inf) * (-math.expm1(-lam * T)) / lam)
    t = 0.5 * T * (GL_X + 1.)
    w = 0.5 * T * GL_W
    rho_t = rho_inf + (rho_s - rho_inf) * np.exp(-lam * t)
    x_inf = ext.x0 + ext.eps * ext.tau_s
    x_t = x_inf + (x_s - x_inf) * np.exp(-t / ext.tau_s)
    f_t = 1. / (1. + np.exp(-x_t))
    wint = h * float(np.sum(w * rho_t * f_t))
    return (ebar, wint, rho_inf + (rho_s - rho_inf) * math.exp(-lam * T),
            x_inf + (x_s - x_inf) * math.exp(-T / ext.tau_s))


def _gap(rho_s, x_s, ext, T):
    return 1. + (rho_s - 1.) * math.exp(-T / ext.tau_p), ext.x0 + (x_s - ext.x0) * math.exp(-T / ext.tau_s)


def subsystem_closed(ext, h, period=K.PERIOD_PRIMARY, n_stim=K.N_STIM, stim=K.STIM_S):
    """Ebar, W, F = W/Ebar, rho and x at each onset, by piecewise exact solution and quadrature."""
    rho, x = 1., ext.x0
    out = dict(Ebar=[], W=[], rho_pre=[], x_pre=[])
    for n in range(n_stim):
        out['rho_pre'].append(rho)
        out['x_pre'].append(x)
        e, w, rho, x = _window(rho, x, ext, h, stim)
        out['Ebar'].append(e)
        out['W'].append(w)
        if n < n_stim - 1:
            rho, x = _gap(rho, x, ext, period - stim)
    out = {k: np.array(v) for k, v in out.items()}
    with np.errstate(invalid='ignore', divide='ignore'):
        out['F'] = out['W'] / out['Ebar']
    return out


def _rhs_sub(t, z, s, ext, h):
    rho, x = z[0], z[1]
    f = 1. / (1. + math.exp(-x))
    rate = s * h * rho
    return [-ext.q * rate + (1. - rho) / ext.tau_p, ext.eps * s - (x - ext.x0) / ext.tau_s, rate, rate * f]


def subsystem_ode(ext, h, period=K.PERIOD_PRIMARY, n_stim=K.N_STIM, stim=K.STIM_S):
    """The same quantities by ODE integration, as an independent check of the closed form."""
    z = np.array([1., ext.x0])
    out = dict(Ebar=[], W=[], rho_pre=[], x_pre=[])
    for n in range(n_stim):
        out['rho_pre'].append(z[0])
        out['x_pre'].append(z[1])
        sol = solve_ivp(_rhs_sub, (0., stim), np.r_[z, 0., 0.], args=(1., ext, h), method='LSODA',
                        rtol=1e-12, atol=1e-14)
        z = sol.y[:2, -1]
        out['Ebar'].append(sol.y[2, -1])
        out['W'].append(sol.y[3, -1])
        if n < n_stim - 1:
            sol = solve_ivp(_rhs_sub, (0., period - stim), np.r_[z, 0., 0.], args=(0., ext, h), method='LSODA',
                            rtol=1e-12, atol=1e-14)
            z = sol.y[:2, -1]
    out = {k: np.array(v) for k, v in out.items()}
    out['F'] = out['W'] / out['Ebar']
    return out


# ------------------------------------------------------------------------------------ calibrations

def _brent(g, lo, hi, what):
    glo, ghi = g(lo), g(hi)
    if not (math.isfinite(glo) and math.isfinite(ghi)) or glo * ghi > 0.:
        raise Unreachable(f'{what}: no sign change on [{lo:g}, {hi:g}] ({glo:+.4g}, {ghi:+.4g})')
    return brentq(g, lo, hi, xtol=1e-13, rtol=1e-13, maxiter=300)


def solve_x0(q, tau_p, tau_s, eps, F1, h, period=K.PERIOD_PRIMARY):
    """Onset log-odds x0 at which the event-weighted fraction of the first window equals F1."""
    if eps == 0.:
        return logit(F1)

    def g(x0):
        return subsystem_closed(ExtCond(q, tau_p, tau_s, eps, x0), h, period, 1)['F'][0] - F1

    return _brent(g, -60., 60., 'onset fraction')


def solve_pore(q, tau_p, tau_s, F1, ratio, h, period=K.PERIOD_PRIMARY, bounds=K.EPS_BOUNDS):
    """(eps, x0) with event-weighted F1 equal to the target and F4/F1 equal to `ratio`."""
    def g(eps):
        x0 = solve_x0(q, tau_p, tau_s, eps, F1, h, period)
        F = subsystem_closed(ExtCond(q, tau_p, tau_s, eps, x0), h, period)['F']
        return F[3] / F[0] - ratio

    eps = _brent(g, bounds[0], bounds[1], 'pore rate')
    return eps, solve_x0(q, tau_p, tau_s, eps, F1, h, period)


# ------------------------------------------------------------------------------------ rest segments

def rest_integrate(y0, params_at, duration_s, method=None, rtol=None, atol=None):
    """Rest (fire = printed) for duration_s with parameters params_at(t_seconds); balance checked.

    Returns the end state, the maximum balance error and the state minimum. params_at may return a
    constant Params (state lag) or one that changes in time (parameter lag)."""
    method = method or SOLVER['method']
    rtol = rtol or SOLVER['rtol']
    atol = atol or SOLVER['atol']

    def rhs(t, z):
        p = params_at(t)
        y = z[:9]
        out = np.empty(10)
        out[:9] = np.asarray(derivative(t, y, p)) / HOUR
        out[9] = _external(fluxes(y, p)) / HOUR
        return out

    y0 = np.asarray(y0, float)
    sol = solve_ivp(rhs, (0., duration_s), np.r_[y0, 0.], method=method, rtol=rtol, atol=atol)
    if not sol.success:
        raise NumericalFailure(sol.message)
    err, minimum = _check(sol, y0, 9)
    return sol.y[:9, -1], err, minimum
