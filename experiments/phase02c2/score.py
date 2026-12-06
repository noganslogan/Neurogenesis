"""Score the four frozen Phase 0.2C-2 predictions from archived pulse records."""
import csv
from pathlib import Path

import numpy as np

from experiments.phase02c1.engine import OUT, save
from experiments.phase02c2.trains import BLOCK, FACTORS


def read(tag):
    with (OUT / f'pulses_{tag}.csv').open() as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def tag(factor, b, label='control', form='capacity', eq=False):
    return f'{label}_{form}_{factor}_b{b}' + ('_eq' if eq else '')


def gap(label, b, form='capacity', eq=False):
    low = read(tag(FACTORS[0], b, label, form, eq))['gross']
    high = read(tag(FACTORS[1], b, label, form, eq))['gross']
    return 100 * (high - low) / low


def main():
    rows, verdicts = [], []

    # P1: largest relative turnover gap over the train, by blockade fraction.
    largest = {}
    for b in BLOCK:
        g = gap('control', b)
        largest[b] = float(g.max())
        rows.append(dict(quantity='largest_relative_gap_percent', form='capacity',
                         schedule='control', block=b, value=largest[b],
                         pulse_of_max=int(g.argmax()) + 1))
    reduction = 100 * (largest[0.] - largest[.75]) / largest[0.]
    monotone = all(largest[a] >= largest[c] for a, c in zip(BLOCK, BLOCK[1:]))
    verdicts.append(dict(prediction='P1_gap_compression',
                         criterion='largest gap falls >=10% and monotonically in b',
                         observed=f'{largest[0.]:.2f}% to {largest[.75]:.2f}%, '
                                  f'reduction {reduction:.2f}%, monotone={monotone}',
                         met=bool(reduction >= 10 and monotone)))

    # P2: late-train depletion cost of blockade in each system.
    late = {}
    for factor in FACTORS:
        for b in BLOCK:
            d = read(tag(factor, b))
            late[(factor, b)] = float(d['gross'][-1])
            rows.append(dict(quantity='pulse1000_gross', form='capacity',
                             schedule='control', block=b, value=late[(factor, b)],
                             pulse_of_max=1000, factor=factor))
    changes = {f: 100 * (late[(f, .75)] - late[(f, 0.)]) / late[(f, 0.)] for f in FACTORS}
    verdicts.append(dict(prediction='P2_depletion_cost',
                         criterion='pulse 1000 release >=10% below b=0 in both systems',
                         observed='; '.join(f's={f}: {changes[f]:+.2f}%' for f in FACTORS),
                         met=bool(all(changes[f] <= -10 for f in FACTORS))))

    # P3: extracellular peak excess rises while gross release falls, at pulse 100.
    found = []
    for factor in FACTORS:
        ref = read(tag(factor, 0.))
        for b in BLOCK[1:]:
            d = read(tag(factor, b))
            peak = 100 * (d['peak_excess'][99] - ref['peak_excess'][99]) / ref['peak_excess'][99]
            gross = 100 * (d['gross'][99] - ref['gross'][99]) / ref['gross'][99]
            rows.append(dict(quantity='pulse100_peak_excess_change_percent', form='capacity',
                             schedule='control', block=b, value=peak, factor=factor))
            rows.append(dict(quantity='pulse100_gross_change_percent', form='capacity',
                             schedule='control', block=b, value=gross, factor=factor))
            if peak >= 10 and gross <= -10:
                found.append(f's={factor}, b={b}: peak {peak:+.2f}%, gross {gross:+.2f}%')
    verdicts.append(dict(prediction='P3_divergent_observables',
                         criterion='some b raises peak excess >=10% while gross falls >=10%',
                         observed='; '.join(found) if found else 'no qualifying case',
                         met=bool(found)))

    # P4: asymmetry of the late-train blockade effect between the two systems.
    spread = abs(changes[FACTORS[1]] - changes[FACTORS[0]])
    verdicts.append(dict(prediction='P4_asymmetry',
                         criterion="systems' pulse-1000 changes differ >=10% of low change",
                         observed=f'low {changes[FACTORS[0]]:+.2f}%, '
                                  f'high {changes[FACTORS[1]]:+.2f}%, spread {spread:.2f} points',
                         met=bool(spread >= abs(changes[FACTORS[0]]) * .10)))

    # Descriptive comparators: competitive form, re-equilibrated start, shorter interval.
    for form, eq, label in [('competitive', False, 'control'), ('capacity', True, 'control'),
                            ('capacity', False, 'short_gap')]:
        b = .5
        g0 = gap(label, 0. if label == 'short_gap' else 0.)
        g = gap(label, b, form, eq)
        for factor in FACTORS:
            d = read(tag(factor, b, label, form, eq))
            ref = read(tag(factor, 0.))
            rows.append(dict(quantity='pulse1000_gross', form=form + ('_eq' if eq else ''),
                             schedule=label, block=b, value=float(d['gross'][-1]),
                             factor=factor, reference_b0=float(ref['gross'][-1])))
        rows.append(dict(quantity='largest_relative_gap_percent',
                         form=form + ('_eq' if eq else ''), schedule=label, block=b,
                         value=float(g.max()), pulse_of_max=int(g.argmax()) + 1,
                         reference_b0=float(g0.max())))

    fields = ['quantity', 'form', 'schedule', 'block', 'factor', 'value',
              'pulse_of_max', 'reference_b0']
    save('scores.csv', [{k: r.get(k, '') for k in fields} for r in rows])
    save('verdicts.csv', verdicts)
    for v in verdicts:
        print(f"{v['prediction']}: {'MET' if v['met'] else 'NOT MET'} | {v['observed']}", flush=True)


if __name__ == '__main__':
    main()
