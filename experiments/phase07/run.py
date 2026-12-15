"""Run the frozen Phase 0.7 benchmark into a fresh output directory.

    python -m experiments.phase07.run --out results/phase-0.7/run

Deterministic; no random numbers. Order: gate 8 (the scorer's synthetic-array tests), the arm catalog of every
bath variant (store-compensation solves), the resting state, the pulses, the potassium windows and the reuptake
blocks of every arm, then gates 1 to 7 and 9. Numerical failures and unreachable solves are recorded and listed,
never dropped. The run refuses to write into a directory that already holds a run. The scorer is a separate
command (score.py). `--smoke` runs three arms at the primary cell into a scratch directory and is never scored.
"""
import argparse
import csv
import hashlib
import json
import math
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import scipy

from experiments.phase07 import constants as K
from experiments.phase07 import engine as G
from neurogenesis.model import BASE, VDA, EDA

HOUR = 3600.
SOURCES = ('neurogenesis/model.py', 'neurogenesis/data/parameters.tsv', 'experiments/phase06/arms.py',
           'experiments/phase06/engine.py', 'experiments/phase07/constants.py', 'experiments/phase07/engine.py',
           'experiments/phase07/run.py', 'experiments/phase07/score.py', 'tests/test_phase07_reference.py',
           'tests/test_phase07_engine.py', 'tests/test_phase07_score.py', K.PROTOCOL)
INPUTS = ('evidence/phase07/sources.tsv', 'evidence/phase07/measurements.tsv', 'evidence/phase07/derived.tsv',
          'results/phase-0.6/audit/resting_states.csv', 'results/phase-0.6/run/observables.csv')
SMOKE_ARMS = ('ref', 'datJ', 'datJ_comp')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_at(commit, path):
    out = subprocess.run(['git', 'show', f'{commit}:{path}'], capture_output=True)
    return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else 'unavailable'


def write_csv(path, rows, fields=None):
    rows = list(rows)
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def record(gate, name, passed, measured, tolerance, detail=''):
    return dict(gate=gate, name=name, passed=bool(passed), measured=measured, tolerance=tolerance, detail=detail)


def say(g):
    print(f'gate {g["gate"]:>3s} {"PASS" if g["passed"] else "FAIL"}  {g["name"]}: {g["measured"]}', flush=True)


def vlabel(**kw):
    return ';'.join(f'{k}={v:g}' for k, v in kw.items())


def gate8_scorer_tests(out):
    """Gate 8: the scorer's synthetic-array tests, run here so that the log belongs to this run."""
    cmd = [sys.executable, '-m', 'unittest', 'tests.test_phase07_score.ScorerOnSyntheticArrays', '-v']
    proc = subprocess.run(cmd, capture_output=True, text=True)
    log = Path(out) / 'gate8_scorer_tests.log'
    log.write_text(f'$ {" ".join(cmd)}\nexit status {proc.returncode}\n\n--- stdout ---\n{proc.stdout}\n'
                   f'--- stderr ---\n{proc.stderr}')
    detail = dict(score_sha256=sha256('experiments/phase07/score.py'),
                  tests_sha256=sha256('tests/test_phase07_score.py'), log=log.name)
    return record('8', 'scorer tests on synthetic arrays (exit status of the unittest run, 0 = all passed)',
                  proc.returncode == 0, proc.returncode, 0, json.dumps(detail))


def run_bath(bath, arm_ids, rows, systems, tally, failures):
    """Every arm of one bath variant. Appends long-format observable rows and returns the per-arm resting data."""
    y_ref, r_ref = G.rest({}, bath)
    p_ref = G.params({}, bath)
    v_ref = float(y_ref[VDA])
    drives = {}
    for w, peak in K.PULSES:
        drives[(w, peak)] = G.calibrate_drive(y_ref, p_ref, w, peak)
    rest_data = {}
    for aid in arm_ids:
        spec = K.ARMS[aid]
        sysrow = dict(arm=aid, bath=bath, prep=spec['prep'], lesion=json.dumps(spec['lesion']), comp=int(spec['comp']),
                      P=spec['P'], th_mult='', unreachable='', V='', residual='')
        th_mult = None
        if spec['comp']:
            try:
                th_mult = G.solve_comp(spec['lesion'], bath, v_ref)
            except G.Unreachable as err:
                sysrow['unreachable'] = str(err)
                systems.append(sysrow)
                continue
            sysrow['th_mult'] = th_mult
        y, resid = G.rest(spec['lesion'], bath, th_mult)
        p = G.params(spec['lesion'], bath, th_mult)
        sysrow.update(V=float(y[VDA]), residual=resid)
        systems.append(sysrow)
        tally['residual'] = max(tally['residual'], resid)
        if spec['comp']:
            tally['comp_error'] = max(tally['comp_error'], abs(float(y[VDA]) - v_ref))
        obs = G.resting(y, p)
        obs.update(residual=resid, th_mult=th_mult if th_mult is not None else 1.0)
        for q, v in obs.items():
            rows.append(dict(arm=aid, bath=bath, kind='rest', variant='', quantity=q, value=v))
        rest_data[aid] = (y, p, obs)
        for (w, peak), m in drives.items():
            try:
                res = G.pulse(y, p, m, w)
            except G.NumericalFailure as err:
                failures.append(dict(arm=aid, bath=bath, kind='pulse', variant=vlabel(w=w, P=peak), error=str(err)))
                continue
            const = (m - 1.) * p.fire / HOUR * float(y[VDA]) * w
            res.update(m=m, G_const=const)
            tally['balance'] = max(tally['balance'], res['err'])
            tally['minimum'] = min(tally['minimum'], res['minimum'])
            tally['g_identity'] = max(tally['g_identity'], abs(res['G'] / const - 1.))
            for q, v in res.items():
                rows.append(dict(arm=aid, bath=bath, kind='pulse', variant=vlabel(w=w, P=peak), quantity=q, value=v))
        for m in K.KPLUS_M:
            try:
                res = G.kplus(y, p, m)
            except G.NumericalFailure as err:
                failures.append(dict(arm=aid, bath=bath, kind='kplus', variant=vlabel(m=m), error=str(err)))
                continue
            tally['balance'] = max(tally['balance'], res['err'])
            tally['minimum'] = min(tally['minimum'], res['minimum'])
            for q, v in res.items():
                rows.append(dict(arm=aid, bath=bath, kind='kplus', variant=vlabel(m=m), quantity=q, value=v))
        for b, t in K.BLOCKS:
            try:
                res = G.block(y, p, b, t)
            except G.NumericalFailure as err:
                failures.append(dict(arm=aid, bath=bath, kind='block', variant=vlabel(b=b, t=t), error=str(err)))
                continue
            tally['balance'] = max(tally['balance'], res['err'])
            tally['minimum'] = min(tally['minimum'], res['minimum'])
            for q, v in res.items():
                rows.append(dict(arm=aid, bath=bath, kind='block', variant=vlabel(b=b, t=t), quantity=q, value=v))
    return rest_data, drives, v_ref


def replay_gate(rest_data, drives):
    """Gate 7: a Radau replay of every primary-cell pulse agrees with LSODA on G and peak."""
    w, peak = K.PRIMARY_PULSE
    m = drives[K.PRIMARY_PULSE]
    worst, where = 0., ''
    for aid, (y, p, _) in rest_data.items():
        a = G.pulse(y, p, m, w, decay=False)
        b = G.pulse(y, p, m, w, decay=False, method='Radau', rtol=2e-9, atol=1e-12)
        for q in ('G', 'peak'):
            rel = abs(a[q] - b[q]) / abs(a[q])
            if rel > worst:
                worst, where = rel, f'{aid} {q}'
    return worst, where


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if any((out / n).exists() for n in ('run_manifest.json', 'observables.csv', 'systems.csv')):
        sys.exit(f'{out} already holds a run; choose a fresh output path')
    if args.smoke and 'phase-0.7/run' in str(out.resolve()):
        sys.exit('--smoke must not write to the real run directory')
    started = time.time()
    gates = [gate8_scorer_tests(out)]
    say(gates[-1])
    if not gates[-1]['passed']:
        sys.exit('gate 8 failed; nothing was run')

    baths = (K.PRIMARY_BATH,) if args.smoke else K.BATHS
    arm_ids = SMOKE_ARMS if args.smoke else tuple(K.ARMS)
    rows, systems, failures = [], [], []
    tally = dict(residual=0., balance=0., minimum=1.0, g_identity=0., comp_error=0.)
    primary_rest = primary_drives = None
    for bath in baths:
        t0 = time.time()
        rest_data, drives, v_ref = run_bath(bath, arm_ids, rows, systems, tally, failures)
        print(f'bath x{bath:g}: {len(rest_data)} arms, {time.time() - t0:.1f} s, failures {len(failures)}', flush=True)
        if bath == K.PRIMARY_BATH:
            primary_rest, primary_drives = rest_data, drives

    # ---- gates 1 to 7 and 9
    gates.append(record('1', 'every resting equilibrium has an absolute rate residual below the limit (max, uM/h)',
                        tally['residual'] < K.RESIDUAL_TOL, tally['residual'], K.RESIDUAL_TOL))
    say(gates[-1])
    y_ref, p_ref, obs_ref = primary_rest['ref']
    dv = abs(float(y_ref[VDA]) / K.PHASE06_CONTROL['V'] - 1.)
    de = abs(float(y_ref[EDA]) / K.PHASE06_CONTROL['E'] - 1.)
    gates.append(record('2', 'ref equals the committed Phase 0.6 control (max relative difference of V and E)',
                        max(dv, de) < K.GATE_TOLERANCE['g2'], max(dv, de), K.GATE_TOLERANCE['g2']))
    say(gates[-1])
    algebra = BASE.dat_v / (BASE.dat_k + obs_ref['E']) + BASE.remove + BASE.cat_v / (BASE.cat_k + obs_ref['E'])
    rel = abs(obs_ref['KTOT'] / algebra - 1.)
    gates.append(record('3', 'k_tot of ref equals its algebra from the printed parameters (relative)',
                        rel < K.GATE_TOLERANCE['g3'], rel, K.GATE_TOLERANCE['g3']))
    say(gates[-1])
    committed = None
    with open('results/phase-0.6/run/observables.csv', newline='') as f:
        for r in csv.DictReader(f):
            if (r['arm'], r['bath'], r['period'], r['m'], r['cond']) == ('control', '1.0', '120.0', '320', 'C') \
                    or (r['arm'] == 'control' and float(r['bath']) == 1. and float(r['period']) == 120.
                        and float(r['m']) == 320. and r['cond'] == 'C'):
                committed = float(r['F1'])
                break
    f1 = next(r['value'] for r in rows if r['arm'] == 'ref' and r['bath'] == K.PRIMARY_BATH and r['kind'] == 'kplus'
              and r['variant'] == vlabel(m=K.PRIMARY_KPLUS) and r['quantity'] == 'F1')
    rel = abs(f1 / committed - 1.) if committed else math.inf
    gates.append(record('4', 'ref K+ pool fraction at m = 320 equals the committed Phase 0.6 value (relative)',
                        rel < K.GATE_TOLERANCE['g4'], rel, K.GATE_TOLERANCE['g4']))
    say(gates[-1])
    gates.append(record('5', 'largest total-dopamine balance error (uM-equivalent) and lowest state over all integrations',
                        tally['balance'] < K.BALANCE_TOL and tally['minimum'] > K.STATE_MIN_TOL,
                        dict(balance=tally['balance'], minimum=tally['minimum']),
                        dict(balance=K.BALANCE_TOL, minimum=K.STATE_MIN_TOL)))
    say(gates[-1])
    gates.append(record('6', 'G of a pulse equals (m - 1) fire V w (largest relative deviation)',
                        tally['g_identity'] < K.GATE_TOLERANCE['g6'], tally['g_identity'], K.GATE_TOLERANCE['g6']))
    say(gates[-1])
    worst, where = replay_gate(primary_rest, primary_drives)
    gates.append(record('7', 'Radau replay of the primary-cell pulses agrees with LSODA on G and peak (max relative)',
                        worst < K.GATE_TOLERANCE['g7'], worst, K.GATE_TOLERANCE['g7'], where))
    say(gates[-1])
    gates.append(record('9', 'store-compensation solves return the control store (max absolute difference, uM)',
                        tally['comp_error'] < K.GATE_TOLERANCE['g9'], tally['comp_error'], K.GATE_TOLERANCE['g9']))
    say(gates[-1])

    write_csv(out / 'systems.csv', systems)
    write_csv(out / 'observables.csv', rows, ['arm', 'bath', 'kind', 'variant', 'quantity', 'value'])
    write_csv(out / 'failures.csv', failures or [dict(arm='', bath='', kind='', variant='', error='none')],
              ['arm', 'bath', 'kind', 'variant', 'error'])
    (out / 'gates.json').write_text(json.dumps(gates, indent=1, default=str) + '\n')
    (out / 'drives.json').write_text(json.dumps({f'{w:g};{p:g}': m for (w, p), m in primary_drives.items()}, indent=1) + '\n')
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--short', '--', 'experiments', 'neurogenesis', 'tests', 'evidence'],
                           capture_output=True, text=True).stdout.strip()
    manifest = dict(
        command=' '.join([sys.executable, '-m', 'experiments.phase07.run'] + sys.argv[1:]),
        git_head=head, uncommitted_in_run_paths=dirty or 'none', smoke=args.smoke,
        python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, platform=platform.platform(),
        solver=K.SOLVER['method'], replay_solver='Radau', rtol=K.SOLVER['rtol'], atol=K.SOLVER['atol'],
        balance_tolerance=K.BALANCE_TOL, positivity_tolerance=K.STATE_MIN_TOL, equilibrium_residual_tolerance=K.RESIDUAL_TOL,
        random_seeds='none; deterministic', protocol_freeze_commit=K.FREEZE_COMMIT,
        protocol_sha256_at_freeze=sha256_at(K.FREEZE_COMMIT, K.PROTOCOL), protocol_sha256_now=sha256(K.PROTOCOL),
        arms=len(arm_ids), baths=list(baths), observable_rows=len(rows), numerical_failures=len(failures),
        gates={g['gate']: g['passed'] for g in gates}, elapsed_s=round(time.time() - started, 1),
        source_sha256={s: sha256(s) for s in SOURCES if Path(s).exists()},
        input_sha256={s: sha256(s) for s in INPUTS if Path(s).exists()})
    (out / 'run_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    failed = [g['gate'] for g in gates if not g['passed']]
    print(f'done in {manifest["elapsed_s"]} s; rows {len(rows)}; numerical failures {len(failures)}; '
          f'gates failed: {failed or "none"}', flush=True)


if __name__ == '__main__':
    main()
