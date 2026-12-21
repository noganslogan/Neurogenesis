"""Stage A3 audit gates. These support numerical claims about archived files only.

They pin the archive-derived numbers that experiments/phase05a3/PROTOCOL.md cites in
its disclosure section, so those numbers cannot drift silently. A passing test here says
the arithmetic on committed data is reproducible. It says nothing about biology, iron
or any person, and it is not validation of the model.
"""
import csv
import subprocess
import unittest

import numpy as np

from experiments.phase05a3 import audit_archive as A

NPZ_SHA = '50592368831d1102473e5ef303c237bdf18610c6540aba3007053ab350fc3a0f'
SYS_SHA = '19c0fc7d17bc200e1e443cf77b9af0161c7e32c3aa7afbecf9d51f6a3a784399'
TH50 = 'chronic_phi0.5_d1'
TH75 = 'chronic_phi0.75_d1'


def _atlas(path, ref='origin/phase-0.5b-1'):
    try:
        out = A.git_show(ref, path)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    return list(csv.DictReader(out.splitlines()))


class AuditInputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rec, cls.ix, cls.rest = A.load()
        cls.rec = rec
        cls.S = {sid: A.series(a, cls.ix) for sid, a in rec.items()}

    def test_input_files_are_the_archived_ones(self):
        self.assertEqual(A.sha(A.NPZ), NPZ_SHA)
        self.assertEqual(A.sha(A.SYS), SYS_SHA)

    def test_records_are_numerically_clean(self):
        for sid in [A.REF, A.DAT75] + A.TH_ONLY + A.COMBO:
            a = self.rec[sid]
            self.assertLess(float(a[:, self.ix['err']].max()), 1e-9, sid)
            self.assertGreater(float(a[:, self.ix['min_state']].min()), 0.0, sid)

    def test_late_floor_is_steady_so_disposal_equals_synthesis(self):
        """The supply/loss reading needs |external| << AADC over pulses 3301-3600."""
        for sid in (A.REF, A.DAT75, TH75, TH50):
            f = A.floor_decomposition(self.S, sid)
            self.assertLess(f['ext_over_aadc'], 5e-3, sid)
            self.assertAlmostEqual(f['disp'] / f['aadc'], 1.0, delta=5e-3, msg=sid)

    def test_shares_sum_to_one(self):
        for sid in [A.DAT75] + A.TH_ONLY + A.COMBO:
            f = A.floor_decomposition(self.S, sid)
            self.assertAlmostEqual(f['supply_share'] + f['loss_share'], 1.0, places=12, msg=sid)

    def test_cited_floor_numbers_for_the_dat_only_system(self):
        f = A.floor_decomposition(self.S, A.DAT75)
        self.assertAlmostEqual(f['g_ratio'], 0.6183, delta=5e-4)
        self.assertAlmostEqual(f['aadc_ratio'], 0.6735, delta=5e-4)
        self.assertAlmostEqual(f['eps_ratio_inv'], 0.9181, delta=5e-4)
        self.assertAlmostEqual(f['supply_share'], 0.822, delta=3e-3)
        self.assertAlmostEqual(f['loss_share'], 0.178, delta=3e-3)

    def test_cited_floor_numbers_for_the_th_only_systems(self):
        f50, f75 = A.floor_decomposition(self.S, TH50), A.floor_decomposition(self.S, TH75)
        self.assertAlmostEqual(f50['g_ratio'], 0.7114, delta=5e-4)
        self.assertAlmostEqual(f75['g_ratio'], 0.8756, delta=5e-4)
        # the unrecovered fraction FALLS for a TH cap, so its loss share is negative
        self.assertLess(f50['loss_share'], 0.0)
        self.assertLess(f75['loss_share'], 0.0)

    def test_cited_crossing_times(self):
        self.assertEqual(A.first_crossing(A.retention(self.S, A.DAT75), 0.9), 220)
        self.assertEqual(A.first_crossing(A.retention(self.S, A.DAT75), 0.8), 351)
        self.assertEqual(A.first_crossing(A.retention(self.S, TH50), 0.9), 1966)
        self.assertEqual(A.first_crossing(A.retention(self.S, TH50), 0.8), -1)
        self.assertEqual(A.first_crossing(A.retention(self.S, TH75), 0.9), -1)

    def test_first_crossing_logic_on_a_synthetic_series(self):
        R = np.ones(100)
        R[4] = 0.1            # before the start index, must be ignored
        R[59:] = 0.85
        self.assertEqual(A.first_crossing(R, 0.9), 60)
        self.assertEqual(A.first_crossing(R, 0.8), -1)

    def test_cited_secant_exponents(self):
        kd = A.secant_exponent(self.S, A.DAT75, 1000, 0.75)
        kt = A.secant_exponent(self.S, TH75, 1000, 0.75)
        self.assertAlmostEqual(kd, 1.587, delta=2e-3)
        self.assertAlmostEqual(kt, 0.186, delta=2e-3)
        self.assertAlmostEqual(A.secant_exponent(self.S, A.DAT75, 3600, 0.75), 1.671, delta=2e-3)
        self.assertAlmostEqual(A.secant_exponent(self.S, TH75, 3600, 0.75), 0.462, delta=2e-3)

    def test_stage_a_pulse_1000_matches_the_separately_coded_atlas(self):
        """Cross-code numerical agreement. Skipped where the atlas ref is not fetched."""
        rows = _atlas('results/phase-0.5B-1/interaction_analysis.csv')
        if rows is None:
            self.skipTest('origin/phase-0.5b-1 not available')
        wt = float(rows[0]['wt'])
        atlas = {float(r['dat']): float(r['dat_only']) / wt for r in rows}
        mine = self.S[A.DAT75]['gross'][999] / self.S[A.REF]['gross'][999]
        self.assertAlmostEqual(mine, atlas[0.75], delta=1e-4 * atlas[0.75])

    def test_resting_synthesis_follows_the_autoreceptor_factor_across_the_dat_grid(self):
        rows = _atlas('results/phase-0.5B-1/factorial_equilibria.csv')
        if rows is None:
            self.skipTest('origin/phase-0.5b-1 not available')
        wt = [r for r in rows if float(r['th']) == 1.0 and float(r['dat']) == 1.0][0]
        for d in (0.25, 0.5, 0.75, 1.25, 1.5):
            r = [x for x in rows if float(x['th']) == 1.0 and float(x['dat']) == d][0]
            th = float(r['TH']) / float(wt['TH'])
            au = float(r['autoreceptor']) / float(wt['autoreceptor'])
            self.assertLess(abs(th - au), 0.01, d)

    def test_stage_a_resting_th_flux_for_the_dat_lesion_matches_the_atlas(self):
        self.assertAlmostEqual(float(self.rest[A.DAT75]['th_flux']), 21.599202774959863, places=9)
        rows = _atlas('results/phase-0.5B-1/factorial_equilibria.csv')
        if rows is None:
            self.skipTest('origin/phase-0.5b-1 not available')
        r = [x for x in rows if float(x['th']) == 1.0 and float(x['dat']) == 0.75][0]
        self.assertAlmostEqual(float(r['TH']), float(self.rest[A.DAT75]['th_flux']), delta=1e-6)


if __name__ == '__main__':
    unittest.main()
