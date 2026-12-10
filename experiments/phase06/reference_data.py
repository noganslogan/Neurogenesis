"""Reference measurements of Wang, Gu and Ewing (2022) and quantities derived from them.

The measured values are read from evidence/phase06/wang2022_measurements.tsv (provenance and
status per row). Everything computed here is an *inferred or derived value* in the sense of
SCIENTIFIC_CHARTER.md: the algebra is in the code and in docs/PHASE_0_6_EVIDENCE.md.

Uncertainty. The source prints plus/minus values without saying whether they are SD or SEM
(the text and legends read do not say). Two readings are carried and labelled:

    SEM   the printed number is a standard error of the mean (reading A, the wider one);
    SD19  the printed number is a standard deviation with the smallest group size that
          satisfies the legend 'n>18 cells', so the standard error is the number / sqrt(19).

Propagation is first-order (delta method) and treats the groups as independent. That is an
assumption: SCA cells are paired across stimulations and the fraction of release combines SCA
and IVIEC means from different cells, so correlations are unknown.

    python -m experiments.phase06.reference_data --write   rewrite evidence/phase06/wang2022_derived.tsv
"""
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MEASURED = ROOT / 'evidence/phase06/wang2022_measurements.tsv'
DERIVED = ROOT / 'evidence/phase06/wang2022_derived.tsv'
N_MIN = 19                                       # smallest integer satisfying 'n>18 cells'
CONDITIONS = ('C', 'I', 'R')                     # control, iron deficient (DFOM), iron replete (DFOM+FAC)
READINGS = ('SEM', 'SD19')

# row ids of the measured table
SCA1 = {'C': 'W01', 'I': 'W02', 'R': 'W03'}      # molecules per event, 1st stimulation
IVIEC0 = {'C': 'W04', 'I': 'W05', 'R': 'W06'}    # molecules per vesicle, no stimulation
FRAC = {('C', 1): 'W07', ('C', 4): 'W08', ('I', 1): 'W09',
        ('I', 4): 'W10', ('R', 1): 'W11', ('R', 4): 'W12'}   # fraction of release, percent
VESICLES = {'I': 'W13', 'R': 'W14'}              # relative vesicle number, percent of control


def load():
    with MEASURED.open(encoding='utf-8', newline='') as f:
        return {row['id']: row for row in csv.DictReader(f, delimiter='\t')}


def val(rows, rid):
    return float(rows[rid]['value'])


def err(rows, rid, reading='SEM'):
    """Standard error of the mean implied by the printed plus/minus under the stated reading."""
    pm = float(rows[rid]['pm'])
    return pm if reading == 'SEM' else pm / math.sqrt(N_MIN)


def ratio(a, sa, b, sb):
    r = a / b
    return r, abs(r) * math.hypot(sa / a, sb / b)


def difference(a, sa, b, sb):
    return a - b, math.hypot(sa, sb)


def restoration(i, si, r, sr, c, sc):
    """Fraction of the deficit-minus-control gap that repletion closed: (I - R) / (I - C)."""
    num, sn = difference(i, si, r, sr)
    den, sd = difference(i, si, c, sc)
    q = num / den
    # var(q) = (sn/den)^2 + (q sd/den)^2, written so that num = 0 needs no special case
    return q, math.hypot(sn / den, q * sd / den)


def derived(reading='SEM'):
    """Rows of the derived table as dicts (id, quantity, value, se, derivation)."""
    m = load()
    out = []

    def add(rid, quantity, value, se, derivation, flag=''):
        out.append(dict(id=rid, reading=reading, quantity=quantity, value=value, se=se,
                        derivation=derivation, flag=flag))

    # D01-D03 consistency of the printed fraction with the ratio of the printed means
    for k, c in enumerate(CONDITIONS):
        a, sa = val(m, SCA1[c]), err(m, SCA1[c], reading)
        b, sb = val(m, IVIEC0[c]), err(m, IVIEC0[c], reading)
        r, sr = ratio(a, sa, b, sb)
        printed = val(m, FRAC[(c, 1)])
        add(f'D0{k + 1}', f'ratio of means SCA(1st) / IVIEC(none), percent, {c}', 100 * r, 100 * sr,
            f'{SCA1[c]} / {IVIEC0[c]}; printed fraction {FRAC[(c, 1)]} = {printed:g} percent, '
            f'difference {100 * r - printed:+.2f} percentage points')
    # D04-D05 content, D06-D07 per-event release, D08-D09 first-stimulation fraction: I/C and R/C
    blocks = ((4, 'IVIEC content ratio to control', IVIEC0),
              (6, 'SCA molecules per event ratio to control, 1st stimulation', SCA1),
              (8, 'fraction of release ratio to control, 1st stimulation',
               {c: FRAC[(c, 1)] for c in CONDITIONS}))
    for first, label, ids in blocks:
        for k, c in enumerate(('I', 'R')):
            r, s = ratio(val(m, ids[c]), err(m, ids[c], reading),
                         val(m, ids['C']), err(m, ids['C'], reading))
            add(f'D{first + k:02d}', f'{label}, {c}', r, s, f'{ids[c]} / {ids["C"]}')
    # D10-D12 repetition ratio of the fraction of release within a condition
    for k, c in enumerate(CONDITIONS):
        r, s = ratio(val(m, FRAC[(c, 4)]), err(m, FRAC[(c, 4)], reading),
                     val(m, FRAC[(c, 1)]), err(m, FRAC[(c, 1)], reading))
        add(f'D{10 + k}', f'fraction of release, 4th / 1st stimulation, {c}', r, s,
            f'{FRAC[(c, 4)]} / {FRAC[(c, 1)]}')
    # D13-D14 4th-stimulation fraction ratios to control
    for k, c in enumerate(('I', 'R')):
        r, s = ratio(val(m, FRAC[(c, 4)]), err(m, FRAC[(c, 4)], reading),
                     val(m, FRAC[('C', 4)]), err(m, FRAC[('C', 4)], reading))
        add(f'D{13 + k}', f'fraction of release ratio to control, 4th stimulation, {c}', r, s,
            f'{FRAC[(c, 4)]} / {FRAC[("C", 4)]}')
    # D15-D18 restoration fractions (I - R) / (I - C)
    quant = (('IVIEC content', IVIEC0), ('SCA molecules per event, 1st stimulation', SCA1),
             ('fraction of release, 1st stimulation', {c: FRAC[(c, 1)] for c in CONDITIONS}),
             ('fraction of release, 4th stimulation', {c: FRAC[(c, 4)] for c in CONDITIONS}))
    for k, (label, ids) in enumerate(quant):
        q, s = restoration(val(m, ids['I']), err(m, ids['I'], reading), val(m, ids['R']),
                           err(m, ids['R'], reading), val(m, ids['C']), err(m, ids['C'], reading))
        add(f'D{15 + k}', f'restoration fraction (I - R)/(I - C), {label}', q, s,
            f'({ids["I"]} - {ids["R"]}) / ({ids["I"]} - {ids["C"]}); 1 is full restoration, 0 none',
            'first-order propagation; I appears in numerator and denominator so the SE is approximate')
    # D19 restoration of the rough vesicle number (no uncertainty printed)
    ni, nr = val(m, VESICLES['I']) / 100, val(m, VESICLES['R']) / 100
    add('D19', 'restoration fraction (R - I)/(C - I), relative vesicle number', (nr - ni) / (1 - ni), float('nan'),
        f'({VESICLES["R"]} - {VESICLES["I"]}) / (100 - {VESICLES["I"]})', 'rough estimate by the authors; no uncertainty')
    # D20-D21 aggregate-pool proxy: relative vesicle number times relative content
    for k, c in enumerate(('I', 'R')):
        nrel = val(m, VESICLES[c]) / 100
        cr, sr = ratio(val(m, IVIEC0[c]), err(m, IVIEC0[c], reading),
                       val(m, IVIEC0['C']), err(m, IVIEC0['C'], reading))
        add(f'D{20 + k}', f'aggregate vesicular pool proxy ratio to control, {c} (vesicle number x content)',
            nrel * cr, nrel * sr, f'{VESICLES[c]}/100 x {IVIEC0[c]}/{IVIEC0["C"]}',
            'vesicle number is a rough IVIEC event-count estimate; its own uncertainty is not included')
    # D22 lower bound on the control content after 3 stimulations
    q1, c0, f4 = val(m, SCA1['C']), val(m, IVIEC0['C']), val(m, FRAC[('C', 4)]) / 100
    add('D22', 'lower bound of IVIEC content after 3 stimulations / unstimulated content, control',
        q1 / (f4 * c0), float('nan'),
        f'{SCA1["C"]} / ({FRAC[("C", 4)]}/100 x {IVIEC0["C"]}): Q4 = F4 x C3 and the 4th-stimulation release per event '
        'exceeds the 1st (Q01); means only, no uncertainty',
        'inference from printed means and the direction statement Q01; the upper bound is 1 by Q04')
    # D23 same bound for the iron-replete group, where the increase is slight and not significant
    q1r, c0r, f4r = val(m, SCA1['R']), val(m, IVIEC0['R']), val(m, FRAC[('R', 4)]) / 100
    add('D23', 'content after 3 stimulations / unstimulated content, iron replete, if release per event is unchanged',
        q1r / (f4r * c0r), float('nan'),
        f'{SCA1["R"]} / ({FRAC[("R", 4)]}/100 x {IVIEC0["R"]}); Q03 reads slight increase, not significant',
        'illustration only: assumes the 4th-stimulation release equals the 1st')
    return out


def write(path=DERIVED):
    cols = ('id', 'reading', 'quantity', 'value', 'se', 'derivation', 'flag')
    with Path(path).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        for reading in READINGS:
            for row in derived(reading):
                w.writerow([row[c] if not isinstance(row[c], float) else f'{row[c]:.6g}' for c in cols])


if __name__ == '__main__':
    if '--write' in sys.argv:
        write()
        print('wrote', DERIVED)
    else:
        for row in derived('SEM'):
            print(f"{row['id']} {row['value']:9.4f} +- {row['se']:.4f}  {row['quantity']}")
