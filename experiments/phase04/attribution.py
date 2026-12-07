"""Phase 0.4 • Which term makes the store rise with transporter capacity?"""
import csv
from itertools import product
from pathlib import Path

import numpy as np

from neurogenesis.model import (BASE, CDA, EDA, VDA, Feedback, equilibrium,
                                fluxes)

OUT = Path('results/phase-0.4')
FRACTIONS = (0., .5, 1., 1.5, 2., 3.)
EXPONENTS = (1., 1.5, 2., 3., 4.)
KI_C = (110., 11., 2.6)
SCORED = 1.5


def capacity(fraction):
    return BASE._replace(dat_v=BASE.dat_v * fraction)


def solve(fraction, exponent, autoreceptors, ki_c):
    fb = Feedback(autoreceptors=autoreceptors, loss_exponent=exponent,
                  th_ki_c=None if ki_c == 110. else ki_c)
    p = capacity(fraction)
    y = equilibrium(p, fb)
    j = fluxes(y, p, fb)
    return y, j, fb


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for exponent, autoreceptors, ki_c in product(EXPONENTS, (True, False), KI_C):
        reference, _, _ = solve(1., exponent, autoreceptors, ki_c)
        for fraction in FRACTIONS:
            y, j, _ = solve(fraction, exponent, autoreceptors, ki_c)
            rows.append(dict(
                exponent=exponent, autoreceptors=autoreceptors, th_ki_c=ki_c,
                dat_fraction=fraction,
                store=y[VDA], cytosol=y[CDA], extracellular_nM=y[EDA] * 1000,
                store_over_wt=y[VDA] / reference[VDA],
                cytosol_over_wt=y[CDA] / reference[CDA],
                extracellular_over_wt=y[EDA] / reference[EDA],
                synthesis=j['AADC'], cytosolic_loss=j['cda_loss'],
                extracellular_disposal=j['CATAB'] + j['removal'],
                recapture=j['DAT']))
    with (OUT / 'attribution.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def cell(exponent, autoreceptors, ki_c, fraction):
        return next(r for r in rows if r['exponent'] == exponent
                    and r['autoreceptors'] == autoreceptors
                    and r['th_ki_c'] == ki_c and r['dat_fraction'] == fraction)

    # Wild-type preservation under the loss family, verified not assumed.
    base = equilibrium(capacity(1.), Feedback())
    drift = max(float(np.max(np.abs(equilibrium(capacity(1.), Feedback(
        loss_exponent=n)) - base))) for n in EXPONENTS)

    verdicts = []
    # P1: the loss exponent alone, with reference feedbacks.
    ratios = {n: cell(n, True, 110., SCORED)['store_over_wt'] for n in EXPONENTS}
    verdicts.append(dict(
        prediction='P1_loss_term_insufficient',
        criterion='no exponent <= 4 brings the 1.5x store below wild type',
        observed='; '.join(f'n={n}: {v:.4f}' for n, v in ratios.items()),
        met=all(v > 1 for v in ratios.values())))

    # P2: autoreceptor attribution at the reference exponent.
    on = cell(1., True, 110., SCORED)['store_over_wt']
    off = cell(1., False, 110., SCORED)['store_over_wt']
    removed = 100 * (on - off) / (on - 1)
    verdicts.append(dict(
        prediction='P2_autoreceptor_carries_most',
        criterion='switching autoreceptors off removes >=50% of the excess over wild type',
        observed=f'on {on:.4f}, off {off:.4f}, excess removed {removed:.2f}%',
        met=bool(removed >= 50)))

    # P3: any configuration flipping the sign at the scored level.
    flips = [r for r in rows if r['dat_fraction'] == SCORED and r['store_over_wt'] < 1]
    verdicts.append(dict(
        prediction='P3_some_configuration_flips',
        criterion='at least one configuration gives a 1.5x store below wild type',
        observed='; '.join(f"n={r['exponent']}, auto={r['autoreceptors']}, "
                           f"ki_c={r['th_ki_c']}: {r['store_over_wt']:.4f}"
                           for r in flips[:8]) or 'none',
        met=bool(flips)))

    # P4: the knockout direction must survive in every flipping configuration.
    kept = []
    for r in flips:
        ko = cell(r['exponent'], r['autoreceptors'], r['th_ki_c'], 0.)
        kept.append((r, ko['store_over_wt']))
    verdicts.append(dict(
        prediction='P4_knockout_direction_survives',
        criterion='every flipping configuration keeps the zero-capacity store below 0.3x wild type',
        observed='; '.join(f"n={r['exponent']}/auto={r['autoreceptors']}/"
                           f"ki_c={r['th_ki_c']}: KO {k:.4f}" for r, k in kept[:8]) or 'no flips',
        met=bool(kept) and all(k < .3 for _, k in kept)))

    with (OUT / 'verdicts.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(verdicts[0]))
        w.writeheader()
        w.writerows(verdicts)

    print(f'Wild-type drift across the loss family: {drift:.3e} uM (preserved by construction)\n')
    print('Store at 1.5x capacity, relative to that configuration\'s own wild type')
    print(f"{'n':>4s} {'auto':>6s} " + ' '.join(f'ki_c={k:g}'.rjust(11) for k in KI_C))
    for n in EXPONENTS:
        for a in (True, False):
            vals = ' '.join(f"{cell(n, a, k, SCORED)['store_over_wt']:11.4f}" for k in KI_C)
            print(f'{n:4.1f} {str(a):>6s} {vals}')
    print()
    for v in verdicts:
        print(f"{v['prediction']}: {'MET' if v['met'] else 'NOT MET'}")
        print(f"   {v['observed']}")


if __name__ == '__main__':
    main()
