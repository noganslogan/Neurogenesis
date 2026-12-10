"""Phase 0.6 report tables: markdown tables written from the committed scorer and post hoc CSVs.

Every number quoted in docs/PHASE_0_6.md is meant to be a copy of a cell printed here, so the report can be audited
against files rather than against memory. The script reads files only; it integrates nothing and decides nothing.

    python -m experiments.phase06.report_tables --run results/phase-0.6/run \
        --posthoc results/phase-0.6/posthoc --out results/phase-0.6/report_tables.md
"""
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from experiments.phase06 import provenance as PV
from experiments.phase06 import score as S
from neurogenesis.model import BASE

PRIMARY = (1.0, 120.0)
CLAIM_TEXT = {
    'K1': 'resting store I/C (P)', 'K1A': 'resting store I/C (A)', 'K2': 'F1 ratio I/C', 'K3': 'F1 ratio R/C',
    'K4': 'control F4/F1 (E1)', 'K5': 'iron-deficient F4/F1 (E2)', 'K6': 'control V4-/V1-',
    'K6c': 'V4-/V1- of I over that of C', 'K7': 'iron-deficient V4-/V1- (E3)', 'K7R': 'iron-replete V4-/V1-',
    'K8': 'signature index S of I', 'K9': 'F4(R)/F4(C) (E4)', 'K10': 'iron-replete F4/F1 (E4)',
    'K11': 'resting store R/C (P)', 'K11A': 'resting store R/C (A)', 'K12': 'E4/E1 in C, I and R',
    'K13': 'F4/F1 of every condition (reference arms)'}
CLAIM_ORDER = tuple(CLAIM_TEXT)
STIM_H = 5. / 3600.
GROUPS = ('C1', 'C2', 'C3', 'C4a', 'C4b', 'C4c', 'C4d', 'C5 no exo', 'C5 exo')


def num(x, nd=4):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if math.isnan(v):
        return '–'
    if math.isinf(v):
        return 'inf'
    return f'{v:.{nd}g}'


def table(rows, cols, heads=None):
    heads = heads or cols
    out = ['| ' + ' | '.join(heads) + ' |', '|' + '|'.join(['---'] * len(cols)) + '|']
    for r in rows:
        out.append('| ' + ' | '.join(str(r.get(c, '')) for c in cols) + ' |')
    return '\n'.join(out)


def group_of(r):
    fam, cls = r['family'], r['cls']
    if fam == 'C4':
        return 'C4' + cls
    if fam == 'C5':
        return 'C5 exo' if cls != 'REF' else 'C5 no exo'
    return fam


def is_primary(r):
    return (float(r['bath']), float(r['period'])) == PRIMARY


def section(title, body, note=None):
    s = f'### {title}\n\n{body}\n'
    if note:
        s += f'\n{note}\n'
    return s + '\n'


def t_reference(claims):
    rows = []
    for r in claims:
        if r['arm'] == 'control' and is_primary(r):
            lo, hi = r['band_lo'], r['band_hi']
            rows.append(dict(claim=r['claim'], what=CLAIM_TEXT[r['claim']], cls=r['claim_class'],
                             band=f'{num(lo, 3)} to {num(hi, 3)}', value=num(r['value']), status=r['status']))
    rows.sort(key=lambda r: CLAIM_ORDER.index(r['claim']))
    return table(rows, ['claim', 'what', 'cls', 'band', 'value', 'status'],
                 ['Claim', 'Quantity', 'Class', 'Frozen band', 'Value', 'Status'])


def window_fraction(m, v_minus, v_rest, leak, fire0, stim_h=STIM_H):
    """Closed form of F = G/V- for one stimulation window of the reference structure, refill held constant.

    Net refill R0 = (leak + fire0) V_rest is the resting balance of dV/dt = R - leak V - fire V. During a window
    fire = m fire0, so dV/dt = R0 - k V with k = leak + m fire0, and the evoked gross release is
    G = (m - 1) fire0 * integral of V dt. With rho = R0 / (k V-):
        F = G / V- = (m - 1) fire0 [rho T + (1 - rho)(1 - exp(-k T)) / k].
    Units: 1/h and h. The cytosolic pool is held fixed, so this is an approximation the model's own value checks.
    """
    k = leak + m * fire0
    rho = (leak + fire0) * v_rest / (k * v_minus)
    return (m - 1.) * fire0 * (rho * stim_h + (1. - rho) * (1. - math.exp(-k * stim_h)) / k)


def t_window_algebra(obs):
    rows = []
    for r in obs:
        if r['arm'] == 'control' and is_primary(r) and r['cond'] == 'C':
            m, v0 = float(r['m']), float(r['V0'])
            v41, f1, f41 = float(r['V41']), float(r['F1']), float(r['F41'])
            c1 = window_fraction(m, v0, v0, BASE.leak, BASE.fire)
            c4 = window_fraction(m, v0 * v41, v0, BASE.leak, BASE.fire)
            rows.append(dict(m=num(m, 3), f1=num(f1, 5), c1=num(c1, 5), ratio=num(f1 / c1, 5), v41=num(v41, 4),
                             f41=num(f41, 5), c41=num(c4 / c1, 5), dpp=num((c4 / c1 - f41) * 100., 2)))
    rows.sort(key=lambda r: float(r['m']))
    return table(rows, ['m', 'f1', 'c1', 'ratio', 'v41', 'f41', 'c41', 'dpp'],
                 ['Drive m', 'F1 (model)', 'F1 (closed form)', 'Model / closed form', 'V4-/V1- (model)', 'F4/F1 (model)',
                  'F4/F1 (closed form at the model V4-)', 'Closed form minus model (percentage points)'])


TRACE_PICKS = (('control', 'C'), ('xd_s1800_p3600', 'C'), ('xd_s1800_p3600', 'I'), ('xd_s1800_p3600', 'R0.5'),
               ('xb_s300', 'C'), ('xb_s300', 'I'), ('vmat@P+xd', 'C'), ('vmat@P+xd', 'I'))


def t_traces(sched, drive, picks=TRACE_PICKS):
    rows = []
    for arm, cond in picks:
        m = str(int(float(drive[arm])))
        for r in sched:
            if (r['arm'] == arm and r['cond'] == cond and is_primary(r) and str(int(float(r['m']))) == m):
                rows.append(dict(arm=arm, cond=cond, m=m, n=r['n'], v=num(r['V_pre'], 5), g=num(r['G'], 5),
                                 f=num(r['F'], 4), e=num(r['Ebar'], 4)))
    return table(rows, ['arm', 'cond', 'm', 'n', 'v', 'g', 'f', 'e'],
                 ['Arm', 'Condition', 'm', 'Stimulation', 'V- (uM, store at onset)', 'G (uM, evoked gross release)',
                  'F (fraction per event; pool fraction G/V- for the reference arm)', 'Events per vesicle'])


def t_gates(gates):
    rows = []
    for g in gates:
        m, t, f = g['measured'], g['tolerance'], g['frozen_tolerance']
        rows.append(dict(gate=g['gate'], name=g['name'], measured=json.dumps(m) if isinstance(m, dict) else num(m, 3),
                         tol=json.dumps(t) if isinstance(t, dict) else num(t, 3), passed='yes' if g['passed'] else 'NO',
                         frozen='yes' if g['passed_frozen'] else 'NO'))
    return table(rows, ['gate', 'name', 'measured', 'tol', 'passed', 'frozen'],
                 ['Gate', 'Check', 'Measured', 'Tolerance used', 'Passed', 'Passed at the frozen tolerance'])


def t_families(arms):
    by = defaultdict(list)
    for r in arms:
        if is_primary(r) and r['status'] == 'OK' and r['mode'] != 'control' and r['T']:
            by[group_of(r)].append(r)
    rows = []
    for g in GROUPS:
        a = by.get(g, [])
        if not a:
            continue
        best = max(a, key=lambda r: float(r['T']))
        rows.append(dict(group=g, n=len(a), Tmax=best['T'], arm=best['arm'], Pmin=min(int(r['P']) for r in a),
                         Hmax=num(max(float(r['H']) for r in a if r['H']), 3),
                         t0=num(max(float(r['T_lam_0']) for r in a), 4), t25=num(max(float(r['T_lam_0.25']) for r in a), 4),
                         t5=num(max(float(r['T_lam_0.5']) for r in a), 4), t1=num(max(float(r['T_lam_1']) for r in a), 4),
                         sd=max(int(r['T_sd19']) for r in a)))
    return table(rows, ['group', 'n', 'Tmax', 'arm', 'Pmin', 'Hmax', 't0', 't25', 't5', 't1', 'sd'],
                 ['Group', 'Arms', 'Best T', 'An arm at best T', 'Fewest P', 'Best H', 'Best T (lambda 0)', '(0.25)', '(0.5)',
                  '(1)', 'Best T, SD19 reading'])


def endpoint_status(claims, reading):
    key = 'status' if reading == 'SEM' else 'status_sd19'
    st = defaultdict(dict)
    for r in claims:
        if is_primary(r):
            st[r['arm']][r['claim']] = r[key]
    out = {}
    for a, d in st.items():
        out[a] = dict(E1=d.get('K4'), E2=d.get('K5'), E3=d.get('K7'),
                      E4='MET' if d.get('K9') == 'MET' and d.get('K10') == 'MET' else (d.get('K9'), d.get('K10')))
    return out


def t_endpoints(arms, claims, reading):
    fam = {r['arm']: group_of(r) for r in arms if is_primary(r) and r['mode'] != 'control'}
    ep = endpoint_status(claims, reading)
    rows = []
    for g in GROUPS:
        members = [a for a, f in fam.items() if f == g and a in ep]
        row = dict(group=g, n=len(members))
        for e in ('E1', 'E2', 'E3', 'E4'):
            met = [a for a in members if ep[a][e] == 'MET']
            row[e] = f'{len(met)} of {len(members)}'
        rows.append(row)
    return table(rows, ['group', 'n', 'E1', 'E2', 'E3', 'E4'],
                 ['Group', 'Arms', 'E1 (K4) MET', 'E2 (K5) MET', 'E3 (K7) MET', 'E4 (K9 and K10) MET'])


def t_scorecard(arms, claims, only_reps=True):
    ep = endpoint_status(claims, 'SEM')
    rows = []
    order = {g: i for i, g in enumerate(GROUPS)}
    for r in arms:
        if not is_primary(r) or r['mode'] == 'control' or r['status'] != 'OK':
            continue
        if only_reps and r['representative'] != 'True':
            continue
        e = ep[r['arm']]
        rows.append(dict(group=group_of(r), arm=r['arm'], map=r['mapping'], m=num(r['m_cal'], 4), rstar=r['r_star'], T=r['T'],
                         P=r['P'], H=num(r['H'], 3), t25=num(r['T_lam_0.25'], 4), t5=num(r['T_lam_0.5'], 4),
                         t1=num(r['T_lam_1'], 4), sd=r['T_sd19'],
                         E=''.join(k[1] if e[k] == 'MET' else '-' for k in ('E1', 'E2', 'E3', 'E4'))))
    rows.sort(key=lambda r: (order[r['group']], -int(r['T']), r['arm']))
    return table(rows, ['group', 'arm', 'map', 'm', 'rstar', 'T', 'P', 'H', 't25', 't5', 't1', 'sd', 'E'],
                 ['Group', 'Arm', 'Map', 'm_cal', 'r*', 'T', 'P', 'H', 'T-0.25P', 'T-0.5P', 'T-P', 'T (SD19)', 'Endpoints met'])


def t_robustness(path, claims=('K4', 'K5', 'K6c', 'K7', 'K8', 'K9', 'K10', 'K12')):
    by = defaultdict(dict)
    for r in S.read_csv(path):
        g = group_of(dict(family=r['family'], cls=r['cls']))
        by[g][r['claim']] = (int(r['n_met']), int(r['n_evaluable']))
    rows = []
    for g in GROUPS:
        if g not in by:
            continue
        row = dict(group=g)
        for c in claims:
            m = by[g].get(c)
            row[c] = f'{m[0]} of {m[1]}' if m and m[1] else '–'
        rows.append(row)
    return table(rows, ['group'] + list(claims), ['Group'] + list(claims))


def t_scenarios(scen, arms, names=('D1', 'D2', 'D3', 'D4', 'D5', 'D7')):
    rows = []
    for aid in arms:
        for r in scen:
            if r['arm'] != aid or r['status'] != 'ok':
                continue
            if r['kind'] == 'D' and r['name'] in names or r['kind'] in ('D6', 'D6b'):
                rows.append(dict(arm=aid, scenario=r['name'], K7R=r['K7R'], K9=r['K9'], K10=r['K10'], K11=r['K11'],
                                 f4=num(r['F4_over_control'], 4), f41=num(r['F41'], 4), v41=num(r['V41'], 4),
                                 ok='yes' if r['reproduces'] == 'True' else 'no'))
    return table(rows, ['arm', 'scenario', 'K7R', 'K9', 'K10', 'K11', 'f4', 'f41', 'v41', 'ok'],
                 ['Arm', 'Scenario', 'K7R', 'K9', 'K10', 'K11', 'F4(R)/F4(C)', 'F4/F1 (R)', 'V4-/V1- (R)', 'Reproduces'])


def t_surprises(path):
    rows = S.read_csv(path)
    cnt = Counter((r['claim'], r['direction']) for r in rows)
    arms = defaultdict(set)
    for r in rows:
        arms[(r['claim'], r['direction'])].add(r['arm'])
    out = [dict(claim=c, direction=d, n=n, arms=', '.join(sorted(arms[(c, d)])[:6]) + (' ...' if len(arms[(c, d)]) > 6 else ''))
           for (c, d), n in sorted(cnt.items())]
    return table(out, ['claim', 'direction', 'n', 'arms'], ['Claim', 'Direction', 'Cells', 'Arms (first six)'])


def t_variants(path):
    rows = S.read_csv(path)
    base = {r['arm']: r for r in rows if r['variant'] == 'base'}
    claims = ('K4', 'K5', 'K6c', 'K7', 'K8', 'K12', 'K13')
    n = Counter()
    dev = Counter()
    where = defaultdict(list)
    for r in rows:
        if r['variant'] == 'base':
            continue
        for c in claims:
            n[c] += 1
            if r[c] != base[r['arm']][c]:
                dev[c] += 1
                where[c].append(f"{r['arm']}/{r['variant']}")
    out = [dict(claim=c, cells=n[c], changed=dev[c], detail='; '.join(where[c][:4]) + (' ...' if len(where[c]) > 4 else ''))
           for c in claims]
    return table(out, ['claim', 'cells', 'changed', 'detail'], ['Claim', 'Cells (22 variants x 10 arms)', 'Status differs from base',
                                                                'Where (first four)'])


MATRIX_ARMS = ('control', 'datx0.5', 'th@P', 'vmat@P', 'xb_s300', 'xd_s1800_p3600', 'vmat@P+xd', 'dat0.5+vmat@P+xd')
CLASS_LETTER = {'FIT': 'F', 'HELD': 'H', 'DERIVED': 'D', 'STRUCT': 'S', 'NR': 'N'}
STATUS_SHORT = {'MET': 'MET', 'NOT MET': 'not met', 'NOT EVALUABLE': '\u2013', 'NOT REPRESENTABLE': 'n/r',
                'NOT APPLICABLE': 'n/a'}


def t_matrix(claims, arms=MATRIX_ARMS):
    cl = {(r['arm'], r['claim']): r for r in claims if is_primary(r)}
    rows = []
    for c in CLAIM_ORDER:
        row = dict(claim=c, what=CLAIM_TEXT[c])
        for a in arms:
            r = cl.get((a, c))
            if r is None:
                row[a] = ''
            elif r['status'] in ('MET', 'NOT MET'):
                row[a] = f"{num(r['value'], 3)} {STATUS_SHORT[r['status']]} [{CLASS_LETTER.get(r['claim_class'], '?')}]"
            else:
                row[a] = STATUS_SHORT[r['status']]
        rows.append(row)
    return table(rows, ['claim', 'what'] + list(arms), ['Claim', 'Quantity'] + list(arms))


def t_rescue(verdict, arms):
    rows = []
    for a in arms:
        r = verdict['rescue'].get(a)
        if r is None:
            continue
        deg = [f"{p['a']}~{p['b']}" for p in r['pairs'] if p['degenerate']]
        rows.append(dict(arm=a, full=', '.join(r['fully_rescue']) or 'none', no=', '.join(r['not_rescuing']) or 'none',
                         deg=', '.join(deg) or 'none', obs=', '.join(r['observables_defined'])))
    return table(rows, ['arm', 'full', 'no', 'deg', 'obs'],
                 ['Arm', 'Component that fully rescues', 'Components that do not', 'Observationally degenerate pairs',
                  'Observables defined'])


def t_applicability(verdict):
    rows = []
    for key in ('B1_P120', 'B1_P125', 'B10_P120', 'B10_P125', 'B100_P120', 'B100_P125'):
        d = verdict['decisions'][key]
        cls = '; '.join(f"lambda {k}: {', '.join(v['classes'])}" for k, v in d['Q2']['per_lambda'].items())
        e3 = d['Q3']['sufficient_by_endpoint_insufficiency_arms']['E3']
        rows.append(dict(cell=key, q2=cls, q3_e3=', '.join(e3) or 'none',
                         h5=', '.join(d['NG_H5']['meets_E1_to_E4']) or 'none'))
    return table(rows, ['cell', 'q2', 'q3_e3', 'h5'],
                 ['Cell', 'Leading classes by lambda (Q2)', 'DAT-insufficiency arms that meet E3 (Q3)',
                  'DAT-containing arms that meet E1 to E4 (NG-H5)'])


def t_identifiability(verdict):
    rows = []
    for sub, rec in sorted(verdict['identifiability'].items()):
        par = rec['parameters']
        rows.append(dict(sub=sub, tmax=rec['T_max'], at=', '.join(rec['arms_at_max']),
                         ts=', '.join(f'{k}: T {v}' for k, v in par['tau_s']['best_T_by_value'].items()),
                         tp=', '.join(f'{k}: T {v}' for k, v in par['tau_p']['best_T_by_value'].items())))
    return table(rows, ['sub', 'tmax', 'at', 'ts', 'tp'],
                 ['Sub-arm', 'Best T', 'Arms at best T', 'Best T by tau_s (s)', 'Best T by tau_p (s)'])


WATCH_ARMS = ('datx0.75', 'datx0.5', 'dat@A', 'thx0.5', 'th@A', 'vmatx0.5', 'vmat@A', 'kmx2', 'leakx2', 'xb_s300',
              'xd_s1800_p3600', 'vmat@P+xd', 'dat0.5+vmat@P+xd', 'dat0.5+th@P')


def t_watch(path):
    rows = {r['arm']: r for r in S.read_csv(path)}
    out = []
    for a in WATCH_ARMS:
        r = rows.get(a)
        if r is None:
            continue
        out.append(dict(arm=a, v0=num(r['V0_ratio'], 3), vp=num(r['V_pre4_ratio'], 3), k6c=num(r['K6c_ratio'], 3),
                        g1=num(r['G1_ratio'], 3), g4=num(r['G4_ratio'], 3), f41=num(r['F41_I'], 4),
                        up=r['store_up_release_down'], fast=r['faster_fractional_store_loss'],
                        slow=r['slower_fractional_store_loss'], pore=r['per_event_fraction_changes']))
    return table(out, ['arm', 'v0', 'vp', 'k6c', 'g1', 'g4', 'f41', 'up', 'fast', 'slow', 'pore'],
                 ['Arm', 'Resting store I/C', 'Store at onset of stim. 4, I/C', 'K6c', 'G1 I/C', 'G4 I/C', 'F4/F1 (I)',
                  'Store up, release down', 'Faster fractional loss', 'Slower fractional loss', 'Per-event fraction changes'])


def t_conceal(path):
    rows = S.read_csv(path)
    cols = list(rows[0].keys())
    return table([{k: (num(v, 4) if k not in ('with_dat', 'without_dat') else v) for k, v in r.items()} for r in rows], cols)


def t_isi(path):
    rows = [r for r in S.read_csv(path) if r['status'] == 'ok']
    sel = []
    for a, conds in (('xd_s300_p3600', ('C', 'I')), ('xd_s1800_p3600', ('C', 'I')), ('xd_s1800_p900', ('C',)),
                     ('xd_s1800_p14400', ('C',)), ('datx0.5', ('C', 'I')), ('th@A', ('C', 'I'))):
        for cnd in conds:
            line = {r['period']: r for r in rows if r['arm'] == a and r['cond'] == cnd}
            if not line:
                continue
            sel.append(dict(arm=a, cond=cnd, **{f'F41 {int(float(p))} s': num(line[p]['F41'], 3) for p in sorted(line, key=float)},
                            **{f'E41 {int(float(p))} s': num(line[p]['E41'], 3) for p in sorted(line, key=float)[:0]}))
    cols = list(dict.fromkeys(k for r in sel for k in r))
    t1 = table(sel, cols)
    sel2 = []
    for a in ('xd_s1800_p900', 'xd_s1800_p3600', 'xd_s1800_p14400'):
        line = {r['period']: r for r in rows if r['arm'] == a and r['cond'] == 'C'}
        sel2.append(dict(arm=a, **{f'E4/E1 {int(float(p))} s': num(line[p]['E41'], 3) for p in sorted(line, key=float)}))
    cols2 = list(dict.fromkeys(k for r in sel2 for k in r))
    return t1 + '\n\n' + table(sel2, cols2)


def n_components(arm):
    """Lesion components of an arm as the protocol lists them: DAT, store setter, loading, pore, availability, hazard.
    A name is split at '+'; the two-state extension 'xd' counts as pore plus availability."""
    return sum(2 if tok.startswith('xd') else 1 for tok in arm.split('+'))


def t_smallest(arms):
    """The frozen rule: among arms with T at least T_max - 1, fewest P, ties to fewer components. The scorer has no
    code for this rule, so it is applied here to arms.csv, after scoring."""
    ok = [r for r in arms if is_primary(r) and r['status'] == 'OK' and r['mode'] != 'control' and r['T']]
    tmax = max(int(r['T']) for r in ok)
    cand = [r for r in ok if int(r['T']) >= tmax - 1]
    best = min(int(r['P']) for r in cand)
    least = [r for r in cand if int(r['P']) == best]
    k = min(n_components(r['arm']) for r in least)
    pick = [r for r in least if n_components(r['arm']) == k]
    rows = [dict(arm=r['arm'], T=r['T'], P=r['P'], comp=n_components(r['arm']), H=num(r['H'], 3), tmax=tmax,
                 chosen='yes' if r in pick else 'tie on P, more components') for r in sorted(least, key=lambda r: r['arm'])]
    return table(rows, ['arm', 'T', 'P', 'comp', 'H', 'tmax', 'chosen'],
                 ['Arm with fewest P among T >= T_max - 1', 'T', 'P', 'Components', 'H', 'T_max', 'Smallest defensible'])


def build(run, posthoc):
    run, posthoc = Path(run), Path(posthoc)
    arms, claims = S.read_csv(run / 'arms.csv'), S.read_csv(run / 'claims.csv')
    gates = json.loads((run / 'gates.json').read_text())
    verdict = json.loads((run / 'verdict.json').read_text())
    scen = S.read_csv(run / 'scenarios.csv')
    parts = ['# Phase 0.6 report tables\n\nGenerated by `python -m experiments.phase06.report_tables`. Primary cell: bath x1, '
             'period 120 s, SEM reading unless stated. Every table is a view of a committed CSV or JSON file.\n']
    parts.append(section('T01 Unchanged reference (Experiment B), primary cell', t_reference(claims),
                         'K4, K6 and K13 are the only claims the unchanged control can evaluate; the rest need an iron-deficient '
                         'or replete condition.'))
    obs = S.read_csv(run / 'observables.csv')
    parts.append(section('T01b First-window algebra of the reference structure against the model, unchanged control',
                         t_window_algebra(obs),
                         'Closed form: F = (m - 1) fire0 [rho T + (1 - rho)(1 - exp(-k T))/k], k = leak + m fire0, '
                         'rho = (leak + fire0) V0 / (k V-), net refill held at its resting value (section 4 of the report).'))
    drive = json.loads((run / 'drive_selection.json').read_text())
    parts.append(section('T01c Per-stimulation traces at the calibrated drive, primary cell',
                         t_traces(S.read_csv(run / 'schedules.csv'), drive)))
    parts.append(section('T02 Gates', t_gates(gates)))
    parts.append(section('T03 Groups of arms: best scores', t_families(arms)))
    parts.append(section('T04a Endpoints reached, SEM reading', t_endpoints(arms, claims, 'SEM')))
    parts.append(section('T04b Endpoints reached, SD19 (strict) reading', t_endpoints(arms, claims, 'SD19')))
    parts.append(section('T05 Cells meeting each claim over the whole grid (drive x r* x bath x period)',
                         t_robustness(run / 'robustness.csv')))
    parts.append(section('T06 Claim by claim, eight arms (class in brackets: F fitted, H held out, D derived, S structural)',
                         t_matrix(claims)))
    parts.append(section('T07 Representative arms', t_scorecard(arms, claims)))
    parts.append(section('T07b The smallest defensible model (frozen rule, applied to arms.csv after scoring)', t_smallest(arms)))
    names = [a for a in ('xd_s1800_p3600', 'xb_s300', 'vmat@P+xd', 'dat0.5+vmat@P+xd', 'th@P') if any(r['arm'] == a for r in scen)]
    parts.append(section('T08 Scenarios D', t_scenarios(scen, names)))
    persist = {a: v for a, v in verdict['persistence_reproducing'].items() if v}
    parts.append(section('T09 Arms and scenarios that reproduce the restoration pattern without fitting r',
                         table([dict(arm=a, scenarios=', '.join(v)) for a, v in sorted(persist.items())], ['arm', 'scenarios'],
                               ['Arm', 'Scenarios (K7R, K9, K10, K11 all MET)'])))
    rescue_arms = ('xd_s1800_p3600', 'xb_s300', 'th@P', 'vmat@P', 'datx0.5', 'dat@A', 'vmat@P+xd', 'th@P+xd', 'dat0.5+xd',
                   'dat0.75+xd', 'dat0.5+th@P', 'dat0.5+vmat@P', 'dat0.75+th@P+xd', 'dat0.5+vmat@P+xd')
    parts.append(section('T10 Experiment E: mechanism-specific rescue', t_rescue(verdict, rescue_arms)))
    parts.append(section('T11 Surprise rule (frozen Q7), cells by claim and direction', t_surprises(run / 'surprises.csv')))
    parts.append(section('T12 Applicability variants', t_applicability(verdict)))
    parts.append(section('T13 Identifiability of the extension timescales', t_identifiability(verdict)))
    if (posthoc / 'drive_fine_summary.csv').exists():
        rows = S.read_csv(posthoc / 'drive_fine_summary.csv')
        cols = list(rows[0].keys())
        parts.append(section('T14 Post hoc: finer drive grid summary',
                             table([{k: num(v, 4) if k != 'arm' else v for k, v in r.items()} for r in rows], cols)))
    if (posthoc / 'watch.csv').exists():
        parts.append(section('T16 Post hoc: store against transmission, selected arms', t_watch(posthoc / 'watch.csv')))
    if (posthoc / 'conceal.csv').exists():
        parts.append(section('T17 Post hoc: does synthesis compensation conceal a DAT lesion?', t_conceal(posthoc / 'conceal.csv')))
    if (posthoc / 'isi.csv').exists():
        parts.append(section('T18 Post hoc: interstimulus-interval dependence', t_isi(posthoc / 'isi.csv')))
    if (posthoc / 'variants.csv').exists():
        parts.append(section('T15 Post hoc: reference-parameter variants', t_variants(posthoc / 'variants.csv')))
    return '\n'.join(parts)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--posthoc', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    text = build(args.run, args.posthoc)
    Path(args.out).write_text(text)
    print('report tables written to', args.out, f'({len(text.splitlines())} lines)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
