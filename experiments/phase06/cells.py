"""Phase 0.6 cells and scenarios.

A cell is one arm in one bath variant with one schedule reading, run at every drive multiplier of the
grid for the conditions C, I and R(r). Scenarios D (persistence, state lag, parameter lag) and E (rescue)
reuse the same primitives at the arm's calibrated drive. Nothing here scores a claim: `score.py` does.

Observables per run (`summarize`): resting store V0, store at onset V_pre, evoked gross release G, the
per-event fraction F (event-weighted for extension arms, the pool fraction G / V_pre for reference arms,
mapping F), events per vesicle Ebar (extension arms) and the numerical acceptance numbers.
"""
import itertools
import math

import numpy as np

from experiments.phase06 import protocol_constants as K
from experiments.phase06.arms import lesion_params
from experiments.phase06.catalog import (GROUPS, condition_lesion, control_lesion, persistence, uniform_r)
from experiments.phase06.engine import (ExtCond, NumericalFailure, Unreachable, hazard, rest_integrate, rest_state,
                                        run_schedule, solve_pore, solve_x0, subsystem_closed)
from neurogenesis.model import VDA

FAILURES = (NumericalFailure, RuntimeError, ValueError, FloatingPointError, ZeroDivisionError)


def summarize(res, v0, residual):
    """JSON-friendly record of one schedule run."""
    def lst(a):
        return None if a is None else [float(x) for x in a]

    return dict(V0=float(v0), resid=float(residual), V_pre=lst(res['V_pre']), G=lst(res['G']), F=lst(res['F']),
                Ebar=lst(res['Ebar']), V_end=lst(res['V_end']), err=float(np.max(res['err'])),
                minimum=float(np.min(res['minimum'])))


# ------------------------------------------------------------------------------------ patterns

def main_patterns():
    """Conditions of the main scoring: C, I and R at the interior restoration fractions."""
    pats = {'C': dict(r=uniform_r(1.), F1=K.FRACTION_1['C']), 'I': dict(r=uniform_r(0.), F1=K.FRACTION_1['I'])}
    for r in K.R_INTERIOR:
        pats[f'R{r:g}'] = dict(r=uniform_r(r), F1=K.FRACTION_1['R'])
    return pats


def scenario_name(subset):
    single = {'dat': 'D2', 'load': 'D3', 'exo': 'D4', 'synth': 'D7'}
    if not subset:
        return 'D1'
    if len(subset) == 1:
        return single[subset[0]]
    return 'D5[' + '+'.join(subset) + ']'


def scenario_patterns(arm):
    """D1 to D5 and D7: every subset of the arm's groups persists (r = 0), the rest is restored (r = 1)."""
    out = {}
    for k in range(len(arm.groups) + 1):
        for subset in itertools.combinations(arm.groups, k):
            out[scenario_name(subset)] = dict(r=persistence(set(subset)), F1=K.FRACTION_1['R'])
    return out


def rescue_patterns(arm):
    """Condition I with one group restored by r, the others held at their lesioned values."""
    out = {}
    f_c, f_i = K.FRACTION_1['C'], K.FRACTION_1['I']
    for g in arm.groups:
        for r in (0.25, 0.5, 0.75, 1.):
            r_by = {x: 0. for x in GROUPS}
            r_by[g] = r
            r_exo = r_by['exo']
            out[f'E[{g}]{r:g}'] = dict(r=r_by, F1=f_c + (1. - r_exo) * (f_i - f_c))
    return out


# ------------------------------------------------------------------------------------ extension resolution

def _anchor(call):
    try:
        eps, x0 = call()
        return dict(status='ok', eps=eps, x0=x0, message='')
    except Unreachable as err:
        return dict(status='unreachable', eps=math.nan, x0=math.nan, message=str(err))


def resolve_ext(arm, m, period, patterns):
    """Concrete extension parameters of every pattern at drive m.

    The pore rate of a pattern interpolates between the control anchor eps_C and the iron-deficient anchor
    eps_I on the value scale by the exocytotic restoration fraction r_exo; each anchor is solved on its own
    printed targets (F1 and F4/F1). Returns ({name: ExtCond or None}, {name: record}) where the record holds
    the calibration status ('ok', 'unreachable' or 'failed').
    """
    e = arm.ext
    h0 = hazard(m)
    anchors = {}
    if e.pore:
        anchors['C'] = _anchor(lambda: solve_pore(e.q, e.tau_p, e.tau_s, K.FRACTION_1['C'], K.F4_OVER_F1['C'],
                                                  h0, period))
        anchors['I'] = _anchor(lambda: solve_pore(e.q, e.tau_p * e.a_I, e.tau_s, K.FRACTION_1['I'],
                                                  K.F4_OVER_F1['I'], h0 * e.kappa_I, period))
    conds, records = {}, {}
    for name, pat in patterns.items():
        r = pat['r']['exo']
        kappa = 1. + (1. - r) * (e.kappa_I - 1.)
        a = 1. + (1. - r) * (e.a_I - 1.)
        needed = [k for k, used in (('C', r > 0.), ('I', r < 1.)) if used and e.pore]
        bad = [k for k in needed if anchors[k]['status'] != 'ok']
        if bad:
            conds[name] = None
            records[name] = dict(status='unreachable', eps=math.nan, x0=math.nan,
                                 message='; '.join(f'{k}: {anchors[k]["message"]}' for k in bad))
            continue
        eps = 0.
        if e.pore:
            eps_c = anchors['C']['eps'] if anchors['C']['status'] == 'ok' else 0.
            eps_i = anchors['I']['eps'] if anchors['I']['status'] == 'ok' else 0.
            eps = r * eps_c + (1. - r) * eps_i
        try:
            x0 = solve_x0(e.q, e.tau_p * a, e.tau_s, eps, pat['F1'], h0 * kappa, period)
        except Unreachable as err:
            conds[name] = None
            records[name] = dict(status='unreachable', eps=eps, x0=math.nan, message=str(err))
            continue
        conds[name] = ExtCond(e.q, e.tau_p * a, e.tau_s, eps, x0, kappa)
        sub = subsystem_closed(conds[name], h0 * kappa, period)['F']
        records[name] = dict(status='ok', eps=eps, x0=x0, F1=float(sub[0]), F41=float(sub[3] / sub[0]), message='')
    return conds, records


# ------------------------------------------------------------------------------------ one run

def run_pattern(arm, bath, m, period, pat, ext_cond, solver=None):
    """Schedule of one condition. Returns (summary, None) or (None, error message). `solver` is a dict of
    method, rtol and atol for the replays of gates 6 and 7."""
    solver = solver or {}
    try:
        lesion = condition_lesion(arm, bath, pat['r'])
        y0, residual = rest_state(lesion)
        p = lesion_params(lesion)
        if arm.ext is None:
            res = run_schedule(y0, p, m, None, 1., period, **solver)
        else:
            res = run_schedule(y0, p, m, ext_cond, ext_cond.kappa, period, **solver)
        return summarize(res, y0[VDA], residual), None
    except FAILURES as err:
        return None, f'{type(err).__name__}: {err}'


def run_cell(arm, bath, period, m_grid=K.M_GRID, patterns=None):
    """Every drive multiplier, every main condition of one arm in one variant."""
    patterns = patterns or main_patterns()
    cell = dict(arm=arm.aid, bath=float(bath), period=float(period), status='ok', reason=arm.unreachable,
                m_grid=[float(m) for m in m_grid], obs={}, calib={}, failures=[])
    if arm.unreachable:
        cell['status'] = 'unreachable'
        return cell
    for m in m_grid:
        key = f'{m:g}'
        cell['obs'][key], cell['calib'][key] = {}, {}
        if arm.ext is None:
            conds = {n: None for n in patterns}
            records = {n: dict(status='ok', eps=math.nan, x0=math.nan, message='') for n in patterns}
        else:
            conds, records = resolve_ext(arm, m, period, patterns)
        cell['calib'][key] = records
        for name, pat in patterns.items():
            if arm.ext is not None and conds[name] is None:
                cell['obs'][key][name] = None
                continue
            summary, error = run_pattern(arm, bath, m, period, pat, conds[name])
            cell['obs'][key][name] = summary
            if error:
                cell['failures'].append(dict(m=float(m), cond=name, error=error))
    return cell


# ------------------------------------------------------------------------------------ scenarios

def run_patterns_at(arm, bath, period, m, patterns, solver=None):
    """Patterns (scenario D1 to D7, rescue E or a replay) at one drive multiplier:
    {name: (summary, calibration record, error)}."""
    if arm.ext is None:
        conds = {n: None for n in patterns}
        records = {n: dict(status='ok', eps=math.nan, x0=math.nan, message='') for n in patterns}
    else:
        conds, records = resolve_ext(arm, m, period, patterns)
    out = {}
    for name, pat in patterns.items():
        if arm.ext is not None and conds[name] is None:
            out[name] = (None, records[name], 'calibration unreachable')
            continue
        summary, error = run_pattern(arm, bath, m, period, pat, conds[name], solver)
        out[name] = (summary, records[name], error)
    return out


def run_state_lag(arm, bath, period, m, t_obs_h):
    """D6: all parameters normalize at time zero, the states start at the iron-deficient equilibrium and rest
    for t_obs_h hours before the schedule. Returns (summary or None, error message)."""
    try:
        y0, _ = rest_state(condition_lesion(arm, bath, uniform_r(0.)))
        p = lesion_params(control_lesion(bath))
        y1, err, minimum = rest_integrate(y0, lambda t: p, t_obs_h * 3600.)
        ext = None
        if arm.ext is not None:
            pats = {'R': dict(r=uniform_r(1.), F1=K.FRACTION_1['R'])}
            conds, records = resolve_ext(arm, m, period, pats)
            if conds['R'] is None:
                return None, 'calibration unreachable'
            ext = conds['R']
        res = run_schedule(y1, p, m, ext, ext.kappa if ext else 1., period)
        out = summarize(res, y1[VDA], 0.)
        out['rest_err'], out['rest_minimum'] = float(err), float(minimum)
        return out, None
    except FAILURES as err:
        return None, f'{type(err).__name__}: {err}'


def run_parameter_lag(arm, bath, period, m, tau_param_h, observe_h=K.OBSERVE_H):
    """D6b: parameters recover on the value scale by a first-order lag for observe_h hours from the
    iron-deficient equilibrium, then the schedule runs with the parameters frozen at that time."""
    try:
        lesion_i = condition_lesion(arm, bath, uniform_r(0.))
        y0, _ = rest_state(lesion_i)
        tau_s = tau_param_h * 3600.

        def params_at(t):
            decay = math.exp(-t / tau_s)
            lesion = {k: (v if k == 'bath' else 1. + (v - 1.) * decay) for k, v in lesion_i.items()}
            return lesion_params(lesion)

        y1, err, minimum = rest_integrate(y0, params_at, observe_h * 3600.)
        r_eff = 1. - math.exp(-observe_h / tau_param_h)
        lesion_end = condition_lesion(arm, bath, uniform_r(r_eff))
        p = lesion_params(lesion_end)
        ext = None
        if arm.ext is not None:
            pats = {'R': dict(r=uniform_r(r_eff), F1=K.FRACTION_1['R'])}
            conds, records = resolve_ext(arm, m, period, pats)
            if conds['R'] is None:
                return None, 'calibration unreachable'
            ext = conds['R']
        res = run_schedule(y1, p, m, ext, ext.kappa if ext else 1., period)
        out = summarize(res, y1[VDA], 0.)
        out['rest_err'], out['rest_minimum'], out['r_eff'] = float(err), float(minimum), float(r_eff)
        return out, None
    except FAILURES as err:
        return None, f'{type(err).__name__}: {err}'


# ------------------------------------------------------------------------------------ scenario rows

def _rows(arm, kind, name, param, m, summary, message=''):
    """Rows of scenario_schedules.csv: four per run, or one failure row with an empty n."""
    base = dict(arm=arm, kind=kind, name=name, param=param, m=m, message=message)
    if summary is None:
        return [dict(base, n='', V0='', V_pre='', G='', F='', Ebar='', V_end='', err='', minimum='')]
    out = []
    for n in range(len(summary['V_pre'])):
        out.append(dict(base, n=n + 1, V0=summary['V0'], V_pre=summary['V_pre'][n], G=summary['G'][n],
                        F=summary['F'][n], Ebar='' if summary['Ebar'] is None else summary['Ebar'][n],
                        V_end=summary['V_end'][n], err=summary['err'], minimum=summary['minimum']))
    return out


def scenario_rows(arm, bath, period, m):
    """Scenarios D (persistence patterns, state lag D6, parameter lag D6b) and rescue E at drive m.

    Returns the rows of scenario_schedules.csv for one arm. Every run is listed, failed runs included.
    """
    rows = []
    for kind, patterns in (('D', scenario_patterns(arm)), ('E', rescue_patterns(arm))):
        runs = run_patterns_at(arm, bath, period, m, patterns)
        for name, (summary, rec, error) in runs.items():
            param = float(name.split(']')[1]) if kind == 'E' else 0.
            msg = error or (rec['message'] if rec and rec.get('status') != 'ok' else '')
            rows += _rows(arm.aid, kind, name, param, m, summary, msg)
    for t in K.T_OBS_H:
        summary, error = run_state_lag(arm, bath, period, m, t)
        rows += _rows(arm.aid, 'D6', f'T{t:g}h', t, m, summary, error or '')
    for tau in K.TAU_PARAM_H:
        summary, error = run_parameter_lag(arm, bath, period, m, tau)
        rows += _rows(arm.aid, 'D6b', f'tau{tau:g}h', tau, m, summary, error or '')
    return rows
