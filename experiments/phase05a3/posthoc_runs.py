"""Phase 0.5 Stage A3 post-hoc inspection, part 2: new integrations.

POST HOC. Evaluates the predictions that need new integrations (PA1, PB2, PD1) and the three
numerical replays (RA, RB, RC) of `experiments/phase05a3/POSTHOC.md`, registered at commit
72f8df6 before this script was written or run. The scored arrays are read, never changed,
and no verdict changes. Every system is the reference model with printed `Params` values
replaced, exactly as in the frozen grid; the engine is `experiments/phase05a3/engine.py`
unchanged.

Comparators. The archived V0 wild-type train is the comparator for the new 400-pulse trains.
Trains are deterministic and each pulse is integrated from the state the previous one ended
in, so the first 400 pulses of the archived 3600-pulse train are those of a fresh 400-pulse
train (checked in RA by replaying the wild type).

Independent loop (RB). `independent_gross` does not use the Stage A `advance` or the A3
`run_train`. It integrates the nine reference states plus the release integral
``G' = fire * vda`` with BDF (rtol 1e-10, atol 1e-12) through each 0.3 s pulse (fire = 900)
and the following 0.7 s (fire = 1), and returns G at the end of each pulse. The equilibrium
is shared with the engine (verified by gate 1a and by the atlas agreement of gate 1d).
Deviation from the register: POSTHOC.md says the loop is built on `neurogenesis.model.integrate`.
`integrate` cannot carry the release integral, so the loop calls `solve_ivp` on the model's own
`derivative` with BDF, the same integrator family and the same right-hand side.

Algebra of the block forms used in PB2 (same as PROTOCOL.md)::

    capacity      J_DAT = (1 - b) dat_v E / (dat_k + E)
    competitive   J_DAT = dat_v E / (dat_k / (1 - b) + E)
    elasticity of J_DAT to dat_k:  -dat_k / (dat_k + E)   (small when E >> dat_k)

Run: python -m experiments.phase05a3.posthoc_runs
"""
import csv
import functools
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from experiments.phase05a3 import engine as E
from experiments.phase05a3.posthoc_tables import OUT, Arrays, delta_p, extremum, verdict
from neurogenesis.model import VDA, derivative

SAMPLE_N = (1, 10, 30, 70, 100, 150, 300, 1000)
REPLAY_PULSES = 1000
TOL = 1e-5
PA1_PULSES = PD1_PULSES = 400
DRIVE_M = (0.03, 0.1, 0.3, 1.0)
PRINT_N = (11, 20, 30, 50, 70, 100, 150, 200, 300, 400)


# ---------------------------------------------------------------------------- helpers

def retention_from_gross(g, ref):
    """R_n = [g_n / g_1](S) / [g_n / g_1](ref) over the common length."""
    n = min(len(g), len(ref))
    return (g[:n] / g[0]) / (ref[:n] / ref[0])


def replay_job(spec):
    """Worker: run_job with LSODA at rtol 1e-11 when the spec id starts with 'tight'."""
    if not spec.jid.startswith('RA/tight'):
        return E.run_job(spec)
    original = E.advance
    E.advance = functools.partial(original, rtol=1e-11)
    try:
        return E.run_job(spec)
    finally:
        E.advance = original


HOUR = 3600.                                  # model rates are per hour, the loop's time is in seconds


def _rhs10(t, z, p):
    return [x / HOUR for x in derivative(t, z[:9], p)] + [p.fire * z[VDA] / HOUR]


def _rhs9(t, y, p):
    return [x / HOUR for x in derivative(t, y, p)]


def independent_gross(p, y0, pulses):
    """Gross release per pulse by a pulse loop that shares no code with the engine."""
    pulse, rest = p._replace(fire=E.DRIVE), p
    y, out = np.array(y0, float), np.empty(pulses)
    for n in range(pulses):
        on = solve_ivp(_rhs10, (0, E.WIDTH), np.r_[y, 0.], args=(pulse,), method='BDF',
                       rtol=1e-10, atol=1e-12)
        if not on.success:
            raise RuntimeError(on.message)
        out[n] = on.y[9, -1]
        off = solve_ivp(_rhs9, (0, 1. - E.WIDTH), on.y[:9, -1], args=(rest,), method='BDF',
                        rtol=1e-10, atol=1e-12)
        if not off.success:
            raise RuntimeError(off.message)
        y = off.y[:, -1]
    return out


def independent_job(jid):
    spec = E.Spec(jid, d={'V0/d1': 1., 'V0/d1.5': 1.5}[jid])
    p, _, y, _ = E.build(spec)
    return jid, independent_gross(p, y, 150)


def block_replay(method):
    """Pulse-10 peak excess of the WT unblocked, capacity and competitive (b = 0.5) trains."""
    p, _, y, _ = E.build(E.Spec('x'))
    peaks = {}
    for label, q in (('unblocked', p), ('capacity', E.blocked_params(p, 'capacity', .5)),
                     ('competitive', E.blocked_params(p, 'competitive', .5))):
        cols, _, _, _ = E.run_train(y, q, pulses=10, method=method)
        peaks[label] = float(cols['peak_excess'][9])
    return peaks


def short_train(spec):
    res = E.run_job(spec)
    if not res['ok']:
        raise RuntimeError(f'{spec.jid}: {res["error"]}')
    return res


def min_r(r):
    return extremum(r, 'min', (11, 300))


# ---------------------------------------------------------------------------- predictions

def run_pa1(a, pool, out):
    g1_wt = float(a.metrics['V0/d1']['g1'])
    target = float(a.metrics['V0/d1.5']['O'])
    phi = E.match_phi(target, g1_wt, lo=1., hi=4.)
    ratio = E.first_release(E.Spec('x', phi=phi)) / g1_wt
    res = short_train(E.Spec('PH/thgain', phi=phi, pulses=PA1_PULSES))
    r = retention_from_gross(res['cols']['gross'], a.col('V0/d1', 'gross')[:PA1_PULSES])
    lo, n_lo = min_r(r)
    r15 = retention_from_gross(a.col('V0/d1.5', 'gross')[:PA1_PULSES], a.col('V0/d1', 'gross')[:PA1_PULSES])
    out.append(f'PA1 matched TH gain: phi* = {phi:.6f}; first-release ratio {ratio:.6f} against target {target:.6f}')
    out.append('    n          ' + ' '.join(f'{n:6d}' for n in PRINT_N))
    out.append('    R_n phi*   ' + ' '.join(f'{r[n - 1]:6.3f}' for n in PRINT_N) + f'   min[11,300]={lo:.4f}@{n_lo}')
    out.append('    R_n d=1.5  ' + ' '.join(f'{r15[n - 1]:6.3f}' for n in PRINT_N) + f'   min[11,300]={min_r(r15)[0]:.4f}@{min_r(r15)[1]}')
    ok = lo <= 0.90 and 40 <= n_lo <= 120 and abs(ratio - target) <= 5e-4
    return dict(id='PA1', status=verdict(ok),
                rule='TH gain matched to d=1.5 first release: min R(11..300) <= 0.90 at n in [40,120]',
                value=f'phi*={phi:.5f}; min R={lo:.4f} at n={n_lo}; matched ratio {ratio:.5f} vs {target:.5f}')


def run_pd1(a, out):
    wt = a.col('V0/d1', 'gross')[:PD1_PULSES]
    mins = {}
    for d in (1.1, 2.0):
        res = short_train(E.Spec(f'PD/d{d:g}', d=d, pulses=PD1_PULSES))
        r = retention_from_gross(res['cols']['gross'], wt)
        mins[d] = min_r(r)
        out.append(f'PD1 d={d:<4} R_n ' + ' '.join(f'{r[n - 1]:6.3f}' for n in PRINT_N)
                   + f'   min[11,300]={mins[d][0]:.4f}@{mins[d][1]}')
    ok = 0.9208 < mins[1.1][0] <= 1.0 and mins[2.0][0] < 0.8552
    return dict(id='PD1', status=verdict(ok),
                rule='min R(d=1.1) in (0.9208, 1.0] and min R(d=2.0) < 0.8552',
                value=f'min R(1.1)={mins[1.1][0]:.4f}@{mins[1.1][1]}; min R(2.0)={mins[2.0][0]:.4f}@{mins[2.0][1]}')


def run_pb2(out):
    p, _, y, _ = E.build(E.Spec('x'))
    rows = {}
    out.append('PB2 WT, b = 0.5, pulse 10: dP against the unblocked WT at the same drive')
    out.append('    m        drive/h   unblocked peak (uM)   dP competitive   dP capacity')
    for m in DRIVE_M:
        peaks = {}
        for label, q in (('unblocked', p), ('competitive', E.blocked_params(p, 'competitive', .5)),
                         ('capacity', E.blocked_params(p, 'capacity', .5))):
            cols, _, _, _ = E.run_train(y, q, pulses=10, drive=E.DRIVE * m)
            peaks[label] = float(cols['peak_excess'][9])
        rows[m] = (peaks['competitive'] / peaks['unblocked'] - 1., peaks['capacity'] / peaks['unblocked'] - 1.,
                   peaks['unblocked'])
        out.append(f'    {m:<8g} {E.DRIVE * m:8.1f}  {rows[m][2]:18.5f}   {rows[m][0]:+14.4f}   {rows[m][1]:+11.4f}')
    comp = [rows[m][0] for m in DRIVE_M]
    ok = all(x >= y_ for x, y_ in zip(comp, comp[1:])) and comp[0] >= 0.10
    return dict(id='PB2', status=verdict(ok),
                rule='dP_competitive non-increasing in m over (0.03, 0.1, 0.3, 1) and dP(0.03) >= 0.10',
                value='; '.join(f'm={m:g}:{rows[m][0]:+.4f}' for m in DRIVE_M)), rows


def run_replays(a, pool, out):
    """RA, RB and RC. Returns three prediction records."""
    jobs = []
    for jid, d in (('wt', 1.), ('d1.25', 1.25), ('d1.5', 1.5)):
        jobs.append(E.Spec(f'RA/radau_{jid}', d=d, pulses=REPLAY_PULSES, method='Radau'))
        jobs.append(E.Spec(f'RA/tight_{jid}', d=d, pulses=REPLAY_PULSES))
    results = {r['jid']: r for r in pool.map(replay_job, jobs, chunksize=1)}
    ra_ok, ra_worst = True, 0.
    out.append('RA  replays (1000 pulses): max relative difference from the archive at n in '
               + str(SAMPLE_N))
    for kind in ('radau', 'tight'):
        ref_wt = results[f'RA/{kind}_wt']
        for jid, archive in (('wt', 'V0/d1'), ('d1.25', 'V0/d1.25'), ('d1.5', 'V0/d1.5')):
            res = results[f'RA/{kind}_{jid}']
            if not (res['ok'] and ref_wt['ok']):
                ra_ok = False
                out.append(f'    {kind:5s} {jid:6s} NOT EVALUABLE: {res["error"] or ref_wt["error"]}')
                continue
            g, g_arch = res['cols']['gross'], a.col(archive, 'gross')[:REPLAY_PULSES]
            gw, gw_arch = ref_wt['cols']['gross'], a.col('V0/d1', 'gross')[:REPLAY_PULSES]
            idx = [n - 1 for n in SAMPLE_N]
            dg = float(np.max(np.abs(g[idx] / g_arch[idx] - 1.)))
            r_new = retention_from_gross(g, gw)
            r_old = retention_from_gross(g_arch, gw_arch)
            dr = float(np.max(np.abs(r_new[idx] / r_old[idx] - 1.)))
            ra_worst = max(ra_worst, dg, dr)
            ra_ok = ra_ok and dg <= TOL and dr <= TOL
            out.append(f'    {kind:5s} {jid:6s} gross {dg:.2e}   R_n {dr:.2e}   '
                       f'R_300 replay {r_new[299]:.6f} archive {r_old[299]:.6f}   '
                       f'min[11,300] replay {min_r(r_new)[0]:.5f}@{min_r(r_new)[1]}')
    pa = dict(id='RA', status=verdict(ra_ok), rule=f'gross and R_n within {TOL:g} of the archive at the sampled n',
              value=f'worst relative difference {ra_worst:.2e}')

    wt_j, d15_j = pool.map(independent_job, ('V0/d1', 'V0/d1.5'), chunksize=1)
    rb_worst = 0.
    for (jid, g_ind) in (wt_j, d15_j):
        g_arch = a.col(jid, 'gross')[:150]
        rb_worst = max(rb_worst, float(np.max(np.abs(g_ind / g_arch - 1.))))
    r_ind = retention_from_gross(d15_j[1], wt_j[1])
    r_arch = retention_from_gross(a.col('V0/d1.5', 'gross')[:150], a.col('V0/d1', 'gross')[:150])
    out.append(f'RB  independent BDF loop, 150 pulses: max relative gross difference {rb_worst:.2e}; '
               f'R_70 {r_ind[69]:.6f} (archive {r_arch[69]:.6f}), R_150 {r_ind[149]:.6f} (archive {r_arch[149]:.6f})')
    pb = dict(id='RB', status=verdict(rb_worst <= TOL), rule=f'gross within {TOL:g} at every n <= 150',
              value=f'worst relative difference {rb_worst:.2e}')

    peaks = block_replay('Radau')
    dp = {form: peaks[form] / peaks['unblocked'] - 1. for form in ('capacity', 'competitive')}
    diff = {form: abs(dp[form] - delta_p(a, form, .5)) for form in dp}
    out.append('RC  Radau replay of the WT b = 0.5 blocks: dP capacity {:+.8f} (scored {:+.8f}), '
               'competitive {:+.8f} (scored {:+.8f})'.format(dp['capacity'], delta_p(a, 'capacity', .5),
                                                             dp['competitive'], delta_p(a, 'competitive', .5)))
    pc = dict(id='RC', status=verdict(max(diff.values()) <= 1e-6), rule='dP within 1e-6 of the scored values',
              value=f'capacity diff {diff["capacity"]:.2e}; competitive diff {diff["competitive"]:.2e}')
    return [pa, pb, pc]


def main():
    t0 = time.time()
    a = Arrays()
    out = ['POST HOC new integrations (registered before running in POSTHOC.md, commit 72f8df6).',
           'The frozen verdict is unchanged by anything below.', '']
    preds = []

    def guarded(pid, rule, fn):
        """A prediction that cannot be evaluated is recorded as NOT MET with the reason."""
        try:
            return fn()
        except (ValueError, RuntimeError, ArithmeticError) as err:
            out.append(f'{pid} failed to evaluate: {type(err).__name__}: {err}')
            return dict(id=pid, status='NOT MET', rule=rule, value=f'no evaluation: {type(err).__name__}: {err}')

    with ProcessPoolExecutor(max_workers=4) as pool:
        replays = run_replays(a, pool, out)
        out.append('')
        preds.append(guarded('PA1', 'TH gain matched to d=1.5 first release', lambda: run_pa1(a, pool, out)))
        out.append('')
        preds.append(guarded('PD1', 'bounds of the gain dip', lambda: run_pd1(a, out)))
        out.append('')
        preds.append(guarded('PB2', 'competitive block versus drive', lambda: run_pb2(out)[0]))
    preds.extend(replays)
    out.append('')
    out.append('PREDICTIONS AND REPLAYS (new integrations; POSTHOC.md)')
    for p in preds:
        out.append(f'  {p["id"]:4s} {p["status"]:8s} {p["rule"]}: {p["value"]}')
    out.append(f'elapsed {time.time() - t0:.1f} s')
    print('\n'.join(out))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / 'predictions_runs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['id', 'status', 'rule', 'value'])
        w.writeheader()
        w.writerows(preds)
    return 0


if __name__ == '__main__':
    sys.exit(main())
