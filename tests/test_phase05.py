"""Phase 0.5 Stage A verification gates. These support numerical claims only.

Each test implements one gate named in experiments/phase05/PROTOCOL.md, Numerical
acceptance. None of them says anything about biology, iron or any person.
"""
import csv
import math
import unittest
from pathlib import Path

import numpy as np

from experiments.phase02c1.engine import params as turnover_params
from experiments.phase05 import engine as E
from experiments.phase05 import score as S
from neurogenesis.model import BASE, EDA, VDA, derivative, equilibrium, fluxes

ARCHIVE = Path('results/phase-0.2C-2/pulses_control_capacity_0.6_b0.0.csv')


class ReferenceIdentity(unittest.TestCase):
    def test_unscaled_system_is_the_reference_equilibrium(self):
        p, y, residual = E.build(E.System(1., 1., 'chronic'))
        self.assertLess(float(np.max(np.abs(y - equilibrium()))), 1e-6)
        self.assertLess(residual, 1e-8)

    def test_every_chronic_system_equilibrates_and_does_not_activate_e1_at_rest(self):
        for s in E.CHRONIC:
            p, y, residual = E.build(s)
            self.assertLess(residual, 1e-8, s.sid)
            self.assertLessEqual(p.fire * y[VDA] / E.J_REF, 1 + 1e-12, s.sid)

    def test_e1_leaves_rest_unchanged_and_the_filter_at_zero(self):
        """a stays at floating-point zero and the state at equilibrium over 60 s of rest.

        The first version of this test asserted a == 0 exactly, as the frozen protocol
        was worded, and failed: for the reference system rho - 1 is 0 at equilibrium
        and solver drift of about 1e-10 uM in the store lifts it fractionally above 1,
        so a reaches 3.1e-15. Seven of eight chronic systems have rho < 1 and a == 0
        exactly. The gate is restated as a < 1e-12 (erratum in PROTOCOL.md).
        """
        for s in E.CHRONIC:
            p, y, _ = E.build(s)
            for arm in (E.E1(20, 10, 1), E.E1(5, 600, 10)):
                y1, a1, *_ = E.advance(y, 0., p, 60., arm)
                self.assertLess(a1, 1e-12, (s.sid, arm.tag))
                self.assertLess(float(np.max(np.abs(y1 - y))), 1e-9, (s.sid, arm.tag))

    def test_amax_one_equals_the_reference_arm(self):
        """A_max = 1 makes A identically 1, so E1 must not perturb a train."""
        p, y, _ = E.build(E.System(.5, 1., 'chronic'))
        ref, _ = E.train(y, 0., p, None, pulses=20)
        e1, _ = E.train(y, 0., p, E.E1(1, 60, 1), pulses=20)
        for k in ('gross', 'peak_excess', 'vda_offset'):
            self.assertLess(float(np.max(np.abs(ref[k] - e1[k]))), 1e-9, k)


class ArchiveReproduction(unittest.TestCase):
    def test_first_ten_pulses_reproduce_the_phase02c2_control(self):
        with ARCHIVE.open() as f:
            archived = np.array([float(r['gross']) for r in csv.DictReader(f)])[:10]
        out, _ = E.train(equilibrium(), 0., turnover_params(.6), None, pulses=10, method='Radau')
        self.assertLess(float(np.max(np.abs(out['gross'] - archived))), 1e-5)


class ExtensionAlgebra(unittest.TestCase):
    def test_target_is_zero_at_and_below_rest_and_half_at_rho50(self):
        self.assertEqual(E.activation_target(1., 10.), 0.)
        self.assertEqual(E.activation_target(.3, 1.), 0.)
        self.assertAlmostEqual(E.activation_target(11., 10.), .5, places=14)
        self.assertAlmostEqual(E.activation_target(2., 1.), .5, places=14)
        self.assertLess(E.activation_target(1e6, 1.), 1.)

    def test_effective_th_scale(self):
        arm = E.E1(5, 60, 1)
        self.assertEqual(E.effective(BASE, arm, 0.).th_v, BASE.th_v)
        self.assertAlmostEqual(E.effective(BASE, arm, 1.).th_v, 5 * BASE.th_v, places=10)
        self.assertEqual(E.effective(BASE, None, .7).th_v, BASE.th_v)

    def test_complete_block_has_zero_th_flux_and_th_never_appears_at_phi_zero(self):
        p, y, _ = E.build(E.System(0., 1., 'acute'))
        self.assertEqual(fluxes(y, p)['TH'], 0.)
        y1, a1, *_ = E.advance(y, 0., p._replace(fire=900.), .3, E.E1(20, 60, 1))
        self.assertTrue(np.all(np.isfinite(y1)))

    def test_half_time_recovers_an_exponential(self):
        tau = .37
        got = E.half_time(lambda t: math.exp(-t / tau) - .5, 5.)
        self.assertAlmostEqual(got, tau * math.log(2), places=9)
        self.assertTrue(math.isnan(E.half_time(lambda t: 1., 1.)))


class BalanceAndPositivity(unittest.TestCase):
    def test_e1_train_balances_and_stays_nonnegative(self):
        p, y, _ = E.build(E.System(.25, 1., 'chronic'))
        out, _ = E.train(y, 0., p, E.E1(20, 60, 1), pulses=60)
        self.assertLess(float(out['err'].max()), 1e-6)
        self.assertGreater(float(out['min_state'].min()), -1e-9)

    def test_sustained_balances(self):
        p, y, _ = E.build(E.System(.5, 1., 'chronic'))
        _, diag = E.sustained(y, 0., p, 30, E.E1(5, 60, 1), duration=600.)
        self.assertLess(diag['max_balance_error'], 1e-6)
        self.assertGreater(diag['min_state'], -1e-9)


class IndependentSolver(unittest.TestCase):
    def test_radau_agrees_with_lsoda_on_sustained_e1(self):
        p, y, _ = E.build(E.System(.5, 1., 'chronic'))
        a, _ = E.sustained(y, 0., p, 10, E.E1(5, 60, 1), duration=3600.)
        b, _ = E.sustained(y, 0., p, 10, E.E1(5, 60, 1), duration=3600., method='Radau')
        for ra, rb in zip(a, b):
            for k in ('eda', 'vda', 'cda'):
                self.assertLess(abs(ra[k] - rb[k]) / max(abs(ra[k]), 1e-12), 1e-6, (ra['t'], k))

    def test_radau_agrees_with_lsoda_on_the_first_fifty_pulses(self):
        p, y, _ = E.build(E.System(.5, 1., 'chronic'))
        a, _ = E.train(y, 0., p, E.E1(5, 60, 1), pulses=50)
        b, _ = E.train(y, 0., p, E.E1(5, 60, 1), pulses=50, method='Radau')
        for k in ('gross', 'peak_excess', 'vda_offset'):
            self.assertLess(float(np.max(np.abs(a[k] - b[k]) / np.abs(a[k]))), 1e-6, k)


class ScorerLogic(unittest.TestCase):
    """The scorer is checked on synthetic records whose answers are known by hand."""

    @staticmethod
    def s1(rest, on, w900, w1800, w3600):
        e = {5.: rest + on, 900.: rest + on * w900, 1800.: rest + on * w1800,
             3600.: rest + on * w3600, 'rest': rest}
        return e

    def test_reference_scores_one_and_a_known_waning_case_scores_exactly(self):
        ref = self.s1(.002, 4., .9, .8, .7)
        cap = self.s1(.002, 3.6, .9 * .5, .8 * .5, .7 * .4)   # onset 0.9, R_1800 0.5, R_3600 0.4
        data = {(E.REFERENCE_SID, 'REF', 'S1_k3'): ref,
                ('chronic_phi0.5_d1', 'REF', 'S1_k3'): cap}
        rows = {r['sid']: r for r in S.metrics(data)}
        self.assertAlmostEqual(rows[E.REFERENCE_SID]['O'], 1., places=12)
        self.assertAlmostEqual(rows[E.REFERENCE_SID]['R3600'], 1., places=12)
        got = rows['chronic_phi0.5_d1']
        self.assertAlmostEqual(got['O'], .9, places=12)
        self.assertAlmostEqual(got['R900'], .5, places=12)
        self.assertAlmostEqual(got['R1800'], .5, places=12)
        self.assertAlmostEqual(got['R3600'], .4, places=12)
        self.assertTrue(got['SIG_O0.8'] and not rows[E.REFERENCE_SID]['SIG_O0.8'])

    def test_onset_floor_blocks_the_signature(self):
        ref = self.s1(.002, 4., .9, .8, .7)
        low = self.s1(.002, 2., .9 * .5, .8 * .5, .7 * .4)     # onset ratio 0.5
        data = {(E.REFERENCE_SID, 'REF', 'S1_k3'): ref,
                ('chronic_phi0.5_d1', 'REF', 'S1_k3'): low}
        got = {r['sid']: r for r in S.metrics(data)}['chronic_phi0.5_d1']
        self.assertFalse(got['SIG_O0.8'])
        self.assertTrue(got['SIG_O0.7'] is False)

    def test_s2_uses_pulse_one_and_pulse_T(self):
        peak = np.ones(3600)
        peak[899], peak[1799], peak[3599] = .5, .25, .1
        e_on, ex = S.excesses(dict(peak=peak), 'S2')
        self.assertEqual(e_on, 1.)
        self.assertEqual(ex, {900: .5, 1800: .25, 3600: .1})


if __name__ == '__main__':
    unittest.main()
