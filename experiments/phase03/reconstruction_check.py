"""Phase 0.3 • Does the reconstruction reproduce Best's own stated model values?

Best 2009 p11 states four vesicular store values for the Figure 7 genotypes.
That is the only place in the paper where the store, rather than a digitized
curve, is given as a number. It is therefore the strongest available test of
whether this reconstruction is the same model, independent of any raster reading.
"""
import csv

import numpy as np

from experiments.phase02c1.engine import CDA, EDA, VDA, params
from neurogenesis.model import equilibrium

# Best 2009, p11: "vda, the pool available for release, has the following model
# values: vda = 98.9 uM (DAT-tg), vda = 81 uM (WT), vda = 59 uM (DAT+/-),
# vda = 11.4 uM (DAT-/-)."  Vmax raised 50%, lowered 50%, and set to zero.
BEST_STATED = {'DAT-tg': (1.5, 98.9), 'WT': (1.0, 81.0),
               'DAT+/-': (0.5, 59.0), 'DAT-/-': (0.0, 11.4)}

# Independent measurements, all relative to wild type. Direction is what matters:
# none of these needs a calibrated terminal density or electrode response.
OBSERVED = {
    'DAT-/-': dict(tissue_da=0.05, evoked_release=0.25, extracellular=5.0,
                   source='Jones 1998; Sotnikova 2005 via Lohr 2017'),
    'DAT-tg': dict(tissue_da=None, evoked_release=0.54, extracellular=0.60,
                   source='Salahpour 2008; Masoud 2015 (tissue DA reduced, '
                          'direction only); release under DAT blockade -46%'),
}


def main():
    rows = []
    wt = equilibrium(params(1.0))
    for name, (fraction, stated) in BEST_STATED.items():
        p = params(1.0)
        p = p._replace(dat_v=p.dat_v * fraction)
        y = equilibrium(p)
        rows.append(dict(
            genotype=name, dat_fraction=fraction,
            best_stated_vda=stated, reconstructed_vda=y[VDA],
            absolute_difference=y[VDA] - stated,
            relative_difference_percent=100 * (y[VDA] - stated) / stated,
            store_over_wt=y[VDA] / wt[VDA],
            cytosol_over_wt=y[CDA] / wt[CDA],
            extracellular_over_wt=y[EDA] / wt[EDA]))

    with open('results/phase-0.3/reconstruction_check.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print('Best 2009 p11 stated store values versus this reconstruction')
    print(f"{'genotype':10s} {'DAT':>5s} {'stated':>8s} {'rebuilt':>9s} "
          f"{'diff':>8s} {'rel %':>7s}")
    for r in rows:
        print(f"{r['genotype']:10s} {r['dat_fraction']:5.1f} "
              f"{r['best_stated_vda']:8.1f} {r['reconstructed_vda']:9.4f} "
              f"{r['absolute_difference']:+8.4f} "
              f"{r['relative_difference_percent']:+7.3f}")

    worst = max(abs(r['relative_difference_percent']) for r in rows)
    print(f'\nLargest relative deviation from a stated value: {worst:.3f}%')
    print('Stated values carry 3 significant figures, so agreement is limited '
          'by their printed precision, not by the reconstruction.')

    print('\nDirection of the store response, model versus independent measurement')
    for name in ('DAT-/-', 'DAT-tg'):
        r = next(x for x in rows if x['genotype'] == name)
        obs = OBSERVED[name]
        model_dir = 'higher' if r['store_over_wt'] > 1 else 'lower'
        if obs['tissue_da'] is not None:
            obs_dir = 'higher' if obs['tissue_da'] > 1 else 'lower'
            detail = f"{obs['tissue_da']:.2f} of WT"
        else:
            obs_dir, detail = 'lower', 'reduced, direction reported'
        verdict = 'AGREES' if model_dir == obs_dir else 'DISAGREES ON SIGN'
        print(f'  {name:8s} model store {r["store_over_wt"]:.3f} of WT '
              f'({model_dir}); tissue DA {detail} ({obs_dir}) -> {verdict}')
        print(f'           {obs["source"]}')


if __name__ == '__main__':
    main()
