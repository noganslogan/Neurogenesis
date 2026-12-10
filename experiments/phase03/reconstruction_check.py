"""Phase 0.3 • Does the reconstruction reproduce Best's own stated model values?

Best 2009 p11 states four vesicular store values for the Figure 7 genotypes.
That is the only place in the paper where the store, rather than a digitized
curve, is given as a number. It is therefore the strongest available test of
whether this reconstruction is the same model, independent of any raster reading.

Output policy (finalization fix, 2026-12-10): the historical archived result
``results/phase-0.3/reconstruction_check.csv`` is NEVER overwritten by
default, per the repository AGENTS.md fresh-destination rule. By default this
script writes ``results/phase-0.3/reproduction-rerun.csv``. Use ``--output``
for an explicit fresh destination. Writing to the historical file requires
both ``--output results/phase-0.3/reconstruction_check.csv`` and ``--force``;
without ``--force`` the script refuses and exits with code 2.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

from experiments.phase02c1.engine import CDA, EDA, VDA, params
from neurogenesis.model import equilibrium

# Best 2009, p11: "vda, the pool available for release, has the following model
# values: vda = 98.9 uM (DAT-tg), vda = 81 uM (WT), vda = 59 uM (DAT+/-),
# vda = 11.4 uM (DAT-/-)."  Vmax raised 50%, lowered 50%, and set to zero.
BEST_STATED = {'DAT-tg': (1.5, 98.9), 'WT': (1.0, 81.0),
               'DAT+/-': (0.5, 59.0), 'DAT-/-': (0.0, 11.4)}

# Independent measurements, all relative to wild type. RETAINED FOR PROVENANCE
# ONLY: since the Phase 0.4 retraction of NG-011 (see main()), these tissue
# values are no longer scored against the model in this script.
OBSERVED = {
    'DAT-/-': dict(tissue_da=0.05, evoked_release=0.25, extracellular=5.0,
                   source='Jones 1998; Sotnikova 2005 via Lohr 2017'),
    'DAT-tg': dict(tissue_da=None, evoked_release=0.54, extracellular=0.60,
                   source='Salahpour 2008; Masoud 2015 (tissue DA reduced, '
                          'direction only); release under DAT blockade -46%'),
}


HISTORICAL_OUTPUT = Path('results/phase-0.3/reconstruction_check.csv')
DEFAULT_OUTPUT = Path('results/phase-0.3/reproduction-rerun.csv')


def resolve_output(output, force=False):
    """Return the output path, refusing to overwrite the historical archive
    unless ``force`` is explicitly given."""
    out = Path(output) if output is not None else DEFAULT_OUTPUT
    if out.resolve() == HISTORICAL_OUTPUT.resolve() and not force:
        print(
            'Refusing to overwrite the historical archived result '
            f'{HISTORICAL_OUTPUT}. Re-run with --force only if you '
            'intentionally want to replace it, or choose a fresh '
            f'--output path (default: {DEFAULT_OUTPUT}).',
            file=sys.stderr)
        raise SystemExit(2)
    return out


def main(output=None, force=False):
    out_path = resolve_output(output, force=force)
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

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f'Wrote {out_path}')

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

    # RETRACTION (Phase 0.4, docs/PHASE_0_4.md section 5; DISCOVERIES.md):
    # NG-011 was retracted on 7 December 2026. The earlier version of this
    # script printed a per-genotype AGREES / DISAGREES ON SIGN verdict scoring
    # whole-tissue dopamine against this single-terminal model's store. That
    # comparison is invalid: in the DAT-tg line the whole-tissue fall is
    # dominated by a 30-36% loss of midbrain dopamine neurons, and the source
    # itself infers per-cell accumulation, which is the model's direction.
    # NG-013 replaces NG-011: whole-tissue ratios cannot test this model
    # without terminal-density normalization. The model store ratios are
    # printed below for the record, with NO tissue-direction verdict.
    print('\nModel store ratios (no tissue-direction verdict; see retraction note)')
    for name in ('DAT-/-', 'DAT-tg'):
        r = next(x for x in rows if x['genotype'] == name)
        print(f'  {name:8s} model store {r["store_over_wt"]:.3f} of WT')
    print('  NG-011 RETRACTED in Phase 0.4 (docs/PHASE_0_4.md section 5); '
          'NG-013: whole-tissue dopamine ratios cannot test this '
          'single-terminal model without terminal-density normalization.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--output', default=None,
        help=f'Output CSV path (default: {DEFAULT_OUTPUT}; the historical '
             f'{HISTORICAL_OUTPUT} is never the default)')
    parser.add_argument(
        '--force', action='store_true',
        help='Allow --output to overwrite the historical archived CSV. '
             'Has no effect for other output paths.')
    args = parser.parse_args()
    main(output=args.output, force=args.force)
