"""Tests of the Phase 0.6 structural audit (experiments/phase06/audit.py and arms.py).

Verification only: they check exact identities of the release equation, resting-state and
linearization properties of the reference model and the lesion bookkeeping. They say nothing
about biology.
"""
import csv
import unittest
from pathlib import Path

import numpy as np

from experiments.phase06 import arms, audit
from neurogenesis.model import BASE, VDA, derivative, equilibrium

ROOT = Path(__file__).resolve().parents[1]


class ReleaseEquation(unittest.TestCase):
    def test_closed_form_pool_fraction_when_refill_is_removed(self):
        # S1 of docs/PHASE_0_6_AUDIT.md: F = 1 - exp(-fire T) for every initial store.
        for v0 in (10., 81., 250.):
            for fire in (50., 200.):
                self.assertLess(abs(audit.frozen_store_decay_error(v0, fire, 5. / 3600.)), 1e-9)

    def test_store_dependence_inside_the_leading_order_bound(self):
        # S2: relative departure from the closed form is at most M_max T / (2 V0) here.
        for scale in (0.4, 0.7, 1.0, 1.3):
            for m in (10., 50., 200.):
                f, closed, dev, bound = audit.window_fraction(scale, m)
                self.assertLessEqual(dev, bound, (scale, m))
                self.assertGreater(f, 0.)

    def test_facilitation_by_the_store_alone_is_far_below_the_observed_control_ratio(self):
        # F4/F1 = 1.55 in the control cells. The largest ratio of pool fractions between any two
        # store levels of the audit table is below 1.1.
        for m in (10., 50., 200.):
            values = [audit.window_fraction(s, m)[0] for s in (0.4, 0.7, 1.0, 1.3)]
            self.assertLess(max(values) / min(values), 1.1)

    def test_release_flux_is_first_order_in_the_store(self):
        from neurogenesis.model import fluxes
        y = np.array(audit.REFERENCE)
        j1 = fluxes(y)['release']
        y2 = y.copy()
        y2[VDA] *= 3.
        j2 = fluxes(y2)['release']
        self.assertAlmostEqual(j2 / j1, 3.)


class RestingStates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {label: audit.resting(label, lesion) for label, lesion in arms.single_component_grid()}

    def test_equilibrium_residual_meets_the_charter_threshold(self):
        for label, r in self.rows.items():
            self.assertLess(r['residual'], 1e-8, label)

    def test_control_is_the_reference(self):
        self.assertAlmostEqual(self.rows['control']['store_ratio'], 1.)
        self.assertAlmostEqual(self.rows['control']['vda'], 80.966, places=2)

    def test_monotone_directions_of_the_store(self):
        def seq(comp, grid):
            return [self.rows[f'{comp}x{v:g}']['store_ratio'] for v in sorted(grid)]
        for comp, grid in (('dat', arms.D_GRID + arms.D_SENSITIVITY), ('th', arms.TH_GRID),
                           ('auto', arms.AUTO_GRID), ('vmat', arms.VMAT_GRID)):
            s = seq(comp, grid)
            if comp == 'auto':
                self.assertTrue(all(b >= a for a, b in zip(s, s[1:])), comp)
            else:
                self.assertTrue(all(b > a for a, b in zip(s, s[1:])), comp)
        for comp, grid in (('km', arms.KM_GRID), ('leak', arms.LEAK_GRID)):
            s = seq(comp, grid)
            self.assertTrue(all(b < a for a, b in zip(s, s[1:])), comp)

    def test_transporter_insufficiency_reaches_neither_baseline_target(self):
        for d in arms.D_GRID:
            store = self.rows[f'datx{d:g}']['store_ratio']
            self.assertLess(store, 1.)                  # never the +25 percent per-vesicle target
            self.assertGreater(store, 0.562)            # nor the aggregate-pool target

    def test_th_realised_flux_is_not_proportional_to_capacity(self):
        ref = self.rows['control']['th_flux']
        self.assertGreater(self.rows['thx0.5']['th_flux'] / ref, 0.7)       # 0.72, not 0.5
        self.assertLess(self.rows['thx2']['th_flux'] / ref, 1.6)            # 1.49, not 2


class Linearization(unittest.TestCase):
    def test_modes_and_store_loading(self):
        _, taus, nzero = audit.timescales(audit.REFERENCE, BASE)
        self.assertEqual(nzero, 1)                      # bh2 + bh4 is conserved
        self.assertEqual(len(taus), 8)
        self.assertTrue(4.9 < taus[0] < 5.2)
        modes = audit.vesicle_loading(audit.REFERENCE, BASE)
        self.assertLess(modes[0][1], 0.05)              # 5 h mode hardly moves the store
        self.assertLess(modes[1][1], 0.05)              # 1.2 h mode likewise
        store_modes = [tau for tau, load in modes if load > 0.5]
        self.assertAlmostEqual(max(store_modes), 0.86, places=1)

    def test_a_24_hour_gap_leaves_under_one_percent_of_the_slowest_mode(self):
        _, taus, _ = audit.timescales(audit.REFERENCE, BASE)
        self.assertLess(np.exp(-24. / taus[0]), 0.01)


class Arms(unittest.TestCase):
    def test_lesion_multiplies_the_printed_parameter(self):
        p = arms.lesion_params({'dat': 0.5, 'th': 2., 'auto': 4., 'leak': 3.})
        self.assertEqual(p.dat_v, 0.5 * BASE.dat_v)
        self.assertEqual(p.th_v, 2. * BASE.th_v)
        self.assertEqual(p.auto_ref, 4. * BASE.auto_ref)
        self.assertEqual(p.leak, 3. * BASE.leak)
        self.assertEqual(p.mat_v, BASE.mat_v)

    def test_empty_lesion_is_the_printed_reference_exactly(self):
        self.assertEqual(arms.lesion_params(), BASE)
        self.assertEqual(arms.lesion_params({}), BASE)

    def test_unknown_component_is_refused(self):
        with self.assertRaises(KeyError):
            arms.lesion_params({'nope': 1.})

    def test_partial_restoration_is_linear_on_the_multiplier(self):
        les = {'dat': 0.5, 'th': 2.}
        self.assertEqual(arms.restored(les, ['dat'], 0.), les)
        self.assertEqual(arms.restored(les, ['dat'], 1.), {'dat': 1., 'th': 2.})
        self.assertAlmostEqual(arms.restored(les, ['th'], 0.25)['th'], 1.75)

    def test_reference_equilibrium_is_unchanged_by_a_trivial_lesion(self):
        y = equilibrium(arms.lesion_params({'dat': 1.}))
        self.assertLess(float(np.max(np.abs(y - audit.REFERENCE))), 1e-6)
        self.assertLess(float(np.max(np.abs(derivative(0., y, BASE)))), 1e-8)


class ObservableMap(unittest.TestCase):
    def test_table_is_complete(self):
        with (ROOT / 'evidence/phase06/observable_map.tsv').open(encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f, delimiter='\t'))
        ids = [r['id'] for r in rows]
        self.assertEqual(ids, [f'O{k:02d}' for k in range(1, 13)])
        for r in rows:
            self.assertTrue(r['class'] and r['use_in_protocol'], r['id'])
            self.assertTrue(r['class'][0] in 'DAUn', r['id'])


if __name__ == '__main__':
    unittest.main()
