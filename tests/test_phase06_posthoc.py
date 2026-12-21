"""Phase 0.6 post hoc helper tests: identities between two computations of the same quantity.

The post hoc module re-implements the schedule loop for other base parameters and other intervals, so these
tests check that, with the printed base and the printed interval, it reproduces the frozen engine's cell.
Verification only; no benchmark value computed from the model is asserted.
"""
import unittest

import numpy as np

from experiments.phase06 import catalog as C
from experiments.phase06 import cells as X
from experiments.phase06 import posthoc as P
from experiments.phase06 import protocol_constants as K
from experiments.phase06.arms import lesion_params
from neurogenesis.model import BASE


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a - b) / np.abs(b)))


class PostHocHelpers(unittest.TestCase):
    def test_apply_lesion_equals_the_frozen_lesion_params(self):
        for lesion in ({'dat': .5}, {'th': 2., 'bath': 10.}, {'vmat': .75, 'km': 2., 'leak': .5, 'auto': 4.}):
            self.assertEqual(P.apply_lesion(BASE, lesion), lesion_params(lesion))

    def test_variant_cell_with_the_printed_base_reproduces_the_frozen_cell(self):
        arm = next(a for a in C.build_arms(1.) if a.aid == 'datx0.5')
        pats = X.main_patterns()
        mine = P.variant_cell(arm, BASE, 1., K.PERIOD_PRIMARY, (40., 160.), pats)
        ref = X.run_cell(arm, 1., K.PERIOD_PRIMARY, m_grid=(40., 160.))
        for m in ('40', '160'):
            for cond in ('C', 'I', 'R0.5'):
                for k in ('V_pre', 'G', 'F'):
                    self.assertLess(rel(mine['obs'][m][cond][k], ref['obs'][m][cond][k]), 1e-12, (m, cond, k))

    def test_extension_variant_cell_reproduces_the_frozen_cell(self):
        arm = next(a for a in C.build_arms(1.) if a.aid == 'xd_s1800_p3600')
        pats = {k: v for k, v in X.main_patterns().items() if k in ('C', 'I')}
        mine = P.variant_cell(arm, BASE, 1., K.PERIOD_PRIMARY, (160.,), pats)
        ref = X.run_cell(arm, 1., K.PERIOD_PRIMARY, m_grid=(160.,), patterns=pats)
        for cond in ('C', 'I'):
            for k in ('V_pre', 'G', 'F', 'Ebar'):
                if ref['obs']['160'][cond] is None:
                    self.assertIsNone(mine['obs']['160'][cond])
                    continue
                self.assertLess(rel(mine['obs']['160'][cond][k], ref['obs']['160'][cond][k]), 1e-12)

    def test_interval_table_at_the_printed_interval_equals_the_primary_run(self):
        arm = next(a for a in C.build_arms(1.) if a.aid == 'datx0.5')
        rows = P.isi_table(['datx0.5'], {'datx0.5': 80.}, {'datx0.5': 'R0.5'}, periods=(120.,))
        ref = X.run_cell(arm, 1., K.PERIOD_PRIMARY, m_grid=(80.,))['obs']['80']
        got = {r['cond']: r for r in rows}
        self.assertAlmostEqual(got['C']['V41'], ref['C']['V_pre'][3] / ref['C']['V_pre'][0], places=12)
        self.assertAlmostEqual(got['I']['F41'], ref['I']['F'][3] / ref['I']['F'][0], places=12)

    def test_interval_table_keeps_the_calibration_of_the_primary_interval(self):
        # a longer interval gives the pore state more time to relax toward its onset value
        rows = P.isi_table(['xb_s1800'], {'xb_s1800': 160.}, {'xb_s1800': 'R0.5'}, periods=(120., 960.))
        by = {(r['period'], r['cond']): r for r in rows if r['status'] == 'ok'}
        if (120., 'C') in by and (960., 'C') in by:
            self.assertNotEqual(by[(120., 'C')]['F41'], by[(960., 'C')]['F41'])


def summary(v0=80., v_pre=(80., 72., 66., 60.), g=(30., 27., 24., 22.), f=(.36, .36, .36, .36), ebar=None):
    return dict(V0=v0, V_pre=list(v_pre), G=list(g), F=list(f), Ebar=None if ebar is None else list(ebar))


class DriveAndWatch(unittest.TestCase):
    def test_fine_drive_grid_contains_the_frozen_grid(self):
        for m in K.M_GRID:
            self.assertIn(float(m), P.M_FINE)

    def test_drive_job_at_a_frozen_grid_point_equals_the_primary_run(self):
        arm = next(a for a in C.build_arms(1.) if a.aid == 'datx0.5')
        rows = P.drive_job(('datx0.5', 1., K.PERIOD_PRIMARY, (160.,)))
        ref = X.run_cell(arm, 1., K.PERIOD_PRIMARY, m_grid=(160.,))['obs']['160']
        self.assertAlmostEqual(rows[0]['V41_C'], ref['C']['V_pre'][3] / ref['C']['V_pre'][0], places=12)
        self.assertAlmostEqual(rows[0]['V41_I'], ref['I']['V_pre'][3] / ref['I']['V_pre'][0], places=12)

    def test_drive_summary_interpolates_the_control_target_on_the_log_drive_axis(self):
        rows = [dict(arm='a', m=100., status='ok', V41_C=.9, V41_I=.8, K6=True, K7=True, K6_and_K7=True),
                dict(arm='a', m=200., status='ok', V41_C=.7, V41_I=.6, K6=True, K7=False, K6_and_K7=False)]
        out = P.drive_summary(rows)[0]
        t = (.805 - .9) / (.7 - .9)
        self.assertAlmostEqual(out['m_at_control_target'], 100. * 2. ** t, places=9)
        self.assertAlmostEqual(out['V41_I_there'], .8 + t * (.6 - .8), places=12)
        self.assertEqual((out['n_K6_and_K7'], out['m_min_K6_and_K7'], out['m_max_K6_and_K7']), (1, 100., 100.))
        self.assertFalse(out['K7_there'])                        # 0.705 lies below the band's lower end 0.77


    def test_watch_row_flags_store_up_release_down_and_the_signatures(self):
        C = summary(v_pre=(80., 72., 66., 60.), g=(30., 27., 24., 22.))
        # an arm with a larger store whose fourth evoked release falls below the control's
        I = summary(v0=100., v_pre=(100., 90., 85., 80.), g=(40., 12., 5., 2.), f=(.61, .55, .49, .44),
                    ebar=(.8, .18, .06, .04))
        row = P.watch_row('x', 'C4', 640., C, I)
        self.assertTrue(row['store_up_release_down'])
        self.assertTrue(row['per_event_fraction_changes'])
        self.assertFalse(row['faster_fractional_store_loss'])
        self.assertAlmostEqual(row['V0_ratio'], 1.25)
        self.assertAlmostEqual(row['G4_ratio'], 2. / 22.)
        # a store-lowering lesion with a faster fractional loss and a structural, constant fraction
        J = summary(v0=60., v_pre=(60., 48., 40., 34.), g=(22., 17., 14., 12.))
        row = P.watch_row('y', 'C1', 320., C, J)
        self.assertTrue(row['faster_fractional_store_loss'])
        self.assertFalse(row['store_up_release_down'])
        self.assertFalse(row['per_event_fraction_changes'])

    def test_conceal_row_compares_resting_first_and_fourth_window(self):
        N = summary(v0=100., v_pre=(100., 90., 82., 74.), g=(36., 32., 29., 26.))
        W = summary(v0=100., v_pre=(100., 83., 70., 60.), g=(36., 30., 25., 22.))
        row = P.conceal_row('w', 'n', W, N)
        self.assertEqual(row['V0_ratio'], 1.)
        self.assertEqual(row['G1_ratio'], 1.)
        self.assertAlmostEqual(row['V_pre4_ratio'], 60. / 74.)
        self.assertAlmostEqual(row['G4_ratio'], 22. / 26.)
        self.assertLess(row['G41_with'], row['G41_without'])


if __name__ == '__main__':
    unittest.main()
