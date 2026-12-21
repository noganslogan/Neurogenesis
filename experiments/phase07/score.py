"""Apply the frozen Phase 0.7 claim table, decision rows and surprise rule to the raw files of a finished run.

    python -m experiments.phase07.score --run results/phase-0.7/run [--out DIR]

Pure functions on the long-format `observables.csv`; the model is never integrated here. Written and tested on
synthetic arrays (tests/test_phase07_score.py) before any model output was scored. The scorer refuses a run whose
`gates.json` holds a failed gate. A claim value is the ratio of an arm's quantity to the control's (`ref`) in the same
bath and variant; a claim is MET when the value lies in the closed band of the frozen table.
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

from experiments.phase07 import constants as K

PRIMARY_VARIANT = {'rest': '', 'pulse': f'w={K.PRIMARY_PULSE[0]:g};P={K.PRIMARY_PULSE[1]:g}',
                   'kplus': f'm={K.PRIMARY_KPLUS:g}', 'block': f'b={K.PRIMARY_BLOCK[0]:g};t={K.PRIMARY_BLOCK[1]:g}'}
OBS_MAP = {'E': ('rest', 'E'), 'TISSUE': ('rest', 'TISSUE'), 'CATAB': ('rest', 'CATAB'), 'DOPAC': ('rest', 'DOPAC'),
           'HVA': ('rest', 'HVA'), 'KTOT': ('rest', 'KTOT'), 'G': ('pulse', 'G'), 'PEAK': ('pulse', 'peak'),
           'F1': ('kplus', 'F1'), 'FOLD': ('block', 'FOLD')}
MEASURED_TAU_RATIO = 0.648 / 0.409           # S02, heterozygous over wild type (decay time constants)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def status_of(value, lo, hi):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return 'NOT EVALUABLE'
    return 'MET' if lo <= value <= hi else 'NOT MET'


def index(rows):
    """{(arm, bath, kind, variant, quantity): value} from long-format rows (strings are converted)."""
    out = {}
    for r in rows:
        out[(r['arm'], float(r['bath']), r['kind'], r['variant'], r['quantity'])] = float(r['value'])
    return out


def ratio(idx, arm, bath, kind, variant, quantity):
    a = idx.get((arm, bath, kind, variant, quantity))
    b = idx.get(('ref', bath, kind, variant, quantity))
    if a is None or b is None or b == 0:
        return None
    return a / b


def variants_of(idx, kind):
    return sorted({k[3] for k in idx if k[2] == kind})


def claim_rows(idx, arms):
    """One row per arm, claim, bath and variant. `arms` maps arm id to (prep, P)."""
    rows = []
    for claim, spec in K.CLAIMS.items():
        kind, quantity = OBS_MAP[spec['obs']]
        for arm, (prep, P) in arms.items():
            if prep not in spec['preps']:
                continue
            for bath in K.BATHS:
                for variant in (variants_of(idx, kind) if kind != 'rest' else ['']):
                    v = ratio(idx, arm, bath, kind, variant, quantity)
                    primary = (bath == K.PRIMARY_BATH and variant == PRIMARY_VARIANT[kind])
                    rows.append(dict(arm=arm, prep=prep, P=P, claim=claim, cls=spec['cls'], bath=bath, variant=variant,
                                     value=math.nan if v is None else v, lo=spec['lo'], hi=spec['hi'],
                                     status=status_of(v, spec['lo'], spec['hi']), prior=spec['prior'], primary=primary))
    return rows


def primary_status(rows, arm, claim):
    for r in rows:
        if r['arm'] == arm and r['claim'] == claim and r['primary']:
            return r['status'], r['value']
    return 'NOT EVALUABLE', math.nan


def decisions(rows, idx):
    """Q1 to Q6 of PROTOCOL section 8, from the primary cell."""
    out = {}
    j1, v1 = primary_status(rows, 'datJ', 'J1')
    j2, v2 = primary_status(rows, 'datJ', 'J2')
    out['Q1'] = dict(arm='datJ', outcome=K.Q1_WORDING[(j1 == 'MET', j2 == 'MET')] if 'NOT EVALUABLE' not in (j1, j2) else 'not evaluable',
                     J1=dict(status=j1, value=v1), J2=dict(status=j2, value=v2),
                     others={c: dict(zip(('status', 'value'), primary_status(rows, 'datJ', c))) for c in ('J3', 'J4', 'J5', 'J6')})
    both = [a for a in K.J_ARMS if primary_status(rows, a, 'J1')[0] == 'MET' and primary_status(rows, a, 'J2')[0] == 'MET']
    out['Q2'] = dict(outcome=K.Q2_CONFIRMED if not both else f'{K.Q2_NOT_CONFIRMED}: {", ".join(both)}', arms_meeting_both=both)
    q3 = {}
    for a in K.J_ARMS:
        met = [c for c in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6') if primary_status(rows, a, c)[0] == 'MET']
        q3[a] = dict(met=met, n=len(met))
    top = max((v['n'] for v in q3.values()), default=0)
    out['Q3'] = dict(arms=q3, leaders=[a for a, v in q3.items() if v['n'] == top])
    q4 = {}
    for a, spec in K.ARMS.items():
        if spec['prep'] != 'R':
            continue
        st = {c: primary_status(rows, a, c) for c in ('R1', 'R2', 'R3', 'R4', 'R5')}
        held = [c for c in K.HELD_RAT if st[c][0] == 'MET']
        q4[a] = dict(held_met=held, n_held=len(held), R5=st['R5'][0], values={c: st[c][1] for c in st})
    out['Q4'] = dict(arms=q4, outcome=f'DAT-only lesion reproduces {q4["datID70"]["n_held"]} of the four held-out rat claims (R1 to R4): '
                                      f'{", ".join(q4["datID70"]["held_met"]) or "none"}' if 'datID70' in q4 else 'not evaluable')
    n = q4.get('datID70', dict(n_held=0))['n_held']
    row = 'P-i' if n == 4 else ('P-ii' if n >= 2 else 'P-iii')
    out['Q5'] = dict(row=row, wording=K.ROW_WORDING[row], n_held_met=n,
                     status_text=f'Unvalidated mechanistic hypothesis; Phase 0.7: {K.ROW_WORDING[row]} (DAT-only lesion at the measured size meets {n} of R1 to R4); sustained release untested')
    q6 = {}
    for a in ('datK', 'datK_D2a'):
        st, val = primary_status(rows, a, 'K1')
        tau = ratio(idx, a, K.PRIMARY_BATH, 'pulse', PRIMARY_VARIANT['pulse'], 'tau')
        q6[a] = dict(K1_status=st, K1_value=val, model_tau_ratio=tau, measured_tau_ratio=MEASURED_TAU_RATIO)
    out['Q6'] = q6
    return out


def surprises(rows):
    """Primary arm of each preparation; a claim MET with prior <= 0.25 or NOT MET with prior >= 0.75."""
    out = []
    for prep, arm in K.PRIMARY_ARM.items():
        for r in rows:
            if r['arm'] == arm and r['primary'] and r['status'] in ('MET', 'NOT MET'):
                if (r['status'] == 'MET' and r['prior'] <= 0.25) or (r['status'] == 'NOT MET' and r['prior'] >= 0.75):
                    out.append(dict(arm=arm, claim=r['claim'], status=r['status'], value=r['value'], lo=r['lo'], hi=r['hi'],
                                    prior=r['prior']))
    return out


def applicability(rows):
    """For the primary arms: claims whose status changes with the bath, pulse, window or block variant."""
    dependent = {}
    for prep, arm in K.PRIMARY_ARM.items():
        for claim in K.CLAIMS:
            rs = [r for r in rows if r['arm'] == arm and r['claim'] == claim]
            if not rs:
                continue
            base = next((r['status'] for r in rs if r['primary']), None)
            differ = [f'bath {r["bath"]:g} {r["variant"]}'.strip() for r in rs if r['status'] != base]
            if differ:
                dependent[f'{arm}:{claim}'] = dict(primary=base, differs_in=differ)
    return dependent


def arms_table(rows):
    out = []
    for arm, spec in K.ARMS.items():
        mine = [r for r in rows if r['arm'] == arm and r['primary']]
        met = [r['claim'] for r in mine if r['status'] == 'MET']
        out.append(dict(arm=arm, prep=spec['prep'], P=spec['P'], evaluable=sum(r['status'] != 'NOT EVALUABLE' for r in mine),
                        met=len(met), claims_met=' '.join(met)))
    return out


def write_all(run, out=None):
    run = Path(run)
    out = Path(out) if out else run
    out.mkdir(parents=True, exist_ok=True)
    gates = json.loads((run / 'gates.json').read_text())
    failed = [g['gate'] for g in gates if not g['passed']]
    if failed:
        sys.exit(f'gates failed in {run}: {failed}; the scorer does not score a run with a failed gate')
    with open(run / 'observables.csv', newline='') as f:
        idx = index(csv.DictReader(f))
    with open(run / 'systems.csv', newline='') as f:
        systems = list(csv.DictReader(f))
    unreachable = {(r['arm'], float(r['bath'])) for r in systems if r['unreachable']}
    arms = {a: (s['prep'], s['P']) for a, s in K.ARMS.items() if s['prep'] != 'ref'}
    rows = claim_rows(idx, arms)
    for r in rows:
        if (r['arm'], r['bath']) in unreachable:
            r['value'], r['status'] = math.nan, 'NOT EVALUABLE'
    dec = decisions(rows, idx)
    sur = surprises(rows)
    app = applicability(rows)
    fields = ['arm', 'prep', 'P', 'claim', 'cls', 'bath', 'variant', 'value', 'lo', 'hi', 'status', 'prior', 'primary']
    with open(out / 'claims.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    at = arms_table(rows)
    with open(out / 'arms.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(at[0]))
        w.writeheader()
        w.writerows(at)
    with open(out / 'surprises.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['arm', 'claim', 'status', 'value', 'lo', 'hi', 'prior'])
        w.writeheader()
        w.writerows(sur)
    verdict = dict(primary_cell=dict(bath=K.PRIMARY_BATH, pulse=K.PRIMARY_PULSE, kplus_m=K.PRIMARY_KPLUS, block=K.PRIMARY_BLOCK),
                   decisions=dec, applicability_dependent=app, n_surprises=len(sur), unreachable=sorted(f'{a}@{b:g}' for a, b in unreachable))
    (out / 'verdict.json').write_text(json.dumps(verdict, indent=1, default=str) + '\n')
    manifest = dict(score_sha256=sha256(__file__), constants_sha256=sha256(K.__file__), gates_failed=failed,
                    inputs={n: sha256(run / n) for n in ('systems.csv', 'observables.csv', 'failures.csv', 'gates.json',
                                                         'run_manifest.json') if (run / n).exists()})
    (out / 'score_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print(f'scored {len(rows)} claim rows; surprises {len(sur)}')
    print('Q1', dec['Q1']['outcome'])
    print('Q2', dec['Q2']['outcome'])
    print('Q4', dec['Q4']['outcome'])
    print('Q5', dec['Q5']['row'], dec['Q5']['status_text'])
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--out', default=None)
    args = ap.parse_args(argv)
    return write_all(args.run, args.out)


if __name__ == '__main__':
    sys.exit(main())
