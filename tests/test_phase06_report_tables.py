"""Phase 0.6 report-table tests: the closed form the report quotes, and that the committed tables are a pure view.

Verification only. The closed form is checked against an integration of the same simplified equation (two
computations of one quantity) and against the committed model output with a stated tolerance, which is a statement
about how well a two-parameter approximation describes the integrated nine-state model, not about biology.
"""
import math
import unittest
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from experiments.phase06 import report_tables as RT
from experiments.phase06 import score as S

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'results' / 'phase-0.6' / 'run'
POSTHOC = ROOT / 'results' / 'phase-0.6' / 'posthoc'
COMMITTED = ROOT / 'results' / 'phase-0.6' / 'report_tables.md'


class WindowClosedForm(unittest.TestCase):
    def test_closed_form_equals_the_integration_of_the_same_equation(self):
        # dV/dt = R0 - k V with R0 = (leak + fire0) V_rest, evoked release (m - 1) fire0 V, window T hours.
        for m, leak, fire0, v_rest, v_minus in ((20., 40., 1., 80., 80.), (320., 40., 1., 81., 61.), (640., 10., 2., 50., 30.),
                                                (5., 0., 1., 10., 10.), (100., 200., 1., 81., 40.)):
            k, r0 = leak + m * fire0, (leak + fire0) * v_rest

            def rhs(t, z):
                return [r0 - k * z[0], (m - 1.) * fire0 * z[0]]

            sol = solve_ivp(rhs, (0., RT.STIM_H), [v_minus, 0.], rtol=1e-12, atol=1e-14)
            direct = sol.y[1, -1] / v_minus
            closed = RT.window_fraction(m, v_minus, v_rest, leak, fire0)
            self.assertAlmostEqual(closed, direct, delta=1e-10 * max(1., direct))

    def test_without_refill_or_leak_it_reduces_to_the_exact_first_order_fraction(self):
        # With no refill the pool fraction released is (m - 1)/m (1 - exp(-m fire0 T)). Here R0 = 0 needs v_rest = 0.
        m, fire0 = 320., 1.
        f = RT.window_fraction(m, 50., 0., 0., fire0)
        self.assertAlmostEqual(f, (m - 1.) / m * (1. - math.exp(-m * fire0 * RT.STIM_H)), places=14)

    def test_a_larger_pool_at_onset_does_not_change_the_fraction_when_refill_is_zero(self):
        a = RT.window_fraction(160., 20., 0., 0., 1.)
        b = RT.window_fraction(160., 90., 0., 0., 1.)
        self.assertAlmostEqual(a, b, places=14)


@unittest.skipUnless((RUN / 'observables.csv').exists(), 'committed run outputs absent')
class CommittedTables(unittest.TestCase):
    def test_model_first_window_fraction_is_within_two_percent_of_the_closed_form(self):
        obs = S.read_csv(RUN / 'observables.csv')
        rows = [r for r in obs if r['arm'] == 'control' and RT.is_primary(r) and r['cond'] == 'C']
        self.assertEqual(len(rows), 6)
        for r in rows:
            m, v0, f1 = float(r['m']), float(r['V0']), float(r['F1'])
            closed = RT.window_fraction(m, v0, v0, RT.BASE.leak, RT.BASE.fire)
            self.assertLess(abs(f1 / closed - 1.), 0.02, m)

    def test_closed_form_facilitation_matches_the_model_within_half_a_percentage_point(self):
        obs = S.read_csv(RUN / 'observables.csv')
        rows = [r for r in obs if r['arm'] == 'control' and RT.is_primary(r) and r['cond'] == 'C']
        for r in rows:
            m, v0, v41, f41 = float(r['m']), float(r['V0']), float(r['V41']), float(r['F41'])
            c1 = RT.window_fraction(m, v0, v0, RT.BASE.leak, RT.BASE.fire)
            c4 = RT.window_fraction(m, v0 * v41, v0, RT.BASE.leak, RT.BASE.fire)
            self.assertLess(abs(c4 / c1 - f41), 0.005, m)

    def test_trace_table_has_four_stimulations_per_picked_condition(self):
        import json
        sched = S.read_csv(RUN / 'schedules.csv')
        drive = json.loads((RUN / 'drive_selection.json').read_text())
        text = RT.t_traces(sched, drive)
        body = [ln for ln in text.splitlines()[2:] if ln.strip()]
        self.assertEqual(len(body), 4 * len(RT.TRACE_PICKS))

    def test_applicability_table_lists_arms_and_agrees_with_the_verdict_file(self):
        import json
        verdict = json.loads((RUN / 'verdict.json').read_text())
        text = RT.t_applicability(verdict)
        for key, d in verdict['decisions'].items():
            self.assertIn(key, text)
            for arm in d['Q3']['sufficient_by_endpoint_insufficiency_arms']['E3']:
                self.assertIn(arm, text)

    @unittest.skipUnless(COMMITTED.exists() and POSTHOC.exists(), 'committed tables absent')
    def test_committed_report_tables_are_exactly_what_the_generator_writes_from_the_committed_files(self):
        self.assertEqual(RT.build(RUN, POSTHOC), COMMITTED.read_text())


if __name__ == '__main__':
    unittest.main()
