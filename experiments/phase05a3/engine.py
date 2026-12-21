"""Phase 0.5 Stage A3 engine (DAT route).

Every system is the Best (2009) reference model of `neurogenesis.model` with some printed
`Params` values replaced, so no equation is added or changed. The Stage A engine
(`experiments/phase05/engine.py`) supplies the integrator, the balance check and the S0
function unchanged. Time is in seconds, amounts in uM-equivalent in the model's normalized
common volume with equal compartment weights (a change of concentration equals a change of
amount), so the Stage A balance d(C + V + E)/dt = AADC - cda_loss - CATAB - removal applies
as written.

Algebra of the parameter replacements (all multiplicative on the variant's own value)::

    DAT capacity d       dat_v -> d * dat_v          J_DAT = d dat_v E / (dat_k + E)
    TH capacity phi      th_v  -> phi * c * th_v     J_TH linear in th_v
    block, capacity      dat_v -> (1 - b) dat_v
    block, competitive   dat_k -> dat_k / (1 - b)
    autoreceptor shape   auto(E) = amp / (1 + w (E / auto_ref)^n) + floor,
                         w = amp / (1 - floor) - 1   =>   auto(auto_ref) = 1 exactly
    arm F1               amp = 0, floor = 1          =>   auto == 1
    arm F2               th_ki_c = inf               =>   1 + cda / inf = 1

Protocol: experiments/phase05a3/PROTOCOL.md (frozen at commit 1c0ceea).
"""
import math
import time
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

from experiments.phase05.engine import (J_REF, REFERENCE, V_REF, NumericalFailure, advance,
                                        half_time, single_pulse)
from neurogenesis.model import BASE, CDA, EDA, VDA, derivative, equilibrium, fluxes

__all__ = ['NumericalFailure', 'BASE', 'REFERENCE', 'V_REF', 'J_REF', 'half_time']

DRIVE, WIDTH = 900., .3                       # T1 pulse: 0.3 s at 900 x the baseline fire rate
PULSES_LONG, PULSES_SHORT = 3600, 1000
FLOOR_FIRST, FLOOR_LAST = 3301, 3600          # floor window, 1-based inclusive
BRANCH_CYCLE = 1000                           # recovery branches after this cycle of T1
PROBE_REST_S = (10, 30, 100, 300, 1000, 3000, 10800)
PROBE_PULSES = 10
TRAIN_COLS = ('gross', 'peak_excess', 'vda_offset', 'cda_offset', 'eda_offset', 'aadc_cycle',
              'dat_cycle', 'external_cycle', 'err', 'min_state')

DAT_GRID = (1.5, 1.25, 1., .9, .75, .6, .5, .25)
TH_GRID = (.9, .75, .6, .5, .25)
MATCHED_D = (.75, .6, .5)
RECOVERY_D = (1., .75, .5)                    # DAT systems that branch into recovery probes
RECOVERY_MATCHED = (.75, .5)                  # matched TH systems that branch into recovery
COMP_FIXED = (1.25, 1.5, 2.)
BLOCK_B = (.25, .5, .75)
BLOCK_FORMS = ('capacity', 'competitive')
INTERVALS = (.5, 3.)
S0_SYSTEMS = ('V0/d1', 'V0/d0.75', 'V0/d0.5', 'V0/phi0.5')          # scored by C10
S0_RECORDED = ('V0/phi0.9', 'V0/phi0.6')                              # recorded, not scored
MATCH_TOL_FIRST_RELEASE = 5e-4
MATCH_TOL_TH_REST = 1e-6
MATCH_TOL_PEAK = 1e-6

# The 22 single-parameter variants of the frozen protocol. kind 'scale' multiplies the
# base value, kind 'set' replaces it. A varied auto_amp or auto_floor renormalizes the
# autoreceptor weight w so that auto(auto_ref) = 1 is kept.
VARIANTS = (
    ('dat_v_x0.5', 'dat_v', 'scale', .5), ('dat_v_x2', 'dat_v', 'scale', 2.),
    ('dat_k_1.6', 'dat_k', 'set', 1.6), ('dat_k_2', 'dat_k', 'set', 2.),
    ('auto_amp_3', 'auto_amp', 'set', 3.), ('auto_amp_1.5', 'auto_amp', 'set', 1.5),
    ('auto_power_2', 'auto_power', 'set', 2.), ('auto_power_8', 'auto_power', 'set', 8.),
    ('auto_floor_0.25', 'auto_floor', 'set', .25), ('auto_floor_0.75', 'auto_floor', 'set', .75),
    ('th_ki_c_55', 'th_ki_c', 'set', 55.), ('th_ki_c_220', 'th_ki_c', 'set', 220.),
    ('mat_v_x0.5', 'mat_v', 'scale', .5), ('mat_v_x2', 'mat_v', 'scale', 2.),
    ('leak_x0.5', 'leak', 'scale', .5), ('leak_x2', 'leak', 'scale', 2.),
    ('remove_x0.5', 'remove', 'scale', .5), ('remove_x2', 'remove', 'scale', 2.),
    ('cat_v_x0.5', 'cat_v', 'scale', .5), ('cat_v_x2', 'cat_v', 'scale', 2.),
    ('loss_c_x0.5', 'loss_c', 'scale', .5), ('loss_c_x2', 'loss_c', 'scale', 2.))
VARIANT_NAMES = tuple(v[0] for v in VARIANTS)
AUTO_SHAPE_VARIANTS = tuple(v[0] for v in VARIANTS if v[1].startswith('auto_'))

# Feedback-ablation arms, by parameter replacement.
ARMS = {'V0': {}, 'F1': dict(auto_amp=0., auto_floor=1.), 'F2': dict(th_ki_c=math.inf),
        'F3': dict(auto_amp=0., auto_floor=1., th_ki_c=math.inf)}


def auto_factor(p, eda):
    """The autoreceptor multiplier of fluxes(), written out for the algebra checks."""
    return p.auto_amp / (1 + p.auto_weight * (eda / p.auto_ref) ** p.auto_power) + p.auto_floor


def variant_params(name):
    """Printed Params with the named arm or variant applied (no lesion)."""
    if name in ARMS:
        return BASE._replace(**ARMS[name])
    for vname, par, kind, value in VARIANTS:
        if vname == name:
            p = BASE._replace(**{par: getattr(BASE, par) * value if kind == 'scale' else value})
            if par in ('auto_amp', 'auto_floor'):
                p = p._replace(auto_weight=p.auto_amp / (1. - p.auto_floor) - 1.)
            return p
    raise KeyError(name)


@dataclass(frozen=True)
class Spec:
    """One train integration. d, phi and c multiply the variant's own dat_v and th_v."""
    jid: str
    variant: str = 'V0'
    d: float = 1.
    phi: float = 1.
    c: float = 1.
    block: tuple = None                       # (form, b), applied to the system's own equilibrium
    interval: float = 1.
    pulses: int = PULSES_LONG
    recovery: bool = False
    method: str = 'LSODA'


def chronic_params(spec):
    pv = variant_params(spec.variant)
    return pv._replace(th_v=pv.th_v * spec.phi * spec.c, dat_v=pv.dat_v * spec.d)


def blocked_params(p, form, b):
    """Same forms as Phase 0.2C-2 `blocked`: capacity dat_v (1 - b), competitive dat_k / (1 - b)."""
    if b == 0:
        return p
    if form == 'capacity':
        return p._replace(dat_v=p.dat_v * (1 - b))
    if form == 'competitive':
        return p._replace(dat_k=p.dat_k / (1 - b))
    raise ValueError(form)


def build(spec):
    """Return (chronic params, run params, resting state, equilibrium residual).

    The state is the equilibrium of the chronic, unblocked parameters. A block is applied
    to the run parameters only, so a blocked train starts at the unblocked resting state.
    """
    p = chronic_params(spec)
    y = equilibrium(p)
    residual = float(np.max(np.abs(derivative(0, y, p))))
    q = p if spec.block is None else blocked_params(p, *spec.block)
    return p, q, y, residual


def run_train(y, p, pulses=PULSES_LONG, interval=1., drive=DRIVE, width=WIDTH, method='LSODA',
              snapshots=()):
    """`pulses` pulses of `width` s at `drive`, one per `interval` s (e1 = None).

    The operation order is that of experiments.phase05.engine.train so the two agree
    exactly (gate 1). Returns (columns, resting EDA, {cycle: state}, final state). A
    segment that breaks the balance or positivity acceptance raises NumericalFailure
    naming the pulse.
    """
    base = float(y[EDA])
    out = np.zeros((pulses, len(TRAIN_COLS)))
    grid = np.linspace(0, width, 301)
    kept, a = {}, 0.
    for n in range(pulses):
        try:
            y, a, on, e_on, m_on, f = advance(y, a, p._replace(fire=drive), width, None,
                                              method=method, dense=True)
            peak = float(f(grid)[EDA].max()) - base
            gross, vda_on, cda_on, eda_on = on['gross'], y[VDA], y[CDA], y[EDA]
            y, a, off, e_off, m_off, _ = advance(y, a, p, interval - width, None, method=method)
        except NumericalFailure as err:
            raise NumericalFailure(f'pulse {n + 1}: {err}') from err
        out[n] = (gross, peak, vda_on, cda_on, eda_on, on['aadc'] + off['aadc'],
                  on['dat'] + off['dat'], on['external'] + off['external'],
                  max(e_on, e_off), min(m_on, m_off))
        if n + 1 in snapshots:
            kept[n + 1] = y.copy()
    return dict(zip(TRAIN_COLS, out.T)), base, kept, y


def recovery_probes(y_branch, p):
    """Rest at the resting fire rate for each probe time, then PROBE_PULSES pulses of T1."""
    rows = []
    for rest in PROBE_REST_S:
        y1, _, _, err, minimum, _ = advance(y_branch, 0., p, float(rest))
        cols, _, _, _ = run_train(y1, p, pulses=PROBE_PULSES)
        rows.append(dict(rest_s=rest, rest_balance_error=err, rest_min_state=minimum,
                         eda_after_rest=float(y1[EDA]), vda_after_rest=float(y1[VDA]),
                         cda_after_rest=float(y1[CDA]), gross=[float(g) for g in cols['gross']]))
    return rows


def describe(spec, p, q, y, residual):
    """Resting-state record of one system (all in uM or uM/h)."""
    j = fluxes(y, p)
    return dict(
        jid=spec.jid, variant=spec.variant, d=spec.d, phi=spec.phi, c=spec.c,
        block_form=spec.block[0] if spec.block else '', block_b=spec.block[1] if spec.block else 0.,
        interval_s=spec.interval, pulses=spec.pulses, method=spec.method, eq_residual=residual,
        th_v=p.th_v, dat_v=p.dat_v, dat_k=p.dat_k, run_dat_v=q.dat_v, run_dat_k=q.dat_k,
        rest_vda=float(y[VDA]), rest_store_ratio=float(y[VDA] / V_REF), rest_cda=float(y[CDA]),
        rest_eda=float(y[EDA]), rest_ldopa=float(y[3]), rest_tyr=float(y[2]),
        rest_th_flux=j['TH'], rest_aadc_flux=j['AADC'], rest_dat_flux=j['DAT'],
        rest_release_flux=j['release'], rest_removal=j['removal'], rest_catab=j['CATAB'],
        rest_cda_loss=j['cda_loss'], rest_auto=auto_factor(p, float(y[EDA])))


def run_job(spec):
    """Integrate one train (and recovery probes if requested). Never raises numerical errors."""
    t0 = time.time()
    res = dict(jid=spec.jid, ok=False, error='', meta={}, cols=None, recovery=None)
    try:
        p, q, y, residual = build(spec)
        res['meta'] = describe(spec, p, q, y, residual)
        cols, _, kept, _ = run_train(y, q, spec.pulses, spec.interval, method=spec.method,
                                     snapshots=(BRANCH_CYCLE,) if spec.recovery else ())
        res['cols'] = cols
        if spec.recovery:
            res['recovery'] = recovery_probes(kept[BRANCH_CYCLE], q)
        res['ok'] = True
    except (NumericalFailure, RuntimeError, ValueError, FloatingPointError, ZeroDivisionError) as err:
        res['error'] = f'{type(err).__name__}: {err}'
    res['seconds'] = time.time() - t0
    return res


# --------------------------------------------------------------------------- job ids

def v0_dat(d):
    return f'V0/d{d:g}'


def v0_th(phi):
    return f'V0/phi{phi:g}'


def v0_matched(d):
    return f'V0/thstar_d{d:g}'


WT = v0_dat(1.)
ARM_SYSTEMS = (('wt', {}), ('d0.75', dict(d=.75)), ('d0.5', dict(d=.5)), ('phi0.75', dict(phi=.75)))
VARIANT_SYSTEMS = (('wt', {}), ('d0.75', dict(d=.75)), ('phi0.75', dict(phi=.75)))


def arm_jid(arm, system):
    return f'{arm}/{system}'


def comp_jid(c):
    return 'C/cstar' if c == 'star' else f'C/c{c:g}'


def block_jid(form, b, system):
    return f'B/{form}_b{b:g}/{system}'


def interval_jid(interval, system):
    return f'I{interval:g}/{system}'


def variant_jid(variant, system):
    return f'S/{variant}/{system}'


def grid_specs(phi_star, c_star):
    """The frozen grid. phi_star maps d to the matched TH fraction, c_star is the restoring c."""
    specs = []
    for d in DAT_GRID:
        specs.append(Spec(v0_dat(d), d=d, recovery=d in RECOVERY_D))
    for phi in TH_GRID:
        specs.append(Spec(v0_th(phi), phi=phi))
    for d in MATCHED_D:
        specs.append(Spec(v0_matched(d), phi=phi_star[d], recovery=d in RECOVERY_MATCHED))
    for arm in ('F1', 'F2', 'F3'):
        for name, kw in ARM_SYSTEMS:
            specs.append(Spec(arm_jid(arm, name), variant=arm, **kw))
    for c in COMP_FIXED + ('star',):
        specs.append(Spec(comp_jid(c), d=.75, c=c_star if c == 'star' else c))
    for form in BLOCK_FORMS:
        for b in BLOCK_B:
            for name, d in (('wt', 1.), ('d0.75', .75)):
                specs.append(Spec(block_jid(form, b, name), d=d, block=(form, b)))
    for iv in INTERVALS:
        for name, kw in (('wt', {}), ('d0.75', dict(d=.75)), ('d0.5', dict(d=.5)),
                         ('thstar0.75', dict(phi=phi_star[.75]))):
            specs.append(Spec(interval_jid(iv, name), interval=iv, pulses=PULSES_SHORT, **kw))
    for vname in VARIANT_NAMES:
        for name, kw in VARIANT_SYSTEMS:
            specs.append(Spec(variant_jid(vname, name), variant=vname, **kw))
    ids = [s.jid for s in specs]
    assert len(ids) == len(set(ids)), 'duplicate job id'
    return specs


def radau_specs():
    """Gate 6 replays of the V0 WT and d = 0.75 trains with the implicit Radau method."""
    return [Spec('R6/wt', method='Radau'), Spec('R6/d0.75', d=.75, method='Radau')]


# --------------------------------------------------------------------------- root finds

def first_release(spec):
    """Gross release of pulse 1 of T1 from the system's own resting equilibrium."""
    p, q, y, _ = build(spec)
    _, _, acc, _, _, _ = advance(y, 0., q._replace(fire=DRIVE), WIDTH, None, dense=True)
    return float(acc['gross'])


def resting_th_flux(spec):
    p, _, y, _ = build(spec)
    return float(fluxes(y, p)['TH'])


def peak_excess_at(y, p, m):
    """Peak EDA excess over the resting EDA for one 0.3 s pulse at drive m * 900 (S0 definition)."""
    base = float(y[EDA])
    _, _, _, _, _, f = advance(y, 0., p._replace(fire=m * DRIVE), WIDTH, None, dense=True)
    return float(f(np.linspace(0, WIDTH, 3001))[EDA].max()) - base


def solve_bracketed(func, lo, hi):
    """brentq with a clear message when the bracket does not change sign."""
    f_lo, f_hi = func(lo), func(hi)
    if not (math.isfinite(f_lo) and math.isfinite(f_hi)) or f_lo * f_hi > 0:
        raise ValueError(f'no sign change on [{lo}, {hi}]: f(lo)={f_lo:.6g}, f(hi)={f_hi:.6g}')
    return float(brentq(func, lo, hi, xtol=1e-12, rtol=1e-12, maxiter=200))


def match_phi(target_ratio, g1_wt, lo=.05, hi=1.):
    """phi* with g1(phi*)/g1(WT) = target_ratio."""
    return solve_bracketed(
        lambda phi: first_release(Spec('root', phi=phi)) / g1_wt - target_ratio, lo, hi)


def match_c(th_wt, d=.75, lo=1., hi=5.):
    """c* with resting TH flux (d, c*) = resting TH flux (WT)."""
    return solve_bracketed(lambda c: resting_th_flux(Spec('root', d=d, c=c)) / th_wt - 1., lo, hi)


def match_drive(y_s, p_s, target_peak, lo=.3, hi=3.):
    """m* with peak_excess(S, m*) = target_peak."""
    return solve_bracketed(lambda m: peak_excess_at(y_s, p_s, m) - target_peak, lo, hi)


def compute_roots():
    """All frozen root finds. A root that cannot be found is recorded, not hidden."""
    roots = dict(phi_star={}, c_star=None, m_star={}, errors={})
    wt = Spec(WT)
    g1_wt = first_release(wt)
    th_wt = resting_th_flux(wt)
    roots['g1_wt'], roots['th_rest_wt'] = g1_wt, th_wt
    for d in MATCHED_D:
        try:
            target = first_release(Spec(v0_dat(d), d=d)) / g1_wt
            phi = match_phi(target, g1_wt)
            got = first_release(Spec('root', phi=phi)) / g1_wt
            roots['phi_star'][d] = dict(phi=phi, target_ratio=target, got_ratio=got,
                                        abs_diff=abs(got - target))
        except (ValueError, RuntimeError, NumericalFailure) as err:
            roots['errors'][f'phi_star_d{d:g}'] = f'{type(err).__name__}: {err}'
    try:
        c = match_c(th_wt)
        got = resting_th_flux(Spec('root', d=.75, c=c)) / th_wt
        roots['c_star'] = dict(c=c, th_ratio_got=got, abs_diff=abs(got - 1.))
    except (ValueError, RuntimeError, NumericalFailure) as err:
        roots['errors']['c_star'] = f'{type(err).__name__}: {err}'
    try:
        p_wt, q_wt, y_wt, _ = build(wt)
        target_peak = peak_excess_at(y_wt, q_wt, 1.)
        roots['peak_target_wt'] = target_peak
        for jid in S0_SYSTEMS[1:] + S0_RECORDED:
            spec = spec_of(jid)
            p, q, y, _ = build(spec)
            try:
                m = match_drive(y, q, target_peak)
                got = peak_excess_at(y, q, m)
                roots['m_star'][jid] = dict(m=m, target=target_peak, got=got,
                                            rel_mismatch=abs(got - target_peak) / target_peak)
            except (ValueError, RuntimeError, NumericalFailure) as err:
                roots['errors'][f'm_star_{jid}'] = f'{type(err).__name__}: {err}'
    except (RuntimeError, NumericalFailure) as err:
        roots['errors']['m_star'] = f'{type(err).__name__}: {err}'
    return roots


def spec_of(jid):
    """Spec of a V0 job id (used by S0 for the systems that need no root)."""
    if jid == WT:
        return Spec(jid)
    kind, name = jid.split('/')
    if name.startswith('d'):
        return Spec(jid, d=float(name[1:]))
    if name.startswith('phi'):
        return Spec(jid, phi=float(name[3:]))
    raise KeyError(jid)


def s0_rows(roots):
    """S0 at m = 1 for the five V0 systems and at the matched m* where one exists."""
    rows = []
    for jid in S0_SYSTEMS + S0_RECORDED:
        spec = spec_of(jid)
        p, q, y, _ = build(spec)
        drives = [('1', 1.)]
        if jid in roots['m_star']:
            drives.append(('matched', roots['m_star'][jid]['m']))
        for kind, m in drives:
            try:
                r = single_pulse(y, 0., q, None, drive=m * DRIVE)
                rows.append(dict(jid=jid, drive_kind=kind, m=m, ok=True, error='', **r))
            except (NumericalFailure, RuntimeError, ValueError) as err:
                rows.append(dict(jid=jid, drive_kind=kind, m=m, ok=False,
                                 error=f'{type(err).__name__}: {err}'))
    return rows
