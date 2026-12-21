"""Run the frozen Phase 0.5 Stage A3 grid into a fresh output directory.

    python -m experiments.phase05a3.run --out results/phase-0.5A3/run --workers 4

Deterministic; no random numbers. Order: gate 8 (the scorer's synthetic-array tests), the
pre-flight gates 1a, 1b, 2, 3 and 4, the root finds, the grid and the Radau replays, then
gates 1c, 5, 6 and 7 and the clearance table. Numerical failures are recorded and listed,
never dropped. The run refuses to write into a directory that already holds a run. The
scorer is a separate command and is run on the finished directory (score.py).

`--smoke` runs only three seen systems for 40 pulses into a scratch directory, to exercise
the file writing and the pool; its output is never scored.
"""
import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy

from experiments.phase05a3 import engine as E
from experiments.phase05a3 import gates as G

FREEZE_COMMIT = '1c0ceea'
PROTOCOL = 'experiments/phase05a3/PROTOCOL.md'
SOURCES = ('neurogenesis/model.py', 'neurogenesis/data/parameters.tsv',
           'experiments/phase05/engine.py', 'experiments/phase05a3/engine.py',
           'experiments/phase05a3/gates.py', 'experiments/phase05a3/run.py',
           'experiments/phase05a3/score.py', 'tests/test_phase05a3.py', PROTOCOL)
INPUTS = ('results/phase-0.5/s2_pulses.npz', 'results/phase-0.5/systems.csv',
          'results/phase-0.2C-2/pulses_control_capacity_0.6_b0.5.csv',
          'results/phase-0.2C-2/pulses_control_competitive_0.6_b0.5.csv',
          'experiments/phase02c1/engine.py', 'experiments/phase02c2/trains.py')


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


def write_run_files(out, results, roots, s0, gates):
    """Write the files the scorer reads. `results` are run_job() dicts, in grid order."""
    out = Path(out)
    ok = [r for r in results if r['ok']]
    np.savez_compressed(
        out / 'pulses.npz', columns=np.array(E.TRAIN_COLS),
        **{r['jid'].replace('/', '__'): np.array([r['cols'][c] for c in E.TRAIN_COLS]).T for r in ok})
    write_csv(out / 'systems.csv', [r['meta'] for r in ok if r['meta']])
    write_csv(out / 'failures.csv',
              [dict(jid=r['jid'], error=r['error']) for r in results if not r['ok']]
              or [dict(jid='', error='none')], ['jid', 'error'])
    write_csv(out / 'recovery.csv',
              [dict(jid=r['jid'], rest_s=row['rest_s'], pulse=i + 1, gross=g)
               for r in ok if r['recovery'] for row in r['recovery'] for i, g in enumerate(row['gross'])],
              ['jid', 'rest_s', 'pulse', 'gross'])
    write_csv(out / 's0.csv', s0)
    (out / 'roots.json').write_text(json.dumps(roots, indent=1, default=str) + '\n')
    (out / 'gates.json').write_text(json.dumps(gates, indent=1, default=str) + '\n')


def gate8_scorer_tests(out):
    """Gate 8: the scorer's synthetic-array tests, run here so the log belongs to this run."""
    cmd = [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_phase05a3.py',
           '-k', 'ScorerOnSyntheticArrays', '-v']
    proc = subprocess.run(cmd, capture_output=True, text=True)
    log = Path(out) / 'gate8_scorer_tests.log'
    log.write_text(f'$ {" ".join(cmd)}\nexit status {proc.returncode}\n\n--- stdout ---\n{proc.stdout}\n'
                   f'--- stderr ---\n{proc.stderr}')
    detail = dict(score_sha256=sha256('experiments/phase05a3/score.py'),
                  tests_sha256=sha256('tests/test_phase05a3.py'), log=str(log))
    return G.record('8', 'scorer tests on synthetic arrays passed', proc.returncode == 0,
                    proc.returncode, 0, json.dumps(detail))


def say(gate):
    print(f'gate {gate["gate"]:>2s} {"PASS" if gate["passed"] else "FAIL"}  {gate["name"]}: '
          f'{gate["measured"]}', flush=True)


def smoke_specs():
    return [E.Spec(E.WT, pulses=40), E.Spec(E.v0_dat(.75), pulses=40), E.Spec(E.v0_th(.5), pulses=40)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if any((out / n).exists() for n in ('run_manifest.json', 'systems.csv', 'pulses.npz')):
        sys.exit(f'{out} already holds a run; choose a fresh output path')
    if args.smoke and 'phase-0.5A3/run' in str(out.resolve()):
        sys.exit('--smoke must not write to the real run directory')
    started = time.time()
    gates = [gate8_scorer_tests(out)]
    say(gates[-1])
    for fn in (G.gate1_equilibrium, G.gate1_loop, G.gate2_feedback_arms,
               G.gate3_autoreceptor_shapes, G.gate4_block_archive):
        gates.append(fn())
        say(gates[-1])
    if not all(g['passed'] for g in gates):
        (out / 'gates_preflight.json').write_text(json.dumps(gates, indent=1, default=str) + '\n')
        sys.exit('a pre-flight gate failed; no grid was run (see gates_preflight.json)')

    if args.smoke:
        roots, specs, dropped = dict(phi_star={}, c_star=None, m_star={}, errors={}), smoke_specs(), []
    else:
        roots = E.compute_roots()
        print('roots: ' + json.dumps({k: v for k, v in roots.items() if k != 'errors'}, default=str), flush=True)
        for key, msg in roots['errors'].items():
            print(f'ROOT ERROR {key}: {msg}', flush=True)
        phi = {d: (roots['phi_star'][d]['phi'] if d in roots['phi_star'] else None) for d in E.MATCHED_D}
        c = roots['c_star']['c'] if roots['c_star'] else None
        every = E.grid_specs(phi, c) + E.radau_specs()
        specs = [s for s in every if s.phi is not None and s.c is not None]
        dropped = [s.jid for s in every if s not in specs]
    print(f'{len(specs)} jobs on {args.workers} workers; {len(dropped)} dropped for a missing root', flush=True)

    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for r in pool.map(E.run_job, specs, chunksize=1):
            results.append(r)
            print(f'{r["jid"]:34s} {r["seconds"]:7.1f}s {"ok" if r["ok"] else "FAILED " + r["error"]}', flush=True)
    results += [dict(jid=j, ok=False, error='root finding failed: no system could be built',
                     meta={}, cols=None, recovery=None, seconds=0.) for j in dropped]

    gross = {r['jid']: r['cols']['gross'] for r in results if r['ok']}
    if not args.smoke:
        lsoda = {j: g for j, g in gross.items() if not j.startswith('R6/')}
        radau = {j: g for j, g in gross.items() if j.startswith('R6/')}
        meta = {r['jid']: r['meta'] for r in results if r['ok']}
        for gate in (G.gate1_archive(lsoda), G.gate1_systems(meta, lsoda, roots), G.gate5_atlas(lsoda),
                     G.gate6_radau(lsoda, radau), G.gate7_roots(roots)):
            gates.append(gate)
            say(gate)
        s0 = E.s0_rows(roots)
    else:
        s0 = [dict(jid='none', drive_kind='none', m=0., ok=False, error='smoke run')]

    write_run_files(out, results, roots, s0, gates)
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--short', '--', 'experiments', 'neurogenesis', 'tests'],
                           capture_output=True, text=True).stdout.strip()
    failed = [r['jid'] for r in results if not r['ok']]
    manifest = dict(
        command=' '.join([sys.executable, '-m', 'experiments.phase05a3.run'] + sys.argv[1:]),
        git_head=head, uncommitted_in_run_paths=dirty or 'none', smoke=args.smoke,
        python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
        platform=platform.platform(), solver='LSODA', replay_solver='Radau', rtol=2e-9, atol=1e-12,
        balance_tolerance=1e-6, positivity_tolerance=-1e-9, equilibrium_residual_tolerance=1e-8,
        random_seeds='none; deterministic', workers=args.workers,
        protocol_freeze_commit=FREEZE_COMMIT, protocol_sha256_at_freeze=sha256_at(FREEZE_COMMIT, PROTOCOL),
        protocol_sha256_now=sha256(PROTOCOL), jobs=len(results), failures=len(failed), failed_jobs=failed,
        gates={g['gate']: g['passed'] for g in gates}, elapsed_s=round(time.time() - started, 1),
        reference_store_uM=E.V_REF, reference_release_flux_uM_per_h=E.J_REF,
        source_sha256={s: sha256(s) for s in SOURCES}, input_sha256={s: sha256(s) for s in INPUTS})
    (out / 'run_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print(f'done in {manifest["elapsed_s"]} s; jobs {len(results)}; failures {len(failed)}; '
          f'gates failed: {[g["gate"] for g in gates if not g["passed"]] or "none"}', flush=True)


if __name__ == '__main__':
    main()
