"""Tables of docs/PHASE_0_7.md, built from the committed scorer and post hoc outputs. Nothing is integrated here.

    python -m experiments.phase07.report_tables --run results/phase-0.7/run --posthoc results/phase-0.7/posthoc \
        --out results/phase-0.7/report_tables.md
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

from experiments.phase07 import constants as K

ORDER = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'K1', 'R1', 'R2', 'R3', 'R4', 'R5']
LABEL = {'J1': 'basal extracellular dopamine', 'J2': 'evoked release per pulse', 'J3': 'extracellular 3-MT', 'J4': 'tissue DOPAC/dopamine',
         'J5': 'tissue HVA/dopamine', 'J6': 'tissue dopamine (derived)', 'K1': 'single-pulse peak', 'R1': 'extracellular dopamine (rat)',
         'R2': 'tissue dopamine (rat)', 'R3': 'K+-evoked fractional release', 'R4': 'fold response to a 50% block (600 s)',
         'R5': 'clearance constant (structural)'}
PRIOR = {'datJ': 'J', 'datK': 'K', 'datID70': 'R'}


def rows_of(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def g4(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if math.isnan(v):
        return 'n/a'
    return f'{v:.4g}'


def md(header, rows):
    out = ['| ' + ' | '.join(header) + ' |', '|' + '|'.join(['---'] * len(header)) + '|']
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return '\n'.join(out)


def claims_table(claims, prep, arms):
    prim = {(r['arm'], r['claim']): r for r in claims if r['primary'] == 'True'}
    names = [c for c in ORDER if prep in K.CLAIMS[c]['preps']]
    rows = []
    for c in names:
        spec = K.CLAIMS[c]
        row = [c, LABEL[c], f'{spec["lo"]:g} to {spec["hi"]:g}', spec['cls'], f'{spec["prior"]:g}']
        for a in arms:
            r = prim.get((a, c))
            row.append('n/a' if r is None else f'{g4(r["value"])} {r["status"].replace("NOT MET", "not met").replace("NOT EVALUABLE", "n/e")}')
        rows.append(row)
    return md(['Claim', 'Quantity (arm over control)', 'Frozen band', 'Class', 'Prior (primary arm)'] + [f'`{a}`' for a in arms], rows)


def gates_table(gates):
    return md(['Gate', 'Check', 'Measured', 'Tolerance', 'Passed'],
              [[g['gate'], g['name'], json.dumps(g['measured']) if isinstance(g['measured'], dict) else g4(g['measured']),
                json.dumps(g['tolerance']) if isinstance(g['tolerance'], dict) else g4(g['tolerance']), 'yes' if g['passed'] else 'NO'] for g in gates])


def expectation_table(claims):
    """Audit section 6 expectations against the run (primary cell)."""
    prim = {(r['arm'], r['claim']): float(r['value']) for r in claims if r['primary'] == 'True'}
    exp = [('J1 E ratio (datJ)', 1.358, prim[('datJ', 'J1')]), ('J2 evoked ratio (datJ)', 0.767, prim[('datJ', 'J2')]),
           ('J3 3-MT ratio (datJ)', 1.358, prim[('datJ', 'J3')]), ('J4 DOPAC index ratio (datJ)', 0.834, prim[('datJ', 'J4')]),
           ('J5 HVA index ratio (datJ)', 0.834, prim[('datJ', 'J5')]), ('J6 tissue ratio (datJ)', 0.763, prim[('datJ', 'J6')]),
           ('R1 E ratio (datID70)', 1.202, prim[('datID70', 'R1')]), ('R2 tissue ratio (datID70)', 0.840, prim[('datID70', 'R2')]),
           ('R5 clearance ratio (datID70)', 0.702, prim[('datID70', 'R5')])]
    return md(['Quantity', 'Audit expectation (interpolated from committed Phase 0.6 rows)', 'Frozen run'],
              [[n, f'{e:.3f}', f'{v:.4f}'] for n, e, v in exp])


def applicability_table(verdict):
    rows = [[k, d['primary'], '; '.join(d['differs_in'][:4]) + (' ...' if len(d['differs_in']) > 4 else '')]
            for k, d in verdict['applicability_dependent'].items()]
    return md(['Arm and claim', 'Status at the primary cell', 'Differs in'], rows)


def logslope_table(rows):
    return md(['Source', 'Extracellular ratio', 'Clearance ratio', 'Log-slope'],
              [[r['source'], g4(r['E_ratio']), g4(r['k_ratio']), g4(r['slope'])] for r in rows])


def trains_table(rows):
    pulses = ('1', '10', '100', '300')
    arms = list(dict.fromkeys(r['arm'] for r in rows))
    out = []
    for a in arms:
        by = {r['pulse']: r for r in rows if r['arm'] == a}
        out.append([f'`{a}`'] + [g4(by[p]['G_ratio']) for p in pulses] + [g4(by['300']['G_over_G1']), g4(by['300']['ref_G_over_G1'])])
    return md(['Arm', 'Pulse 1', 'Pulse 10', 'Pulse 100', 'Pulse 300', 'G300/G1 (arm)', 'G300/G1 (control)'], out)


def kplus_table(rows):
    arms = list(dict.fromkeys(r['arm'] for r in rows))
    out = []
    for a in arms:
        by = {r['stimulation']: r for r in rows if r['arm'] == a}
        out.append([f'`{a}`'] + [g4(by[str(n)]['G_ratio']) for n in (1, 2, 3, 4)] + [g4(by['4']['G_over_G1']), g4(by['4']['ref_G_over_G1'])])
    return md(['Arm', 'Window 1', 'Window 2', 'Window 3', 'Window 4', 'G4/G1 (arm)', 'G4/G1 (control)'], out)


def block_table(rows):
    sel = [r for r in rows if r['t'] == '600.0' and r['arm'] in ('datJ', 'datID70', 'datID70_comp')]
    return md(['Arm', 'Block fraction b', 'Fold ratio (arm over control)', 'Absolute increase ratio'],
              [[f'`{r["arm"]}`', g4(r['b']), g4(r['fold_ratio']), g4(r['increase_ratio'])] for r in sel])


def km_table(rows):
    return md(['Arm', 'Km factor', 'E ratio', 'Tissue ratio', 'G ratio', 'Peak ratio', 'Tau ratio', 'Fold ratio'],
              [[f'`{r["arm"]}`', g4(r['dat_k_factor']), g4(r['E_ratio']), g4(r['tissue_ratio']), g4(r['G_ratio']), g4(r['peak_ratio']),
                g4(r['tau_ratio']), g4(r['fold_ratio'])] for r in rows])


def window_table(rows):
    feas = [r for r in rows if r['feasible_g'] == 'True']
    lo, hi = min(float(r['auto_multiplier']) for r in feas), max(float(r['auto_multiplier']) for r in feas)
    sel = [r for r in rows if float(r['auto_multiplier']) in (1.0, 1.1, 1.15, 1.3, 1.5, 1.55, 2.0)]
    t = md(['Autoreceptor multiplier', 'E ratio', 'Tissue ratio', 'J1, J3, J6 met', 'g for J2 (low to high)', 'Feasible'],
           [[g4(r['auto_multiplier']), g4(r['E_ratio']), g4(r['tissue_ratio']), r['J1_J3_J6_met'], f'{g4(r["g_for_J2_low"])} to {g4(r["g_for_J2_high"])}', r['feasible_g']] for r in sel])
    return t, lo, hi


def build(run, posthoc):
    run, posthoc = Path(run), Path(posthoc)
    claims = rows_of(run / 'claims.csv')
    verdict = json.loads((run / 'verdict.json').read_text())
    gates = json.loads((run / 'gates.json').read_text())
    sur = rows_of(run / 'surprises.csv')
    win, lo, hi = window_table(rows_of(posthoc / 'posthoc7_window_added_exploratory.csv'))
    roots = rows_of(posthoc / 'posthoc6_autobound_roots_added.csv')
    parts = [('T01 Heterozygote claims, primary cell (Jones 1998)', claims_table(claims, 'J', ['datJ', 'datJ_D2a', 'datJ_D2b', 'datJ_TH41', 'datJ_comp'])),
             ('T02 Second heterozygote, primary cell (Kramer 2021)', claims_table(claims, 'K', ['datK', 'datK_D2a'])),
             ('T03 Iron-deficient rat claims, primary cell', claims_table(claims, 'R', ['datID70', 'datID70_D2a', 'datID70_D2b', 'datID70_comp', 'datID80', 'datID80_D2a', 'datID50'])),
             ('T04 Gates', gates_table(gates)),
             ('T05 Pre-run expectations against the frozen run', expectation_table(claims)),
             ('T06 Surprise cells', md(['Arm', 'Claim', 'Status', 'Value', 'Band', 'Prior'],
                                       [[r['arm'], r['claim'], r['status'], g4(r['value']), f'{g4(r["lo"])} to {g4(r["hi"])}', r['prior']] for r in sur])),
             ('T07 Applicability-dependent claims of the primary arms', applicability_table(verdict)),
             ('T08 Log-slope of extracellular dopamine against reciprocal clearance (post hoc)', logslope_table(rows_of(posthoc / 'posthoc3_logslope.csv'))),
             ('T09 Sustained release, 1 Hz train of 300 pulses, ratio to control at the same pulse (post hoc)', trains_table(rows_of(posthoc / 'posthoc1_trains.csv'))),
             ('T10 Sustained release, four 5 s K+ windows, ratio to control (post hoc)', kplus_table(rows_of(posthoc / 'posthoc2_kplus4.csv'))),
             ('T11 Reuptake-block response against the blocked fraction, 600 s (post hoc, added)', block_table(rows_of(posthoc / 'posthoc5_block_added.csv'))),
             ('T12 Michaelis-constant sensitivity (post hoc)', km_table(rows_of(posthoc / 'posthoc4_km.csv'))),
             ('T13 Autoreceptor bounds (post hoc, added)', md(['Bound', 'Autoreceptor half-point multiplier'], [[r['item'], g4(r['value'])] for r in roots])),
             ('T14 Exploratory compatibility window of the heterozygote (post hoc, added)', win +
              f'\n\nJ1, J3 and J6 are met together for autoreceptor multipliers from {lo:g} to {hi:g}; a feasible evoked factor g (at most 1) exists in the same range.')]
    out = ['# Phase 0.7 report tables', '',
           'Built by `experiments/phase07/report_tables.py` from the committed scorer and post hoc outputs; `tests/test_phase07_report_tables.py` checks that this file equals the build.', '']
    for title, body in parts:
        out += [f'### {title}', '', body, '']
    return '\n'.join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--posthoc', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    text = build(args.run, args.posthoc)
    Path(args.out).write_text(text)
    print(f'report tables written to {args.out} ({len(text.splitlines())} lines)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
