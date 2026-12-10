"""Run the frozen Phase 0.6 benchmark grid into a fresh output directory.

    python -m experiments.phase06.run --out results/phase-0.6/run --workers 4

Deterministic; no random numbers. Order: gate 8 (the scorer's synthetic-array tests), the pre-flight gates
1a, 2a, 2b, 3a and 3b, the arm catalog of every bath variant (rule R1 solves), the grid of every arm in every
bath variant and schedule reading, the reference-only drive multiplier, the scenarios D and E and the replays
at the primary cell, then gates 1b, 4, 5, 6 and 7. Numerical failures, unreachable calibrations and failed
gates are recorded and listed, never dropped. The run refuses to write into a directory that already holds a
run. The scorer is a separate command (score.py) and is run on the finished directory.

`--smoke` runs three arms at one bath and one schedule into a scratch directory, to exercise the file writing
and the pool; its output is never scored.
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
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import brentq

from experiments.phase06 import cells as X
from experiments.phase06 import engine as E
from experiments.phase06 import gates as G
from experiments.phase06 import protocol_constants as K
from experiments.phase06 import score as S
from experiments.phase06.arms import lesion_params
from experiments.phase06.catalog import build_arms, control_arm, store_ratio

FREEZE_COMMIT = '03d8008'
PROTOCOL = 'experiments/phase06/PROTOCOL.md'
SOURCES = ('neurogenesis/model.py', 'neurogenesis/data/parameters.tsv', 'experiments/phase05/engine.py',
           'experiments/phase06/arms.py', 'experiments/phase06/protocol_constants.py',
           'experiments/phase06/reference_data.py', 'experiments/phase06/engine.py',
           'experiments/phase06/catalog.py', 'experiments/phase06/cells.py', 'experiments/phase06/gates.py',
           'experiments/phase06/run.py', 'experiments/phase06/score.py', 'tests/test_phase06_engine.py',
           'tests/test_phase06_score.py', 'tests/test_phase06_protocol.py', PROTOCOL)
INPUTS = ('evidence/phase06/wang2022_measurements.tsv', 'evidence/phase06/wang2022_derived.tsv',
          'evidence/phase06/protocol_inputs.tsv', 'evidence/phase06/observable_map.tsv',
          'evidence/phase06/pc12_applicability.tsv')
DOP853_SUBSET = ('control', 'datx0.5', 'thx0.5', 'vmatx0.5', 'xb_s1800', 'xd_s1800_p3600', 'dat0.5+xd')
TOLERANCE_REPLAY = ('control', 'datx0.5', 'thx0.5', 'autox2', 'vmatx0.5', 'kmx2', 'leakx2', 'xd_s1800_p3600')
SMOKE_ARMS = ('control', 'datx0.5', 'xd_s1800_p3600')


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


# ------------------------------------------------------------------------------------ workers

def _catalog_job(bath):
    """Arm catalog of one bath variant (the R1 solves are bath specific)."""
    return bath, build_arms(bath) + [control_arm()]


def _cell_job(arm, bath, period):
    t = time.time()
    cell = X.run_cell(arm, bath, period)
    return cell, time.time() - t


def _scenario_job(arm, mkey):
    t = time.time()
    rows = X.scenario_rows(arm, S.PRIMARY[0], S.PRIMARY[1], float(mkey))
    return arm.aid, rows, time.time() - t


def _replay_job(arm, mkey, base_obs, solver, label):
    worst, detail = G.replay_job(arm, S.PRIMARY[0], S.PRIMARY[1], mkey, base_obs, solver)
    return label, arm.aid, worst, detail


# ------------------------------------------------------------------------------------ rows

def system_row(arm, bath):
    row = dict(arm=arm.aid, bath=bath, family=arm.family, cls=arm.cls, mode=arm.mode, mapping=arm.mapping,
               lesion=json.dumps(dict(arm.lesion)), ext=json.dumps(arm.ext_params) if arm.ext else '',
               n_solves=arm.n_solves, n_severity=arm.n_severity, n_params=arm.n_params,
               groups='+'.join(arm.groups), has_dat='1' if arm.has_dat else '0',
               dat_mult='' if arm.dat_mult is None else arm.dat_mult, grid_family=arm.grid_family,
               without_dat=arm.without_dat, unreachable=arm.unreachable, store_target='', store_ratio='')
    if arm.unreachable:
        return row
    row['store_ratio'] = store_ratio(arm.lesion_dict, bath)
    if arm.n_solves >= 1:
        row['store_target'] = K.TARGET_A['I'] if arm.mapping == 'A' else K.TARGET_P['I']
    return row


def schedule_rows(cells):
    for (aid, bath, period), cell in cells.items():
        for mkey, conds in cell['obs'].items():
            for cond, s in conds.items():
                if s is None:
                    continue
                for n in range(len(s['V_pre'])):
                    yield dict(arm=aid, bath=bath, period=period, m=mkey, cond=cond, n=n + 1, V0=s['V0'],
                               resid=s['resid'], V_pre=s['V_pre'][n], G=s['G'][n], F=s['F'][n],
                               Ebar='' if s['Ebar'] is None else s['Ebar'][n], V_end=s['V_end'][n],
                               err=s['err'], minimum=s['minimum'])


def calibration_rows(cells):
    for (aid, bath, period), cell in cells.items():
        for mkey, recs in cell['calib'].items():
            for cond, rec in recs.items():
                yield dict(arm=aid, bath=bath, period=period, m=mkey, cond=cond, status=rec['status'],
                           eps=rec['eps'], x0=rec['x0'], F1=rec.get('F1', math.nan), F41=rec.get('F41', math.nan),
                           message=rec['message'])


def failure_rows(cells):
    for (aid, bath, period), cell in cells.items():
        for f in cell['failures']:
            yield dict(arm=aid, bath=bath, period=period, m=f['m'], cond=f['cond'], error=f['error'])


def reference_drive_rows(baths):
    """Reference only, never used for scoring: the multiplier at which the unchanged control releases 56% of
    its pool in the first window (mapping F), by brentq on the log multiplier with real integrations."""
    rows = []
    for bath in baths:
        y0, _ = E.rest_state({'bath': bath})
        p = lesion_params({'bath': bath})

        def g(logm):
            return E.run_schedule(y0, p, math.exp(logm), n_stim=1)['F'][0] - K.FRACTION_1['C']

        lo, hi = math.log(10.), math.log(1e5)
        try:
            root = brentq(g, lo, hi, xtol=1e-12, rtol=1e-12)
            rows.append(dict(bath=bath, m_F56=math.exp(root), status='ok', message=''))
        except (ValueError, E.NumericalFailure) as err:
            rows.append(dict(bath=bath, m_F56=math.nan, status='unreachable', message=str(err)))
    return rows


# ------------------------------------------------------------------------------------ gate 8

def gate8_scorer_tests(out):
    """Gate 8: the scorer's synthetic-array tests, run here so that the log belongs to this run."""
    cmd = [sys.executable, '-m', 'unittest', 'tests.test_phase06_score.ScorerOnSyntheticArrays', '-v']
    proc = subprocess.run(cmd, capture_output=True, text=True)
    log = Path(out) / 'gate8_scorer_tests.log'
    log.write_text(f'$ {" ".join(cmd)}\nexit status {proc.returncode}\n\n--- stdout ---\n{proc.stdout}\n'
                   f'--- stderr ---\n{proc.stderr}')
    detail = dict(score_sha256=sha256('experiments/phase06/score.py'),
                  tests_sha256=sha256('tests/test_phase06_score.py'), log=str(log))
    return G.record('8', 'scorer tests on synthetic arrays passed', proc.returncode == 0, proc.returncode, 0,
                    json.dumps(detail))


def say(gate):
    ok = 'PASS' if gate['passed'] else 'FAIL'
    frozen = '' if gate['passed_frozen'] == gate['passed'] else f' (frozen tolerance: {"PASS" if gate["passed_frozen"] else "FAIL"})'
    print(f'gate {gate["gate"]:>8s} {ok}{frozen}  {gate["name"]}: {gate["measured"]}', flush=True)


# ------------------------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if any((out / n).exists() for n in ('run_manifest.json', 'systems.csv', 'schedules.csv')):
        sys.exit(f'{out} already holds a run; choose a fresh output path')
    if args.smoke and 'phase-0.6/run' in str(out.resolve()):
        sys.exit('--smoke must not write to the real run directory')
    started = time.time()

    gates = [gate8_scorer_tests(out)]
    say(gates[-1])
    for fn in (G.gate1_controls, G.gate2_reduction, G.gate2_stage_a, G.gate3_s1, G.gate3_s4):
        gates.append(fn())
        say(gates[-1])
    if not all(g['passed'] for g in gates):
        (out / 'gates_preflight.json').write_text(json.dumps(gates, indent=1, default=str) + '\n')
        sys.exit('a pre-flight gate failed; no grid was run (see gates_preflight.json)')

    baths = (1.,) if args.smoke else K.BATH_GRID
    periods = (K.PERIOD_PRIMARY,) if args.smoke else (K.PERIOD_PRIMARY, K.PERIOD_ALT)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        catalog = dict(pool.map(_catalog_job, baths))
        if args.smoke:
            catalog = {b: [a for a in arms if a.aid in SMOKE_ARMS] for b, arms in catalog.items()}
        arms_all = {(a.aid, b): a for b, arms in catalog.items() for a in arms}
        systems = [system_row(a, b) for (aid, b), a in arms_all.items()]
        print(f'{len(arms_all)} arm entries in {len(baths)} bath variants; '
              f'{sum(1 for r in systems if r["unreachable"])} unreachable by construction or bound', flush=True)
        jobs = [(a, b, p) for (aid, b), a in arms_all.items() if not a.unreachable for p in periods]
        print(f'{len(jobs)} cells on {args.workers} workers', flush=True)
        cells = {}
        for cell, seconds in pool.map(_cell_job, [j[0] for j in jobs], [j[1] for j in jobs],
                                      [j[2] for j in jobs], chunksize=1):
            cells[(cell['arm'], cell['bath'], cell['period'])] = cell
            print(f'{cell["arm"]:22s} B{cell["bath"]:<4g} P{cell["period"]:<4g} {seconds:6.1f}s '
                  f'failures {len(cell["failures"])}', flush=True)

        # unreachable arms still get a (empty) cell so the scorer lists them
        for (aid, b), a in arms_all.items():
            if a.unreachable:
                for p in periods:
                    cells[(aid, b, p)] = dict(arm=aid, bath=b, period=p, status='unreachable', reason=a.unreachable,
                                              obs={}, calib={}, failures=[])

        primary = {aid: a for (aid, b), a in arms_all.items() if b == S.PRIMARY[0] and not a.unreachable}
        drive = {}
        for aid in primary:
            cell = cells.get((aid, S.PRIMARY[0], S.PRIMARY[1]))
            if cell is not None:
                drive[aid] = S.calibrate_drive(cell)[0]
        scen_jobs = [(a, drive[aid]) for aid, a in primary.items()
                     if drive.get(aid) is not None and a.mode != 'control']
        scenario = []
        for aid, rows, seconds in pool.map(_scenario_job, [j[0] for j in scen_jobs], [j[1] for j in scen_jobs],
                                           chunksize=1):
            scenario += rows
            print(f'scenarios {aid:22s} {seconds:6.1f}s rows {len(rows)}', flush=True)

        replay = {}
        replay_specs = []
        for aid, a in primary.items():
            mkey = drive.get(aid)
            if mkey is None:
                continue
            base = cells[(aid, S.PRIMARY[0], S.PRIMARY[1])]['obs'][mkey]
            for method in ('Radau', 'BDF'):
                replay_specs.append((a, mkey, base, dict(method=method, rtol=2e-9, atol=1e-12), method))
            if aid in DOP853_SUBSET:
                replay_specs.append((a, mkey, base, dict(method='DOP853', rtol=2e-9, atol=1e-12), 'DOP853'))
            if aid in TOLERANCE_REPLAY:
                replay_specs.append((a, mkey, base, dict(method='LSODA', rtol=2e-11, atol=1e-12), 'rtol2e-11'))
        for label, aid, worst, detail in pool.map(_replay_job, *zip(*replay_specs), chunksize=1):
            replay.setdefault(label, {})[aid] = (worst, detail)
            print(f'replay {label:10s} {aid:22s} max rel {worst:.3g}', flush=True)

    all_arms = [a for (aid, b), a in arms_all.items() if b == S.PRIMARY[0] and not a.unreachable]
    gates.append(G.gate1_residuals(cells))
    say(gates[-1])
    gates.append(G.gate4_subsystem(all_arms, periods=periods))
    say(gates[-1])
    gates.append(G.gate5_calibrations(systems, cells))
    say(gates[-1])
    tol_results = replay.pop('rtol2e-11', {})
    gates += G.gate6_summary(replay)
    gates.append(G.gate7_summary(tol_results))
    for g in gates[-(len(replay) + 1):]:
        say(g)
    reference_drive = reference_drive_rows(baths)

    write_csv(out / 'systems.csv', systems)
    write_csv(out / 'schedules.csv', schedule_rows(cells))
    write_csv(out / 'calibrations.csv', calibration_rows(cells))
    write_csv(out / 'failures.csv', list(failure_rows(cells)) or [dict(arm='', bath='', period='', m='', cond='',
                                                                       error='none')],
              ['arm', 'bath', 'period', 'm', 'cond', 'error'])
    write_csv(out / 'scenario_schedules.csv', scenario)
    write_csv(out / 'reference_drive.csv', reference_drive)
    (out / 'gates.json').write_text(json.dumps(gates, indent=1, default=str) + '\n')
    (out / 'drive_selection.json').write_text(json.dumps(drive, indent=1) + '\n')

    head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--short', '--', 'experiments', 'neurogenesis', 'tests', 'evidence'],
                           capture_output=True, text=True).stdout.strip()
    n_fail = sum(len(c['failures']) for c in cells.values())
    manifest = dict(
        command=' '.join([sys.executable, '-m', 'experiments.phase06.run'] + sys.argv[1:]),
        git_head=head, uncommitted_in_run_paths=dirty or 'none', smoke=args.smoke,
        python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
        platform=platform.platform(), solver=K.SOLVER['method'], replay_solvers=['Radau', 'BDF', 'DOP853'],
        rtol=K.SOLVER['rtol'], atol=K.SOLVER['atol'], balance_tolerance=K.BALANCE_TOL,
        positivity_tolerance=K.STATE_MIN_TOL, equilibrium_residual_tolerance=1e-8,
        random_seeds='none; deterministic', workers=args.workers, protocol_freeze_commit=FREEZE_COMMIT,
        protocol_sha256_at_freeze=sha256_at(FREEZE_COMMIT, PROTOCOL), protocol_sha256_now=sha256(PROTOCOL),
        arms=len(arms_all), cells=len(cells), numerical_failures=n_fail,
        gates={g['gate']: g['passed'] for g in gates}, gates_passed_frozen={g['gate']: g['passed_frozen'] for g in gates},
        elapsed_s=round(time.time() - started, 1), source_sha256={s: sha256(s) for s in SOURCES if Path(s).exists()},
        input_sha256={s: sha256(s) for s in INPUTS if Path(s).exists()})
    (out / 'run_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    failed = [g['gate'] for g in gates if not g['passed']]
    print(f'done in {manifest["elapsed_s"]} s; cells {len(cells)}; numerical failures {n_fail}; '
          f'gates failed: {failed or "none"}', flush=True)


if __name__ == '__main__':
    main()
