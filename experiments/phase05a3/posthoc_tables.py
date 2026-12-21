"""Phase 0.5 Stage A3 post-hoc inspection, part 1: tables from the stored arrays.

POST HOC. Read-only on `results/phase-0.5A3/run` (the scored arrays and tables). It
integrates nothing and cannot change a verdict. It evaluates the table-only predictions
PA2, PA3, PB1 and PC1 of `experiments/phase05a3/POSTHOC.md` (registered at commit 72f8df6,
before this script was written or run) and prints the trace tables used in the report, so
that the numbers in the report can be traced to a logged command.

Conventions follow PROTOCOL.md. Amounts are uM-equivalent in the normalized common volume
with equal compartment weights, so a change of concentration equals a change of amount.
Pulse n is 1-based. Per-pulse columns: `gross` is the release integrated over pulse n,
`vda_offset`, `cda_offset` and `eda_offset` are states at the end of the 0.3 s pulse, and
the `*_cycle` columns are integrated over the whole cycle that starts with pulse n.

Net vesicular inflow between the offsets of pulses n and n + 1 (from the vesicular balance
d vda / dt = MAT - release, with MAT = mat_v cda / (mat_k + cda) - leak vda)::

    MAT_in(n) = vda_offset(n + 1) - vda_offset(n) + gross(n + 1)
              = integral of MAT over the interval - baseline release between the pulses

`gross` counts the release during pulses only, so MAT_in is the vesicular inflow net of the
baseline release (fire = 1 per hour) in the 0.7 s of rest, about 1% of the train inflow. The
identity is tested against an independent integration in tests/test_phase05a3_posthoc.py.

Run: python -m experiments.phase05a3.posthoc_tables
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import trapezoid

from neurogenesis.model import BASE

RUN = Path('results/phase-0.5A3/run')
OUT = Path('results/phase-0.5A3/posthoc')
SELECTED_N = (1, 5, 10, 11, 20, 30, 50, 75, 100, 150, 200, 300, 500, 1000, 2000, 3600)
CYCLE_N = (1, 2, 5, 10, 30, 70, 150, 300, 1000, 3600)
DAT_SYSTEMS = ('1.5', '1.25', '1', '0.9', '0.75', '0.6', '0.5', '0.25')
WINDOW = (11, 300)                            # n range of "Min R" in POSTHOC.md


class Arrays:
    """The stored per-pulse arrays and the scored tables."""

    def __init__(self, directory=RUN):
        self.z = np.load(directory / 'pulses.npz')
        self.cols = list(self.z['columns'])
        self.metrics = {r['jid']: r for r in csv.DictReader(open(directory / 'metrics.csv'))}
        self.systems = {r['jid']: r for r in csv.DictReader(open(directory / 'systems.csv'))}

    def col(self, jid, name):
        return self.z[jid.replace('/', '__')][:, self.cols.index(name)]


def retention(a, jid, ref):
    """R_n = [g_n / g_1](S) / [g_n / g_1](ref)."""
    g, r = a.col(jid, 'gross'), a.col(ref, 'gross')
    return (g / g[0]) / (r / r[0])


def extremum(r, which, window=WINDOW):
    """Min or max of R_n over the window and the 1-based n where it is attained."""
    lo, hi = window
    seg = r[lo - 1:hi]
    i = int(np.argmin(seg) if which == 'min' else np.argmax(seg))
    return float(seg[i]), lo + i


def net_inflow(a, jid):
    """MAT_in(n) for n = 1 .. N - 1 (index n - 1)."""
    v, g = a.col(jid, 'vda_offset'), a.col(jid, 'gross')
    return v[1:] - v[:-1] + g[1:]


def verdict(ok):
    return 'MET' if ok else 'NOT MET'


def table_retention(a, out):
    out.append('T1  R_n of the V0 DAT systems against the V0 wild type (n = 1-based pulse)')
    out.append('    n         ' + ' '.join(f'{n:6d}' for n in SELECTED_N))
    wt = 'V0/d1'
    for d in DAT_SYSTEMS:
        jid = f'V0/d{d}'
        r = retention(a, jid, wt)
        lo, n_lo = extremum(r, 'min')
        hi, n_hi = extremum(r, 'max')
        out.append(f'    d={d:>5}  ' + ' '.join(f'{r[n - 1]:6.3f}' for n in SELECTED_N)
                   + f'   min[11,300]={lo:.4f}@{n_lo}  max[11,300]={hi:.4f}@{n_hi}')
    out.append('T1b R_n of the V0 TH-only systems against the V0 wild type')
    for phi in ('0.9', '0.75', '0.6', '0.5', '0.25'):
        jid = f'V0/phi{phi}'
        r = retention(a, jid, wt)
        lo, n_lo = extremum(r, 'min')
        hi, n_hi = extremum(r, 'max')
        out.append(f'    phi={phi:>4} ' + ' '.join(f'{r[n - 1]:6.3f}' for n in SELECTED_N)
                   + f'   min[11,300]={lo:.4f}@{n_lo}  max[11,300]={hi:.4f}@{n_hi}')
    out.append('T2  absolute gross ratio g_n(S) / g_n(WT) of the gain systems')
    for d in ('1.5', '1.25'):
        ratio = a.col(f'V0/d{d}', 'gross') / a.col(wt, 'gross')
        i = int(np.argmin(ratio))
        out.append(f'    d={d:>5}  ' + ' '.join(f'{ratio[n - 1]:6.3f}' for n in SELECTED_N)
                   + f'   min over all n = {ratio[i]:.4f} at n = {i + 1}')


def table_crossings(a, out):
    """Width of the C2 failure and the times at which R_n crosses 1 (1-based n)."""
    out.append('T8  where R_n sits below the C2 floor 0.98 (gain) and where it crosses 1 (n = 1-based pulse)')
    wt = 'V0/d1'
    for d in ('1.25', '1.5'):
        r = retention(a, f'V0/d{d}', wt)
        idx = np.flatnonzero(r[10:] < 0.98) + 11
        contiguous = len(idx) == idx[-1] - idx[0] + 1
        back = int(np.flatnonzero(r[idx[-1]:] >= 1.0)[0] + idx[-1] + 1)
        out.append(f'    gain d={d:>5}: R_n < 0.98 for n = {idx[0]}..{idx[-1]} ({len(idx)} pulses, contiguous={contiguous}); '
                   f'R_n >= 1 again from n = {back}; the scored cells are n = 300 (R = {r[299]:.4f}) and 3600 (R = {r[3599]:.4f})')
    for kind, names in (('DAT loss', [f'V0/d{d}' for d in ('0.9', '0.75', '0.6', '0.5', '0.25')]),
                        ('TH loss', [f'V0/phi{p}' for p in ('0.9', '0.75', '0.6', '0.5', '0.25')])):
        for jid in names:
            r = retention(a, jid, wt)
            hi, n_hi = extremum(r, 'max')
            below = np.flatnonzero(r[n_hi:] < 1.0)
            n_below = int(below[0] + n_hi + 1) if len(below) else None
            n09 = a.metrics[jid]['n09']
            out.append(f'    {kind:8s} {jid:11s}: early maximum {hi:.4f} at n = {n_hi}; '
                       f'R_n < 1 from n = {n_below}; first R_n < 0.9 (n09) = {n09}')


def table_recovery(a, out, directory=RUN):
    """r(t) = first probe pulse / the system's own first release, and A_rec (the C11 quantity)."""
    probes = (10, 30, 100, 300, 1000, 3000, 10800)
    first = {}
    for row in csv.DictReader(open(directory / 'recovery.csv')):
        if int(row['pulse']) == 1:
            first.setdefault(row['jid'], {})[int(row['rest_s'])] = float(row['gross'])
    out.append('T9  recovery r(t) = first probe pulse / own first release, and A_rec = trapezoid of r over log10 t')
    out.append('    system            ' + ' '.join(f'{t:7d}' for t in probes) + '    A_rec')
    for jid in ('V0/d1', 'V0/d0.75', 'V0/thstar_d0.75', 'V0/d0.5', 'V0/thstar_d0.5'):
        g1 = float(a.col(jid, 'gross')[0])
        r = [first[jid][t] / g1 for t in probes]
        out.append(f'    {jid:17s} ' + ' '.join(f'{x:7.4f}' for x in r)
                   + f'  {float(trapezoid(r, np.log10(probes))):.4f}')


def table_cycles(a, out):
    out.append('T3  per-cycle accounting (uM-equivalent per cycle of 1 s)')
    out.append('    n               ' + ' '.join(f'{n:8d}' for n in CYCLE_N))
    for d in ('1.5', '1', '0.75', '0.25'):
        jid = f'V0/d{d}'
        mi = net_inflow(a, jid)
        out.append(f'    d={d}  rest vda {float(a.systems[jid]["rest_vda"]):.3f}  '
                   f'rest cda {float(a.systems[jid]["rest_cda"]):.3f}')
        for name, series in (('gross', a.col(jid, 'gross')), ('vda_offset', a.col(jid, 'vda_offset')),
                             ('cda_offset', a.col(jid, 'cda_offset')), ('dat_cycle', a.col(jid, 'dat_cycle')),
                             ('MAT_in', np.r_[mi, np.nan]),
                             ('VMAT sat', a.col(jid, 'cda_offset') / (BASE.mat_k + a.col(jid, 'cda_offset')))):
            out.append(f'      {name:11s}' + ' '.join(f'{series[n - 1]:8.3f}' for n in CYCLE_N))
        refill = np.r_[mi, np.nan] / np.r_[a.col(jid, 'gross')[1:], np.nan]
        out.append('      MAT_in/gross(n+1)' + ' '.join(f'{refill[n - 1]:8.3f}' for n in CYCLE_N))


def prediction_pa2(a):
    values = {phi: float(retention(a, f'V0/phi{phi}', 'V0/d1')[49]) for phi in ('0.75', '0.5')}
    ok = all(v >= 1.0 for v in values.values())
    return dict(id='PA2', status=verdict(ok), rule='R_50 >= 1.00 for TH phi 0.75 and 0.5',
                value=f'R50(phi0.75)={values["0.75"]:.4f}; R50(phi0.5)={values["0.5"]:.4f}')


def prediction_pa3(a):
    sl = slice(4, 15)                         # cycles n = 5 .. 15
    mat = net_inflow(a, 'V0/d1.5')[sl].mean() / net_inflow(a, 'V0/d1')[sl].mean()
    dat = a.col('V0/d1.5', 'dat_cycle')[sl].mean() / a.col('V0/d1', 'dat_cycle')[sl].mean()
    ok = mat <= 1.15 and dat >= 1.4
    return dict(id='PA3', status=verdict(ok),
                rule='mean n=5..15: MAT_in ratio (d1.5/WT) <= 1.15 and dat_cycle ratio >= 1.4',
                value=f'MAT_in ratio={mat:.4f}; dat_cycle ratio={dat:.4f}')


def delta_p(a, form, b, system='wt', unblocked='V0/d1'):
    """Peak-excess change at pulse 10 of a blocked WT against the same unblocked WT."""
    blocked = a.col(f'B/{form}_b{b:g}/{system}', 'peak_excess')[9]
    return float(blocked / a.col(unblocked, 'peak_excess')[9] - 1.)


def prediction_pb1(a, out):
    rows = {(form, b): delta_p(a, form, b) for form in ('capacity', 'competitive')
            for b in (.25, .5, .75)}
    comp = [rows[('competitive', b)] for b in (.25, .5, .75)]
    cap = [rows[('capacity', b)] for b in (.25, .5, .75)]
    ok = comp[0] < comp[1] < comp[2] and all(x > y for x, y in zip(cap, comp))
    out.append('T4  acute block, WT, peak excess change at pulse 10 (dP) and the DAT flux factor at the peak')
    wt_peak = float(a.col('V0/d1', 'peak_excess')[9])
    rest = float(a.systems['V0/d1']['rest_eda'])
    out.append(f'    unblocked WT pulse-10 peak excess {wt_peak:.4f} uM; resting EDA {rest:.5f} uM; DAT Km {BASE.dat_k} uM')
    for form in ('capacity', 'competitive'):
        for b in (.25, .5, .75):
            eda = wt_peak + rest
            km = BASE.dat_k
            factor = (1 - b) if form == 'capacity' else (km + eda) / (km / (1 - b) + eda)
            out.append(f'    {form:11s} b={b:<4} dP={rows[(form, b)]:+.4f}   DAT flux factor at the peak '
                       f'(blocked/unblocked at eda={eda:.3f}) = {factor:.4f}')
    return dict(id='PB1', status=verdict(ok),
                rule='competitive dP rises with b; capacity dP > competitive dP at each b',
                value='; '.join(f'{f[:3]}{b:g}={rows[(f, b)]:.4f}'
                                for f in ('capacity', 'competitive') for b in (.25, .5, .75)))


def prediction_pc1(a, out):
    out.append('T5  floor budget of the feedback arms at d = 0.75 (each against its own WT)')
    out.append('    arm   F        A_r      eps_r    s        ln A_r')
    res = {}
    for arm in ('V0', 'F1', 'F2', 'F3'):
        jid = 'V0/d0.75' if arm == 'V0' else f'{arm}/d0.75'
        m = a.metrics[jid]
        F, Ar, er = float(m['F']), float(m['A_r']), float(m['eps_r'])
        s = m['s']
        res[arm] = math.log(Ar)
        out.append(f'    {arm:5s} {F:.4f}   {Ar:.4f}   {er:.4f}   {s:>8s} {math.log(Ar):+.4f}')
    ok = abs(res['F1']) <= 0.05 and abs(res['F3']) <= 0.05
    return dict(id='PC1', status=verdict(ok), rule='abs(ln A_r) <= 0.05 for F1 and F3 at d = 0.75',
                value=f'ln A_r(F1)={res["F1"]:+.4f}; ln A_r(F3)={res["F3"]:+.4f}')


def describe_c12(a, out):
    out.append('T6  C12a/C12b description: the 22 variants at d = 0.75 (each against its own WT)')
    out.append('    variant                R300     R1000    n09')
    rows = []
    for jid, m in a.metrics.items():
        if jid.startswith('S/') and jid.endswith('/d0.75'):
            rows.append((jid.split('/')[1], float(m['R300']), float(m['R1000']), m['n09']))
    v0 = a.metrics['V0/d0.75']
    out.append(f'    {"V0 (base)":22s} {float(v0["R300"]):.4f}   {float(v0["R1000"]):.4f}   {v0["n09"]}')
    for name, r300, r1000, n09 in sorted(rows, key=lambda x: -x[1]):
        flag = '  <- R300 > 0.90' if r300 > 0.90 else ''
        out.append(f'    {name:22s} {r300:.4f}   {r1000:.4f}   {n09}{flag}')


def describe_c13(a, out):
    out.append('T7  C13 description: R_n(0.75) at the three train intervals (each against its own WT)')
    n_sel = (20, 50, 100, 150, 200, 250, 300, 500, 1000)
    out.append('    n              ' + ' '.join(f'{n:6d}' for n in n_sel))
    sets = (('0.5 s', 'I0.5/d0.75', 'I0.5/wt'), ('1 s', 'V0/d0.75', 'V0/d1'), ('3 s', 'I3/d0.75', 'I3/wt'))
    for label, jid, ref in sets:
        r = retention(a, jid, ref)
        m = a.metrics[jid]
        out.append(f'    R_n  {label:5s}    ' + ' '.join(f'{r[n - 1]:6.3f}' for n in n_sel)
                   + f'   n09={m["n09"]}')
    for label, _, ref in sets:
        g = a.col(ref, 'gross')
        out.append(f'    WT g_n/g_1 {label:5s} ' + ' '.join(f'{g[n - 1] / g[0]:6.3f}' for n in n_sel))


def main():
    a = Arrays()
    out = ['POST HOC tables from the stored Stage A3 arrays (read-only). The frozen verdict is unchanged.', '']
    table_retention(a, out)
    out.append('')
    table_crossings(a, out)
    out.append('')
    table_recovery(a, out)
    out.append('')
    table_cycles(a, out)
    out.append('')
    preds = [prediction_pa2(a), prediction_pa3(a), prediction_pb1(a, out), prediction_pc1(a, out)]
    out.append('')
    describe_c12(a, out)
    out.append('')
    describe_c13(a, out)
    out.append('')
    out.append('Consistency with the scored cell dP(WT, competitive, b=0.5): '
               f'{delta_p(a, "competitive", .5):.10f} (scored 0.016180306774518094)')
    out.append('')
    out.append('PREDICTIONS (table-only; POSTHOC.md)')
    for p in preds:
        out.append(f'  {p["id"]:4s} {p["status"]:8s} {p["rule"]}: {p["value"]}')
    print('\n'.join(out))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / 'predictions_tables.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['id', 'status', 'rule', 'value'])
        w.writeheader()
        w.writerows(preds)
    return 0


if __name__ == '__main__':
    sys.exit(main())
