"""Phase 0.7 engine identities on the unchanged reference model.

Verification only: these tests check algebra, conservation and agreement between two solvers. No benchmark
value computed from the model is asserted here.
"""
import math
import unittest

import numpy as np

from experiments.phase07 import constants as K
from experiments.phase07 import engine as G
from neurogenesis.model import BASE, CDA, EDA, VDA, derivative, fluxes

HOUR = 3600.


class RestingState(unittest.TestCase):
    def test_the_control_equals_the_committed_phase06_control(self):
        y, resid = G.rest({}, 1.0)
        self.assertLess(resid, 1e-8)
        self.assertAlmostEqual(float(y[VDA]) / K.PHASE06_CONTROL['V'], 1.0, places=9)
        self.assertAlmostEqual(float(y[EDA]) / K.PHASE06_CONTROL['E'], 1.0, places=9)

    def test_the_clearance_constant_is_the_printed_algebra(self):
        y, _ = G.rest({}, 1.0)
        obs = G.resting(y, G.params({}, 1.0))
        e = float(y[EDA])
        algebra = BASE.dat_v / (BASE.dat_k + e) + BASE.remove + BASE.cat_v / (BASE.cat_k + e)
        self.assertAlmostEqual(obs['KTOT'] / algebra, 1.0, places=12)
        self.assertGreater(obs['DAT'] / (obs['DAT'] + obs['REMOVAL'] + obs['CATAB']), 0.98)

    def test_resting_extracellular_dopamine_is_release_over_clearance(self):
        for lesion in ({}, {'dat': 0.5625}, {'dat': 0.7, 'auto': 2.0}):
            y, _ = G.rest(lesion, 1.0)
            obs = G.resting(y, G.params(lesion, 1.0))
            self.assertAlmostEqual(obs['RELEASE'] / (obs['KTOT'] * obs['E']), 1.0, places=9)

    def test_catab_ratio_equals_the_extracellular_ratio_because_E_is_far_below_cat_k(self):
        y0, _ = G.rest({}, 1.0)
        y1, _ = G.rest({'dat': 0.5625}, 1.0)
        o0, o1 = G.resting(y0, G.params({}, 1.0)), G.resting(y1, G.params({'dat': 0.5625}, 1.0))
        self.assertAlmostEqual((o1['CATAB'] / o0['CATAB']) / (o1['E'] / o0['E']), 1.0, delta=1e-3)

    def test_observable_definitions(self):
        lesion = {'dat': 0.7}
        y, _ = G.rest(lesion, 1.0)
        p = G.params(lesion, 1.0)
        obs = G.resting(y, p)
        self.assertAlmostEqual(obs['TISSUE'], float(y[CDA] + y[VDA]), places=12)
        self.assertAlmostEqual(obs['DOPAC'] * obs['TISSUE'], BASE.loss_c * float(y[CDA]), places=9)
        self.assertAlmostEqual(obs['HVA'] * obs['TISSUE'], obs['HVA_STATE'], places=12)

    def test_a_dat_lesion_lowers_the_clearance_constant_by_about_its_scale(self):
        y0, _ = G.rest({}, 1.0)
        y1, _ = G.rest({'dat': 0.5625}, 1.0)
        k0, k1 = G.resting(y0, G.params({}, 1.0))['KTOT'], G.resting(y1, G.params({'dat': 0.5625}, 1.0))['KTOT']
        self.assertAlmostEqual(k1 / k0, 0.565, delta=0.005)

    def test_the_store_compensation_solve_returns_the_target(self):
        y_ref, _ = G.rest({}, 1.0)
        x = G.solve_comp({'dat': 0.7}, 1.0, float(y_ref[VDA]))
        y, resid = G.rest({'dat': 0.7}, 1.0, x)
        self.assertLess(resid, 1e-8)
        self.assertLess(abs(float(y[VDA]) - float(y_ref[VDA])), 1e-8)
        self.assertGreater(x, 1.0)

    def test_an_unreachable_store_target_raises(self):
        with self.assertRaises(G.Unreachable):
            G.solve_comp({'dat': 0.7}, 1.0, 1e6)


class Pulses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.y, _ = G.rest({}, 1.0)
        cls.p = G.params({}, 1.0)
        cls.m = G.calibrate_drive(cls.y, cls.p, 0.1, 0.5)

    def test_the_calibrated_drive_gives_the_target_peak(self):
        out = G.pulse(self.y, self.p, self.m, 0.1, decay=False)
        self.assertAlmostEqual(out['peak'], 0.5, places=9)

    def test_evoked_release_is_first_order_in_the_store(self):
        out = G.pulse(self.y, self.p, self.m, 0.1)
        const = (self.m - 1.) * self.p.fire / HOUR * float(self.y[VDA]) * 0.1
        self.assertLess(abs(out['G'] / const - 1.), K.GATE_TOLERANCE['g6'])

    def test_total_dopamine_is_conserved_and_states_stay_positive(self):
        out = G.pulse(self.y, self.p, self.m, 0.1)
        self.assertLess(out['err'], K.BALANCE_TOL)
        self.assertGreater(out['minimum'], K.STATE_MIN_TOL)

    def test_the_peak_is_the_value_at_the_end_of_the_pulse(self):
        short = G.pulse(self.y, self.p, self.m, 0.1, t_end=0.1 + 1e-6, decay=True)
        self.assertAlmostEqual(short['peak'], 0.5, places=9)

    def test_a_lesion_changes_G_in_proportion_to_the_store(self):
        lesion = {'dat': 0.5625}
        y1, _ = G.rest(lesion, 1.0)
        p1 = G.params(lesion, 1.0)
        a = G.pulse(self.y, self.p, self.m, 0.1, decay=False)
        b = G.pulse(y1, p1, self.m, 0.1, decay=False)
        self.assertAlmostEqual((b['G'] / a['G']) / (float(y1[VDA]) / float(self.y[VDA])), 1.0, delta=2e-3)

    def test_radau_agrees_with_lsoda(self):
        a = G.pulse(self.y, self.p, self.m, 0.1, decay=False)
        b = G.pulse(self.y, self.p, self.m, 0.1, decay=False, method='Radau', rtol=2e-9, atol=1e-12)
        for q in ('G', 'peak'):
            self.assertLess(abs(a[q] - b[q]) / abs(a[q]), K.GATE_TOLERANCE['g7'])

    def test_the_decay_time_is_longer_when_clearance_is_slower(self):
        lesion = {'dat': 0.5625}
        y1, _ = G.rest(lesion, 1.0)
        a = G.pulse(self.y, self.p, self.m, 0.1)
        b = G.pulse(y1, G.params(lesion, 1.0), self.m, 0.1)
        self.assertGreater(b['tau'], a['tau'])


class WindowsAndBlock(unittest.TestCase):
    def test_the_potassium_window_reproduces_the_committed_control_pool_fraction(self):
        y, _ = G.rest({}, 1.0)
        out = G.kplus(y, G.params({}, 1.0), 320.)
        self.assertAlmostEqual(out['F1'], 0.363131, places=5)          # docs/PHASE_0_6.md section 4 (printed 0.3631)
        self.assertLess(out['err'], K.BALANCE_TOL)

    def test_the_pool_fraction_is_nearly_independent_of_a_dat_lesion(self):
        y0, _ = G.rest({}, 1.0)
        y1, _ = G.rest({'dat': 0.7}, 1.0)
        a = G.kplus(y0, G.params({}, 1.0), 320.)['F1']
        b = G.kplus(y1, G.params({'dat': 0.7}, 1.0), 320.)['F1']
        self.assertLess(abs(b / a - 1.), 0.02)

    def test_no_block_leaves_the_resting_state_unchanged(self):
        y, _ = G.rest({}, 1.0)
        out = G.block(y, G.params({}, 1.0), 0.0, 600.)
        self.assertAlmostEqual(out['FOLD'], 1.0, places=6)

    def test_a_block_raises_extracellular_dopamine_and_conserves_dopamine(self):
        y, _ = G.rest({}, 1.0)
        out = G.block(y, G.params({}, 1.0), 0.5, 600.)
        self.assertGreater(out['FOLD'], 1.5)
        self.assertLess(out['err'], K.BALANCE_TOL)


class Arms(unittest.TestCase):
    def test_arm_lesions_are_parameter_only_multipliers_of_printed_values(self):
        for aid, spec in K.ARMS.items():
            p = G.params(spec['lesion'], 1.0)
            for name in p._fields:
                if name not in ('dat_v', 'th_v', 'auto_ref'):
                    self.assertEqual(getattr(p, name), getattr(BASE, name), (aid, name))
        p = G.params(K.ARMS['datJ']['lesion'], 1.0)
        self.assertAlmostEqual(p.dat_v / BASE.dat_v, 9. / 16., places=12)
        self.assertEqual(p.dat_k, BASE.dat_k)

    def test_the_bath_variant_scales_only_the_removal(self):
        p = G.params({}, 10.0)
        self.assertEqual(p.remove, BASE.remove * 10.)
        self.assertEqual(p.dat_v, BASE.dat_v)


if __name__ == '__main__':
    unittest.main()
