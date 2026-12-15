"""Phase 0.7 engine: resting states, store-compensation solves, single pulses, potassium windows and a
reuptake block on the unchanged reference model.

Every arm is the Best (2009) model of `neurogenesis.model` with printed `Params` values replaced
(`experiments.phase06.arms.lesion_params`); no equation is added or changed. Amounts are in uM-equivalent of
the model's normalized common volume with equal compartment weights (a transfer between compartments
conserves the amount); `derivative` returns per-hour rates and the integrations here are in seconds.

Algebra (experiments/phase07/PROTOCOL.md section 4, docs/PHASE_0_7_AUDIT.md section 2)::

    rest:   E* = fire V*/k_tot,  k_tot = (DAT + removal + CATAB)/E  [per hour]
    pulse:  fire = m fire0 for w seconds, then fire0;  G = integral (fire - fire0) V dt  [uM-equivalent]
            peak = E(w) - E(rest)   (E rises monotonically during the pulse and falls after it)
    block:  dat_v -> (1 - b) dat_v from rest, everything else fixed
"""
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from experiments.phase05.engine import NumericalFailure
from experiments.phase06 import engine as E6
from experiments.phase06.arms import lesion_params
from experiments.phase07 import constants as K
from neurogenesis.model import CDA, EDA, HVA, VDA, fluxes

HOUR = 3600.

__all__ = ['NumericalFailure', 'Unreachable', 'lesion_items', 'params', 'rest', 'solve_comp', 'resting',
           'pulse', 'calibrate_drive', 'kplus', 'block', 'auto_factor']


class Unreachable(RuntimeError):
    """The store target of a compensation solve lies outside its bracket."""


def lesion_items(lesion, bath, th_mult=None):
    """Lesion dict of the printed components, with the bath variant and a compensation multiplier on th_v."""
    d = dict(lesion)
    if bath != 1.0:
        d['bath'] = d.get('bath', 1.0) * bath
    if th_mult is not None:
        d['th'] = d.get('th', 1.0) * th_mult
    return d


def params(lesion, bath, th_mult=None):
    return lesion_params(lesion_items(lesion, bath, th_mult))


def rest(lesion, bath, th_mult=None):
    """(equilibrium, absolute rate residual) of an arm in a bath variant (cached by the Phase 0.6 engine)."""
    return E6.rest_state(lesion_items(lesion, bath, th_mult))


def solve_comp(lesion, bath, target_store):
    """The th_v multiplier x for which the resting store equals target_store (Brent on log x)."""
    def g(logx):
        y, _ = rest(lesion, bath, math.exp(logx))
        return float(y[VDA]) - target_store

    lo, hi = K.COMP_BRACKET
    glo, ghi = g(lo), g(hi)
    if glo * ghi > 0:
        raise Unreachable(f'store target {target_store:.6g} outside [{target_store + glo:.6g}, {target_store + ghi:.6g}]')
    root = brentq(g, lo, hi, xtol=K.COMP_XTOL, rtol=1e-13)
    return math.exp(root)


def auto_factor(y, p):
    """The multiplier of TH activity from the autoreceptor term, as printed in fluxes()."""
    return p.auto_amp / (1. + p.auto_weight * (y[EDA] / p.auto_ref) ** p.auto_power) + p.auto_floor


def resting(y, p):
    """Resting observables of PROTOCOL section 4."""
    j = fluxes(y, p)
    tissue = float(y[CDA] + y[VDA])
    e = float(y[EDA])
    return dict(V=float(y[VDA]), C=float(y[CDA]), E=e, TISSUE=tissue, TH=float(j['TH']),
                AUTO=float(auto_factor(y, p)), CATAB=float(j['CATAB']), DAT=float(j['DAT']),
                REMOVAL=float(j['removal']), RELEASE=float(j['release']),
                KTOT=(float(j['DAT']) + float(j['removal']) + float(j['CATAB'])) / e,
                DOPAC=float(j['cda_loss']) / tissue, HVA=float(y[HVA]) / tissue, HVA_STATE=float(y[HVA]))


def _opts(method, rtol, atol):
    return (method or K.SOLVER['method'], rtol or K.SOLVER['rtol'], atol or K.SOLVER['atol'])


def pulse(y0, p, m, w, t_end=K.PULSE_T_END, decay=True, method=None, rtol=None, atol=None):
    """One pulse of duration w seconds at drive m from the resting state y0, observed to t_end seconds.

    Returns G (evoked gross release), peak (E at the end of the pulse minus rest), tau (descriptive decay time
    between 50 and 10 percent of the peak, from the logarithmic ratio), the largest balance error and the state
    minimum. A segment that breaks balance or positivity raises NumericalFailure."""
    method, rtol, atol = _opts(method, rtol, atol)
    y0 = np.asarray(y0, float)
    sol = solve_ivp(E6.rhs_ref, (0., w), np.r_[y0, 0., 0.], args=(p, m * p.fire), method=method, rtol=rtol, atol=atol)
    if not sol.success:
        raise NumericalFailure(sol.message)
    err1, min1 = E6._check(sol, y0, 10)
    y1 = sol.y[:9, -1]
    out = dict(G=float(sol.y[9, -1]), peak=float(y1[EDA] - y0[EDA]), tau=math.nan, err=err1, minimum=min1)
    if not decay:
        return out
    grid = np.linspace(0., t_end - w, 4001)
    sol2 = solve_ivp(E6.rhs_ref, (0., t_end - w), np.r_[y1, 0., 0.], args=(p, p.fire), t_eval=grid,
                     method=method, rtol=rtol, atol=atol)
    if not sol2.success:
        raise NumericalFailure(sol2.message)
    err2, min2 = E6._check(sol2, y1, 10)
    excess = sol2.y[EDA] - y0[EDA]
    out['err'], out['minimum'] = max(err1, err2), min(min1, min2)
    peak = out['peak']

    def crossing(level):
        below = np.nonzero(excess <= level * peak)[0]
        if below.size == 0 or below[0] == 0:
            return math.nan
        i = below[0]
        f = (excess[i - 1] - level * peak) / (excess[i - 1] - excess[i])
        return float(grid[i - 1] + f * (grid[i] - grid[i - 1]))

    t50, t10 = crossing(0.5), crossing(0.1)
    if not (math.isnan(t50) or math.isnan(t10)):
        out['tau'] = (t10 - t50) / math.log(5.)
    return out


def calibrate_drive(y0, p, w, target_peak):
    """The drive m at which the control's pulse of w seconds reaches the target peak (Brent on log m)."""
    def g(logm):
        return pulse(y0, p, math.exp(logm), w, decay=False)['peak'] - target_peak

    return math.exp(brentq(g, math.log(2.), math.log(1e7), xtol=1e-13, rtol=1e-13))


def kplus(y0, p, m):
    """One 5 s window at drive m (the Phase 0.6 reference schedule); F1 is the pool fraction G/V at onset."""
    out = E6.run_schedule(y0, p, m, n_stim=1)
    return dict(F1=float(out['F'][0]), G=float(out['G'][0]), V_pre=float(out['V_pre'][0]),
                err=float(out['err'][0]), minimum=float(out['minimum'][0]))


def block(y0, p, b, t):
    """DAT capacity reduced by the fraction b from rest for t seconds, all other parameters fixed."""
    pb = p._replace(dat_v=p.dat_v * (1. - b))
    y_end, err, minimum = E6.rest_integrate(y0, lambda _t: pb, t)
    return dict(E_after=float(y_end[EDA]), FOLD=float(y_end[EDA]) / float(y0[EDA]), err=err, minimum=minimum)
