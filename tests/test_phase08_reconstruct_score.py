"""Scorer tests (verification only): the pure scoring primitives of experiments/phase08/reconstruct.py on SYNTHETIC inputs.
No result of the reconstruction of the published model is asserted here."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from experiments.phase08 import reconstruct as R
from neurogenesis_ne import goldstein2019 as G


class HalfUnitRules(unittest.TestCase):
    def test_frozen_rule_is_an_absolute_half_unit_of_the_last_printed_digit(self):
        self.assertTrue(R.within_half_unit(0.000204, '0.00020'))
        self.assertFalse(R.within_half_unit(0.000206, '0.00020'))
        self.assertTrue(R.within_half_unit(56.4, '56'))
        self.assertFalse(R.within_half_unit(56.6, '56'))
        self.assertTrue(R.within_half_unit(1150.4, '1150'))

    def test_rounding_aware_rule_widens_the_printed_value_by_its_own_half_unit(self):
        self.assertTrue(R.overlaps(0.0201, 0.0300, '0.020'))           # printed 0.020 +/- 0.0005 touches [0.0201, ...]
        self.assertFalse(R.overlaps(0.0206, 0.0300, '0.020'))
        self.assertFalse(R.overlaps(10.0, 11.0, '12'))                  # 12 +/- 0.5 starts at 11.5, above the interval
        self.assertTrue(R.overlaps(10.0, 11.6, '12'))                   # and touches it when the interval reaches 11.6

    def test_interval_arithmetic(self):
        self.assertEqual(R.div_interval((2.0, 4.0), (1.0, 2.0)), (1.0, 4.0))
        self.assertEqual(R.mul_interval((2.0, 4.0), (1.0, 2.0)), (2.0, 8.0))


class Decision(unittest.TestCase):
    def test_categories_of_section_d3(self):
        self.assertEqual(R.decision([True] * 10, True), 'Reproduced')
        self.assertEqual(R.decision([True] * 10, False), 'Partly reproduced')         # every target met but a gate failed
        self.assertEqual(R.decision([True] * 8 + [False] * 2, True), 'Partly reproduced')
        self.assertEqual(R.decision([True] * 7 + [False] * 3, True), 'Not reproduced')
        self.assertEqual(R.decision([], True), 'Not reproduced')


class P2Targets(unittest.TestCase):
    def test_nineteen_targets_with_the_ids_of_the_erratum(self):
        ids = [t[0] for t in R.P2_TARGETS]
        self.assertEqual(len(ids), 19)
        self.assertEqual({i: ids.count(i) for i in set(ids)}, {'E04': 1, 'E05': 1, 'E06': 1, 'E07a': 1, 'E07b': 1, 'E11': 1, 'E12': 8, 'E13': 4, 'E14': 1})

    def test_values_and_intervals_on_synthetic_constants(self):
        consts = {'control': ['1.0'] * 17, 'lewy': ['0.5'] * 17}
        vals = {(t, l): (v, iv) for t, l, p, v, iv in R.p2_values(consts)}
        self.assertAlmostEqual(vals[('E04', 'kTH / kLAAAD, controls, percent')][0], 100.0)
        self.assertAlmostEqual(vals[('E14', 'product of the Lewy body percentages of control of kTH, kLAAAD and kVMAT_DA, percent')][0], 12.5)
        for (t, l), (v, iv) in vals.items():
            self.assertLessEqual(iv[0], v + 1e-9)
            self.assertGreaterEqual(iv[1], v - 1e-9)


class Propagation(unittest.TestCase):
    def test_interval_brackets_the_nominal_steady_state_and_is_tight_for_many_printed_digits(self):
        strs = ['30.00000'] + [f'{v:.5f}' for v in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6)]
        k = np.array([float(s) for s in strs]); x = G.steady_state(k)
        a_lo, a_hi, r_lo, r_hi = R.propagate(strs, np.random.default_rng(1), n_random=200)
        self.assertTrue(np.all(a_lo <= x * (1 + 1e-12)) and np.all(a_hi >= x * (1 - 1e-12)))
        self.assertLess(np.max((a_hi - a_lo) / x), 1e-3)

    def test_coarse_printing_gives_wide_intervals(self):
        strs = ['30'] + ['0.5'] * 16
        k = np.array([float(s) for s in strs]); x = G.steady_state(k)
        a_lo, a_hi, _, _ = R.propagate(strs, np.random.default_rng(1), n_random=200)
        self.assertGreater(np.max((a_hi - a_lo) / x), 0.1)


class Runner(unittest.TestCase):
    def test_refuses_a_directory_that_already_holds_a_run(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'x.txt').write_text('x')
            self.assertEqual(R.main(['--out', d]), 2)


class PostHoc(unittest.TestCase):
    def test_the_variant_builder_changes_only_the_lewy_body_kmao_da(self):
        from experiments.phase08 import posthoc as P
        base = {g: G.constants(g) for g in R.GROUPS}
        v = P.with_lewy_mao_da(base, '0.08')
        self.assertEqual(v['control'], base['control'])
        j = G.NAMES.index('MAO_DA')
        self.assertEqual(v['lewy'][j], '0.08')
        self.assertEqual([x for i, x in enumerate(v['lewy']) if i != j], [x for i, x in enumerate(base['lewy']) if i != j])
        self.assertEqual(P.with_lewy_mao_da(base, None)['lewy'], base['lewy'])


if __name__ == '__main__':
    unittest.main()
