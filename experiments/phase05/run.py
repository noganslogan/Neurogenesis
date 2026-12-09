"""Run the frozen Phase 0.5 Stage A grid into a fresh output directory.

    python -m experiments.phase05.run --out results/phase-0.5

Deterministic; no random numbers. Numerical failures are recorded and listed, never
dropped silently. Nothing in an existing results directory is modified.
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

from experiments.phase05 import engine as E
from neurogenesis.model import BASE, CDA, EDA, VDA, fluxes

K_LIST = (3, 10, 30)
SOURCES = ('neurogenesis/model.py', 'neurogenesis/data/parameters.tsv',
           'experiments/phase05/engine.py', 'experiments/phase05/run.py',
           'experiments/phase05/score.py', 'experiments/phase05/PROTOCOL.md',
           'experiments/phase05/HYPOTHESIS.md')


def job(item):
    si, ai = item
    system, arm = E.SYSTEMS[si], E.ARMS[ai]
    sid, tag = system.sid, E.arm_tag(arm)
    out = dict(sid=sid, arm=tag, s0=None, s1=[], s2=None, failures=[], t0=time.time())
    p, y, residual = E.build(system)
    out['system'] = dict(
        sid=sid, kind=system.kind, phi=system.phi, d=system.d, eq_residual=residual,
        store=float(y[VDA]), store_ratio=float(y[VDA] / E.V_REF), cda=float(y[CDA]),
        eda_rest_nM=float(y[EDA]) * 1000, th_flux=fluxes(y, p)['TH'],
        rho_rest=float(p.fire * y[VDA] / E.J_REF))
    for name, fn in (('S0', lambda: E.single_pulse(y, 0., p, arm)),):
        try:
            out['s0'] = fn()
        except (E.NumericalFailure, RuntimeError, ValueError) as err:
            out['failures'].append((name, str(err)))
    for k in K_LIST:
        try:
            rows, diag = E.sustained(y, 0., p, k, arm)
            out['s1'].append((k, rows, diag))
        except (E.NumericalFailure, RuntimeError, ValueError) as err:
            out['failures'].append((f'S1_k{k}', str(err)))
    try:
        cols, base = E.train(y, 0., p, arm)
        out['s2'] = (cols, base)
    except (E.NumericalFailure, RuntimeError, ValueError) as err:
        out['failures'].append(('S2', str(err)))
    out['seconds'] = time.time() - out['t0']
    return out


def sha256(path):
    h = hashlib.sha256()
    h.update(Path(path).read_bytes())
    return h.hexdigest()


def write_csv(path, rows):
    rows = list(rows)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='results/phase-0.5')
    ap.add_argument('--workers', type=int, default=4)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / 'systems.csv').exists():
        sys.exit(f'{out} already holds a run; choose a fresh output path')
    started = time.time()
    items = [(si, ai) for si in range(len(E.SYSTEMS)) for ai in range(len(E.ARMS))]
    print(f'{len(items)} jobs: {len(E.SYSTEMS)} systems x {len(E.ARMS)} arms', flush=True)

    systems, s0, traj, samples, failures, arrays = {}, [], [], [], [], {}
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for r in pool.map(job, items):
            sid, tag = r['sid'], r['arm']
            systems.setdefault(sid, r['system'])
            if r['s0']:
                s0.append(dict(sid=sid, arm=tag, **r['s0']))
            for k, rows, diag in r['s1']:
                for row in rows:
                    traj.append(dict(sid=sid, arm=tag, k=k, rest_eda=diag['rest_eda'], **row))
            if r['s2']:
                cols, base = r['s2']
                arrays[f'{sid}|{tag}'] = np.array([cols[c] for c in cols]).T
                names = list(cols)
                for n in E.SAMPLE_PULSES:
                    samples.append(dict(sid=sid, arm=tag, pulse=n, rest_eda=base,
                                        **{c: float(cols[c][n - 1]) for c in names}))
            for schedule, message in r['failures']:
                failures.append(dict(sid=sid, arm=tag, schedule=schedule, error=message))
            print(f'{sid:22s} {tag:22s} {r["seconds"]:6.1f}s failures={len(r["failures"])}',
                  flush=True)

    write_csv(out / 'systems.csv', systems.values())
    write_csv(out / 's0.csv', s0)
    write_csv(out / 's1_trajectories.csv', traj)
    write_csv(out / 's2_samples.csv', samples)
    np.savez_compressed(out / 's2_pulses.npz', columns=np.array([
        'gross', 'peak_excess', 'vda_offset', 'cda_offset', 'eda_offset', 'a_offset',
        'aadc_cycle', 'dat_cycle', 'external_cycle', 'err', 'min_state']), **{
            k.replace('|', '__'): v for k, v in arrays.items()})
    write_csv(out / 'failures.csv', failures or [dict(sid='', arm='', schedule='', error='none')])

    head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--short', '--', 'experiments/phase05', 'neurogenesis'],
                           capture_output=True, text=True).stdout.strip()
    manifest = dict(
        command=' '.join([sys.executable, '-m', 'experiments.phase05.run'] + sys.argv[1:]),
        git_head=head, uncommitted_in_run_paths=dirty or 'none',
        python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
        platform=platform.platform(), solver='LSODA', rtol=2e-9, atol=1e-12,
        radau_cross_check='tests/test_phase05.py', random_seeds='none; deterministic',
        systems=[s.sid for s in E.SYSTEMS], arms=[E.arm_tag(a) for a in E.ARMS],
        k_list=list(K_LIST), s2_pulses=3600, reference_store_uM=E.V_REF,
        reference_release_flux_uM_per_h=E.J_REF, th_v=BASE.th_v, dat_v=BASE.dat_v,
        jobs=len(items), failures=len(failures), elapsed_s=round(time.time() - started, 1),
        source_sha256={s: sha256(s) for s in SOURCES})
    (out / 'run_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print(f'done in {manifest["elapsed_s"]} s, failures={len(failures)}', flush=True)


if __name__ == '__main__':
    main()
