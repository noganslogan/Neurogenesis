"""Phase 0.5 Stage A engine.

The Best (2009) reference equations are imported unchanged from neurogenesis.model.
This module adds only (1) multiplicative capacity scalings of TH (phi) and DAT (d)
applied as parameter replacements, and (2) the separately named extension E1, an
activity filter `a` that rescales th_v during a run. Time is in seconds, amounts in
uM-equivalent (common normalized volume, unit weights, as in MODEL.md).
"""
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from neurogenesis.model import BASE, CDA, EDA, VDA, derivative, equilibrium, fluxes

HOUR = 3600.
REFERENCE = equilibrium()
V_REF = float(REFERENCE[VDA])
J_REF = BASE.fire * V_REF            # reference resting release flux, uM/h

# State vector: nine reference states, activity filter a, then four accumulators.
A_IDX, GROSS, EXTERNAL, AADC_INT, DAT_INT = 9, 10, 11, 12, 13
N_Z = 14
SAMPLE_PULSES = (1, 2, 3, 5, 10, 20, 50, 100, 200, 300, 500, 750, 900, 1000,
                 1200, 1500, 1800, 2400, 3000, 3600)


class NumericalFailure(RuntimeError):
    """Raised when a segment breaks the frozen balance or positivity acceptance."""


@dataclass(frozen=True)
class E1:
    """Activity-dependent TH activation. Every field is unknown; grids are bounds."""
    a_max: float
    tau_s: float
    rho50: float

    @property
    def tag(self):
        return f'E1_A{self.a_max:g}_tau{self.tau_s:g}_rho{self.rho50:g}'


@dataclass(frozen=True)
class System:
    phi: float
    d: float
    kind: str                         # 'chronic' (re-equilibrated) or 'acute' (from reference)

    @property
    def sid(self):
        return f'{self.kind}_phi{self.phi:g}_d{self.d:g}'


CHRONIC = [System(phi, 1., 'chronic') for phi in (1., .75, .5, .25, .1)] + \
          [System(phi, .75, 'chronic') for phi in (1., .5, .1)]
ACUTE = [System(phi, 1., 'acute') for phi in (.5, .1, 0.)]
SYSTEMS = CHRONIC + ACUTE
REFERENCE_SID = 'chronic_phi1_d1'
ARMS = [None, E1(2, 60, 1), E1(5, 60, 1), E1(20, 60, 1),
        E1(5, 10, 1), E1(5, 600, 1), E1(5, 60, 10)]


def arm_tag(arm):
    return 'REF' if arm is None else arm.tag


def system_params(system):
    return BASE._replace(th_v=BASE.th_v * system.phi, dat_v=BASE.dat_v * system.d)


def build(system):
    """Return (params, start state, equilibrium residual or nan for acute systems)."""
    p = system_params(system)
    if system.kind == 'acute':
        return p, REFERENCE.copy(), float('nan')
    y = equilibrium(p)
    residual = float(np.max(np.abs(derivative(0, y, p))))
    rho = p.fire * y[VDA] / J_REF
    if rho > 1 + 1e-12:
        raise NumericalFailure(f'{system.sid}: resting rho={rho} above 1, E1 would act at rest')
    return p, y, residual


def activation_target(rho, rho50):
    """s(rho) = max(0, rho-1) / (max(0, rho-1) + rho50). Zero at and below rest."""
    x = max(0., rho - 1.)
    return x / (x + rho50)


def effective(p, e1, a):
    """Parameters with th_v multiplied by A(a) = 1 + (A_max - 1) a."""
    return p if e1 is None else p._replace(th_v=p.th_v * (1. + (e1.a_max - 1.) * a))


def rhs(t, z, p, e1):
    y, a = z[:9], z[A_IDX]
    q = effective(p, e1, a)
    j = fluxes(y, q)
    out = np.zeros(N_Z)
    out[:9] = np.asarray(derivative(t, y, q)) / HOUR
    if e1 is not None:
        out[A_IDX] = (activation_target(q.fire * y[VDA] / J_REF, e1.rho50) - a) / e1.tau_s
    out[GROSS] = j['release'] / HOUR
    out[EXTERNAL] = (j['AADC'] - j['cda_loss'] - j['CATAB'] - j['removal']) / HOUR
    out[AADC_INT] = j['AADC'] / HOUR
    out[DAT_INT] = j['DAT'] / HOUR
    return out


def advance(y, a, p, duration, e1=None, method='LSODA', dense=False, rtol=2e-9):
    """Integrate one segment. Returns end state, end filter, accumulators and diagnostics.

    Balance: d(C+V+E)/dt = AADC - cda_loss - CATAB - removal, checked along the
    whole segment against the integrated external flux. The activity filter carries
    no dopamine, so E1 does not enter the balance.
    """
    z0 = np.r_[y, a, 0., 0., 0., 0.]
    sol = solve_ivp(rhs, (0, duration), z0, args=(p, e1), method=method, rtol=rtol,
                    atol=1e-12, dense_output=dense)
    if not sol.success:
        raise NumericalFailure(sol.message)
    balance = np.sum(sol.y[[CDA, VDA, EDA]], axis=0) - np.sum(y[[CDA, VDA, EDA]]) - sol.y[EXTERNAL]
    err = float(np.max(np.abs(balance)))
    minimum = float(sol.y[:9].min())
    if err > 1e-6 or minimum < -1e-9:
        raise NumericalFailure(f'balance {err:.3g} minimum {minimum:.3g}')
    zf = sol.y[:, -1]
    acc = dict(gross=zf[GROSS], external=zf[EXTERNAL], aadc=zf[AADC_INT], dat=zf[DAT_INT])
    return zf[:9], float(zf[A_IDX]), acc, err, minimum, (sol.sol if dense else None)


def half_time(func, horizon, n=20001):
    """First time func(t) <= 0 on [0, horizon], refined by brentq. NaN if none."""
    grid = np.linspace(0, horizon, n)
    values = np.array([func(t) for t in grid])
    if values[0] <= 0:
        return float('nan')
    idx = np.flatnonzero(values <= 0)
    if not len(idx):
        return float('nan')
    return float(brentq(func, grid[idx[0] - 1], grid[idx[0]], xtol=1e-12))


def single_pulse(y, a, p, e1, drive=900., width=.3, rest=10.):
    """S0. Peak excess over the pre-pulse EDA and post-offset half-excess time."""
    base = float(y[EDA])
    y1, a1, acc, err1, mn1, f = advance(y, a, p._replace(fire=drive), width, e1, dense=True)
    peak = float(f(np.linspace(0, width, 3001))[EDA].max()) - base
    y2, a2, _, err2, mn2, g = advance(y1, a1, p, rest, e1, dense=True)
    half = base + .5 * (y1[EDA] - base)
    clearance = half_time(lambda t: float(g(t)[EDA]) - half, rest)
    return dict(rest_eda=base, peak_excess=peak, offset_excess=float(y1[EDA]) - base,
                clearance_half_s=clearance, gross=acc['gross'],
                max_balance_error=max(err1, err2), min_state=min(mn1, mn2))


SAMPLE_TIMES = np.array([5.] + list(range(60, 3601, 60)))


def sustained(y, a, p, k, e1, duration=3600., method='LSODA'):
    """S1. fire = k * fire0 held for `duration` seconds. Returns sampled trajectory."""
    q = p._replace(fire=k * BASE.fire)
    y1, a1, acc, err, mn, f = advance(y, a, q, duration, e1, method=method, dense=True)
    states = f(SAMPLE_TIMES)
    rows = []
    for i, t in enumerate(SAMPLE_TIMES):
        ys, af = states[:9, i], float(states[A_IDX, i])
        j = fluxes(ys, effective(q, e1, af))
        rows.append(dict(t=float(t), eda=float(ys[EDA]), vda=float(ys[VDA]), cda=float(ys[CDA]),
                         a=af, th=j['TH'], aadc=j['AADC'], release=j['release'], dat=j['DAT']))
    return rows, dict(rest_eda=float(y[EDA]), max_balance_error=err, min_state=mn,
                      gross=acc['gross'])


def train(y, a, p, e1, pulses=3600, drive=900., width=.3, interval=1., method='LSODA'):
    """S2. `pulses` pulses of `width` s at `drive`, one every `interval` s."""
    base = float(y[EDA])
    cols = ('gross', 'peak_excess', 'vda_offset', 'cda_offset', 'eda_offset', 'a_offset',
            'aadc_cycle', 'dat_cycle', 'external_cycle', 'err', 'min_state')
    out = np.zeros((pulses, len(cols)))
    grid = np.linspace(0, width, 301)
    for n in range(pulses):
        y, a, on, e_on, m_on, f = advance(y, a, p._replace(fire=drive), width, e1,
                                          method=method, dense=True)
        peak = float(f(grid)[EDA].max()) - base
        gross, vda_on, cda_on, eda_on, a_on = on['gross'], y[VDA], y[CDA], y[EDA], a
        y, a, off, e_off, m_off, _ = advance(y, a, p, interval - width, e1, method=method)
        # *_offset columns are the state at stimulus offset, as in the Phase 0.2C records.
        out[n] = (gross, peak, vda_on, cda_on, eda_on, a_on, on['aadc'] + off['aadc'],
                  on['dat'] + off['dat'], on['external'] + off['external'],
                  max(e_on, e_off), min(m_on, m_off))
    return dict(zip(cols, out.T)), base
