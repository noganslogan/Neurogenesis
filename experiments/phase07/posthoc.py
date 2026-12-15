"""Labelled post hoc analyses of Phase 0.7, written after the frozen verdicts were read; none changes a verdict.

    python -m experiments.phase07.posthoc --run results/phase-0.7/run --out results/phase-0.7/posthoc

Items 1 to 4 are on the post hoc list of PROTOCOL section 10. Items 5 to 7 were added after the scored results were
read (the block fraction, because the surprise cell was R4; the autoreceptor bound and the compatibility window,
because the D2 arms overshot the tissue bands). Every output carries that label in its file name or header.

1 trains      gross release per pulse over a 1 Hz train of 300 pulses of 0.3 s, as ratios to the control
2 kplus4      four 5 s potassium windows 120 s apart (the Phase 0.6 schedule), as ratios to the control
3 logslope    ln(E ratio)/ln(1/k ratio) for the data and the arms
4 km          the Michaelis-constant assumption: Vmax/Km held at its measured ratio while Km rises
5 block       the reuptake-block response against the blocked fraction, as fold and as absolute increase (added)
6 autobound   the autoreceptor sensitivity loss compatible with the rat tissue and extracellular bands (added)
7 window      the (autoreceptor, evoked factor g) region in which J1, J2, J3 and J6 are met together (added; exploratory)
"""
import argparse
import csv
import hashlib
import json
import math
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from experiments.phase06 import engine as E6
from experiments.phase07 import constants as K
from experiments.phase07 import engine as G
from experiments.phase07.score import MEASURED_TAU_RATIO
from neurogenesis.model import BASE, EDA, VDA, equilibrium

HOUR = 3600.
TRAIN_ARMS = ('datJ', 'datJ_comp', 'datJ_D2a', 'datID70', 'datID70_comp', 'datID70_D2a')
TRAIN_PULSES = 300
TRAIN_WIDTH = 0.3
TRAIN_PERIOD = 1.0
SOURCES = ('experiments/phase07/posthoc.py', 'experiments/phase07/engine.py', 'experiments/phase07/constants.py',
           'experiments/phase07/score.py', 'experiments/phase06/engine.py', 'neurogenesis/model.py')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_csv(path, rows):
    rows = list(rows)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def arm_state(aid, bath=1.0):
    """(y, p) of an arm, with the compensation multiplier solved against the control store."""
    spec = K.ARMS[aid]
    th = None
    if spec['comp']:
        y_ref, _ = G.rest({}, bath)
        th = G.solve_comp(spec['lesion'], bath, float(y_ref[VDA]))
    y, _ = G.rest(spec['lesion'], bath, th)
    return y, G.params(spec['lesion'], bath, th)


def train(y0, p, m, n=TRAIN_PULSES, w=TRAIN_WIDTH, period=TRAIN_PERIOD):
    """n pulses of w seconds at drive m, one per `period` seconds, from rest. Returns V at onset, G and the peak of E."""
    method, rtol, atol = K.SOLVER['method'], K.SOLVER['rtol'], K.SOLVER['atol']
    y = np.array(y0, float)
    out = dict(V_pre=np.zeros(n), G=np.zeros(n), peak=np.zeros(n))
    for i in range(n):
        out['V_pre'][i] = y[VDA]
        s1 = solve_ivp(E6.rhs_ref, (0., w), np.r_[y, 0., 0.], args=(p, m * p.fire), method=method, rtol=rtol, atol=atol)
        s2 = None
        if not s1.success:
            raise G.NumericalFailure(s1.message)
        E6._check(s1, y, 10)
        y1 = s1.y[:9, -1]
        out['G'][i], out['peak'][i] = s1.y[9, -1], y1[EDA] - y[EDA]
        s2 = solve_ivp(E6.rhs_ref, (0., period - w), np.r_[y1, 0., 0.], args=(p, p.fire), method=method, rtol=rtol, atol=atol)
        if not s2.success:
            raise G.NumericalFailure(s2.message)
        E6._check(s2, y1, 10)
        y = s2.y[:9, -1]
    return out


def run_trains(out):
    y_ref, p_ref = arm_state('ref')
    m = G.calibrate_drive(y_ref, p_ref, TRAIN_WIDTH, 0.5)
    ref = train(y_ref, p_ref, m)
    rows = []
    for aid in TRAIN_ARMS:
        y, p = arm_state(aid)
        tr = train(y, p, m)
        for n in (1, 2, 5, 10, 30, 100, 200, 300):
            i = n - 1
            rows.append(dict(arm=aid, pulse=n, drive=m, G_ratio=tr['G'][i] / ref['G'][i], V_pre_ratio=tr['V_pre'][i] / ref['V_pre'][i],
                             peak_ratio=tr['peak'][i] / ref['peak'][i], G_over_G1=tr['G'][i] / tr['G'][0],
                             ref_G_over_G1=ref['G'][i] / ref['G'][0]))
    write_csv(out / 'posthoc1_trains.csv', rows)
    return rows


def run_kplus4(out):
    y_ref, p_ref = arm_state('ref')
    ref = E6.run_schedule(y_ref, p_ref, 320., n_stim=4)
    rows = []
    for aid in TRAIN_ARMS:
        y, p = arm_state(aid)
        s = E6.run_schedule(y, p, 320., n_stim=4)
        for n in range(4):
            rows.append(dict(arm=aid, stimulation=n + 1, G_ratio=s['G'][n] / ref['G'][n], V_pre_ratio=s['V_pre'][n] / ref['V_pre'][n],
                             G_over_G1=s['G'][n] / s['G'][0], ref_G_over_G1=ref['G'][n] / ref['G'][0]))
    write_csv(out / 'posthoc2_kplus4.csv', rows)
    return rows


def run_logslope(run, out):
    idx = {}
    with open(Path(run) / 'observables.csv', newline='') as f:
        for r in csv.DictReader(f):
            idx[(r['arm'], float(r['bath']), r['kind'], r['variant'], r['quantity'])] = float(r['value'])
    rows = [dict(source='data: Jones 1998 heterozygote', E_ratio=12.2 / 6.95, k_ratio=9. / 16., slope=math.log(12.2 / 6.95) / math.log(16. / 9.)),
            dict(source='data: rat, +30 percent, DAT -30 percent', E_ratio=1.30, k_ratio=0.70, slope=math.log(1.30) / math.log(1 / 0.70)),
            dict(source='data: rat, +53 percent, DAT -30 percent', E_ratio=1.53, k_ratio=0.70, slope=math.log(1.53) / math.log(1 / 0.70))]
    for aid, spec in K.ARMS.items():
        if aid == 'ref':
            continue
        e = idx[(aid, 1.0, 'rest', '', 'E')] / idx[('ref', 1.0, 'rest', '', 'E')]
        k = idx[(aid, 1.0, 'rest', '', 'KTOT')] / idx[('ref', 1.0, 'rest', '', 'KTOT')]
        rows.append(dict(source=f'arm {aid}', E_ratio=e, k_ratio=k, slope=math.log(e) / math.log(1 / k)))
    write_csv(out / 'posthoc3_logslope.csv', rows)
    return rows


def km_variant(s, c):
    """DAT lesion with Vmax/Km fixed at s times the printed ratio while Km is multiplied by c."""
    p = BASE._replace(dat_k=BASE.dat_k * c, dat_v=BASE.dat_v * s * c)
    y = equilibrium(p)
    return y, p


def run_km(out):
    rows = []
    y0, p0 = arm_state('ref')
    m_pulse = G.calibrate_drive(y0, p0, *K.PRIMARY_PULSE)
    base = G.pulse(y0, p0, m_pulse, K.PRIMARY_PULSE[0])
    r0 = G.resting(y0, p0)
    for label, s in (('datJ', K.S_J), ('datK', K.S_K), ('datID70', K.S_ID70)):
        for c in (1.0, 1.6, 2.0):
            y, p = km_variant(s, c)
            r = G.resting(y, p)
            pr = G.pulse(y, p, m_pulse, K.PRIMARY_PULSE[0])
            blk = G.block(y, p, *K.PRIMARY_BLOCK)
            blk0 = G.block(y0, p0, *K.PRIMARY_BLOCK)
            rows.append(dict(arm=label, dat_k_factor=c, E_ratio=r['E'] / r0['E'], tissue_ratio=r['TISSUE'] / r0['TISSUE'],
                             G_ratio=pr['G'] / base['G'], peak_ratio=pr['peak'] / base['peak'], tau_ratio=pr['tau'] / base['tau'],
                             fold_ratio=blk['FOLD'] / blk0['FOLD'], KTOT_ratio=r['KTOT'] / r0['KTOT']))
    write_csv(out / 'posthoc4_km.csv', rows)
    return rows


def run_block(out):
    rows = []
    y0, p0 = arm_state('ref')
    for aid in ('datJ', 'datID70', 'datID70_comp', 'datID50'):
        y, p = arm_state(aid)
        for b in (0.25, 0.5, 0.75, 0.9, 0.95, 0.99):
            for t in (60., 600., 1800.):
                a0 = G.block(y0, p0, b, t)
                a1 = G.block(y, p, b, t)
                rows.append(dict(arm=aid, b=b, t=t, fold_ref=a0['FOLD'], fold_arm=a1['FOLD'], fold_ratio=a1['FOLD'] / a0['FOLD'],
                                 increase_ref=a0['E_after'] - float(y0[EDA]), increase_arm=a1['E_after'] - float(y[EDA]),
                                 increase_ratio=(a1['E_after'] - float(y[EDA])) / (a0['E_after'] - float(y0[EDA]))))
    write_csv(out / 'posthoc5_block_added.csv', rows)
    return rows


def auto_ratios(s, a):
    y0, _ = G.rest({}, 1.0)
    y, _ = G.rest({'dat': s, 'auto': a}, 1.0)
    p = G.params({'dat': s, 'auto': a}, 1.0)
    o, o0 = G.resting(y, p), G.resting(y0, G.params({}, 1.0))
    return dict(E=o['E'] / o0['E'], TISSUE=o['TISSUE'] / o0['TISSUE'], V=o['V'] / o0['V'], TH=o['TH'] / o0['TH'],
                DOPAC=o['DOPAC'] / o0['DOPAC'], CATAB=o['CATAB'] / o0['CATAB'])


def root(f, lo=1.0, hi=6.0):
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        return math.nan
    return math.exp(brentq(lambda la: f(math.exp(la)), math.log(lo), math.log(hi), xtol=1e-10))


def run_autobound(out):
    rows = []
    for a in (1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.5, 3.0, 3.3333):
        for label, s in (('rat 0.70', K.S_ID70), ('heterozygote 0.5625', K.S_J)):
            r = auto_ratios(s, a)
            rows.append(dict(lesion=label, auto_multiplier=a, **r))
    b = []
    hi_r2 = root(lambda a: auto_ratios(K.S_ID70, a)['TISSUE'] - K.CLAIMS['R2']['hi'])
    hi_r1 = root(lambda a: auto_ratios(K.S_ID70, a)['E'] - K.CLAIMS['R1']['hi'])
    lo_j1 = root(lambda a: auto_ratios(K.S_J, a)['E'] - K.CLAIMS['J1']['lo'])
    hi_j6 = root(lambda a: auto_ratios(K.S_J, a)['TISSUE'] - K.CLAIMS['J6']['hi'])
    b += [dict(item='rat: largest autoreceptor half-point multiplier with tissue ratio <= R2 upper edge', value=hi_r2),
          dict(item='rat: largest multiplier with extracellular ratio <= R1 upper edge', value=hi_r1),
          dict(item='heterozygote: smallest multiplier with extracellular ratio >= J1 lower edge', value=lo_j1),
          dict(item='heterozygote: largest multiplier with tissue ratio <= J6 upper edge', value=hi_j6)]
    write_csv(out / 'posthoc6_autobound_added.csv', rows)
    write_csv(out / 'posthoc6_autobound_roots_added.csv', b)
    return rows, b


def run_window(out):
    """Exploratory: with the autoreceptor multiplier a and an evoked factor g (the evoked part of the release rate
    multiplied by g, the tonic part unchanged), which (a, g) meet J1, J2, J3 and J6 together? Not an acceptance test."""
    rows = []
    y0, _ = G.rest({}, 1.0)
    p0 = G.params({}, 1.0)
    o0 = G.resting(y0, p0)
    for a in np.round(np.arange(1.0, 2.01, 0.05), 3):
        r = auto_ratios(K.S_J, float(a))
        v = r['V']
        g_center = 0.5625 / v
        g_lo, g_hi = K.CLAIMS['J2']['lo'] / v, K.CLAIMS['J2']['hi'] / v
        ok_tonic = (K.CLAIMS['J1']['lo'] <= r['E'] <= K.CLAIMS['J1']['hi'] and K.CLAIMS['J3']['lo'] <= r['CATAB'] <= K.CLAIMS['J3']['hi']
                    and K.CLAIMS['J6']['lo'] <= r['TISSUE'] <= K.CLAIMS['J6']['hi'])
        rows.append(dict(auto_multiplier=float(a), E_ratio=r['E'], tissue_ratio=r['TISSUE'], store_ratio=v, J1_J3_J6_met=bool(ok_tonic),
                         g_center=g_center, g_for_J2_low=g_lo, g_for_J2_high=g_hi, feasible_g=bool(ok_tonic and g_lo <= 1.0)))
    write_csv(out / 'posthoc7_window_added_exploratory.csv', rows)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if any(out.glob('posthoc*.csv')):
        sys.exit(f'{out} already holds post hoc outputs; choose a fresh path')
    run_trains(out)
    run_kplus4(out)
    run_logslope(args.run, out)
    run_km(out)
    run_block(out)
    run_autobound(out)
    run_window(out)
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--short', '--', 'experiments', 'neurogenesis', 'tests', 'evidence'],
                           capture_output=True, text=True).stdout.strip()
    manifest = dict(command=' '.join([sys.executable, '-m', 'experiments.phase07.posthoc'] + sys.argv[1:]), git_head=head,
                    uncommitted_in_run_paths=dirty or 'none', python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                    solver=K.SOLVER, label='post hoc: written after the frozen verdicts were read; items 5 to 7 added after the scored results',
                    source_sha256={s: sha256(s) for s in SOURCES}, input_sha256={n: sha256(Path(args.run) / n) for n in ('observables.csv', 'claims.csv', 'verdict.json')},
                    outputs={p.name: sha256(p) for p in sorted(out.glob('posthoc*.csv'))})
    (out / 'posthoc_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print('post hoc written to', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
