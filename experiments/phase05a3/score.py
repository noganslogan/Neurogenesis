"""Phase 0.5 Stage A3 scorer. Scores experiments/phase05a3/PROTOCOL.md exactly as frozen.

    python -m experiments.phase05a3.score results/phase-0.5A3/run

Every threshold, window, system and definition below is copied from the protocol frozen at
commit 1c0ceea, with the dated errata at its end. Nothing here is a fit. A claim is MET,
NOT MET or NOT EVALUABLE; it is NOT EVALUABLE if any cell it needs is missing or failed a
numerical acceptance, and every cell is reported. The scorer refuses to score a run whose
verification gates (other than gate 5, a discrepancy report) did not all pass, and refuses
to overwrite an earlier scoring of the same run.
"""
import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from experiments.phase05a3 import engine as E

MET, NOT_MET, NOT_EVAL = 'MET', 'NOT MET', 'NOT EVALUABLE'
WINDOW = slice(E.FLOOR_FIRST - 1, E.FLOOR_LAST)         # pulses 3301..3600
STEADY_TOL = 5e-3
SHARE_GAP = .005
SURPRISE_PRIOR = .75
GATES_REQUIRED = ('1a', '1b', '1c', '1d', '2', '3', '4', '6', '7', '8')    # gate 5 reports only
BUDGET_WINDOWS = ((1, 10), (11, 100), (101, 300), (301, 1000), (1001, 3300), (3301, 3600))

PRIORS = {'C1': .75, 'C2': .85, 'C3': .60, 'C4': .85, 'C5': .65, 'C6': .60, 'C6n': .90,
          'C7': .70, 'C8a': .75, 'C8b': .55, 'C9a': .90, 'C9b': .85, 'C9c': .65, 'C10': .85,
          'C11': .55, 'C12a': .55, 'C12b': .55, 'C12c': .65, 'C12d': .60, 'C13a': .55,
          'C13b': .55, 'C13c': .65}
TEXT = {
    'C1': 'Graded depth: R_n falls by >= 0.005 at every step along d = 1 > 0.9 > 0.75 > 0.6 > 0.5 > 0.25 at n = 300, 1000, 3600',
    'C2': 'No fade for gain: R_n >= 0.98 for d in {1.25, 1.5}, n in {300, 3600}',
    'C3': 'Onset ordering: n_0.9(0.5) < n_0.9(0.6) < n_0.9(0.75) < n_0.9(0.9); n_0.9(0.25) <= n_0.9(0.5); n_0.9(0.5) <= 165',
    'C4': 'Route timing: n_0.9(d) <= 1200 and n_0.9(TH*(d)) >= 3 n_0.9(d) for d in {0.75, 0.6, 0.5}',
    'C5': 'Floor supply share: steady-floor criterion holds and s >= 0.5 at d in {0.6, 0.5}',
    'C6': 'Autoreceptor ablation removes the floor deficit: F(0.75; F1) >= 0.85 and F(0.75; F3) >= 0.85',
    'C6n': 'Product inhibition is a negative control: |F(0.75; F2) - F(0.75; V0)| <= 0.02',
    'C7': 'Early phase survives autoreceptor ablation: R300(0.75; F1) <= 0.90 and R300(0.75; F3) <= 0.90',
    'C8a': 'Compensation persistence: R300 <= 0.90 and R1000 <= 0.90 at c* (against the V0 WT)',
    'C8b': 'Compensation dose-response: F rises >= 0.005 per step along c = 1, 1.25, 1.5, 2; F(c*) bracketed; F(2) >= 0.80',
    'C9a': 'Acute block b = 0.5: peak-excess change dP >= 0.10 for WT under each form',
    'C9b': 'Acute block b = 0.5: late-release loss L1000 >= 0.20 for WT under each form',
    'C9c': 'Acute block b = 0.5: |L1000(d = 0.75) - L1000(WT)| <= 0.15 under each form',
    'C10': 'Amplitude-matched clearance ratio in [1.15, 1.45] (d = 0.75), [1.5, 2.3] (d = 0.5), [0.93, 1.07] (TH 0.5)',
    'C11': 'Recovery discriminates routes: A_rec(TH*(d)) < A_rec(d) for d in {0.75, 0.5}',
    'C12a': 'Robustness: R300(0.75) <= 0.90 in at least ceil(0.9 N_eval) variants',
    'C12b': 'Robustness: R1000(0.75) <= 0.90 in at least ceil(0.9 N_eval) variants',
    'C12c': 'Robustness: F(0.75) rises >= 0.005 along auto_amp 4.5, 3.0, 1.5, then arm F1',
    'C12d': 'Robustness: k1000(DAT) >= 3 max(k1000(TH), 0.05) in at least ceil(0.75 N_eval) variants',
    'C13a': 'Interval: R300(0.75) <= 0.90 at both 0.5 s and 3.0 s',
    'C13b': 'Interval: R1000(0.75) <= 0.90 at both 0.5 s and 3.0 s',
    'C13c': 'Interval: n_0.9(0.75) at 0.5 s <= 220 <= n_0.9(0.75) at 3.0 s'}
REGISTRY = {
    'rejected': 'Falsified hypothesis (tested variant: chronic DAT-capacity lesion)',
    'not_evaluable': 'Inconclusive; failures listed',
    'route': 'Inconclusive for the route claim; the fade is registered as a Reproduced computational finding',
    'conditional': 'Unvalidated mechanistic hypothesis, conditional on the named stress; the numerical '
                   'property is registered as a Reproduced computational finding',
    'survived': 'Unvalidated mechanistic hypothesis; the numerical property is registered as a '
                'Reproduced computational finding'}


class Missing(Exception):
    """A needed job is absent, failed, or breaks the numerical acceptance."""


class GateFailure(RuntimeError):
    pass


@dataclass
class Cell:
    name: str
    value: object
    rule: str
    status: str
    note: str = ''


@dataclass
class Claim:
    cid: str
    text: str
    prior: float
    cells: list
    status: str = ''
    note: str = ''

    def __post_init__(self):
        states = [c.status for c in self.cells]
        if not states or NOT_EVAL in states:
            self.status = NOT_EVAL
        else:
            self.status = MET if all(s == MET for s in states) else NOT_MET
        if self.status == NOT_EVAL and NOT_MET in states:
            self.note = 'at least one evaluable cell is NOT MET; see cells'


class Run:
    """Everything the scorer reads. Built from files by load(), or synthetically in tests."""

    def __init__(self, cols, failures=None, s0=None, recovery=None, roots=None, gates=None, meta=None):
        self.cols = cols                      # jid -> {column: array}
        self.failures = failures or {}        # jid -> message
        self.s0 = s0 or {}                    # (jid, kind) -> dict
        self.recovery = recovery or {}        # jid -> {rest_s: [gross x 10]}
        self.roots = roots or dict(phi_star={}, c_star=None, m_star={}, errors={})
        self.gates = gates or {}              # id -> record
        self.meta = meta or {}                # jid -> resting record

    def train(self, jid):
        if jid in self.failures:
            raise Missing(f'{jid} failed: {self.failures[jid]}')
        if jid not in self.cols:
            raise Missing(f'{jid} absent')
        c = self.cols[jid]
        if not (np.all(np.isfinite(c['gross'])) and np.all(c['gross'] > 0)):
            raise Missing(f'{jid} has non-finite or non-positive gross release')
        if 'err' in c and (np.max(c['err']) > 1e-6 or np.min(c['min_state']) < -1e-9):
            raise Missing(f'{jid} breaks the balance or positivity acceptance')
        return c

    def valid(self, *jids):
        try:
            for j in jids:
                self.train(j)
        except Missing:
            return False
        return True

    @classmethod
    def load(cls, path):
        path = Path(path)
        z = np.load(path / 'pulses.npz')
        names = [str(c) for c in z['columns']]
        cols = {k.replace('__', '/'): dict(zip(names, z[k].T)) for k in z.files if k != 'columns'}
        failures = {}
        with open(path / 'failures.csv', newline='') as f:
            for r in csv.DictReader(f):
                if r['jid']:
                    failures[r['jid']] = r['error']
        s0 = {}
        with open(path / 's0.csv', newline='') as f:
            for r in csv.DictReader(f):
                row = {k: (float(v) if k not in ('jid', 'drive_kind', 'ok', 'error') else v)
                       for k, v in r.items() if v != ''}
                row['ok'] = r['ok'] == 'True'
                s0[(r['jid'], r['drive_kind'])] = row
        recovery = {}
        with open(path / 'recovery.csv', newline='') as f:
            for r in csv.DictReader(f):
                recovery.setdefault(r['jid'], {}).setdefault(int(r['rest_s']), []).append(float(r['gross']))
        roots = json.loads((path / 'roots.json').read_text())
        roots['phi_star'] = {float(k): v for k, v in roots['phi_star'].items()}
        gates = {str(g['gate']): g for g in json.loads((path / 'gates.json').read_text())}
        meta = {}
        with open(path / 'systems.csv', newline='') as f:
            for r in csv.DictReader(f):
                meta[r['jid']] = r
        return cls(cols, failures, s0, recovery, roots, gates, meta)


# --------------------------------------------------------------------------- definitions

def reference_of(jid):
    head = jid.split('/')[0]
    if head in ('V0', 'C', 'B'):
        return E.WT
    if head in ('F1', 'F2', 'F3') or head.startswith('I'):
        return f'{head}/wt'
    if head == 'S':
        return jid.rsplit('/', 1)[0] + '/wt'
    raise KeyError(jid)


def retention_series(S, T):
    """R_n(S) = [g_n / g_1](S) / [g_n / g_1](T) for every pulse n."""
    return (S['gross'] / S['gross'][0]) / (T['gross'] / T['gross'][0])


def R_at(run, jid, n, ref=None):
    S, T = run.train(jid), run.train(ref or reference_of(jid))
    return float(retention_series(S, T)[n - 1])


def crossing(series, x, first=11):
    """n_x = min{n in first..N : R_n < x} (1-based). inf if there is none ("none")."""
    hit = np.flatnonzero(np.asarray(series)[first - 1:] < x)
    return float(first + hit[0]) if len(hit) else math.inf


def n_cross(run, jid, x, ref=None):
    S, T = run.train(jid), run.train(ref or reference_of(jid))
    return crossing(retention_series(S, T), x)


def floor_sums(c):
    return dict(g=float(c['gross'][WINDOW].sum()), aadc=float(c['aadc_cycle'][WINDOW].sum()),
                ext=float(c['external_cycle'][WINDOW].sum()))


def floor_metrics(S, T):
    """F, supply and loss-fraction ratios, supply share s and the steady-floor criterion."""
    a, b = floor_sums(S), floor_sums(T)
    crit_s, crit_t = abs(a['ext']) / a['aadc'], abs(b['ext']) / b['aadc']
    F = a['g'] / b['g']
    A_r = a['aadc'] / b['aadc']
    D_s, D_t = a['aadc'] - a['ext'], b['aadc'] - b['ext']
    eps_r = (D_s / a['g']) / (D_t / b['g'])
    gap = math.log(A_r) - math.log(eps_r)
    holds = crit_s < STEADY_TOL and crit_t < STEADY_TOL
    share = math.log(A_r) / gap if holds and abs(gap) > SHARE_GAP else math.nan
    return dict(F=F, A_r=A_r, eps_r=eps_r, gap=gap, crit_S=crit_s, crit_T=crit_t,
                criterion=holds, s=share, lnF=math.log(F))


def F_of(run, jid, ref=None):
    return floor_metrics(run.train(jid), run.train(ref or reference_of(jid)))['F']


def secant_exponent(run, S_jid, T_jid, n=1000, c=.75):
    S, T = run.train(S_jid), run.train(T_jid)
    return math.log(S['gross'][n - 1] / T['gross'][n - 1]) / math.log(c)


def trapezoid(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return float(np.sum((x[1:] - x[:-1]) * (y[1:] + y[:-1]) / 2))


def recovery_area(run, jid):
    """A_rec = trapezoid integral of r(t) = g_probe1(t) / g_1 over log10 t across the probe times."""
    g1 = float(run.train(jid)['gross'][0])
    if jid not in run.recovery:
        raise Missing(f'{jid} recovery absent')
    rows = run.recovery[jid]
    try:
        r = [rows[t][0] / g1 for t in E.PROBE_REST_S]
    except KeyError as err:
        raise Missing(f'{jid} recovery probe {err} absent')
    return trapezoid(np.log10(E.PROBE_REST_S), r)


def block_effects(run, form, b, system):
    blocked = run.train(E.block_jid(form, b, system))
    unblocked = run.train(E.WT if system == 'wt' else E.v0_dat(.75))
    dP = float(blocked['peak_excess'][9] / unblocked['peak_excess'][9] - 1.)
    L = float(1. - blocked['gross'][999] / unblocked['gross'][999])
    return dP, L


def clearance_ratio(run, jid):
    wt = run.s0.get((E.WT, '1'))
    s = run.s0.get((jid, 'matched'))
    if wt is None or s is None or not (wt['ok'] and s['ok']):
        raise Missing(f'S0 for {jid} or WT missing or failed')
    return float(s['clearance_half_s'] / wt['clearance_half_s'])


def ceil_frac(n, num, den):
    return -((-num * n) // den)          # ceil(num * n / den) in integers


# --------------------------------------------------------------------------- cells

def make(name, rule, fn, test):
    """Evaluate fn; a Missing or undefined value makes the cell NOT EVALUABLE."""
    try:
        v = fn()
    except Missing as err:
        return Cell(name, None, rule, NOT_EVAL, str(err))
    if isinstance(v, float) and math.isnan(v):
        return Cell(name, v, rule, NOT_EVAL, 'undefined')
    return Cell(name, v, rule, MET if test(v) else NOT_MET)


def claim_c1(run):
    chain = (1., .9, .75, .6, .5, .25)
    return [make(f'R{n}(d={hi:g}) - R{n}(d={lo:g})', '>= 0.005',
                 lambda hi=hi, lo=lo, n=n: R_at(run, E.v0_dat(hi), n) - R_at(run, E.v0_dat(lo), n),
                 lambda v: v >= .005)
            for n in (300, 1000, 3600) for hi, lo in zip(chain[:-1], chain[1:])]


def claim_c2(run):
    return [make(f'R{n}(d={d:g})', '>= 0.98', lambda d=d, n=n: R_at(run, E.v0_dat(d), n),
                 lambda v: v >= .98) for d in (1.25, 1.5) for n in (300, 3600)]


def claim_c3(run):
    n = lambda d: n_cross(run, E.v0_dat(d), .9)
    pair = lambda a, b: (lambda: (n(a), n(b)))
    return [
        make('n09(0.5) < n09(0.6)', 'strict', pair(.5, .6), lambda v: v[0] < v[1]),
        make('n09(0.6) < n09(0.75)', 'strict', pair(.6, .75), lambda v: v[0] < v[1]),
        make('n09(0.75) < n09(0.9)', 'strict', pair(.75, .9), lambda v: v[0] < v[1]),
        make('n09(0.25) <= n09(0.5)', 'weak', pair(.25, .5), lambda v: v[0] <= v[1]),
        make('n09(0.5)', '<= 165', lambda: n(.5), lambda v: v <= 165)]


def claim_c4(run):
    cells = []
    for d in E.MATCHED_D:
        cells.append(make(f'n09(d={d:g})', '<= 1200', lambda d=d: n_cross(run, E.v0_dat(d), .9),
                          lambda v: v <= 1200))
        cells.append(make(f'n09(TH*({d:g})) vs 3 n09(d={d:g})', '>=',
                          lambda d=d: (n_cross(run, E.v0_matched(d), .9), n_cross(run, E.v0_dat(d), .9)),
                          lambda v: v[0] >= 3 * v[1]))
    return cells


def claim_c5(run):
    cells = []
    for d in (.6, .5):
        def fm(d=d):
            return floor_metrics(run.train(E.v0_dat(d)), run.train(E.WT))
        def crit(d=d):
            m = fm()
            if not m['criterion']:
                raise Missing(f'steady-floor criterion fails: |ext|/AADC = {m["crit_S"]:.3g} (S), {m["crit_T"]:.3g} (WT)')
            return max(m['crit_S'], m['crit_T'])
        cells.append(make(f'steady-floor criterion (d={d:g})', '< 5e-3', crit, lambda v: True))
        cells.append(make(f'supply share s (d={d:g})', '>= 0.5', lambda d=d: fm(d)['s'], lambda v: v >= .5))
    return cells


def claim_c6(run):
    return [make(f'F(0.75; {arm})', '>= 0.85',
                 lambda arm=arm: F_of(run, E.arm_jid(arm, 'd0.75')), lambda v: v >= .85)
            for arm in ('F1', 'F3')]


def claim_c6n(run):
    return [make('F(0.75; F2) - F(0.75; V0)', '|.| <= 0.02',
                 lambda: F_of(run, E.arm_jid('F2', 'd0.75')) - F_of(run, E.v0_dat(.75)),
                 lambda v: abs(v) <= .02)]


def claim_c7(run):
    return [make(f'R300(0.75; {arm})', '<= 0.90', lambda arm=arm: R_at(run, E.arm_jid(arm, 'd0.75'), 300),
                 lambda v: v <= .9) for arm in ('F1', 'F3')]


def claim_c8a(run):
    jid = E.comp_jid('star')
    return [make(f'R{n}(0.75; c*)', '<= 0.90', lambda n=n: R_at(run, jid, n), lambda v: v <= .9)
            for n in (300, 1000)]


def comp_floor(run, c):
    jid = E.v0_dat(.75) if c == 1. else E.comp_jid(c)
    return F_of(run, jid, E.WT)


def claim_c8b(run):
    fixed = (1.,) + E.COMP_FIXED
    cells = [make(f'F(c={hi:g}) - F(c={lo:g})', '>= 0.005',
                  lambda hi=hi, lo=lo: comp_floor(run, hi) - comp_floor(run, lo), lambda v: v >= .005)
             for lo, hi in zip(fixed[:-1], fixed[1:])]
    star = run.roots.get('c_star')

    def c_star():
        if star is None:
            raise Missing('c* root absent')
        return float(star['c'])

    def f_star():
        c_star()
        return F_of(run, E.comp_jid('star'), E.WT)

    below = lambda: max(c for c in fixed if c <= c_star())
    above = lambda: [c for c in fixed if c >= c_star()]
    cells.append(make('F(c*) >= F(largest fixed c below c*)', 'weak',
                      lambda: (f_star(), comp_floor(run, below())), lambda v: v[0] >= v[1]))

    def upper():
        a = above()
        if not a:
            return math.nan
        return (f_star(), comp_floor(run, min(a)))
    cell = make('F(c*) <= F(smallest fixed c above c*)', 'weak', upper, lambda v: v[0] <= v[1])
    if cell.status == NOT_EVAL and cell.note == 'undefined':
        cell = Cell(cell.name, None, cell.rule, MET, 'c* is above every fixed multiplier; no upper bracket')
    cells.append(cell)
    cells.append(make('F(c=2)', '>= 0.80', lambda: comp_floor(run, 2.), lambda v: v >= .80))
    return cells


def claim_c9a(run):
    return [make(f'dP(WT, {form}, b=0.5)', '>= 0.10', lambda form=form: block_effects(run, form, .5, 'wt')[0],
                 lambda v: v >= .10) for form in E.BLOCK_FORMS]


def claim_c9b(run):
    return [make(f'L1000(WT, {form}, b=0.5)', '>= 0.20', lambda form=form: block_effects(run, form, .5, 'wt')[1],
                 lambda v: v >= .20) for form in E.BLOCK_FORMS]


def claim_c9c(run):
    return [make(f'L1000(d=0.75) - L1000(WT) ({form})', '|.| <= 0.15',
                 lambda form=form: block_effects(run, form, .5, 'd0.75')[1] - block_effects(run, form, .5, 'wt')[1],
                 lambda v: abs(v) <= .15) for form in E.BLOCK_FORMS]


C10_RANGES = {E.v0_dat(.75): (1.15, 1.45), E.v0_dat(.5): (1.5, 2.3), E.v0_th(.5): (.93, 1.07)}


def claim_c10(run):
    return [make(f'C_ratio({jid})', f'in [{lo}, {hi}]', lambda jid=jid: clearance_ratio(run, jid),
                 lambda v, lo=lo, hi=hi: lo <= v <= hi) for jid, (lo, hi) in C10_RANGES.items()]


def claim_c11(run):
    return [make(f'A_rec(TH*({d:g})) - A_rec(d={d:g})', '< 0',
                 lambda d=d: recovery_area(run, E.v0_matched(d)) - recovery_area(run, E.v0_dat(d)),
                 lambda v: v < 0) for d in E.RECOVERY_MATCHED]


def evaluable_variants(run):
    return [v for v in E.VARIANT_NAMES
            if run.valid(*(E.variant_jid(v, s) for s, _ in E.VARIANT_SYSTEMS))]


def count_claim(run, per_variant, num, den, rule, label):
    """Count variants in which per_variant(v) is True; NOT EVALUABLE if fewer than 18 evaluable."""
    ok = evaluable_variants(run)
    n_eval = len(ok)
    if n_eval < 18:
        return [Cell(label, n_eval, 'N_eval >= 18', NOT_EVAL, f'N_eval = {n_eval}')]
    passing = [v for v in ok if per_variant(v)]
    need_n = ceil_frac(n_eval, num, den)
    return [Cell(label, len(passing), f'>= {need_n} of N_eval = {n_eval} ({rule})',
                 MET if len(passing) >= need_n else NOT_MET,
                 'failing: ' + ', '.join(v for v in ok if v not in passing))]


def claim_c12a(run):
    return count_claim(run, lambda v: R_at(run, E.variant_jid(v, 'd0.75'), 300) <= .9, 9, 10,
                       'R300(0.75) <= 0.90', 'variants with R300(0.75) <= 0.90')


def claim_c12b(run):
    return count_claim(run, lambda v: R_at(run, E.variant_jid(v, 'd0.75'), 1000) <= .9, 9, 10,
                       'R1000(0.75) <= 0.90', 'variants with R1000(0.75) <= 0.90')


def claim_c12c(run):
    ladder = [('V0 (auto_amp 4.5)', E.v0_dat(.75)),
              ('auto_amp 3.0', E.variant_jid('auto_amp_3', 'd0.75')),
              ('auto_amp 1.5', E.variant_jid('auto_amp_1.5', 'd0.75')),
              ('arm F1', E.arm_jid('F1', 'd0.75'))]
    return [make(f'F({b[0]}) - F({a[0]})', '>= 0.005', lambda a=a, b=b: F_of(run, b[1]) - F_of(run, a[1]),
                 lambda v: v >= .005) for a, b in zip(ladder[:-1], ladder[1:])]


def claim_c12d(run):
    def per_variant(v):
        kd = secant_exponent(run, E.variant_jid(v, 'd0.75'), E.variant_jid(v, 'wt'))
        kt = secant_exponent(run, E.variant_jid(v, 'phi0.75'), E.variant_jid(v, 'wt'))
        return kd >= 3 * max(kt, .05)
    return count_claim(run, per_variant, 3, 4, 'k1000(DAT) >= 3 max(k1000(TH), 0.05)',
                       'variants with DAT secant exponent >= 3x TH')


def claim_c13a(run):
    return [make(f'R300(0.75) at {iv:g} s', '<= 0.90',
                 lambda iv=iv: R_at(run, E.interval_jid(iv, 'd0.75'), 300), lambda v: v <= .9)
            for iv in E.INTERVALS]


def claim_c13b(run):
    return [make(f'R1000(0.75) at {iv:g} s', '<= 0.90',
                 lambda iv=iv: R_at(run, E.interval_jid(iv, 'd0.75'), 1000), lambda v: v <= .9)
            for iv in E.INTERVALS]


def claim_c13c(run):
    fast = make('n09(0.75) at 0.5 s', '<= 220', lambda: n_cross(run, E.interval_jid(.5, 'd0.75'), .9),
                lambda v: v <= 220)
    slow = make('n09(0.75) at 3.0 s', '>= 220', lambda: n_cross(run, E.interval_jid(3., 'd0.75'), .9),
                lambda v: v >= 220)
    return [fast, slow]


CLAIM_FUNCTIONS = (('C1', claim_c1), ('C2', claim_c2), ('C3', claim_c3), ('C4', claim_c4),
                   ('C5', claim_c5), ('C6', claim_c6), ('C6n', claim_c6n), ('C7', claim_c7),
                   ('C8a', claim_c8a), ('C8b', claim_c8b), ('C9a', claim_c9a), ('C9b', claim_c9b),
                   ('C9c', claim_c9c), ('C10', claim_c10), ('C11', claim_c11),
                   ('C12a', claim_c12a), ('C12b', claim_c12b), ('C12c', claim_c12c),
                   ('C12d', claim_c12d), ('C13a', claim_c13a), ('C13b', claim_c13b),
                   ('C13c', claim_c13c))


# --------------------------------------------------------------------------- decision

def decide(claims, run=None):
    """The frozen decision table, top to bottom. Returns (key, registry status, notes)."""
    st = {c.cid: c.status for c in claims}
    notes = []
    c8a_r300 = next((c.cells[0].value for c in claims if c.cid == 'C8a'
                     if c.cells[0].status != NOT_EVAL), None)
    vanishes = c8a_r300 is not None and c8a_r300 >= .95
    if any(st[k] == NOT_MET for k in ('C1', 'C2', 'C3')) or vanishes:
        if vanishes:
            notes.append(f'R300(0.75; c*) = {c8a_r300:.4f} >= 0.95: the early fade vanishes when resting synthesis is restored')
        key = 'rejected'
    elif any(st[k] == NOT_EVAL for k in ('C1', 'C2', 'C3')):
        key = 'not_evaluable'
    elif st['C4'] != MET:
        key = 'route'
    elif any(st[k] != MET for k in ('C7', 'C8a', 'C12a', 'C13a')):
        key = 'conditional'
        notes.append('named stress: ' + ', '.join(k for k in ('C7', 'C8a', 'C12a', 'C13a') if st[k] != MET))
    else:
        key = 'survived'
    if st['C6'] == MET:
        notes.append('C6 met: the late floor is autoreceptor-conditional')
    elif st['C6'] == NOT_MET:
        notes.append('C6 not met: the supply shortfall has another source; the traces must be inspected')
    if st['C8b'] == MET:
        notes.append('C8b met: the late floor is compensation-sensitive')
    r1000 = next((c.cells[1].value for c in claims if c.cid == 'C8a' and len(c.cells) > 1
                  and c.cells[1].status != NOT_EVAL), None)
    if c8a_r300 is not None and r1000 is not None and r1000 >= .95 and c8a_r300 < .95:
        notes.append('R1000(0.75; c*) >= 0.95 while R300 stays below 0.95: the late fade vanished under compensation')
    return key, REGISTRY[key], notes


def surprises(claims):
    out = []
    for c in claims:
        if c.prior >= SURPRISE_PRIOR and c.status == NOT_MET:
            out.append(f'{c.cid} (prior {c.prior:g}) is NOT MET: the DISCOVERIES.md inspection is triggered')
        elif c.prior >= SURPRISE_PRIOR and c.status == NOT_EVAL:
            out.append(f'{c.cid} (prior {c.prior:g}) is NOT EVALUABLE: inspect the failed cells')
    return out


# --------------------------------------------------------------------------- tables

def score(run, require_gates=True):
    if require_gates:
        missing = [g for g in GATES_REQUIRED if g not in run.gates]
        failed = [g for g in GATES_REQUIRED if g in run.gates and not run.gates[g]['passed']]
        if missing or failed:
            raise GateFailure(f'verification gates missing {missing}, failed {failed}: scoring stops')
    claims = [Claim(cid, TEXT[cid], PRIORS[cid], fn(run)) for cid, fn in CLAIM_FUNCTIONS]
    key, registry, notes = decide(claims, run)
    return dict(claims=claims, outcome=key, registry_status=registry, notes=notes,
                surprises=surprises(claims), n_eval=len(evaluable_variants(run)))


def metrics_rows(run):
    """Per-train observables, recorded for every train that has a comparator (not all scored)."""
    rows = []
    for jid in run.cols:
        try:
            ref = reference_of(jid)
        except KeyError:
            continue
        if not run.valid(jid, ref):
            continue
        S, T = run.train(jid), run.train(ref)
        N = len(S['gross'])
        Rs = retention_series(S, T)
        row = dict(jid=jid, reference=ref, pulses=N, g1=float(S['gross'][0]),
                   O=float(S['gross'][0] / T['gross'][0]),
                   cumulative_output_ratio=float(S['gross'].sum() / T['gross'].sum()),
                   n09=crossing(Rs, .9), n08=crossing(Rs, .8), n095=crossing(Rs, .95))
        for n in (100, 300, 1000, 3600):
            row[f'R{n}'] = float(Rs[n - 1]) if n <= N else math.nan
        if N >= E.FLOOR_LAST:
            fm = floor_metrics(S, T)
            row.update(F=fm['F'], A_r=fm['A_r'], eps_r=fm['eps_r'], s=fm['s'],
                       steady_floor=fm['criterion'], ext_over_aadc_S=fm['crit_S'], ext_over_aadc_T=fm['crit_T'])
        m = run.meta.get(jid)
        if m:
            row.update(rest_store_ratio=m.get('rest_store_ratio'), rest_th_flux=m.get('rest_th_flux'),
                       rest_eda=m.get('rest_eda'), rest_cda=m.get('rest_cda'))
        rows.append(row)
    return rows


def budget_rows(run):
    """Per-window sums of gross release, synthesis and disposal for every V0 train (recorded only)."""
    rows = []
    for jid in sorted(j for j in run.cols if j.startswith('V0/')):
        if not run.valid(jid):
            continue
        c = run.train(jid)
        for lo, hi in BUDGET_WINDOWS:
            sl = slice(lo - 1, hi)
            g, a, e = (float(c[k][sl].sum()) for k in ('gross', 'aadc_cycle', 'external_cycle'))
            rows.append(dict(jid=jid, first=lo, last=hi, gross=g, aadc=a, external=e,
                             disposal=a - e, disposal_over_gross=(a - e) / g))
    return rows


def write_csv(path, rows):
    rows = list(rows)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def write_outputs(run, result, out):
    out = Path(out)
    if (out / 'claims.csv').exists():
        raise FileExistsError(f'{out / "claims.csv"} exists: a run is scored once; use a new --out for any rescoring')
    claims = result['claims']
    write_csv(out / 'claims.csv', [dict(claim=c.cid, prior=c.prior, status=c.status,
                                        cells=len(c.cells), cells_met=sum(x.status == MET for x in c.cells),
                                        cells_not_met=sum(x.status == NOT_MET for x in c.cells),
                                        cells_not_evaluable=sum(x.status == NOT_EVAL for x in c.cells),
                                        note=c.note, text=c.text) for c in claims])
    write_csv(out / 'cells.csv', [dict(claim=c.cid, cell=x.name, value=x.value, rule=x.rule,
                                       status=x.status, note=x.note) for c in claims for x in c.cells])
    write_csv(out / 'metrics.csv', metrics_rows(run))
    write_csv(out / 'budgets.csv', budget_rows(run))
    verdict = dict(outcome=result['outcome'], registry_status=result['registry_status'],
                   notes=result['notes'], surprises=result['surprises'], n_eval_variants=result['n_eval'],
                   statuses={c.cid: c.status for c in claims},
                   gates={g: dict(passed=r['passed'], measured=r['measured']) for g, r in run.gates.items()})
    (out / 'verdict.json').write_text(json.dumps(verdict, indent=1, default=str) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('run_dir')
    ap.add_argument('--out', default=None)
    args = ap.parse_args()
    run = Run.load(args.run_dir)
    try:
        result = score(run)
    except GateFailure as err:
        sys.exit(str(err))
    out = Path(args.out or args.run_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_outputs(run, result, out)
    print(f'{"claim":6s} {"prior":>5s}  {"status":14s} cells (met/not met/not evaluable)')
    for c in result['claims']:
        k = [sum(x.status == s for x in c.cells) for s in (MET, NOT_MET, NOT_EVAL)]
        print(f'{c.cid:6s} {c.prior:5.2f}  {c.status:14s} {len(c.cells):3d} ({k[0]}/{k[1]}/{k[2]})  {c.note}')
    print(f'\nN_eval variants: {result["n_eval"]} of {len(E.VARIANT_NAMES)}')
    print(f'outcome: {result["outcome"]}: {result["registry_status"]}')
    for n in result['notes'] + result['surprises']:
        print(f'  - {n}')


if __name__ == '__main__':
    main()
