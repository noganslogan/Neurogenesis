"""Verification tests of the norepinephrine network engine on SYNTHETIC constants, plus pre-run checks of the transcription of the
printed tables. No reproduction result of the published model is asserted here: the frozen run (experiments/phase08/reconstruct.py)
computes and scores those. A passing test supports numerical and transcription claims only."""
import unittest

import numpy as np

from neurogenesis_ne import goldstein2019 as G


def synthetic_k(seed=7):
    rng = np.random.default_rng(seed)
    return np.concatenate([[30.0], 10.0 ** rng.uniform(-3, 1.2, 16)])


class Structure(unittest.TestCase):
    def test_dimensions_and_rank_match_appendix_1(self):
        self.assertEqual(G.S.shape, (9, 17))                         # m = 9, n = 17
        self.assertEqual(np.linalg.matrix_rank(G.S), 9)

    def test_every_column_has_the_expected_boundary_signature(self):
        sums = dict(zip(G.NAMES, G.S.sum(axis=0)))
        self.assertEqual(sums['TYR_Uptake'], 1.0)
        for n in G.BOUNDARY[1:]:
            self.assertEqual(sums[n], -1.0, n)
        for n in set(G.NAMES) - set(G.BOUNDARY):
            self.assertEqual(sums[n], 0.0, n)

    def test_the_nine_differential_equations_of_appendix_2(self):
        # the right-hand sides written out from Appendix 2 (1) to (9), with the code's names
        k = dict(zip(G.NAMES, synthetic_k()))
        x = dict(zip(G.SPECIES, np.linspace(1.0, 9.0, 9)))
        d = {
            'TYRc': k['TYR_Uptake'] - (k['TH'] + k['TYR_Loss']) * x['TYRc'],
            'DOPAc': k['TH'] * x['TYRc'] - (k['DOPA_Loss'] + k['LAAAD']) * x['DOPAc'],
            'DAv': k['VMAT_DA'] * x['DAc'] - (k['Leak_DA'] + k['DBH']) * x['DAv'],
            'DAc': k['LAAAD'] * x['DOPAc'] + k['Leak_DA'] * x['DAv'] - (k['MAO_DA'] + k['VMAT_DA']) * x['DAc'],
            'DOPACc': k['MAO_DA'] * x['DAc'] - k['DOPAC_Loss'] * x['DOPACc'],
            'NEv': k['DBH'] * x['DAv'] + k['VMAT_NE'] * x['NEc'] - (k['Leak_NE'] + k['NE_Release']) * x['NEv'],
            'NEc': k['Leak_NE'] * x['NEv'] + k['U1'] * x['NEe'] - (k['VMAT_NE'] + k['MAO_NE']) * x['NEc'],
            'DHPGc': k['MAO_NE'] * x['NEc'] - k['DHPG_Loss'] * x['DHPGc'],
            'NEe': k['NE_Release'] * x['NEv'] - (k['U1'] + k['NE_Loss']) * x['NEe'],
        }
        got = G.rhs(0.0, np.array([x[s] for s in G.SPECIES]), synthetic_k())
        for i, s in enumerate(G.SPECIES):
            self.assertAlmostEqual(got[i], d[s], places=10, msg=s)


class SolversOnSyntheticConstants(unittest.TestCase):
    def setUp(self):
        self.k = synthetic_k()
        self.xs = G.steady_state(self.k)

    def test_steady_state_is_an_equilibrium_with_positive_amounts(self):
        self.assertLess(np.max(np.abs(G.rhs(0.0, self.xs, self.k))), 1e-9)
        self.assertGreater(self.xs.min(), 0.0)

    def test_total_balance_identity(self):
        # at equilibrium the uptake equals the five losses
        self.assertAlmostEqual(G.boundary_flux(self.xs, self.k), 0.0, places=9)

    def test_ring_balance_along_an_integration_and_solver_agreement(self):
        x0 = np.linspace(0.5, 5.0, 9)
        ends = {}
        for m in ('LSODA', 'Radau'):
            sol = G.integrate(self.k, x0, 1000.0, method=m, t_eval=np.linspace(0, 1000, 201))
            self.assertLess(G.ring_balance_residual(sol), 1e-10, m)
            far = G.integrate(self.k, x0, 1e6, method=m, rtol=1e-12, atol=1e-14)
            ends[m] = far.y[:9, -1]
            self.assertLess(np.max(np.abs(ends[m] / self.xs - 1)), 1e-8, m)
        self.assertLess(np.max(np.abs(ends['LSODA'] / ends['Radau'] - 1)), 1e-8)

    def test_eigenvalues_have_negative_real_parts(self):
        self.assertTrue(np.all(G.jacobian_eigenvalues(self.k).real < 0))

    def test_analytic_sensitivities_equal_finite_differences(self):
        a, f = G.normalized_sensitivities(self.k), G.finite_difference_sensitivities(self.k)
        self.assertTrue(np.all(np.abs(a - f) <= 0.01 * np.abs(a) + 1e-8))

    def test_batch_steady_state_matches_the_single_solver(self):
        K = np.stack([synthetic_k(s) for s in range(5)], axis=1)
        xb = G.steady_state_batch(K)
        for i in range(5):
            self.assertTrue(np.allclose(xb[:, i], G.steady_state(K[:, i]), rtol=1e-10))

    def test_constants_from_amounts_and_rates_inverts_the_rate_law(self):
        r = G.rates(self.xs, self.k)
        self.assertTrue(np.allclose(G.constants_from(self.xs, r), self.k, rtol=1e-12))


class PrintedPrecision(unittest.TestCase):
    def test_decimals_and_half_units(self):
        self.assertEqual([G.printed_decimals(s) for s in ('56', '0.00020', '1150', '0.6', '17.1')], [0, 5, 0, 1, 1])
        self.assertAlmostEqual(G.half_unit('0.00020'), 5e-6)
        self.assertAlmostEqual(G.half_unit('56'), 0.5)


class TranscriptionChecks(unittest.TestCase):
    """The transcription of the printed tables (read from images) must be consistent with the printed identities, within the
    rounding of the printed digits. A failure means a transcription error to be checked against the image."""

    def bounds(self, group):
        printed = G.printed_rates(group)
        r = np.array([float(v) for v in printed]); h = np.array([G.half_unit(v) for v in printed])
        return r, h

    def test_printed_rates_satisfy_the_equilibrium_within_rounding(self):
        for group in ('control', 'lewy'):
            r, h = self.bounds(group)
            resid = np.abs(G.S @ r)
            bound = np.abs(G.S) @ h
            self.assertTrue(np.all(resid <= bound + 1e-12), (group, resid, bound))

    def test_tissue_derived_amounts_follow_table_2_times_545_g(self):
        for group, table in (('control', 'T3'), ('lewy', 'T5')):
            conc = {r['item']: float(r['value']) for r in G.load_table('T2', group)}
            amt = {r['item']: r['value'] for r in G.load_table(table, group)}
            for sp, tissue in (('NEv', 'NE'), ('DAv', 'DA'), ('DOPAc', 'DOPA'), ('DOPACc', 'DOPAC'), ('DHPGc', 'DHPG')):
                self.assertLessEqual(abs(conc[tissue] * 545.0 - float(amt[sp])), G.half_unit(amt[sp]) + 1e-9, (group, sp))

    # Printed Table 7 entries that contradict the paper's own Tables 5 and 6 and its text (the transcription was re-read at 2x and is right):
    # Lewy kMAO_DA is printed 1.10 while MAO_DA 0.004 nmol/min over DAc 0.05 nmol gives 0.08 and the Results say 27 percent of control (0.081).
    KNOWN_SOURCE_INCONSISTENCIES = {('lewy', 'MAO_DA')}

    def test_printed_constants_follow_printed_rates_and_amounts_within_rounding_except_the_known_source_inconsistency(self):
        failed = set()
        for group in ('control', 'lewy'):
            r, h = self.bounds(group)
            xs = [float(v) for v in G.amounts(group)]; hx = [G.half_unit(v) for v in G.amounts(group)]
            for j, name in enumerate(G.NAMES):
                kp = G.constants(group)[j]
                if j == 0:
                    lo, hi = r[0] - h[0], r[0] + h[0]
                else:
                    s = G.SUB[j]
                    lo, hi = (r[j] - h[j]) / (xs[s] + hx[s]), (r[j] + h[j]) / (xs[s] - hx[s])
                if not (lo - G.half_unit(kp) <= float(kp) <= hi + G.half_unit(kp)):
                    failed.add((group, name))
        self.assertEqual(failed, self.KNOWN_SOURCE_INCONSISTENCIES)

if __name__ == '__main__':
    unittest.main()
