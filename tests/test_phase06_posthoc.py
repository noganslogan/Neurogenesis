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


if __name__ == '__main__':
    unittest.main()
