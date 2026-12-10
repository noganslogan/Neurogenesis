"""Phase 0.6 scorer: raw run files in, frozen claims, arm totals and decision rows out.

Pure functions. Nothing here integrates the model: the scorer reads what `run.py` wrote (`load_run`) and the
frozen constants of `protocol_constants.py`, and applies the rules of PROTOCOL.md. Gate 8 requires that it is
written and tested on synthetic arrays before any model output exists (tests/test_phase06_score.py).

Statuses of a claim: MET, NOT MET, NOT EVALUABLE, NOT REPRESENTABLE (plus NOT APPLICABLE for the structural
claim K13 on an extension arm). A band is a closed interval. A needed run that failed a numerical gate gives
NOT EVALUABLE; a needed calibration that did not converge inside its bounds gives NOT MET.

    python -m experiments.phase06.score --run results/phase-0.6/run
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

from experiments.phase06 import protocol_constants as K
from experiments.phase06 import reference_data as rd

MET, NOT_MET, NOT_EVAL, NOT_REP, NOT_APP = 'MET', 'NOT MET', 'NOT EVALUABLE', 'NOT REPRESENTABLE', 'NOT APPLICABLE'
R_KEYS = tuple(f'R{r:g}' for r in K.R_INTERIOR)
ALL_CLAIMS = ('K1', 'K1A', 'K2', 'K3', 'K4', 'K5', 'K6', 'K6c', 'K7', 'K7R', 'K8', 'K9', 'K10', 'K11', 'K11A',
              'K12', 'K13')
ENDPOINTS = {'E1': ('K4',), 'E2': ('K5',), 'E3': ('K7',), 'E4': ('K9', 'K10')}
NEEDS = {'K1': ('C', 'I'), 'K1A': ('C', 'I'), 'K2': ('C', 'I'), 'K3': ('C', 'R'), 'K4': ('C',), 'K5': ('I',),
         'K6': ('C',), 'K6c': ('C', 'I'), 'K7': ('I',), 'K7R': ('R',), 'K8': ('I',), 'K9': ('C', 'R'),
         'K10': ('R',), 'K11': ('C', 'R'), 'K11A': ('C', 'R'), 'K12': ('C', 'I', 'R'), 'K13': ('C', 'I', 'R')}
PRIMARY = (1., 120.)                  # bath multiplier, onset-to-onset spacing
BATHS = K.BATH_GRID
PERIODS = (K.PERIOD_PRIMARY, K.PERIOD_ALT)
PRIOR_CLASSES = ('REF', 'a', 'b', 'c', 'd')

# data rows behind the bands, for the strict reading (SD19)
D_OF = {'K1': 'D04', 'K1A': 'D20', 'K2': 'D08', 'K3': 'D09', 'K4': 'D10', 'K5': 'D11', 'K9': 'D14',
        'K10': 'D12', 'K11': 'D05', 'K11A': 'D21'}
K1_NULL_CLIP = 1.05                   # K1's lower end is clipped to exclude the null (PROTOCOL.md, claim K1)


# ------------------------------------------------------------------------------------ bands

def bands(reading='SEM'):
    """Claim bands under the lenient (SEM, frozen constants) or the strict (SD19) reading.

    SD19 applies the frozen band rule to the standard errors of wang2022_derived.tsv (the printed plus/minus
    read as a standard deviation of 19 cells, so SE = plus/minus / sqrt(19)): point +/- 2 SE rounded to two
    decimals, K1's lower end clipped as in the SEM reading. K7 and K7R keep their centre and scale their half
    width by 1/sqrt(19). Claims set by the analyst (K6, K6c, K8, K12, K13) are unchanged.
    """
    if reading == 'SEM':
        return dict(K.BANDS)
    if reading != 'SD19':
        raise ValueError(f'unknown reading {reading!r}')
    out = dict(K.BANDS)
    rows = {r['id']: r for r in rd.derived('SD19')}
    for claim, did in D_OF.items():
        v, se = rows[did]['value'], rows[did]['se']
        lo, hi = round(v - 2. * se, 2), round(v + 2. * se, 2)
        out[claim] = (max(lo, K1_NULL_CLIP) if claim == 'K1' else lo, hi)
    half = (K.BANDS['K7'][1] - K.BANDS['K7'][0]) / 2. / math.sqrt(19.)
    out['K7'] = out['K7R'] = (round(1. - half, 2), round(1. + half, 2))
    return out


def sem_bands_from_data():
    """The SEM bands recomputed from the data rows by the frozen rule (a consistency check for the tests)."""
    out = {}
    rows = {r['id']: r for r in rd.derived('SEM')}
    for claim, did in D_OF.items():
        v, se = rows[did]['value'], rows[did]['se']
        lo, hi = round(v - 2. * se, 2), round(v + 2. * se, 2)
        out[claim] = (max(lo, K1_NULL_CLIP) if claim == 'K1' else lo, hi)
    return out


def inside(x, band):
    return x is not None and math.isfinite(x) and band[0] <= x <= band[1]


# ------------------------------------------------------------------------------------ observables of a run

def _ratio(a, b):
    return a / b if b not in (0., None) and math.isfinite(a) and math.isfinite(b) else math.nan


def v41(s):
    return _ratio(s['V_pre'][3], s['V_pre'][0])


def f41(s):
    return _ratio(s['F'][3], s['F'][0])


def e41(s):
    return _ratio(s['Ebar'][3], s['Ebar'][0]) if s.get('Ebar') is not None else math.nan


def signature(s):
    """S = (G4/G1) / (V4-/V1-): evoked gross release ratio over store ratio at onset."""
    return _ratio(_ratio(s['G'][3], s['G'][0]), v41(s))


def observables(s):
    """Derived observables of one run summary."""
    return dict(V0=s['V0'], V41=v41(s), F1=s['F'][0], F4=s['F'][3], F41=f41(s), S=signature(s), E41=e41(s))


# ------------------------------------------------------------------------------------ arm information

def claim_class(info, claim):
    """FIT, HELD, DERIVED, STRUCT or NR of a claim for an arm (PROTOCOL.md, class by arm)."""
    ext, cls = info['ext'], info['cls']
    if claim == 'K1':
        return 'FIT' if info['mapping'] == 'P' and info['n_solves'] >= 1 else 'HELD'
    if claim == 'K1A':
        return 'FIT' if info['mapping'] == 'A' and info['n_solves'] >= 1 else 'HELD'
    if claim in ('K2', 'K3'):
        return 'FIT' if ext else 'HELD'
    if claim in ('K4', 'K5'):
        return 'FIT' if cls in ('b', 'd') else 'HELD'
    if claim == 'K6':
        return 'FIT'
    if claim == 'K8':
        return 'DERIVED' if cls in ('b', 'd') else 'HELD'
    if claim in ('K9', 'K10', 'K11', 'K11A'):
        return 'FIT'
    if claim == 'K12':
        return 'HELD' if ext else 'NR'
    if claim == 'K13':
        return 'STRUCT'
    return 'HELD'                                                     # K6c, K7, K7R


def counted_claims(info):
    """The claims that enter T and H: 13 for a reference arm, 14 for an extension arm."""
    base = K.DATA_CLAIMS_A if info['mapping'] == 'A' else K.DATA_CLAIMS
    return tuple(c for c in base if c != 'K12' or info['ext'])


def endpoint_met(claims, endpoint):
    return all(claims[c]['status'] == MET for c in ENDPOINTS[endpoint])


# ------------------------------------------------------------------------------------ one claim

def get(cell, mkey, cond):
    """(summary, reason) of a condition: reason is None, 'unreachable' or 'failed'."""
    s = cell['obs'].get(mkey, {}).get(cond)
    if s is not None:
        return s, None
    rec = cell.get('calib', {}).get(mkey, {}).get(cond)
    if rec is not None and rec.get('status') == 'unreachable':
        return None, 'unreachable'
    return None, 'failed'


def _values(claim, S):
    """Value(s) of a claim from summaries S = {'C', 'I', 'R'}; K12 and K13 give three."""
    C, I, R = S.get('C'), S.get('I'), S.get('R')
    if claim in ('K1', 'K1A'):
        return [_ratio(I['V0'], C['V0'])]
    if claim == 'K2':
        return [_ratio(I['F'][0], C['F'][0])]
    if claim == 'K3':
        return [_ratio(R['F'][0], C['F'][0])]
    if claim == 'K4':
        return [f41(C)]
    if claim == 'K5':
        return [f41(I)]
    if claim == 'K6':
        return [v41(C)]
    if claim == 'K6c':
        return [_ratio(v41(I), v41(C))]
    if claim == 'K7':
        return [v41(I)]
    if claim == 'K7R':
        return [v41(R)]
    if claim == 'K8':
        return [signature(I)]
    if claim == 'K9':
        return [_ratio(R['F'][3], C['F'][3])]
    if claim == 'K10':
        return [f41(R)]
    if claim in ('K11', 'K11A'):
        return [_ratio(R['V0'], C['V0'])]
    if claim == 'K12':
        return [e41(C), e41(I), e41(R)]
    if claim == 'K13':
        return [f41(C), f41(I), f41(R)]
    raise KeyError(claim)


def evaluate(info, claim, S, reasons, band_set):
    """Status and value of one claim for one arm. `reasons` maps a missing condition to its reason."""
    cls = claim_class(info, claim)
    row = dict(claim=claim, cls=cls, counted=claim in counted_claims(info), band=band_set[claim],
               value=math.nan, status=NOT_EVAL)
    if claim == 'K12' and not info['ext']:
        row['status'] = NOT_REP
        return row
    if claim == 'K13' and info['ext']:
        row['status'] = NOT_APP
        return row
    missing = [c for c in NEEDS[claim] if S.get(c) is None]
    if missing:
        row['status'] = NOT_MET if any(reasons.get(c) == 'unreachable' for c in missing) else NOT_EVAL
        return row
    vals = _values(claim, S)
    row['value'] = max(vals, key=lambda v: abs(v - 1.)) if claim == 'K13' else max(vals)
    row['status'] = MET if all(inside(v, band_set[claim]) for v in vals) else NOT_MET
    return row


# ------------------------------------------------------------------------------------ drive and restoration rules

def calibrate_drive(cell):
    """Rule R2: the grid multiplier at which the control's V4-/V1- is closest to 0.805, ties to the smaller m.

    Returns (key of m_cal or None, {key: V4-/V1- of the control or nan}).
    """
    values = {}
    for key, conds in cell['obs'].items():
        c = conds.get('C')
        values[key] = v41(c) if c is not None else math.nan
    ok = [(round(abs(v - K.K6_CENTRE), 12), float(k), k) for k, v in values.items() if math.isfinite(v)]
    return (min(ok)[2] if ok else None), values


def condition_summaries(cell, mkey, rkey):
    S, reasons = {}, {}
    for name, key in (('C', 'C'), ('I', 'I'), ('R', rkey)):
        S[name], reasons[name] = get(cell, mkey, key)
    return S, reasons


def select_r(info, cell, mkey, band_set):
    """Rule R3: the interior restoration fraction at which the most of K9, K10, K11 (K11A) are MET."""
    fit = ('K9', 'K10', 'K11A' if info['mapping'] == 'A' else 'K11')
    counts = {}
    for rkey in R_KEYS:
        S, reasons = condition_summaries(cell, mkey, rkey)
        counts[rkey] = sum(evaluate(info, c, S, reasons, band_set)['status'] == MET for c in fit)
    order = sorted(R_KEYS, key=lambda k: (-counts[k], abs(float(k[1:]) - .5), float(k[1:])))
    return order[0], counts


def score_at(info, cell, mkey, band_set, rkey=None):
    """All claims of an arm at one drive multiplier, with r* selected unless a condition key is given."""
    counts = None
    if rkey is None:
        rkey, counts = select_r(info, cell, mkey, band_set)
    S, reasons = condition_summaries(cell, mkey, rkey)
    claims = {c: evaluate(info, c, S, reasons, band_set) for c in ALL_CLAIMS}
    return dict(rkey=rkey, r_counts=counts, claims=claims)


def totals(info, claims):
    """T, P, T_lambda and H of an arm from its claim rows."""
    counted = [claims[c] for c in counted_claims(info)]
    t = sum(r['status'] == MET for r in counted)
    p = info['n_params']
    held = [r for r in counted if r['cls'] == 'HELD' and r['status'] in (MET, NOT_MET)]
    h = sum(r['status'] == MET for r in held) / len(held) if held else math.nan
    return dict(T=t, P=p, H=h, H_n=len(held), T_lam={lam: t - lam * p for lam in K.PENALTY_GRID},
                n_met=t, n_not_met=sum(r['status'] == NOT_MET for r in counted),
                n_not_eval=sum(r['status'] == NOT_EVAL for r in counted))


def score_arm(info, cell, band_set):
    """Primary scoring of one arm in one cell: m_cal by R2, r* by R3, claims, totals."""
    if info.get('unreachable') or cell.get('status') == 'unreachable':
        return dict(status='UNREACHABLE', info=info, reason=info.get('unreachable') or cell.get('reason', ''))
    mkey, drive = calibrate_drive(cell)
    if mkey is None:
        return dict(status='NO DRIVE', info=info, reason='no control run at any grid multiplier', drive=drive)
    sc = score_at(info, cell, mkey, band_set)
    out = dict(status='OK', info=info, m_cal=float(mkey), mkey=mkey, drive=drive, **sc)
    out.update(totals(info, sc['claims']))
    return out


def score_control(info, cell, band_set):
    """The unchanged reference (Experiment B): C-only claims; the iron-dependent endpoints are NOT EVALUABLE."""
    mkey, drive = calibrate_drive(cell)
    if mkey is None:
        return dict(status='NO DRIVE', info=info, drive=drive)
    S = {'C': get(cell, mkey, 'C')[0]}
    claims = {}
    for c in ALL_CLAIMS:
        row = dict(claim=c, cls=claim_class(info, c), counted=False, band=band_set[c], value=math.nan,
                   status=NOT_EVAL)
        if c in ('K4', 'K6'):
            row['value'] = _values(c, S)[0]
            row['status'] = MET if inside(row['value'], band_set[c]) else NOT_MET
        elif c == 'K13':
            row['value'] = f41(S['C'])
            row['status'] = MET if inside(row['value'], band_set[c]) else NOT_MET
        elif c == 'K12':
            row['status'] = NOT_REP
        claims[c] = row
    return dict(status='OK', info=info, m_cal=float(mkey), mkey=mkey, drive=drive, rkey=None, r_counts=None,
                claims=claims)


# ------------------------------------------------------------------------------------ priors and surprises

def prior_of(info, claim):
    """The frozen prior of a claim for an arm, or None where the claim is a calibration target."""
    cls = info['cls']
    p = K.PRIORS[claim][cls]
    if p is None:
        return None
    if claim in ('K1', 'K1A') and claim_class(info, claim) == 'FIT':
        return None
    return p


def surprises(scored):
    """Rows whose claim has a prior of at least 0.75 and is NOT MET, or at most 0.25 and is MET."""
    out = []
    for aid, r in scored.items():
        if r['status'] != 'OK':
            continue
        for c, row in r['claims'].items():
            pr = prior_of(r['info'], c)
            if pr is None or not row['counted'] and c != 'K13':
                continue
            if (pr >= 0.75 and row['status'] == NOT_MET) or (pr <= 0.25 and row['status'] == MET):
                out.append(dict(arm=aid, family=r['info']['family'], cls=r['info']['cls'], claim=c, prior=pr,
                                status=row['status'], value=row['value'], band=row['band'],
                                direction='expected met, not met' if row['status'] == NOT_MET
                                else 'expected not met, met'))
    return out


# ------------------------------------------------------------------------------------ ranking (Q2 to Q4)

def representatives(scored):
    """Arms that enter the ranking: every non-grid arm and the best severity of each grid family.

    The best severity is the one of highest T (lambda = 0), ties to the lowest P and then to the first in
    catalog order. Arms that are unreachable or have no drive are left out and listed by the caller.
    """
    out, best = {}, {}
    for aid, r in scored.items():
        if r['status'] != 'OK':
            continue
        info = r['info']
        if info['mode'] != 'grid':
            out[aid] = r
            continue
        g = info['grid_family']
        if g not in best or (r['T'], -r['P']) > (best[g]['T'], -best[g]['P']):
            best[g] = r
    for r in best.values():
        out[r['info']['arm']] = r
    return out


def q2(reps):
    """Class of the arm of highest T_lambda at each penalty, with the within-0.5-claims tie rule."""
    per = {}
    for lam in K.PENALTY_GRID:
        val = {aid: r['T'] - lam * r['P'] for aid, r in reps.items()}
        if not val:
            per[lam] = dict(top=math.nan, best=[], leaders=[], classes=[])
            continue
        top = max(val.values())
        leaders = [a for a, v in val.items() if top - v < K.TIE_CLAIMS]
        per[lam] = dict(top=top, best=[a for a, v in val.items() if v == top], leaders=leaders,
                        classes=sorted({reps[a]['info']['family'] for a in leaders}))
    sets = [tuple(per[lam]['classes']) for lam in K.PENALTY_GRID]
    single = all(len(s) == 1 for s in sets)
    if single and len(set(sets)) == 1:
        verdict = f'robustly best: {sets[0][0]}'
    elif single:
        verdict = 'depends on the penalty: ' + ', '.join(f'lambda {lam:g}: {s[0]}'
                                                         for lam, s in zip(K.PENALTY_GRID, sets))
    else:
        verdict = 'not distinguished within 0.5 claims at lambda ' + ', '.join(
            f'{lam:g}' for lam, s in zip(K.PENALTY_GRID, sets) if len(s) != 1)
    return dict(per_lambda={f'{lam:g}': v for lam, v in per.items()}, verdict=verdict)


def is_insufficiency(info):
    """A DAT-containing arm whose capacity multiplier is below 1 (x1.25 and x1.5 are gain sensitivities)."""
    m = info.get('dat_mult')
    return bool(info.get('has_dat')) and m is not None and math.isfinite(m) and m < 1.


def met_endpoints(r):
    return {e: endpoint_met(r['claims'], e) for e in ENDPOINTS}


def q3(scored):
    """DAT sufficiency per endpoint (C1 arms in grid mode) and necessity in combinations."""
    c1 = {a: r for a, r in scored.items() if r['status'] == 'OK' and r['info']['family'] == 'C1'
          and r['info']['mode'] == 'grid'}
    suff = {e: sorted(a for a, r in c1.items() if endpoint_met(r['claims'], e)) for e in ENDPOINTS}
    joint = sorted(a for a, r in c1.items() if all(met_endpoints(r).values()))
    insuff = {a: r for a, r in c1.items() if is_insufficiency(r['info'])}
    suff_insufficiency = {e: sorted(a for a, r in insuff.items() if endpoint_met(r['claims'], e))
                          for e in ENDPOINTS}
    pairs = []
    for aid, r in scored.items():
        info = r['info']
        if r['status'] != 'OK' or not info.get('has_dat') or info['mode'] != 'combo':
            continue
        other = info.get('without_dat')
        o = scored.get(other)
        if o is None or o['status'] != 'OK':
            pairs.append(dict(arm=aid, without=other, necessary=None, note='counterpart not scored'))
            continue
        diffs = {f'{lam:g}': r['T_lam'][lam] - o['T_lam'][lam] for lam in K.PENALTY_GRID}
        pairs.append(dict(arm=aid, without=other, T_with=r['T'], T_without=o['T'], P_with=r['P'], P_without=o['P'],
                          diff=diffs, necessary=all(v > 0. for v in diffs.values()),
                          meets_all=all(met_endpoints(r).values())))
    return dict(sufficient_by_endpoint=suff, sufficient_jointly=joint,
                sufficient_by_endpoint_insufficiency_arms=suff_insufficiency, pairs=pairs)


def q4(reps, scored):
    """Best loading arm against best exocytotic arm on the endpoints and on T_lambda."""
    def best(family):
        sub = {a: r for a, r in reps.items() if r['info']['family'] == family}
        out = {}
        for lam in K.PENALTY_GRID:
            if not sub:
                out[f'{lam:g}'] = None
                continue
            top = max(sub[a]['T'] - lam * sub[a]['P'] for a in sub)
            out[f'{lam:g}'] = dict(value=top, arms=sorted(a for a in sub if sub[a]['T'] - lam * sub[a]['P'] == top))
        return out

    def reach(family):
        sub = {a: r for a, r in scored.items() if r['status'] == 'OK' and r['info']['family'] == family}
        return {e: sorted(a for a, r in sub.items() if endpoint_met(r['claims'], e)) for e in ENDPOINTS}

    return dict(C3_best=best('C3'), C4_best=best('C4'), C3_reach=reach('C3'), C4_reach=reach('C4'))


def q1(control_scored):
    """Experiment B on the unchanged reference: reproduced iff K4 and K6 are MET."""
    if control_scored.get('status') != 'OK':
        return dict(outcome='NOT EVALUABLE', reason=control_scored.get('status'))
    c = control_scored['claims']
    ok = c['K4']['status'] == MET and c['K6']['status'] == MET
    return dict(outcome='Reproduced' if ok else 'Not reproduced (control facilitation, K4)',
                K4=c['K4'], K6=c['K6'], K13=c['K13'], m_cal=control_scored['m_cal'],
                endpoints={'E1': c['K4']['status'], 'E2': NOT_EVAL, 'E3': NOT_EVAL, 'E4': NOT_EVAL})


def ng_h5_status(scored, q3_result):
    """The NG-H5 decision row. Never 'Falsified' in this phase."""
    dat_arms = {a: r for a, r in scored.items() if r['status'] == 'OK' and is_insufficiency(r['info'])}
    full = [a for a, r in dat_arms.items() if all(met_endpoints(r).values())]
    nec = {p['arm']: p['necessary'] for p in q3_result['pairs']}
    full_necessary = [a for a in full if scored[a]['info']['mode'] == 'grid' or nec.get(a)]
    e12 = [a for a, r in dat_arms.items() if endpoint_met(r['claims'], 'E1') and endpoint_met(r['claims'], 'E2')]
    if full_necessary:
        status = ('Unvalidated mechanistic hypothesis; mechanistic compatibility in this preparation '
                  '(a DAT-containing arm meets E1 to E4 and DAT is necessary)')
        row = 'i'
    elif not e12:
        status = ('Inconclusive: the benchmark does not test the DAT mechanism and the reference-structure '
                  'DAT arm cannot represent E1 and E2')
        row = 'ii'
    else:
        status = 'Unvalidated mechanistic hypothesis; partly compatible'
        row = 'iii'
    return dict(row=row, status=status, meets_E1_to_E4=full, meets_E1_to_E4_and_necessary=full_necessary,
                meets_E1_and_E2=e12)


# ------------------------------------------------------------------------------------ scenarios D and rescue E

def restoration_pattern(info, c_obs, r_obs, band_set):
    """K7R, K9, K10 and K11 (K11A) of a scenario condition R, scored without fitting r."""
    S = dict(C=c_obs, I=None, R=r_obs)
    claims = {c: evaluate(info, c, S, {}, band_set) for c in ('K7R', 'K9', 'K10', 'K11A' if info['mapping'] == 'A'
                                                              else 'K11')}
    return dict(claims=claims, reproduces=all(r['status'] == MET for r in claims.values()))


def rescue_fractions(c_obs, i_obs, e_obs, has_ext):
    """Rescue fraction (O_rescued - O_I)/(O_C - O_I) of F4/F1, V4-/V1- and (extension) E4/E1; None if undefined."""
    out = {}
    names = ('F41', 'V41') + (('E41',) if has_ext else ())
    fn = dict(F41=f41, V41=v41, E41=e41)
    for n in names:
        oc, oi, oe = fn[n](c_obs), fn[n](i_obs), fn[n](e_obs)
        gap = oc - oi
        out[n] = None if not math.isfinite(gap) or abs(gap) < K.RESCUE_MIN_DEV else (oe - oi) / gap
    return out


def full_rescue(fractions):
    """True iff every defined observable has a rescue fraction of at least 0.8; None if none is defined."""
    defined = [v for v in fractions.values() if v is not None]
    return None if not defined else all(v >= K.RESCUE_FULL for v in defined)


def degenerate(frac_a, frac_b):
    """Observationally degenerate: rescue vectors differ by less than 0.2 in every observable defined in both."""
    shared = [n for n in frac_a if frac_a[n] is not None and frac_b.get(n) is not None]
    if not shared:
        return None
    return all(abs(frac_a[n] - frac_b[n]) < K.RESCUE_DEGENERATE for n in shared)


# ------------------------------------------------------------------------------------ reading a run directory

NUM = ('V0', 'V_pre', 'G', 'F', 'Ebar', 'V_end', 'err', 'minimum')


def _f(x):
    return math.nan if x in ('', None) else float(x)


def read_csv(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def mkey_of(m):
    return f'{float(m):g}'


def read_systems(run):
    out = {}
    for r in read_csv(Path(run) / 'systems.csv'):
        info = dict(arm=r['arm'], bath=float(r['bath']), family=r['family'], cls=r['cls'], mode=r['mode'],
                    mapping=r['mapping'], ext=r['ext'] not in ('', '0'),
                    ext_params=json.loads(r['ext']) if r['ext'] not in ('', '0') else None,
                    n_solves=int(r['n_solves']),
                    n_severity=int(r['n_severity']), n_params=int(r['n_params']),
                    groups=tuple(g for g in r['groups'].split('+') if g), has_dat=r['has_dat'] == '1',
                    grid_family=r['grid_family'], without_dat=r['without_dat'], unreachable=r['unreachable'],
                    dat_mult=_f(r['dat_mult']))
        out[(r['arm'], float(r['bath']))] = info
    return out


def read_cells(run):
    """Rebuild the per-cell dictionaries from schedules.csv, calibrations.csv, failures.csv and systems.csv."""
    run = Path(run)
    cells = {}
    systems = read_systems(run)

    def cell(arm, bath, period):
        key = (arm, float(bath), float(period))
        if key not in cells:
            cells[key] = dict(arm=arm, bath=float(bath), period=float(period), status='ok', reason='',
                              obs={}, calib={}, failures=[])
        return cells[key]

    for r in read_csv(run / 'calibrations.csv'):
        c = cell(r['arm'], r['bath'], r['period'])
        mk = mkey_of(r['m'])
        c['calib'].setdefault(mk, {})[r['cond']] = dict(status=r['status'], eps=_f(r['eps']), x0=_f(r['x0']),
                                                        F1=_f(r.get('F1')), F41=_f(r.get('F41')),
                                                        message=r['message'])
        c['obs'].setdefault(mk, {}).setdefault(r['cond'], None)
    grouped = defaultdict(list)
    for r in read_csv(run / 'schedules.csv'):
        grouped[(r['arm'], r['bath'], r['period'], mkey_of(r['m']), r['cond'])].append(r)
    for (arm, bath, period, mk, cond), rows in grouped.items():
        rows.sort(key=lambda x: int(x['n']))
        s = dict(V0=_f(rows[0]['V0']), resid=_f(rows[0].get('resid')), err=max(_f(x['err']) for x in rows),
                 minimum=min(_f(x['minimum']) for x in rows))
        for k in ('V_pre', 'G', 'F', 'V_end'):
            s[k] = [_f(x[k]) for x in rows]
        s['Ebar'] = None if rows[0]['Ebar'] == '' else [_f(x['Ebar']) for x in rows]
        c = cell(arm, bath, period)
        c['obs'].setdefault(mk, {})[cond] = s
    for r in read_csv(run / 'failures.csv'):
        if r['arm']:
            cell(r['arm'], r['bath'], r['period'])['failures'].append(r)
    for (arm, bath), info in systems.items():
        if info['unreachable']:
            for period in PERIODS:
                c = cell(arm, bath, period)
                c['status'], c['reason'] = 'unreachable', info['unreachable']
    return cells, systems


def read_scenario_runs(run):
    """{(arm, kind, name): dict(param, m, summary or None, message)} from scenario_schedules.csv."""
    path = Path(run) / 'scenario_schedules.csv'
    if not path.exists():
        return {}
    grouped = defaultdict(list)
    for r in read_csv(path):
        grouped[(r['arm'], r['kind'], r['name'])].append(r)
    out = {}
    for key, rows in grouped.items():
        rows = [r for r in rows if r['n'] != '']
        first = grouped[key][0]
        if not rows:
            out[key] = dict(param=_f(first['param']), m=_f(first['m']), summary=None, message=first['message'])
            continue
        rows.sort(key=lambda x: int(x['n']))
        s = dict(V0=_f(rows[0]['V0']), err=max(_f(x['err']) for x in rows), minimum=min(_f(x['minimum']) for x in rows))
        for k in ('V_pre', 'G', 'F', 'V_end'):
            s[k] = [_f(x[k]) for x in rows]
        s['Ebar'] = None if rows[0]['Ebar'] == '' else [_f(x['Ebar']) for x in rows]
        out[key] = dict(param=_f(first['param']), m=_f(first['m']), summary=s, message='')
    return out


# ------------------------------------------------------------------------------------ whole-run scoring

def score_run(cells, systems, band_set, bath, period):
    """Score every arm of one (bath, period) cell. Returns {arm id: scored arm}."""
    out = {}
    for (arm, b), info in systems.items():
        if b != float(bath):
            continue
        cell = cells.get((arm, float(bath), float(period)))
        if cell is None:
            out[arm] = dict(status='MISSING', info=info, reason='no cell')
            continue
        if info['mode'] == 'control':
            out[arm] = score_control(info, cell, band_set)
        else:
            out[arm] = score_arm(info, cell, band_set)
    return out


def decisions(scored):
    """Q1 to Q4 and the NG-H5 row for one scored cell (Q5 to Q7 need the scenario runs and priors)."""
    control = next((r for r in scored.values() if r['info']['mode'] == 'control'), None)
    arms = {a: r for a, r in scored.items() if r['info']['mode'] != 'control'}
    reps = representatives(arms)
    res3 = q3(arms)
    return dict(Q1=q1(control) if control else None, Q2=q2(reps), Q3=res3, Q4=q4(reps, arms),
                NG_H5=ng_h5_status(arms, res3), representatives=sorted(reps),
                excluded={a: r['status'] for a, r in arms.items() if r['status'] != 'OK'})


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_gates(run):
    """The gate records of a finished run; a run without `gates.json` is not scored."""
    path = Path(run) / 'gates.json'
    if not path.exists():
        raise SystemExit(f'refusing to score {run}: gates.json is missing')
    return json.loads(path.read_text())


def failed_gates(gates):
    """(names of the gates that did not pass at their recorded tolerance, names that failed the frozen one).

    `passed` is the reading of Erratum 1 (gates 2b and 3b at the adopted tolerances); `passed_frozen` is the
    outcome at the tolerances printed at the freeze. The first list stops scoring; both are written to
    `score_manifest.json`, so a gate that passed only at an adopted tolerance stays visible.
    """
    return ([g['gate'] for g in gates if not g['passed']],
            [g['gate'] for g in gates if not g.get('passed_frozen', g['passed'])])


# ------------------------------------------------------------------------------------ scenarios, rescue, robustness

def _parse_rescue(name):
    """'E[dat]0.5' -> ('dat', 0.5)."""
    comp, rest = name[2:].split(']', 1)
    return comp, float(rest)


def score_scenarios(scored, cells, scen, band_set, bath=PRIMARY[0], period=PRIMARY[1]):
    """Scenario D rows of the primary cell: restoration-pattern claims of every persistence and lag run."""
    rows = []
    for (arm, kind, name), run in scen.items():
        if kind not in ('D', 'D6', 'D6b'):
            continue
        r = scored.get(arm)
        if r is None or r['status'] != 'OK':
            continue
        info = r['info']
        c_obs = get(cells[(arm, float(bath), float(period))], r['mkey'], 'C')[0]
        row = dict(arm=arm, family=info['family'], kind=kind, name=name, param=run['param'], m=run['m'],
                   m_cal=r['m_cal'], status='ok' if run['summary'] is not None else 'failed',
                   message=run['message'], reproduces='', K7R='', K9='', K10='', K11='', V0_over_control='',
                   V41='', F41='', F4_over_control='', E41='')
        if run['summary'] is not None and c_obs is not None:
            pat = restoration_pattern(info, c_obs, run['summary'], band_set)
            cl = pat['claims']
            fit = 'K11A' if info['mapping'] == 'A' else 'K11'
            s = run['summary']
            row.update(reproduces=pat['reproduces'], K7R=cl['K7R']['status'], K9=cl['K9']['status'],
                       K10=cl['K10']['status'], K11=cl[fit]['status'], V0_over_control=s['V0'] / c_obs['V0'],
                       V41=v41(s), F41=f41(s), F4_over_control=s['F'][3] / c_obs['F'][3], E41=e41(s))
        rows.append(row)
    return rows


def score_rescue(scored, cells, scen, bath=PRIMARY[0], period=PRIMARY[1]):
    """Rescue E: rescue fractions of every restored component, plus the per-arm summary at full restoration."""
    rows, summary = [], {}
    for arm, r in scored.items():
        if r['status'] != 'OK' or not r['info']['groups']:
            continue
        cell = cells[(arm, float(bath), float(period))]
        c_obs, i_obs = get(cell, r['mkey'], 'C')[0], get(cell, r['mkey'], 'I')[0]
        if c_obs is None or i_obs is None:
            continue
        at_full = {}
        for (a, kind, name), run in scen.items():
            if a != arm or kind != 'E':
                continue
            comp, rr = _parse_rescue(name)
            fr = rescue_fractions(c_obs, i_obs, run['summary'], r['info']['ext']) if run['summary'] else None
            full = full_rescue(fr) if fr is not None else None
            rows.append(dict(arm=arm, family=r['info']['family'], component=comp, r=rr, status='ok' if fr else 'failed',
                             F41=None if not fr else fr.get('F41'), V41=None if not fr else fr.get('V41'),
                             E41=None if not fr else fr.get('E41'), fully_rescues=full))
            if rr == 1. and fr is not None:
                at_full[comp] = fr
        comps = sorted(at_full)
        pairs = []
        for i, a in enumerate(comps):
            for b in comps[i + 1:]:
                pairs.append(dict(a=a, b=b, degenerate=degenerate(at_full[a], at_full[b])))
        summary[arm] = dict(fully_rescue=[c for c in comps if full_rescue(at_full[c])],
                            not_rescuing=[c for c in comps if full_rescue(at_full[c]) is False],
                            undefined=[c for c in comps if full_rescue(at_full[c]) is None], pairs=pairs,
                            observables_defined=[n for n in ('F41', 'V41', 'E41')
                                                 if any(v.get(n) is not None for v in at_full.values())])
    return rows, summary


def robustness(cells, systems, band_set):
    """Fraction of (arm, bath, period, m) cells in which each counted claim is MET, by arm family."""
    acc = defaultdict(lambda: [0, 0, 0])
    for (arm, bath), info in systems.items():
        if info['mode'] == 'control' or info['unreachable']:
            continue
        for period in PERIODS:
            cell = cells.get((arm, bath, period))
            if cell is None:
                continue
            for mkey in cell['obs']:
                sc = score_at(info, cell, mkey, band_set)
                for c in counted_claims(info):
                    a = acc[(info['family'], info['cls'], c)]
                    a[2] += 1
                    a[0] += sc['claims'][c]['status'] == MET
                    a[1] += sc['claims'][c]['status'] in (MET, NOT_MET)
    return [dict(family=f, cls=cl, claim=c, n_cells=n, n_evaluable=ev, n_met=met, fraction_met=met / ev if ev else None)
            for (f, cl, c), (met, ev, n) in sorted(acc.items())]


def identifiability(scored):
    """Grid values of each extension parameter at which T is maximal (primary cell), over the other parameters."""
    rows = [dict(arm=a, **r['info']['ext_params'], T=r['T'], P=r['P'], m_cal=r['m_cal'])
            for a, r in scored.items() if r['status'] == 'OK' and r['info']['mode'] == 'ext']
    out = {}
    for sub in ('a', 'b', 'c', 'd'):
        sr = [r for r in rows if r['sub'] == sub]
        if not sr:
            continue
        t_max = max(r['T'] for r in sr)
        sets = {}
        for param in ('tau_s', 'tau_p', 'kappa_I', 'a_I'):
            vals = sorted({r[param] for r in sr})
            best = {v: max(r['T'] for r in sr if r[param] == v) for v in vals}
            sets[param] = dict(best_T_by_value={str(v): best[v] for v in vals},
                               maximal_at=[v for v in vals if best[v] == t_max])
        out[sub] = dict(T_max=t_max, arms_at_max=[r['arm'] for r in sr if r['T'] == t_max], parameters=sets)
    return out


# ------------------------------------------------------------------------------------ output

def clean(x):
    """JSON-safe copy: non-finite floats become None, tuples lists, keys strings."""
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [clean(v) for v in x]
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


def write_csv(path, rows, fields=None):
    rows = list(rows)
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def cell_label(bath, period):
    return f'B{bath:g}_P{period:g}'


def compact(dec):
    """The decision fields compared across applicability variants."""
    return dict(Q1=(dec['Q1'] or {}).get('outcome'), Q2=dec['Q2']['verdict'],
                Q2_classes={k: v['classes'] for k, v in dec['Q2']['per_lambda'].items()},
                Q3_sufficient={e: bool(v) for e, v in dec['Q3']['sufficient_by_endpoint'].items()},
                Q3_sufficient_insufficiency_arms={e: bool(v) for e, v in
                                                  dec['Q3']['sufficient_by_endpoint_insufficiency_arms'].items()},
                NG_H5_row=dec['NG_H5']['row'])


def write_all(run, out=None):
    """Score a finished run directory once and write every scorer output next to the raw files."""
    run = Path(run)
    out = Path(out) if out else run
    failed, failed_frozen = failed_gates(read_gates(run))
    if failed:
        raise SystemExit(f"refusing to score {run}: gate(s) failed: {', '.join(failed)}")
    cells, systems = read_cells(run)
    scen = read_scenario_runs(run)
    band = {reading: bands(reading) for reading in ('SEM', 'SD19')}
    scored = {(reading, b, p): score_run(cells, systems, band[reading], b, p)
              for reading in ('SEM', 'SD19') for b in BATHS for p in PERIODS}

    arms_rows, claim_rows, obs_rows, sev_rows = [], [], [], []
    for (b, p) in [(b, p) for b in BATHS for p in PERIODS]:
        sem, strict = scored[('SEM', b, p)], scored[('SD19', b, p)]
        reps = set(representatives({a: r for a, r in sem.items() if r['info']['mode'] != 'control'}))
        for aid, r in sem.items():
            info = r['info']
            row = dict(arm=aid, bath=b, period=p, family=info['family'], cls=info['cls'], mode=info['mode'],
                       mapping=info['mapping'], status=r['status'], reason=r.get('reason', ''),
                       representative=aid in reps)
            if r['status'] == 'OK':
                row.update(m_cal=r['m_cal'], r_star=r['rkey'])
                if 'T' in r:
                    s2 = strict[aid]
                    row.update(T=r['T'], P=r['P'], H=r['H'], H_n=r['H_n'], n_not_met=r['n_not_met'],
                               n_not_evaluable=r['n_not_eval'], T_sd19=s2.get('T'), H_sd19=s2.get('H'),
                               **{f'T_lam_{lam:g}': r['T_lam'][lam] for lam in K.PENALTY_GRID})
                    if info['mode'] == 'grid':
                        sev_rows.append(dict(arm=aid, bath=b, period=p, grid_family=info['grid_family'],
                                             T=r['T'], P=r['P'], H=r['H'], m_cal=r['m_cal'], r_star=r['rkey']))
                for c, cr in r['claims'].items():
                    cr2 = strict[aid]['claims'][c]
                    pr = prior_of(info, c) if info['mode'] != 'control' else None
                    claim_rows.append(dict(
                        arm=aid, bath=b, period=p, family=info['family'], cls=info['cls'], claim=c,
                        claim_class=cr['cls'], counted=cr['counted'], m_cal=r['m_cal'], r_star=r['rkey'],
                        value=cr['value'], band_lo=cr['band'][0], band_hi=cr['band'][1], status=cr['status'],
                        band_lo_sd19=cr2['band'][0], band_hi_sd19=cr2['band'][1], value_sd19=cr2['value'],
                        status_sd19=cr2['status'], prior=pr))
            arms_rows.append(row)
        for (arm, bath, period), cell in cells.items():
            if bath != b or period != p:
                continue
            for mkey, conds in cell['obs'].items():
                for cond, summ in conds.items():
                    if summ is None:
                        continue
                    obs_rows.append(dict(arm=arm, bath=bath, period=period, m=mkey, cond=cond, **observables(summ)))

    primary = scored[('SEM', *PRIMARY)]
    primary_sd = scored[('SD19', *PRIMARY)]
    dec = {cell_label(b, p): decisions(scored[('SEM', b, p)]) for b in BATHS for p in PERIODS}
    dec_sd = decisions(primary_sd)
    primary_dec = dec[cell_label(*PRIMARY)]
    sc_rows = score_scenarios(primary, cells, scen, band['SEM'])
    sc_rows_sd = score_scenarios(primary_sd, cells, scen, band['SD19'])
    rescue_rows, rescue_summary = score_rescue(primary, cells, scen)
    persistence = defaultdict(list)
    for r in sc_rows:
        if r['reproduces'] is True:
            persistence[r['arm']].append(f"{r['name']}" + ('' if r['kind'] == 'D' else f"({r['param']:g})"))
    surprise_rows = surprises({a: r for a, r in primary.items() if r['info']['mode'] != 'control'})
    rob = robustness(cells, systems, band['SEM'])
    ident = identifiability(primary)
    base = compact(primary_dec)
    dependent = {label: {k: v for k, v in compact(d).items() if v != base[k]}
                 for label, d in dec.items() if compact(d) != base}

    write_csv(out / 'arms.csv', arms_rows)
    write_csv(out / 'claims.csv', claim_rows)
    write_csv(out / 'observables.csv', obs_rows)
    write_csv(out / 'severity_table.csv', sev_rows)
    write_csv(out / 'scenarios.csv', sc_rows)
    write_csv(out / 'rescue.csv', rescue_rows)
    write_csv(out / 'robustness.csv', rob)
    write_csv(out / 'surprises.csv', [dict(r, band=f"{r['band'][0]}..{r['band'][1]}") for r in surprise_rows]
              or [dict(arm='none')])
    verdict = dict(
        primary_cell=dict(bath=PRIMARY[0], period=PRIMARY[1]), decisions=dec, primary=primary_dec,
        sd19_primary=dec_sd, persistence_reproducing=dict(persistence), persistence_reproducing_sd19={
            a: [r['name'] for r in sc_rows_sd if r['arm'] == a and r['reproduces'] is True]
            for a in {r['arm'] for r in sc_rows_sd}},
        rescue=rescue_summary, identifiability=ident, applicability_dependent=dependent,
        n_surprises=len(surprise_rows), bands_sem={k: list(v) for k, v in band['SEM'].items()},
        bands_sd19={k: list(v) for k, v in band['SD19'].items()})
    (out / 'verdict.json').write_text(json.dumps(clean(verdict), indent=1) + '\n')
    manifest = dict(score_sha256=sha256(__file__), constants_sha256=sha256(Path(K.__file__)),
                    gates_failed=failed, gates_failed_at_frozen_tolerance=failed_frozen,
                    inputs={n: sha256(run / n) for n in ('systems.csv', 'schedules.csv', 'calibrations.csv',
                                                          'failures.csv', 'scenario_schedules.csv', 'gates.json',
                                                          'run_manifest.json')
                            if (run / n).exists()})
    (out / 'score_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print(f"scored {len(arms_rows)} arm cells, {len(claim_rows)} claim rows; surprises {len(surprise_rows)}")
    print('Q1', (primary_dec['Q1'] or {}).get('outcome'))
    print('Q2', primary_dec['Q2']['verdict'])
    print('NG-H5', primary_dec['NG_H5']['row'], primary_dec['NG_H5']['status'])
    return 0


def main(argv=None):                                   # pragma: no cover - exercised by the run
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--out', default=None)
    args = ap.parse_args(argv)
    return write_all(Path(args.run), args.out)


if __name__ == '__main__':                             # pragma: no cover
    sys.exit(main())
