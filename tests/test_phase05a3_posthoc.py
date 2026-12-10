"""Tests of the Stage A3 post-hoc helpers (experiments/phase05a3/posthoc_*.py).

These are verification tests of the helpers' algebra and index conventions. They support a
numerical claim only; they say nothing about biology and do not touch the frozen scorer.
"""
import unittest

import numpy as np
from scipy.integrate import solve_ivp

from experiments.phase05a3 import engine as E
from experiments.phase05a3 import posthoc_plot as PL
from experiments.phase05a3 import posthoc_runs as PR
from experiments.phase05a3 import posthoc_tables as PT
from neurogenesis.model import BASE, VDA, derivative, fluxes


class FakeArrays:
    """Minimal stand-in for posthoc_tables.Arrays: per-pulse columns by job id."""

    def __init__(self, series):
        self.series = series

    def col(self, jid, name):
        return np.asarray(self.series[(jid, name)], float)


class RetentionAndWindow(unittest.TestCase):
    def test_retention_is_normalised_by_each_first_pulse(self):
        n = np.arange(1, 400)
        ref = 5. * np.exp(-n / 80.)
        a = FakeArrays({('s', 'gross'): 3. * ref, ('r', 'gross'): ref})
        r = PT.retention(a, 's', 'r')
        self.assertTrue(np.allclose(r, 1.))               # a pure rescaling has no retention effect

    def test_retention_of_a_slower_decay(self):
        n = np.arange(1, 400)
        a = FakeArrays({('s', 'gross'): np.exp(-n / 160.), ('r', 'gross'): np.exp(-n / 80.)})
        r = PT.retention(a, 's', 'r')
        self.assertAlmostEqual(r[0], 1.)
        self.assertAlmostEqual(r[99], np.exp(-99 / 160.) / np.exp(-99 / 80.))

    def test_extremum_is_one_based_and_windowed(self):
        r = np.ones(400)
        r[69] = 0.8                                       # pulse n = 70
        r[4] = 0.1                                        # pulse n = 5, outside the window 11..300
        r[349] = 0.05                                     # pulse n = 350, outside the window
        self.assertEqual(PT.extremum(r, 'min', (11, 300)), (0.8, 70))
        r[10] = 0.7                                       # pulse n = 11, the first pulse of the window
        self.assertEqual(PT.extremum(r, 'min', (11, 300)), (0.7, 11))
        r[299] = 0.6                                      # pulse n = 300, the last pulse of the window
        self.assertEqual(PT.extremum(r, 'min', (11, 300)), (0.6, 300))


class CycleAccounting(unittest.TestCase):
    def test_net_inflow_matches_integrated_vesicular_flux(self):
        """MAT_in(n) = vda_offset(n+1) - vda_offset(n) + gross(n+1) equals the integral of
        MAT = mat_v cda/(mat_k + cda) - leak vda from the offset of pulse n to the offset of
        pulse n + 1 minus the baseline release between pulses (gross counts pulses only),
        integrated here by an independent loop with extra MAT and release integrals."""
        p, _, y, _ = E.build(E.Spec('x'))
        pulse = p._replace(fire=E.DRIVE)

        def rhs(t, z, q):                                  # rates per hour, time in seconds
            dz = list(derivative(t, z[:9], q))
            return [x / 3600. for x in dz + [q.fire * z[VDA], fluxes(z[:9], q)['MAT']]]

        vda, gross, parts = [], [], []
        z = np.r_[y, 0., 0.]
        for _ in range(4):
            on = solve_ivp(rhs, (0, E.WIDTH), np.r_[z[:9], 0., 0.], args=(pulse,), method='BDF',
                           rtol=1e-11, atol=1e-13)
            gross.append(on.y[9, -1])
            vda.append(on.y[VDA, -1])
            off = solve_ivp(rhs, (0, 1. - E.WIDTH), np.r_[on.y[:9, -1], 0., 0.], args=(p,), method='BDF',
                            rtol=1e-11, atol=1e-13)
            # (MAT during pulse n, MAT during the rest after pulse n, baseline release during that rest)
            parts.append((on.y[10, -1], off.y[10, -1], off.y[9, -1]))
            z = np.r_[off.y[:9, -1], 0., 0.]
        a = FakeArrays({('s', 'vda_offset'): vda, ('s', 'gross'): gross})
        inflow = PT.net_inflow(a, 's')
        for n in range(3):
            # offset of pulse n to offset of pulse n + 1: the rest after n, then the pulse n + 1
            exact = parts[n][1] + parts[n + 1][0] - parts[n][2]
            self.assertAlmostEqual(inflow[n], exact, places=7)


class BlockAlgebra(unittest.TestCase):
    def test_dat_flux_factors_of_the_two_block_forms(self):
        km, b = BASE.dat_k, .5
        for eda in (1e-3, 0.05, 0.2, 5., 500.):
            base = eda / (km + eda)
            cap = (1 - b) * eda / (km + eda)
            comp = eda / (km / (1 - b) + eda)
            self.assertAlmostEqual(cap / base, 1 - b, places=12)
            self.assertAlmostEqual(comp / base, (km + eda) / (km / (1 - b) + eda), places=12)
        self.assertLess(abs(1. - (km + 50.) / (km / (1 - b) + 50.)), 0.004)    # E >> Km: no effect
        self.assertAlmostEqual((km + 1e-6) / (km / (1 - b) + 1e-6), 1 - b, places=4)  # E << Km: like capacity

    def test_engine_block_forms_apply_the_same_factors(self):
        p = E.BASE
        cap = E.blocked_params(p, 'capacity', .5)
        comp = E.blocked_params(p, 'competitive', .5)
        self.assertAlmostEqual(cap.dat_v, .5 * p.dat_v)
        self.assertAlmostEqual(cap.dat_k, p.dat_k)
        self.assertAlmostEqual(comp.dat_v, p.dat_v)
        self.assertAlmostEqual(comp.dat_k, 2 * p.dat_k)


class NewIntegrationHelpers(unittest.TestCase):
    def test_independent_loop_matches_the_engine(self):
        p, q, y, _ = E.build(E.Spec('x'))
        cols, _, _, _ = E.run_train(y, q, pulses=10)
        g = PR.independent_gross(p, y, 10)
        self.assertLess(float(np.max(np.abs(g / cols['gross'] - 1.))), 1e-6)

    def test_matched_th_gain_has_a_root_above_one(self):
        g1_wt = E.first_release(E.Spec('wt'))
        phi = E.match_phi(1.1, g1_wt, lo=1., hi=4.)
        self.assertGreater(phi, 1.)
        self.assertLess(abs(E.first_release(E.Spec('x', phi=phi)) / g1_wt - 1.1), 5e-4)

    def test_match_phi_reports_a_missing_root(self):
        g1_wt = E.first_release(E.Spec('wt'))
        with self.assertRaises(ValueError):
            E.match_phi(0.5, g1_wt, lo=1., hi=4.)          # TH gain cannot lower the first release

    def test_retention_from_gross_uses_the_common_length(self):
        g, ref = np.linspace(5, 1, 30), np.linspace(5, 2, 20)
        r = PR.retention_from_gross(g, ref)
        self.assertEqual(len(r), 20)
        self.assertAlmostEqual(r[0], 1.)

    def test_posthoc_outputs_are_outside_the_scored_run(self):
        self.assertNotEqual(PT.OUT, PT.RUN)
        self.assertEqual(PT.OUT.as_posix(), 'results/phase-0.5A3/posthoc')


class FigureHelpers(unittest.TestCase):
    """posthoc_plot.py only draws; these pin its two helpers so the figure cannot drift from the records."""

    def test_n0_9_is_the_first_crossing_from_pulse_11(self):
        r = np.ones(100)
        r[4] = 0.5                                        # n = 5 is before the window and is ignored
        self.assertIsNone(PL.n0_9(r))
        r[20:] = 0.85                                     # first n >= 11 below 0.9 is the 1-based pulse 21
        self.assertEqual(PL.n0_9(r), 21)
        self.assertIsNone(PL.n0_9(np.full(100, 0.9)))     # strict inequality: exactly 0.9 does not cross

    def test_th_gain_guard_accepts_the_recorded_pa1_value_only(self):
        r = np.ones(400)
        r[78] = 0.8313                                    # PA1 recorded: min R = 0.8313 at n = 79
        self.assertEqual(PL.check_against_pa1(r), (0.8313, 79))
        r[78], r[80] = 1.0, 0.8313                        # same depth at another pulse
        with self.assertRaises(AssertionError):
            PL.check_against_pa1(r)
        r[80] = 0.84                                      # different depth
        r[78] = 0.84
        with self.assertRaises(AssertionError):
            PL.check_against_pa1(r)


if __name__ == '__main__':
    unittest.main()
