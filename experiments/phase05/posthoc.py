"""POST-HOC diagnostics for Phase 0.5 Stage A. Not frozen, not scored, not predictions.

Written after the frozen scores were read, to test whether two unexpected results
(retention R_T rising as TH capacity falls, and clearance half-excess time falling
under a pure TH lesion) come from the extracellular observable rather than from the
terminal. Every number here is labelled post-hoc in the report and none of it changes
a verdict.

    python -m experiments.phase05.posthoc --run results/phase-0.5
"""
import argparse
import csv
from pathlib import Path

import numpy as np

REF = 'chronic_phi1_d1'
DAT_ONLY = 'chronic_phi1_d0.75'
TH_ONLY = ['chronic_phi0.75_d1', 'chronic_phi0.5_d1', 'chronic_phi0.25_d1', 'chronic_phi0.1_d1']
T_LIST = (900, 1800, 3600)


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', default='results/phase-0.5')
    run = Path(ap.parse_args().run)
    traj = {}
    for r in read(run / 's1_trajectories.csv'):
        if r['arm'] == 'REF':
            traj[(r['sid'], int(r['k']), float(r['t']))] = r
    out = []
    # (a) S1: waning of the EDA excess against waning of the store and of release flux.
    for k in (3, 10, 30):
        def w(sid, key, T, excess=False):
            row0, rowT = traj[(sid, k, 5.)], traj[(sid, k, float(T))]
            rest = float(row0['rest_eda'])
            sub = rest if excess else 0.
            return (float(rowT[key]) - sub) / (float(row0[key]) - sub)
        for sid in TH_ONLY:
            for T in T_LIST:
                eda = w(sid, 'eda', T, True) / w(REF, 'eda', T, True)
                vda = w(sid, 'vda', T) / w(REF, 'vda', T)
                out.append(dict(schedule=f'S1_k{k}', sid=sid, T=T, R_eda_excess=eda, R_store=vda,
                                eda_minus_store=eda - vda))
    # (b) S2: peak-excess waning against waning of gross release per pulse.
    pulses = np.load(run / 's2_pulses.npz')
    cols = list(pulses['columns'])
    for sid in TH_ONLY + [DAT_ONLY]:
        a = pulses[f'{sid}__REF']
        r = pulses[f'{REF}__REF']
        for T in T_LIST:
            row = dict(schedule='S2', sid=sid, T=T)
            for name, key in (('R_peak_excess', 'peak_excess'), ('R_gross_release', 'gross'),
                              ('R_store_offset', 'vda_offset')):
                i = cols.index(key)
                row[name] = (a[T - 1, i] / a[0, i]) / (r[T - 1, i] / r[0, i])
            out.append(row)
    keys = []
    for r in out:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(run / 'posthoc_retention.csv', 'w', newline='') as f:
        w_ = csv.DictWriter(f, fieldnames=keys)
        w_.writeheader()
        w_.writerows(out)
    print('POST-HOC retention by readout (reference arm, chronic TH-only, not scored)')
    for r in out:
        fields = ' '.join(f'{k}={float(v):.4f}' for k, v in r.items() if k.startswith('R_'))
        print(f"  {r['schedule']:6s} {r['sid']:20s} T={r['T']:5d}  {fields}")

    # (c) S0 clearance against pulse amplitude across every reference-arm system.
    s0 = [r for r in read(run / 's0.csv') if r['arm'] == 'REF' and r['sid'].startswith('chronic')]
    ref = [r for r in s0 if r['sid'] == REF][0]
    print('\nPOST-HOC S0: half-excess time against pulse amplitude (reference arm, chronic)')
    rows = []
    for r in s0:
        peak = float(r['peak_excess']) / float(ref['peak_excess'])
        c = float(r['clearance_half_s']) / float(ref['clearance_half_s'])
        rows.append((peak, c, r['sid']))
        print(f"  {r['sid']:22s} peak ratio={peak:.4f}  C ratio={c:.4f}  peak excess uM={float(r['peak_excess']):.4f}")
    th_only = [(p, c) for p, c, s in rows if s.endswith('_d1')]
    p_, c_ = zip(*sorted(th_only))
    fit = np.polyfit(np.log(p_), np.log(c_), 1)
    print(f'\n  TH-only systems: C/C_ref ~ (peak ratio)^{fit[0]:.3f}  (amplitude dependence of the measure)')
    print('  DAT flux at fixed EDA scales with d exactly; TH capacity does not enter the DAT flux.')


if __name__ == '__main__':
    main()
