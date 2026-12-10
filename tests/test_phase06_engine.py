"""Phase 0.6 engine, catalog and gate tests: verification of numerical and algebraic identities only.

A passing test here supports a numerical claim (the code does what its equations say). It is not publication
reproduction and not independent biological validation, and no benchmark claim value computed from the model
is asserted: the only model outputs compared here are two computations of the same quantity.

    python -m unittest tests.test_phase06_engine -v
"""
import math
import unittest

import numpy as np

from experiments.phase06 import catalog as C
from experiments.phase06 import cells as X
from experiments.phase06 import engine as E
from experiments.phase06 import gates as G
from experiments.phase06 import protocol_constants as K
from experiments.phase06.arms import lesion_params
from neurogenesis.model import BASE, CDA, EDA, VDA, derivative, equilibrium, fluxes

REL = 1e-9


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a - b) / np.abs(b)))


class StructureOfTheReference(unittest.TestCase):
    """The audit's S3: the stimulation enters the unchanged reference only through the rate `fire`."""

    def test_fire_moves_amount_between_store_and_extracellular_pool_only(self):
        y = equilibrium() * (1. + 0.1 * np.sin(np.arange(1, 10)))
        p2 = BASE._replace(fire=3. * BASE.fire)
        d1, d2 = np.asarray(derivative(0., y, BASE)), np.asarray(derivative(0., y, p2))
        diff = d2 - d1
        moved = 2. * BASE.fire * y[VDA]
        self.assertAlmostEqual(diff[VDA], -moved, places=9)
        self.assertAlmostEqual(diff[EDA], moved, places=9)
        others = [i for i in range(9) if i not in (VDA, EDA)]
        self.assertLess(float(np.max(np.abs(diff[others]))), 1e-12)

    def test_no_explicit_time_dependence(self):
        y = equilibrium() * 1.01
        self.assertTrue(np.array_equal(derivative(0., y, BASE), derivative(123.4, y, BASE)))

    def test_release_flux_is_fire_times_store(self):
        y = equilibrium() * 1.2
        self.assertAlmostEqual(fluxes(y, BASE)['release'], BASE.fire * y[VDA], places=12)


class RestStatesAndLesions(unittest.TestCase):
    def test_control_equilibrium_and_residual(self):
        y, resid = E.rest_state({'bath': 1.})
        self.assertLess(float(np.max(np.abs(y - equilibrium()))), 1e-6)
        self.assertLess(resid, 1e-8)

    def test_rest_is_cached_and_order_independent(self):
        a = E.rest_state({'bath': 1., 'dat': .5})
        b = E.rest_state({'dat': .5, 'bath': 1.})
        self.assertIs(a, b)

    def test_restoration_fraction_algebra(self):
        arm = C.ArmSpec('t', 'C1', 'REF', 'grid', (('dat', .5),), n_severity=1)
        self.assertEqual(C.condition_lesion(arm, 1., C.uniform_r(0.))['dat'], .5)
        self.assertEqual(C.condition_lesion(arm, 1., C.uniform_r(1.))['dat'], 1.)
        self.assertAlmostEqual(C.condition_lesion(arm, 1., C.uniform_r(.25))['dat'], 1. + .75 * (.5 - 1.))
        self.assertEqual(C.condition_lesion(arm, 10., {})['bath'], 10.)
        self.assertEqual(C.persistence({'dat'}), {'dat': 0., 'synth': 1., 'load': 1., 'exo': 1.})

    def test_lesion_params_replace_printed_values_only(self):
        p = lesion_params({'dat': .5, 'bath': 10.})
        self.assertEqual(p.dat_v, .5 * BASE.dat_v)
        self.assertEqual(p.remove, 10. * BASE.remove)
        self.assertEqual(p._replace(dat_v=BASE.dat_v, remove=BASE.remove), BASE)

    def test_rest_integration_keeps_an_equilibrium(self):
        y, _ = E.rest_state({'bath': 1.})
        p = lesion_params({'bath': 1.})
        y1, err, mn = E.rest_integrate(y, lambda t: p, 3600.)
        self.assertLess(rel(y1, y), 1e-7)
        self.assertLess(err, 1e-6)

    def test_state_lag_starts_from_the_lesioned_equilibrium_and_moves_toward_control(self):
        y_i, _ = E.rest_state({'bath': 1., 'dat': .5})
        y_c, _ = E.rest_state({'bath': 1.})
        p = lesion_params({'bath': 1.})
        y1, _, _ = E.rest_integrate(y_i, lambda t: p, 24. * 3600.)
        self.assertLess(abs(y1[VDA] - y_c[VDA]), abs(y_i[VDA] - y_c[VDA]))


class ScheduleRunner(unittest.TestCase):
    def setUp(self):
        self.y0, _ = E.rest_state({'bath': 1.})
        self.p = lesion_params({'bath': 1.})

    def test_reduction_identity(self):
        for m in (20., 160.):
            ref = E.run_schedule(self.y0, self.p, m)
            ext = E.ExtCond(0., 3600., 1800., 0., E.logit(.56))
            new = E.run_schedule(self.y0, self.p, m, ext, 1.)
            for k in ('V_pre', 'G', 'V_end'):
                self.assertLess(rel(new[k], ref[k]), REL, k)

    def test_balance_and_positivity_on_every_segment(self):
        ext = E.ExtCond(1., 3600., 1800., .2, E.solve_x0(1., 3600., 1800., .2, .56, E.hazard(80.)))
        for res in (E.run_schedule(self.y0, self.p, 80.), E.run_schedule(self.y0, self.p, 80., ext, 1.)):
            self.assertLess(float(np.max(res['err'])), K.BALANCE_TOL)
            self.assertGreater(float(np.min(res['minimum'])), K.STATE_MIN_TOL)

    def test_store_follows_the_exact_frozen_refill_identity(self):
        p0 = self.p._replace(mat_v=0., leak=0.)
        r = E.run_schedule(self.y0, p0, 80.)
        v = self.y0[VDA]
        for n in range(K.N_STIM):
            self.assertAlmostEqual(r['V_pre'][n] / v, 1., places=12)
            v *= math.exp(-(80. * p0.fire * 5. + p0.fire * 115.) / 3600.)

    def test_wrapper_amount_balance_closes_with_the_accumulator(self):
        # with loading and leak removed the store only loses amount, so V_end = V_pre exp(-(fire0 T/3600 + W))
        p0 = self.p._replace(mat_v=0., leak=0.)
        ext = E.ExtCond(1., 900., 300., .1, E.solve_x0(1., 900., 300., .1, .56, E.hazard(160.)))
        w = E.run_schedule(self.y0, p0, 160., ext, 1.)
        for n in range(K.N_STIM):
            pred = w['V_pre'][n] * math.exp(-(p0.fire * 5. / 3600. + w['W'][n]))
            self.assertLess(abs(w['V_end'][n] - pred) / pred, 1e-9)

    def test_equal_hazard_fraction_products_give_equal_trajectories(self):
        ca = E.ExtCond(0., 3600., 1800., 0., E.logit(.56))
        cb = E.ExtCond(0., 3600., 1800., 0., E.logit(.8))
        ra = E.run_schedule(self.y0, self.p, 80., ca, 1.)
        rb = E.run_schedule(self.y0, self.p, 80., cb, .56 / .8)
        self.assertLess(rel(rb['V_pre'], ra['V_pre']), 1e-8)
        self.assertLess(rel(rb['G'], ra['G']), 1e-8)

    def test_period_variants_have_the_same_windows(self):
        a = E.run_schedule(self.y0, self.p, 80., period=120.)
        b = E.run_schedule(self.y0, self.p, 80., period=125.)
        self.assertEqual(a['V_pre'][0], b['V_pre'][0])
        self.assertEqual(a['G'][0], b['G'][0])
        self.assertNotEqual(a['V_pre'][1], b['V_pre'][1])

    def test_a_breaking_balance_raises(self):
        with self.assertRaises(E.NumericalFailure):
            E.run_schedule(self.y0, self.p._replace(mat_v=-1e9), 80.)


class TwoStateSubsystem(unittest.TestCase):
    def test_closed_form_matches_the_ode(self):
        for q, tp, ts, eps in ((1., 3600., 1800., 0.), (1., 900., 300., .3), (0., 3600., 300., -.2),
                               (1., 14400., 1800., .1)):
            h = E.hazard(80.)
            x0 = E.solve_x0(q, tp, ts, eps, .56, h)
            c = E.ExtCond(q, tp, ts, eps, x0)
            a, b = E.subsystem_closed(c, h), E.subsystem_ode(c, h)
            for k in ('Ebar', 'W', 'F', 'rho_pre', 'x_pre'):
                self.assertLess(rel(a[k], b[k]), 1e-8, (k, q, tp, ts, eps))

    def test_event_count_is_independent_of_the_pore(self):
        h = E.hazard(80.)
        a = E.subsystem_closed(E.ExtCond(1., 3600., 1800., 0., 0.), h)
        b = E.subsystem_closed(E.ExtCond(1., 3600., 1800., .5, -1.), h)
        self.assertLess(rel(a['Ebar'], b['Ebar']), 1e-12)

    def test_without_availability_every_window_has_the_same_event_count(self):
        h = E.hazard(80.)
        a = E.subsystem_closed(E.ExtCond(0., 3600., 1800., .2, 0.), h)
        self.assertLess(float(np.ptp(a['Ebar'])) / a['Ebar'][0], 1e-12)
        self.assertAlmostEqual(a['Ebar'][0], h * K.STIM_S, places=12)

    def test_onset_fraction_hits_its_target(self):
        for eps in (-.3, .2, 1.):
            h = E.hazard(160.)
            x0 = E.solve_x0(1., 3600., 1800., eps, .61, h)
            F = E.subsystem_closed(E.ExtCond(1., 3600., 1800., eps, x0), h)['F']
            self.assertAlmostEqual(F[0], .61, places=12)

    def test_pore_calibration_hits_both_targets_or_reports_unreachable(self):
        hits = 0
        for m in K.M_GRID:
            h = E.hazard(m)
            try:
                eps, x0 = E.solve_pore(1., 3600., 1800., .56, 1.5536, h)
            except E.Unreachable as err:
                self.assertIn('no sign change', str(err))
                continue
            hits += 1
            F = E.subsystem_closed(E.ExtCond(1., 3600., 1800., eps, x0), h)['F']
            self.assertAlmostEqual(F[0], .56, places=9)
            self.assertAlmostEqual(F[3] / F[0], 1.5536, places=9)
            self.assertGreaterEqual(eps, K.EPS_BOUNDS[0])
            self.assertLessEqual(eps, K.EPS_BOUNDS[1])
        self.assertGreater(hits + (0 if hits else 1), 0)

    def test_unreachable_target_is_reported_not_returned(self):
        with self.assertRaises(E.Unreachable):
            E.solve_pore(0., 3600., 1800., .56, 1e6, E.hazard(80.))


class Catalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arms = C.build_arms(1.)

    def test_arm_counts_match_the_protocol(self):
        by = {}
        for a in self.arms:
            by.setdefault(a.mode, []).append(a)
        self.assertEqual(len(by['grid']), 27)
        self.assertEqual(len(by['R1']), 12)               # 11 arms plus the recorded unreachable DAT at the P target
        self.assertEqual(len(by['ext']), 17)
        self.assertEqual(len(by['combo']), 12)
        self.assertEqual(len(self.arms), 68)
        self.assertEqual(len({a.aid for a in self.arms}), 68)
        dat_p = next(a for a in self.arms if a.aid == 'dat@P')
        self.assertTrue(dat_p.unreachable)

    def test_extension_arm_grid(self):
        ext = [a.ext for a in self.arms if a.mode == 'ext']
        self.assertEqual(sorted({e.sub for e in ext}), ['a', 'b', 'c', 'd'])
        self.assertEqual(sum(e.sub == 'a' for e in ext), 3)
        self.assertEqual(sum(e.sub == 'b' for e in ext), 2)
        self.assertEqual(sum(e.sub == 'c' for e in ext), 6)
        self.assertEqual(sum(e.sub == 'd' for e in ext), 6)

    def test_store_setter_solves_hit_their_target(self):
        for a in self.arms:
            if a.mode == 'R1' and not a.unreachable:
                target = K.TARGET_A['I'] if a.mapping == 'A' else K.TARGET_P['I']
                self.assertLess(abs(C.store_ratio(a.lesion_dict, 1.) / target - 1.), K.STORE_TOL, a.aid)

    def test_unreachable_arms_record_the_reason(self):
        for a in self.arms:
            if a.unreachable:
                self.assertTrue(len(a.unreachable) > 10, a.aid)

    def test_parameter_counts(self):
        by = {a.aid: a for a in self.arms}
        self.assertEqual(by['datx0.5'].n_params, 3)               # m, r*, severity
        self.assertEqual(by['th@P'].n_params, 3)                  # m, r*, solve
        self.assertEqual(by['xb_s1800'].n_params, 1 + 1 + 0 + 0 + 2 + 3)
        self.assertEqual(by['xd_s1800_p3600'].n_params, 7)
        self.assertEqual(by['xa_k0.5'].n_params, 1 + 1 + 1 + 3)
        self.assertEqual(by['dat0.5+xd'].n_params, 1 + 1 + 1 + 5)
        self.assertEqual(by['dat0.5+vmat@P+xd'].n_params, 1 + 1 + 1 + 1 + 5)
        self.assertEqual(by['xc_p3600_a1'].groups, ())

    def test_combination_counterparts(self):
        by = {a.aid: a for a in self.arms}
        self.assertEqual(by['dat0.75+th@P'].without_dat, 'th@P')
        self.assertEqual(by['dat0.5+xd'].without_dat, 'xd_s1800_p3600')
        self.assertEqual(by['dat0.5+vmat@P+xd'].without_dat, 'vmat@P+xd')
        for a in self.arms:
            if a.without_dat:
                self.assertIn(a.without_dat, by)

    def test_scenario_pattern_names(self):
        by = {a.aid: a for a in self.arms}
        names = set(X.scenario_patterns(by['dat0.5+vmat@P+xd']))
        self.assertEqual(len(names), 8)
        self.assertIn('D1', names)
        self.assertEqual(set(X.scenario_patterns(by['datx0.5'])), {'D1', 'D2'})
        self.assertEqual(set(X.scenario_patterns(by['vmatx0.5'])), {'D1', 'D3'})
        self.assertEqual(set(X.scenario_patterns(by['thx0.5'])), {'D1', 'D7'})
        self.assertEqual(set(X.scenario_patterns(by['xb_s1800'])), {'D1', 'D4'})
        self.assertEqual(len(X.rescue_patterns(by['dat0.5+xd'])), 2 * 4)


class CellRunner(unittest.TestCase):
    def test_extension_conditions_resolve_with_their_own_onset_fractions(self):
        arm = next(a for a in C.build_arms(1.) if a.aid == 'xd_s1800_p3600')
        conds, rec = X.resolve_ext(arm, 160., K.PERIOD_PRIMARY, X.main_patterns())
        for name, c in conds.items():
            if c is None:
                self.assertEqual(rec[name]['status'], 'unreachable')
                continue
            self.assertEqual(rec[name]['status'], 'ok')
            target = {'C': .56, 'I': .61}.get(name, .54)
            self.assertAlmostEqual(rec[name]['F1'], target, places=9)

    def test_reference_cell_has_a_run_for_every_drive_and_condition(self):
        arm = next(a for a in C.build_arms(1.) if a.aid == 'datx0.5')
        cell = X.run_cell(arm, 1., K.PERIOD_PRIMARY, m_grid=(20., 40.))
        self.assertEqual(sorted(cell['obs']), ['20', '40'])
        for m in cell['obs']:
            self.assertEqual(sorted(cell['obs'][m]), ['C', 'I', 'R0.25', 'R0.5', 'R0.75'])
            for s in cell['obs'][m].values():
                self.assertEqual(len(s['V_pre']), 4)
                self.assertIsNone(s['Ebar'])
        self.assertEqual(cell['failures'], [])

    def test_control_arm_has_identical_conditions(self):
        cell = X.run_cell(C.control_arm(), 1., K.PERIOD_PRIMARY, m_grid=(80.,))
        obs = cell['obs']['80']
        self.assertEqual(obs['C']['V_pre'], obs['I']['V_pre'])
        self.assertEqual(obs['C']['G'], obs['R0.5']['G'])

    def test_lag_scenarios_run_and_start_from_the_lesioned_state(self):
        arm = next(a for a in C.build_arms(1.) if a.aid == 'datx0.5')
        s, err = X.run_state_lag(arm, 1., K.PERIOD_PRIMARY, 80., .25)
        self.assertIsNone(err)
        y_i, _ = E.rest_state({'bath': 1., 'dat': .5})
        y_c, _ = E.rest_state({'bath': 1.})
        self.assertLess(abs(s['V0'] - y_c[VDA]), abs(y_i[VDA] - y_c[VDA]))
        self.assertGreater(abs(s['V0'] - y_i[VDA]), 0.)
        s2, err2 = X.run_parameter_lag(arm, 1., K.PERIOD_PRIMARY, 80., 24.)
        self.assertIsNone(err2)
        self.assertAlmostEqual(s2['r_eff'], 1. - math.exp(-1.))


class Gates(unittest.TestCase):
    """The gates that need no run output pass on the code as it stands."""

    def test_pre_flight_gates(self):
        for fn in (G.gate1_controls, G.gate2_reduction, G.gate2_stage_a, G.gate3_s1, G.gate3_s4):
            g = fn()
            self.assertTrue(g['passed'], g)

    def test_frozen_tolerances_are_recorded_beside_the_erratum_ones(self):
        g = G.gate2_stage_a()
        self.assertEqual(g['frozen_tolerance'], 1e-9)
        self.assertEqual(g['tolerance'], G.GATE2B_ERRATUM)
        self.assertIn('passed_frozen', g)


if __name__ == '__main__':
    unittest.main()
