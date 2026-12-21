"""Phase 0.6 verification gates (PROTOCOL.md, Numerical acceptance and verification gates).

Passing a gate supports a numerical claim only: the code reproduces an algebraic identity, an independent
integrator or an archived output. None of it says anything about biology. Every function returns a record
`dict(gate, name, passed, measured, tolerance, frozen_tolerance, passed_frozen, detail)`. Where the dated
erratum of PROTOCOL.md replaced a frozen tolerance, both outcomes are recorded and `passed` uses the erratum.
"""
import json
import math

import numpy as np

from experiments.phase05 import engine as A
from experiments.phase06 import cells as X
from experiments.phase06 import engine as E
from experiments.phase06 import protocol_constants as K
from experiments.phase06 import score as S
from experiments.phase06.arms import lesion_params
from experiments.phase06.catalog import ExtDef, XD_CENTRAL, condition_lesion, uniform_r
from neurogenesis.model import BASE, VDA, equilibrium

GATE2B_ERRATUM = 1e-8              # erratum 1: two LSODA runs with different accumulators agree to ~ rtol
GATE3B_ERRATUM = 1e-8              # erratum 1: two arithmetically different but identical right-hand sides
GATE3B_RHS = 1e-14


def record(gate, name, passed, measured, tolerance, detail='', frozen_tolerance=None, passed_frozen=None):
    return dict(gate=gate, name=name, passed=bool(passed), measured=measured, tolerance=tolerance,
                frozen_tolerance=frozen_tolerance if frozen_tolerance is not None else tolerance,
                passed_frozen=bool(passed if passed_frozen is None else passed_frozen), detail=detail)


def rel_error(a, b):
    """max |a - b| / |b| elementwise; 0 where both are exactly zero."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    diff = np.abs(a - b)
    with np.errstate(divide='ignore', invalid='ignore'):
        r = np.where(diff == 0, 0., diff / np.abs(b))
    return float(np.max(r))


# ------------------------------------------------------------------------------------ gate 1

def gate1_controls():
    """Gate 1a: the control equilibrium of the printed bath reproduces the reference to 1e-6 uM."""
    y, resid = E.rest_state({'bath': 1.})
    diff = float(np.max(np.abs(y - A.REFERENCE)))
    return record('1a', 'control equilibrium of bath x1 equals the reference on all nine states (max abs, uM)',
                  diff < 1e-6 and resid < 1e-8, diff, 1e-6, f'residual {resid:.3g} uM/h')


def gate1_residuals(cells):
    """Gate 1b: every equilibrium used by the run meets the residual of 1e-8 uM/h."""
    worst, who = 0., ''
    n = 0
    for key, cell in cells.items():
        for m, conds in cell['obs'].items():
            for cond, s in conds.items():
                if s is not None:
                    n += 1
                    if s['resid'] > worst:
                        worst, who = s['resid'], f'{key} m={m} {cond}'
    return record('1b', f'every equilibrium used by {n} runs has absolute rate residual below 1e-8 uM/h',
                  worst < 1e-8, worst, 1e-8, who)


# ------------------------------------------------------------------------------------ gate 2

def gate2_reduction():
    """Gate 2a: q = 0, eps = 0, f0 = F1 reproduces the reference arm with fire = m fire0 (1e-9 relative)."""
    worst, detail = 0., {}
    for lesion in ({'bath': 1.}, {'bath': 1., 'dat': .5}, {'bath': 10., 'th': .5}):
        y0, _ = E.rest_state(lesion)
        p = lesion_params(lesion)
        for m in (20., 160., 640.):
            ref = E.run_schedule(y0, p, m)
            ext = E.ExtCond(0., K.TAU_P_CENTRAL, K.TAU_S_CENTRAL, 0., E.logit(K.FRACTION_1['C']))
            new = E.run_schedule(y0, p, m, ext, 1.)
            err = max(rel_error(new[k], ref[k]) for k in ('V_pre', 'G', 'V_end'))
            detail[f'{sorted(lesion.items())}/m{m:g}'] = err
            worst = max(worst, err)
    return record('2a', 'reduction identity: wrapper at q = 0, eps = 0 equals the reference arm (max rel)',
                  worst <= 1e-9, worst, 1e-9, json.dumps(detail))


def gate2_stage_a():
    """Gate 2b: the first window equals the Stage A `advance` integrator on the control."""
    y0, _ = E.rest_state({'bath': 1.})
    p = lesion_params({'bath': 1.})
    worst, detail = 0., {}
    for m in K.M_GRID:
        r = E.run_schedule(y0, p, m, n_stim=1)
        yend, _, acc, _, _, _ = A.advance(y0, 0., p._replace(fire=m * p.fire), K.STIM_S)
        g_scaled = acc['gross'] * (m - 1.) / m
        err = max(abs(r['V_end'][0] - yend[VDA]) / yend[VDA], abs(r['G'][0] - g_scaled) / g_scaled)
        detail[f'm{m:g}'] = err
        worst = max(worst, err)
    return record('2b', 'first window equals Stage A advance on the control (max rel, V_end and evoked gross)',
                  worst <= GATE2B_ERRATUM, worst, GATE2B_ERRATUM, json.dumps(detail), frozen_tolerance=1e-9,
                  passed_frozen=worst <= 1e-9)


# ------------------------------------------------------------------------------------ gate 3

def gate3_s1():
    """Gate 3a (S1): with loading and leak removed the store follows exp(-integral of fire) to 1e-9."""
    y0, _ = E.rest_state({'bath': 1.})
    p = lesion_params({'bath': 1.})._replace(mat_v=0., leak=0.)
    worst = 0.
    for m in (20., 160., 640.):
        r = E.run_schedule(y0, p, m)
        v, pred = y0[VDA], []
        for _ in range(K.N_STIM):
            pred.append(v)
            v *= math.exp(-(m * p.fire * K.STIM_S + p.fire * (K.PERIOD_PRIMARY - K.STIM_S)) / 3600.)
        worst = max(worst, rel_error(r['V_pre'], pred))
        ext = E.ExtCond(1., K.TAU_P_CENTRAL, K.TAU_S_CENTRAL, 0.2,
                        E.solve_x0(1., K.TAU_P_CENTRAL, K.TAU_S_CENTRAL, 0.2, K.FRACTION_1['C'], E.hazard(m)))
        w = E.run_schedule(y0, p, m, ext, 1.)
        # extension: V_end = V_pre exp(-(fire0 T / 3600 + W)), W the integrated hazard times rho times f
        for n in range(K.N_STIM):
            pred_end = w['V_pre'][n] * math.exp(-(p.fire * K.STIM_S / 3600. + w['W'][n]))
            worst = max(worst, abs(w['V_end'][n] - pred_end) / pred_end)
    return record('3a', 'S1: frozen-refill store equals exp(-integral of fire), reference and extension (max rel)',
                  worst <= 1e-9, worst, 1e-9)


def gate3_s4():
    """Gate 3b (S4): (kappa, f0) pairs with equal product give the same right-hand side and trajectory."""
    y0, _ = E.rest_state({'bath': 1.})
    p = lesion_params({'bath': 1.})
    f_a, f_b = .56, .8
    kappa_b = f_a / f_b
    worst_traj, worst_rhs = 0., 0.
    for m in (20., 160., 640.):
        ca = E.ExtCond(0., K.TAU_P_CENTRAL, K.TAU_S_CENTRAL, 0., E.logit(f_a))
        cb = E.ExtCond(0., K.TAU_P_CENTRAL, K.TAU_S_CENTRAL, 0., E.logit(f_b))
        ra = E.run_schedule(y0, p, m, ca, 1.)
        rb = E.run_schedule(y0, p, m, cb, kappa_b)
        worst_traj = max(worst_traj, rel_error(rb['V_pre'], ra['V_pre']), rel_error(rb['G'], ra['G']))
        z = np.r_[y0, 1., ca.x0, 0., 0., 0., 0.]
        zb = np.r_[y0, 1., cb.x0, 0., 0., 0., 0.]
        da = E.rhs_ext(0., z, p, 1., ca, E.hazard(m, 1.))
        db = E.rhs_ext(0., zb, p, 1., cb, E.hazard(m, kappa_b))
        worst_rhs = max(worst_rhs, float(np.max(np.abs(da[:9] - db[:9]) / np.maximum(np.abs(da[:9]), 1e-300))))
    return record('3b', 'S4: equal (hazard x fraction) products give equal right-hand sides and trajectories',
                  worst_traj <= GATE3B_ERRATUM and worst_rhs <= GATE3B_RHS,
                  dict(trajectory=worst_traj, rhs=worst_rhs), dict(trajectory=GATE3B_ERRATUM, rhs=GATE3B_RHS),
                  frozen_tolerance=dict(trajectory=1e-12), passed_frozen=worst_traj <= 1e-12)


# ------------------------------------------------------------------------------------ gate 4

def gate4_subsystem(arms, patterns=None, periods=(K.PERIOD_PRIMARY, K.PERIOD_ALT)):
    """Gate 4: the two-state subsystem by ODE and by closed forms agree on F_n and Ebar_n (1e-8 relative)."""
    patterns = patterns or X.main_patterns()
    worst, n, who = 0., 0, ''
    seen = set()
    for arm in arms:
        if arm.ext is None or arm.unreachable:
            continue
        for period in periods:
            for m in K.M_GRID:
                conds, _ = X.resolve_ext(arm, m, period, patterns)
                for name, c in conds.items():
                    if c is None:
                        continue
                    h = E.hazard(m, c.kappa)
                    key = (c, h, period)
                    if key in seen:
                        continue
                    seen.add(key)
                    a, b = E.subsystem_closed(c, h, period), E.subsystem_ode(c, h, period)
                    err = max(rel_error(a[k], b[k]) for k in ('F', 'Ebar', 'W', 'rho_pre'))
                    n += 1
                    if err > worst:
                        worst, who = err, f'{arm.aid} m={m:g} {name} period={period:g}'
    return record('4', f'two-state subsystem, closed form against ODE, {n} distinct conditions (max rel)',
                  worst <= 1e-8, worst, 1e-8, who)


# ------------------------------------------------------------------------------------ gate 5

def gate5_calibrations(systems_rows, cells):
    """Gate 5: store solves meet their targets to 1e-6 and extension anchors meet theirs to 1e-9."""
    worst_store, who_store = 0., ''
    for r in systems_rows:
        t = r.get('store_target')
        if t not in (None, '') and r.get('store_ratio') not in (None, ''):
            err = abs(float(r['store_ratio']) / float(t) - 1.)
            if err > worst_store:
                worst_store, who_store = err, r['arm']
    worst_ext, who_ext, n = 0., '', 0
    targets = {'C': (K.FRACTION_1['C'], K.F4_OVER_F1['C']), 'I': (K.FRACTION_1['I'], K.F4_OVER_F1['I'])}
    for key, cell in cells.items():
        for m, recs in cell['calib'].items():
            for cond, rec in recs.items():
                if rec.get('status') != 'ok' or not math.isfinite(rec.get('F1', math.nan)):
                    continue
                f1, f41 = targets.get(cond, (K.FRACTION_1['R'], None))
                err = abs(rec['F1'] / f1 - 1.)
                if cond in targets and rec['eps'] != 0.:
                    err = max(err, abs(rec['F41'] / f41 - 1.))
                n += 1
                if err > worst_ext:
                    worst_ext, who_ext = err, f'{key} m={m} {cond}'
    unreachable = sum(1 for c in cells.values() for recs in c['calib'].values() for r in recs.values()
                      if r.get('status') == 'unreachable')
    return record('5', f'calibrations meet their targets; {n} extension conditions, {unreachable} unreachable',
                  worst_store <= 1e-6 and worst_ext <= 1e-9, dict(store=worst_store, extension=worst_ext),
                  dict(store=1e-6, extension=1e-9), f'{who_store}; {who_ext}')


# ------------------------------------------------------------------------------------ gates 6 and 7

def replay_job(arm, bath, period, mkey, base_obs, solver):
    """One arm's primary cell at m_cal replayed with another solver; returns (max rel error, detail).

    base_obs is {condition: summary} from the LSODA run at the same drive."""
    out = X.run_patterns_at(arm, bath, period, float(mkey), X.main_patterns(), solver)
    worst, detail = 0., {}
    for name, (summary, _, error) in out.items():
        ref = base_obs.get(name)
        if ref is None or summary is None:
            detail[name] = 'no run' if summary is None else 'no baseline'
            continue
        err = max(rel_error(summary[k], ref[k]) for k in ('V_pre', 'G', 'F'))
        detail[name] = err
        worst = max(worst, err)
    return worst, detail


def gate6_summary(results, tol=K.REPLAY_TOL):
    """Gate 6 from replay_job results {method: {arm: (worst, detail)}}."""
    recs = []
    for method, by_arm in results.items():
        worst = max((w for w, _ in by_arm.values()), default=0.)
        who = max(by_arm, key=lambda a: by_arm[a][0], default='')
        bad = sorted(a for a, (w, _) in by_arm.items() if not w <= tol)
        recs.append(record(f'6-{method}', f'{method} replay at m_cal agrees with LSODA on V_n, G_n, F_n '
                           f'({len(by_arm)} arms, max rel)', worst <= tol, worst, tol, f'worst {who}; failing {bad}'))
    return recs


def gate7_summary(results, tol=1e-7):
    worst = max((w for w, _ in results.values()), default=0.)
    who = max(results, key=lambda a: results[a][0], default='')
    return record('7', f'tolerance replay at rtol 2e-11 agrees ({len(results)} arms, max rel)', worst <= tol, worst,
                  tol, f'worst {who}')
