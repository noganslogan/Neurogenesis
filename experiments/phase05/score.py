"""Score the six frozen Phase 0.5 Stage A predictions from archived run records.

    python -m experiments.phase05.score --run results/phase-0.5

Thresholds are copied from experiments/phase05/PROTOCOL.md and are not tuned. The
only tolerance not stated there is TOL, used for the monotonicity and bound
comparisons P3 and P6 so that integrator noise is not read as a violation; it equals
the 1e-6 Radau cross-check tolerance of the numerical acceptance section.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from experiments.phase05 import engine as E

T_LIST = (900, 1800, 3600)
O_FLOOR, R1800_MAX, R3600_MAX = .80, .80, .50
O_SENSITIVITY = (.9, .7)
TOL = 1e-6
PHI_ORDER = (1., .75, .5, .25, .1)
TH_ONLY = ['chronic_phi0.5_d1', 'chronic_phi0.25_d1', 'chronic_phi0.1_d1']
DAT_ONLY = 'chronic_phi1_d0.75'
SCHEDULES = ('S1_k3', 'S1_k10', 'S1_k30', 'S2')
E1_TAGS = [E.arm_tag(a) for a in E.ARMS if a is not None]
SCALING_ARMS = ('E1_A2_tau60_rho1', 'E1_A5_tau60_rho1', 'E1_A20_tau60_rho1')


def sid(phi, d, kind='chronic'):
    return f'{kind}_phi{phi:g}_d{d:g}'


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def load(run):
    run = Path(run)
    data = {}
    for r in read(run / 's1_trajectories.csv'):
        key = (r['sid'], r['arm'], f"S1_k{r['k']}")
        data.setdefault(key, {})[float(r['t'])] = float(r['eda'])
        data[key]['rest'] = float(r['rest_eda'])
    pulses = np.load(run / 's2_pulses.npz')
    for name in pulses.files:
        if name == 'columns':
            continue
        s, arm = name.split('__')
        arr = pulses[name]
        columns = list(pulses['columns'])
        data[(s, arm, 'S2')] = dict(peak=arr[:, columns.index('peak_excess')])
    s0 = {(r['sid'], r['arm']): {k: float(v) for k, v in r.items() if k not in ('sid', 'arm')}
          for r in read(run / 's0.csv')}
    return data, s0


def excesses(record, schedule):
    """Return (e_on, {T: e(T)}) or None when the run is absent."""
    if record is None:
        return None
    if schedule == 'S2':
        peak = record['peak']
        return float(peak[0]), {T: float(peak[T - 1]) for T in T_LIST}
    rest = record['rest']
    return record[5.] - rest, {T: record[float(T)] - rest for T in T_LIST}


def metrics(data):
    rows = []
    for (s, arm, schedule) in sorted(data):
        ref = excesses(data.get((E.REFERENCE_SID, arm, schedule)), schedule)
        cur = excesses(data[(s, arm, schedule)], schedule)
        if ref is None or cur is None or ref[0] <= 0 or cur[0] <= 0:
            rows.append(dict(sid=s, arm=arm, schedule=schedule, valid=False))
            continue
        w = {T: cur[1][T] / cur[0] for T in T_LIST}
        wr = {T: ref[1][T] / ref[0] for T in T_LIST}
        row = dict(sid=s, arm=arm, schedule=schedule, valid=True, e_on=cur[0],
                   O=cur[0] / ref[0])
        for T in T_LIST:
            row[f'W{T}'] = w[T]
            row[f'R{T}'] = w[T] / wr[T]
        for floor in (O_FLOOR,) + O_SENSITIVITY:
            row[f'SIG_O{floor:g}'] = bool(row['O'] >= floor and row['R1800'] <= R1800_MAX
                                          and row['R3600'] <= R3600_MAX)
        rows.append(row)
    return rows


def find(rows, **kw):
    return [r for r in rows if r['valid'] and all(r[k] == v for k, v in kw.items())]


def p_signature(rows, arms, floor_key):
    hits = [(r['sid'], r['arm'], r['schedule'], round(r['O'], 4), round(r['R1800'], 4),
             round(r['R3600'], 4))
            for r in rows if r['valid'] and r['sid'] in TH_ONLY and r['arm'] in arms
            and r[floor_key]]
    return hits


def verdicts(rows, s0):
    out = []

    def add(name, met, detail):
        out.append(dict(prediction=name, verdict='MET' if met else 'NOT MET', detail=detail))

    # P1 and P2: SIG on a chronic TH-only system, reference arm and E1 arms.
    for name, arms in (('P1_reference_structure', ['REF']), ('P2_extension_sufficiency', E1_TAGS)):
        hits = p_signature(rows, arms, f'SIG_O{O_FLOOR:g}')
        sens = {f: len(p_signature(rows, arms, f'SIG_O{f:g}')) for f in O_SENSITIVITY}
        detail = f'{len(hits)} (system, arm, schedule) cells satisfy SIG at O>={O_FLOOR:g}; ' \
                 f'at O>=0.9: {sens[.9]}, at O>=0.7: {sens[.7]}; hits={hits[:12]}'
        if name.startswith('P2'):
            minimal = {}
            for schedule in SCHEDULES:
                got = [int(a.split('_A')[1].split('_')[0]) for (s, a, sc, *_)
                       in p_signature(rows, SCALING_ARMS, f'SIG_O{O_FLOOR:g}') if sc == schedule]
                minimal[schedule] = min(got) if got else None
            detail += f'; smallest A_max on grid (tau 60, rho50 1) meeting SIG: {minimal}'
        add(name, bool(hits), detail)

    # P3: chronic TH-only R_T does not rise as phi falls, every arm, schedule and T.
    violations = []
    for arm in ['REF'] + E1_TAGS:
        for schedule in SCHEDULES:
            for T in T_LIST:
                seq = []
                for phi in PHI_ORDER:
                    got = find(rows, sid=sid(phi, 1.), arm=arm, schedule=schedule)
                    seq.append(got[0][f'R{T}'] if got else np.nan)
                for a, b, pa, pb in zip(seq, seq[1:], PHI_ORDER, PHI_ORDER[1:]):
                    if np.isfinite(a) and np.isfinite(b) and b > a + TOL:
                        violations.append((arm, schedule, T, pa, pb, round(a, 6), round(b, 6)))
    add('P3_monotonicity', not violations,
        f'{len(violations)} violations of non-increasing R_T as phi falls; first: {violations[:8]}')

    # P4: clearance time separates TH from DAT lesion at S0, reference arm.
    ref_c = s0[(E.REFERENCE_SID, 'REF')]['clearance_half_s']
    th = {s: s0[(s, 'REF')]['clearance_half_s'] / ref_c for s in
          ('chronic_phi0.5_d1', 'chronic_phi0.25_d1')}
    dat = s0[(DAT_ONLY, 'REF')]['clearance_half_s'] / ref_c
    ok = all(abs(v - 1) <= .10 for v in th.values()) and dat >= 1.20
    add('P4_discrimination', ok, f'C/C_ref: TH-only {th}; DAT-only {dat:.4f} (capacity scaling gives 1.333)')

    # P5: competing DAT route on S2 reference arm.
    r = find(rows, sid=DAT_ONLY, arm='REF', schedule='S2')
    r1800 = r[0]['R1800'] if r else np.nan
    peak = s0[(DAT_ONLY, 'REF')]['peak_excess'] / s0[(E.REFERENCE_SID, 'REF')]['peak_excess']
    add('P5_competing_route', bool(r1800 <= .95 and peak > 1),
        f'DAT-only S2 R1800={r1800:.4f} (<=0.95 required); S0 early peak ratio {peak:.4f} (>1 required)')

    # P6: acute phi=0 is the lower bound on R_T against acute phi=0.5, reference arm.
    bad = []
    for schedule in SCHEDULES:
        a0 = find(rows, sid='acute_phi0_d1', arm='REF', schedule=schedule)
        a5 = find(rows, sid='acute_phi0.5_d1', arm='REF', schedule=schedule)
        if not a0 or not a5:
            bad.append((schedule, 'missing'))
            continue
        for T in T_LIST:
            if a0[0][f'R{T}'] > a5[0][f'R{T}'] + TOL:
                bad.append((schedule, T, round(a0[0][f'R{T}'], 6), round(a5[0][f'R{T}'], 6)))
    add('P6_acute_bound', not bad, f'{len(bad)} violations: {bad}')
    return out


def write(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', default='results/phase-0.5')
    args = ap.parse_args()
    data, s0 = load(args.run)
    rows = metrics(data)
    vs = verdicts(rows, s0)
    write(Path(args.run) / 'metrics.csv', rows)
    write(Path(args.run) / 'verdicts.csv', vs)
    invalid = [r for r in rows if not r['valid']]
    print(f'{len(rows)} cells, {len(invalid)} invalid')
    for v in vs:
        print(f"{v['prediction']:28s} {v['verdict']:8s} {v['detail'][:600]}")


if __name__ == '__main__':
    main()
