"""Phase 0.5 Stage A3 tests: verification only.

Each group implements a gate or an algebra identity named in
experiments/phase05a3/PROTOCOL.md. A passing test supports a numerical or logical claim
about the code and says nothing about biology, iron or any person. The scorer tests
(`ScorerOnSyntheticArrays`) use analytic arrays that were never produced by the model, so
they exist before any A3 model output does (gate 8).
"""
import copy
import csv
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from experiments.phase05 import engine as A
from experiments.phase05a3 import engine as E
from experiments.phase05a3 import gates as G
from experiments.phase05a3 import run as RUN
from experiments.phase05a3 import score as S
from neurogenesis.model import BASE, Feedback, derivative, equilibrium, fluxes


class VariantAndSystemAlgebra(unittest.TestCase):
    def test_there_are_22_variants_with_the_frozen_values(self):
        self.assertEqual(len(E.VARIANTS), 22)
        self.assertEqual(len(set(E.VARIANT_NAMES)), 22)
        expected = {'dat_v_x0.5': ('dat_v', 4000.), 'dat_v_x2': ('dat_v', 16000.),
                    'dat_k_1.6': ('dat_k', 1.6), 'dat_k_2': ('dat_k', 2.), 'auto_amp_3': ('auto_amp', 3.),
                    'auto_amp_1.5': ('auto_amp', 1.5), 'auto_power_2': ('auto_power', 2.),
                    'auto_power_8': ('auto_power', 8.), 'auto_floor_0.25': ('auto_floor', .25),
                    'auto_floor_0.75': ('auto_floor', .75), 'th_ki_c_55': ('th_ki_c', 55.),
                    'th_ki_c_220': ('th_ki_c', 220.), 'mat_v_x0.5': ('mat_v', 3541.),
                    'mat_v_x2': ('mat_v', 14164.), 'leak_x0.5': ('leak', 20.), 'leak_x2': ('leak', 80.),
                    'remove_x0.5': ('remove', 200.), 'remove_x2': ('remove', 800.),
                    'cat_v_x0.5': ('cat_v', 15.), 'cat_v_x2': ('cat_v', 60.),
                    'loss_c_x0.5': ('loss_c', 5.), 'loss_c_x2': ('loss_c', 20.)}
        for name, (par, value) in expected.items():
            self.assertAlmostEqual(getattr(E.variant_params(name), par), value, places=9, msg=name)

    def test_each_variant_changes_only_its_own_parameter_and_the_renormalized_weight(self):
        for name, par, _, _ in E.VARIANTS:
            p = E.variant_params(name)
            changed = {f for f in BASE._fields if getattr(p, f) != getattr(BASE, f)}
            allowed = {par} | ({'auto_weight'} if par in ('auto_amp', 'auto_floor') else set())
            self.assertEqual(changed, allowed, name)

    def test_renormalized_autoreceptor_weights(self):
        self.assertEqual(BASE.auto_weight, 4.5 / (1 - .5) - 1)
        for name, w in (('auto_amp_3', 5.), ('auto_amp_1.5', 2.), ('auto_floor_0.25', 5.),
                        ('auto_floor_0.75', 17.), ('auto_power_2', 8.), ('auto_power_8', 8.)):
            self.assertAlmostEqual(E.variant_params(name).auto_weight, w, places=12, msg=name)

    def test_auto_equals_one_at_auto_ref_for_every_shape_variant(self):
        for name in E.AUTO_SHAPE_VARIANTS:
            p = E.variant_params(name)
            self.assertLess(abs(E.auto_factor(p, p.auto_ref) - 1.), 1e-12, name)

    def test_arm_parameters_equal_the_code_feedback_switches_in_the_derivative(self):
        """Gate 2."""
        self.assertTrue(G.gate2_feedback_arms()['passed'])

    def test_lesions_are_multiplicative_on_the_variants_own_values(self):
        p = E.chronic_params(E.Spec('x', variant='dat_v_x2', d=.75, phi=.5, c=1.5))
        self.assertAlmostEqual(p.dat_v, 2 * BASE.dat_v * .75, places=9)
        self.assertAlmostEqual(p.th_v, BASE.th_v * .5 * 1.5, places=9)
        q = E.chronic_params(E.Spec('y', d=1., phi=1., c=1.))
        self.assertEqual(q, BASE)

    def test_blocked_params_equal_the_archived_phase02c2_helper(self):
        from experiments.phase02c2.trains import blocked
        for form in E.BLOCK_FORMS:
            for b in (0., .25, .5, .75):
                self.assertEqual(E.blocked_params(BASE, form, b), blocked(BASE, b, form), (form, b))

    def test_job_ids_are_unique_and_the_grid_has_the_frozen_size(self):
        phi = {d: .5 for d in E.MATCHED_D}
        specs = E.grid_specs(phi, 1.3)
        ids = [s.jid for s in specs]
        self.assertEqual(len(ids), len(set(ids)))
        long = [s for s in specs if s.pulses == 3600]
        short = [s for s in specs if s.pulses == 1000]
        self.assertEqual((len(long), len(short)), (110, 8))
        self.assertEqual(sum(s.jid.startswith('V0/') for s in specs), 16)
        self.assertEqual(sum(s.jid.startswith('S/') for s in specs), 66)
        self.assertEqual(sorted(s.jid for s in specs if s.recovery),
                         sorted([E.WT, 'V0/d0.75', 'V0/d0.5', 'V0/thstar_d0.75', 'V0/thstar_d0.5']))
        self.assertEqual({s.interval for s in short}, {.5, 3.})

    def test_every_job_id_the_scorer_asks_for_exists_in_the_grid(self):
        asked = set()

        class Probe(S.Run):
            def train(self, jid):
                asked.add(jid)
                raise S.Missing(jid)
        probe = Probe({}, roots=dict(phi_star={}, c_star=dict(c=1.3), m_star={}, errors={}))
        S.score(probe, require_gates=False)
        grid = {s.jid for s in E.grid_specs({d: .5 for d in E.MATCHED_D}, 1.3)}
        self.assertTrue(asked <= grid, sorted(asked - grid))
        self.assertTrue(set(S.C10_RANGES) <= set(E.S0_SYSTEMS))
        self.assertTrue(all(E.spec_of(j) for j in E.S0_SYSTEMS + E.S0_RECORDED))


class EngineOnSeenCells(unittest.TestCase):
    """Only the reference, the archived Stage A systems and archived Phase 0.2C-2 runs."""

    def test_gate_1_reference_identity_and_loop_identity(self):
        self.assertTrue(G.gate1_equilibrium()['passed'])
        r = G.gate1_loop(pulses=20)
        self.assertTrue(r['passed'], r)

    def test_gate_3_autoreceptor_variants(self):
        r = G.gate3_autoreceptor_shapes()
        self.assertTrue(r['passed'], r)

    def test_gate_4_block_helpers_reproduce_the_archived_trains(self):
        r = G.gate4_block_archive()
        self.assertTrue(r['passed'], r)

    def test_first_release_equals_pulse_one_of_the_train(self):
        spec = E.Spec(E.WT)
        p, q, y, _ = E.build(spec)
        cols, _, _, _ = E.run_train(y, q, 1)
        self.assertEqual(E.first_release(spec), float(cols['gross'][0]))

    def test_snapshots_restart_the_train_exactly(self):
        p, q, y, _ = E.build(E.Spec(E.v0_dat(.75)))
        whole, _, kept, y_end = E.run_train(y, q, 6, snapshots=(3,))
        tail, _, _, _ = E.run_train(kept[3], q, 3)
        self.assertTrue(np.array_equal(whole['gross'][3:], tail['gross']))
        self.assertTrue(np.array_equal(E.run_train(y, q, 6)[3], y_end))

    def test_a_block_starts_at_the_unblocked_equilibrium_and_runs_blocked(self):
        spec = E.Spec('x', d=.75, block=('capacity', .5))
        p, q, y, residual = E.build(spec)
        self.assertLess(float(np.max(np.abs(y - equilibrium(p)))), 1e-12)
        self.assertEqual(q.dat_v, p.dat_v * .5)
        self.assertLess(residual, 1e-8)
        p2, q2, _, _ = E.build(E.Spec('y', d=.75, block=('competitive', .5)))
        self.assertEqual(q2.dat_k, p2.dat_k / .5)

    def test_probe_from_rest_returns_the_first_release_at_every_rest_time(self):
        """From the resting equilibrium a rest of any length changes nothing: r(t) = 1."""
        p, q, y, _ = E.build(E.Spec(E.WT))
        g1 = float(E.run_train(y, q, 1)[0]['gross'][0])
        for row in E.recovery_probes(y, q):
            self.assertLess(abs(row['gross'][0] / g1 - 1.), 1e-6, row['rest_s'])
            self.assertEqual(len(row['gross']), E.PROBE_PULSES)

    def test_a_numerical_failure_is_recorded_with_its_pulse_and_not_raised(self):
        with mock.patch.object(E, 'advance', side_effect=E.NumericalFailure('boom')):
            res = E.run_job(E.Spec('x', pulses=5))
        self.assertFalse(res['ok'])
        self.assertIn('pulse 1: boom', res['error'])
        self.assertIsNone(res['cols'])

    def test_s0_peak_helper_matches_the_stage_a_single_pulse(self):
        p, q, y, _ = E.build(E.Spec(E.WT))
        full = A.single_pulse(y, 0., q, None)
        self.assertEqual(E.peak_excess_at(y, q, 1.), full['peak_excess'])

    def test_balance_and_positivity_hold_on_a_short_seen_train(self):
        p, q, y, _ = E.build(E.Spec(E.v0_th(.5)))
        cols, _, _, _ = E.run_train(y, q, 30)
        self.assertLess(float(cols['err'].max()), 1e-6)
        self.assertGreater(float(cols['min_state'].min()), -1e-9)

    def test_bracketed_root_finder(self):
        self.assertAlmostEqual(E.solve_bracketed(lambda x: x ** 3 - 2, 0., 3.), 2 ** (1 / 3), places=10)
        with self.assertRaises(ValueError):
            E.solve_bracketed(lambda x: x ** 2 + 1, -1., 1.)

    def test_the_compensation_root_restores_resting_th_flux(self):
        th_wt = E.resting_th_flux(E.Spec(E.WT))
        c = E.match_c(th_wt)
        self.assertGreater(c, 1.)
        self.assertLess(abs(E.resting_th_flux(E.Spec('x', d=.75, c=c)) / th_wt - 1.), 1e-6)

    def test_gate_5_discrepancy_report_flags_a_perfect_match_against_rounded_values_only(self):
        """A perfect match to the full-precision atlas ratios passes; the four-decimal values
        of the frozen text would fail at d = 0.25 and 0.5 on rounding alone."""
        n = np.ones(1000)
        wt = {E.WT: n * G.ATLAS_WT}
        gross = dict(wt)
        for d, v in G.ATLAS_DAT_ONLY.items():
            gross[E.v0_dat(d)] = n * v
        r = G.gate5_atlas(gross)
        self.assertTrue(r['passed'])
        self.assertLess(r['measured']['full_precision'], 1e-12)
        self.assertGreater(r['measured']['frozen_4dp'], 1e-4)


class SystemConstruction(unittest.TestCase):
    """Regression tests for the defect of the aborted first launch: a matched TH system built from a
    wild-type partner. The job table below is written out literally from PROTOCOL.md and does not
    call grid_specs() to build its expectations."""

    VARIANT_NAMES = ['dat_v_x0.5', 'dat_v_x2', 'dat_k_1.6', 'dat_k_2', 'auto_amp_3', 'auto_amp_1.5',
                     'auto_power_2', 'auto_power_8', 'auto_floor_0.25', 'auto_floor_0.75',
                     'th_ki_c_55', 'th_ki_c_220', 'mat_v_x0.5', 'mat_v_x2', 'leak_x0.5', 'leak_x2',
                     'remove_x0.5', 'remove_x2', 'cat_v_x0.5', 'cat_v_x2', 'loss_c_x0.5', 'loss_c_x2']

    @classmethod
    def literal_grid(cls, phi_star, c_star):
        X = {}

        def add(jid, variant='V0', d=1., phi=1., c=1., block=None, interval=1., pulses=3600, recovery=False):
            assert jid not in X, jid
            X[jid] = (variant, d, phi, c, block, interval, pulses, recovery)
        for jid, d in (('V0/d1.5', 1.5), ('V0/d1.25', 1.25), ('V0/d1', 1.), ('V0/d0.9', .9), ('V0/d0.75', .75),
                       ('V0/d0.6', .6), ('V0/d0.5', .5), ('V0/d0.25', .25)):
            add(jid, d=d, recovery=jid in ('V0/d1', 'V0/d0.75', 'V0/d0.5'))
        for jid, phi in (('V0/phi0.9', .9), ('V0/phi0.75', .75), ('V0/phi0.6', .6), ('V0/phi0.5', .5),
                         ('V0/phi0.25', .25)):
            add(jid, phi=phi)
        for jid, d in (('V0/thstar_d0.75', .75), ('V0/thstar_d0.6', .6), ('V0/thstar_d0.5', .5)):
            add(jid, phi=phi_star[d], recovery=d in (.75, .5))
        for arm in ('F1', 'F2', 'F3'):
            add(f'{arm}/wt', variant=arm)
            add(f'{arm}/d0.75', variant=arm, d=.75)
            add(f'{arm}/d0.5', variant=arm, d=.5)
            add(f'{arm}/phi0.75', variant=arm, phi=.75)
        for jid, c in (('C/c1.25', 1.25), ('C/c1.5', 1.5), ('C/c2', 2.), ('C/cstar', c_star)):
            add(jid, d=.75, c=c)
        for form in ('capacity', 'competitive'):
            for b in (.25, .5, .75):
                add(f'B/{form}_b{b:g}/wt', d=1., block=(form, b))
                add(f'B/{form}_b{b:g}/d0.75', d=.75, block=(form, b))
        for tag, iv in (('0.5', .5), ('3', 3.)):
            add(f'I{tag}/wt', interval=iv, pulses=1000)
            add(f'I{tag}/d0.75', d=.75, interval=iv, pulses=1000)
            add(f'I{tag}/d0.5', d=.5, interval=iv, pulses=1000)
            add(f'I{tag}/thstar0.75', phi=phi_star[.75], interval=iv, pulses=1000)
        for v in cls.VARIANT_NAMES:
            add(f'S/{v}/wt', variant=v)
            add(f'S/{v}/d0.75', variant=v, d=.75)
            add(f'S/{v}/phi0.75', variant=v, phi=.75)
        return X

    def test_every_job_has_exactly_the_parameters_the_protocol_names(self):
        phi_star = {.75: .41, .6: .33, .5: .27}
        expected = self.literal_grid(phi_star, 1.31)
        got = {s.jid: (s.variant, s.d, s.phi, s.c, s.block, s.interval, s.pulses, s.recovery)
               for s in E.grid_specs(phi_star, 1.31)}
        self.assertEqual(set(got), set(expected))
        for jid in expected:
            self.assertEqual(got[jid], expected[jid], jid)
        self.assertEqual({s.method for s in E.grid_specs(phi_star, 1.31)}, {'LSODA'})
        self.assertEqual(self.VARIANT_NAMES, list(E.VARIANT_NAMES))

    def test_roots_are_built_from_the_dat_lesion_and_are_not_degenerate(self):
        roots = E.compute_roots()
        self.assertEqual(roots['errors'], {})
        z = np.load(G.ARCHIVE_STAGE_A)
        gi = [str(c) for c in z['columns']].index('gross')
        archived = z['chronic_phi1_d0.75__REF'][0, gi] / z['chronic_phi1_d1__REF'][0, gi]
        r = roots['phi_star']
        self.assertAlmostEqual(r[.75]['target_ratio'], archived, places=9)      # the seen first-release ratio
        for d in E.MATCHED_D:
            self.assertLess(r[d]['target_ratio'], 1 - 1e-3, d)
            self.assertTrue(.05 + 1e-6 < r[d]['phi'] < 1 - 1e-6, d)
            self.assertLess(r[d]['abs_diff'], E.MATCH_TOL_FIRST_RELEASE, d)
        self.assertLess(r[.5]['target_ratio'], r[.6]['target_ratio'])
        self.assertLess(r[.6]['target_ratio'], r[.75]['target_ratio'])
        self.assertLess(r[.5]['phi'], r[.6]['phi'])
        self.assertLess(r[.6]['phi'], r[.75]['phi'])
        self.assertTrue(G.gate7_roots(roots)['passed'])

    def test_the_degenerate_roots_of_the_aborted_launch_fail_gate_7(self):
        roots = E.compute_roots()
        bad = copy.deepcopy(roots)
        for d in E.MATCHED_D:
            bad['phi_star'][d] = dict(phi=1.0, target_ratio=1.0, got_ratio=1.0, abs_diff=0.0)
        report = G.gate7_roots(bad)
        self.assertFalse(report['passed'])
        self.assertIn('bracket end', report['detail'])
        self.assertIn('does not lower first release', report['detail'])
        for key, value in (('c_star', 1.0), ('c_star', 5.0)):
            worse = copy.deepcopy(roots)
            worse[key]['c'] = value
            self.assertFalse(G.gate7_roots(worse)['passed'])
        worse = copy.deepcopy(roots)
        first = next(iter(worse['m_star']))
        worse['m_star'][first]['m'] = 3.0
        self.assertFalse(G.gate7_roots(worse)['passed'])

    def test_dat_only_resting_stores_equal_the_atlas_equilibria(self):
        for d, v in G.ATLAS_REST_VDA.items():
            p, q, y, _ = E.build(E.Spec('x', d=d))
            self.assertLess(abs(y[5] / v - 1.), G.ATLAS_REST_TOL, d)

    def synthetic_inputs(self):
        meta, gross = {}, {}
        wt = np.full(10, 6.)
        for d, v in G.ATLAS_REST_VDA.items():
            meta[E.v0_dat(d)] = dict(rest_vda=v, phi=1., c=1., rest_th_flux=27.)
            gross[E.v0_dat(d)] = wt * (.8 if d < 1 else 1.)
        gross[E.WT] = wt
        for d, phi in ((.75, .41), (.6, .33), (.5, .27)):
            meta[E.v0_matched(d)] = dict(rest_vda=70., phi=phi, c=1., rest_th_flux=20.)
            gross[E.v0_matched(d)] = wt * .8
            gross[E.v0_dat(d)] = wt * .8
        meta[E.comp_jid('star')] = dict(rest_vda=80., phi=1., c=1.31, rest_th_flux=27.)
        return meta, gross

    def test_gate_1d_passes_on_consistent_systems_and_fails_on_each_defect(self):
        meta, gross = self.synthetic_inputs()
        self.assertTrue(G.gate1_systems(meta, gross, {})['passed'])
        a = copy.deepcopy(meta)
        a[E.v0_dat(.75)]['rest_vda'] *= 1 + 1e-6
        self.assertFalse(G.gate1_systems(a, gross, {})['passed'])                    # DAT not as in the atlas
        b = copy.deepcopy(meta)
        b[E.v0_matched(.6)]['phi'] = 1.0
        self.assertFalse(G.gate1_systems(b, gross, {})['passed'])                    # the aborted launch's phi
        g = {k: v.copy() for k, v in gross.items()}
        g[E.v0_matched(.5)] = g[E.v0_matched(.5)] * 1.001
        self.assertFalse(G.gate1_systems(meta, g, {})['passed'])                     # first release not matched
        g = {k: v.copy() for k, v in gross.items()}
        g[E.v0_dat(.75)] = g[E.WT].copy()
        g[E.v0_matched(.75)] = g[E.WT].copy()
        self.assertFalse(G.gate1_systems(meta, g, {})['passed'])                     # partner is not a lesion
        c = copy.deepcopy(meta)
        c[E.comp_jid('star')]['rest_th_flux'] = 26.
        self.assertFalse(G.gate1_systems(c, gross, {})['passed'])                    # TH flux not restored
        c = copy.deepcopy(meta)
        c[E.comp_jid('star')]['c'] = 1.0
        self.assertFalse(G.gate1_systems(c, gross, {})['passed'])
        d = copy.deepcopy(meta)
        del d[E.v0_matched(.5)]
        self.assertFalse(G.gate1_systems(d, gross, {})['passed'])

    def test_gate_1c_reads_the_archive_keys_and_catches_a_wrong_system(self):
        z = np.load(G.ARCHIVE_STAGE_A)
        gi = [str(c) for c in z['columns']].index('gross')
        gross = {jid: z[key][:, gi].copy() for jid, key in G.ARCHIVE_STAGE_A_KEYS.items()}
        self.assertEqual(len(gross), 5)
        self.assertTrue(G.gate1_archive(gross)['passed'])
        wrong = dict(gross)
        wrong[E.v0_dat(.75)] = gross[E.WT]                                          # a WT mislabelled as d = 0.75
        self.assertFalse(G.gate1_archive(wrong)['passed'])
        self.assertFalse(G.gate1_archive({E.WT: gross[E.WT]})['passed'])           # missing systems fail

    def test_gate_6_plumbing(self):
        base = np.linspace(1., 2., 3600)
        lsoda = {'V0/d1': base, 'V0/d0.75': base * .9}
        radau = {'R6/wt': base * (1 + 1e-7), 'R6/d0.75': base * .9}
        self.assertTrue(G.gate6_radau(lsoda, radau)['passed'])
        radau['R6/d0.75'] = base * .9 * (1 + 1e-4)
        self.assertFalse(G.gate6_radau(lsoda, radau)['passed'])
        self.assertFalse(G.gate6_radau(lsoda, {})['passed'])


# --------------------------------------------------------------------------- synthetic runs

N_LONG, N_SHORT = E.PULSES_LONG, E.PULSES_SHORT
WIN = slice(E.FLOOR_FIRST - 1, E.FLOOR_LAST)
VAR_SYS = (('wt', {}), ('d0.75', dict(D=.25, h=400, F=.62)), ('phi0.75', dict(D=.02, h=800, F=.97)))


def wt_series(N, g1=6.):
    n = np.arange(1, N + 1)
    return g1 * (.4 + .6 * np.exp(-(n - 1) / 700.))


def synth_train(N=N_LONG, D=0., h=100., F=None, s=.8, ext_frac=1e-4, peak=.1, Rfun=None):
    """Analytic train. R_n = 1 - D (n-1) / (n-1+h) is the retention against the synthetic WT;
    F sets the floor ratio through the first-release ratio; s sets the supply share by
    A_r = F**s, so the scorer's s equals the input to rounding."""
    wt = wt_series(N)
    w = wt / wt[0]
    n = np.arange(1, N + 1)
    R = 1. - D * (n - 1) / (n - 1 + h)
    if Rfun is not None:                      # custom curve, normalized so that R_1 = 1
        R = Rfun(n.astype(float)) / Rfun(np.array([1.]))[0]
    O = 1. if F is None else F * w[WIN].sum() / (R * w)[WIN].sum()
    a_ratio = 1. if F is None else F ** s
    aadc = 20. * w * a_ratio
    return dict(gross=wt[0] * O * R * w, peak_excess=np.full(N, peak), vda_offset=np.full(N, 50.),
                cda_offset=np.full(N, 2.), eda_offset=np.full(N, .01), aadc_cycle=aadc,
                dat_cycle=.5 * aadc, external_cycle=ext_frac * aadc, err=np.zeros(N),
                min_state=np.zeros(N))


def blocked_from(base, L, dP):
    c = {k: v.copy() for k, v in base.items()}
    c['gross'] = base['gross'] * (1 - L)
    c['peak_excess'] = base['peak_excess'] * (1 + dP)
    return c


def ideal_table():
    """Per-job generator arguments for a dataset on which every frozen claim is met."""
    T = {}
    dat = {1.5: dict(D=-.03, h=300, F=1.3), 1.25: dict(D=-.02, h=300, F=1.15), 1.: {},
           .9: dict(D=.08, h=500, F=.92), .75: dict(D=.25, h=400, F=.62),
           .6: dict(D=.40, h=400, F=.45), .5: dict(D=.55, h=300, F=.35),
           .25: dict(D=.80, h=300, F=.15)}
    for d, kw in dat.items():
        T[E.v0_dat(d)] = kw
    for phi, F in ((.9, .98), (.75, .96), (.6, .94), (.5, .92), (.25, .85)):
        T[E.v0_th(phi)] = dict(D=.02, h=800, F=F)
    for d in E.MATCHED_D:
        T[E.v0_matched(d)] = dict(D=.05, h=2000, F=.9)
    arms = {'F1': {'d0.75': dict(D=.3, h=300, F=.92), 'd0.5': dict(D=.5, h=300, F=.8)},
            'F2': {'d0.75': dict(D=.25, h=400, F=.63), 'd0.5': dict(D=.55, h=300, F=.36)},
            'F3': {'d0.75': dict(D=.3, h=300, F=.93), 'd0.5': dict(D=.5, h=300, F=.81)}}
    for arm, kw in arms.items():
        T[E.arm_jid(arm, 'wt')] = {}
        T[E.arm_jid(arm, 'd0.75')] = kw['d0.75']
        T[E.arm_jid(arm, 'd0.5')] = kw['d0.5']
        T[E.arm_jid(arm, 'phi0.75')] = dict(D=.02, h=800, F=.96)
    T[E.comp_jid(1.25)] = dict(D=.22, h=400, F=.70)
    T[E.comp_jid(1.5)] = dict(D=.2, h=300, F=.78)
    T[E.comp_jid(2.)] = dict(D=.18, h=300, F=.86)
    T[E.comp_jid('star')] = dict(D=.2, h=200, F=.74)
    for iv, curve in ((.5, dict(D=.25, h=100)), (3., dict(D=.35, h=600))):
        T[E.interval_jid(iv, 'wt')] = dict(N=N_SHORT)
        T[E.interval_jid(iv, 'd0.75')] = dict(N=N_SHORT, **curve)
        T[E.interval_jid(iv, 'd0.5')] = dict(N=N_SHORT, D=.5, h=100)
        T[E.interval_jid(iv, 'thstar0.75')] = dict(N=N_SHORT, D=.03, h=800)
    for v in E.VARIANT_NAMES:
        for name, kw in VAR_SYS:
            T[E.variant_jid(v, name)] = dict(kw)
    T[E.variant_jid('auto_amp_3', 'd0.75')] = dict(D=.25, h=400, F=.70)
    T[E.variant_jid('auto_amp_1.5', 'd0.75')] = dict(D=.25, h=400, F=.78)
    return T


def ideal_gates():
    return {g: dict(gate=g, passed=True, measured=0.)
            for g in ('1a', '1b', '1c', '1d', '2', '3', '4', '5', '6', '7', '8')}


def ideal_s0_rows():
    rows = [dict(jid=E.WT, drive_kind='1', m=1., ok=True, error='', clearance_half_s=1.0)]
    for jid, ratio in ((E.v0_dat(.75), 1.3), (E.v0_dat(.5), 1.8), (E.v0_th(.5), 1.0)):
        rows.append(dict(jid=jid, drive_kind='matched', m=1.2, ok=True, error='', clearance_half_s=ratio))
    return rows


def ideal_recovery_rows():
    """Recovery r(t) = 1 - exp(-t / tau): slower for the matched TH systems than for DAT."""
    out = {}
    for jid, tau in ((E.WT, 100.), (E.v0_dat(.75), 100.), (E.v0_dat(.5), 100.),
                     (E.v0_matched(.75), 400.), (E.v0_matched(.5), 400.)):
        g1 = float(synth_train(**ideal_table()[jid])['gross'][0])
        out[jid] = [dict(rest_s=t, gross=[g1 * (1 - math.exp(-t / tau))] + [g1] * 9) for t in E.PROBE_REST_S]
    return out


def ideal_results(table=None, remove=(), recovery=None, blocked=None):
    """run_job()-shaped results for the ideal table, including the blocked trains."""
    table = ideal_table() if table is None else table
    cols = {jid: synth_train(**kw) for jid, kw in table.items()}
    for form in E.BLOCK_FORMS:
        for b in E.BLOCK_B:
            for name, base in (('wt', E.WT), ('d0.75', E.v0_dat(.75))):
                L = {'wt': .35, 'd0.75': .40}[name] if b == .5 else .2 * b / .5
                cols[E.block_jid(form, b, name)] = (blocked or blocked_from)(cols[base], L, .3)
    recovery = ideal_recovery_rows() if recovery is None else recovery
    results = []
    for jid, c in cols.items():
        if jid in remove:
            continue
        results.append(dict(jid=jid, ok=True, error='', meta=dict(jid=jid), cols=c,
                            recovery=recovery.get(jid), seconds=0.))
    for jid in remove:
        results.append(dict(jid=jid, ok=False, error='synthetic failure', meta={}, cols=None,
                            recovery=None, seconds=0.))
    return results


def to_run(results, s0_rows=None, roots=None, gates=None, recovery=None):
    cols = {r['jid']: r['cols'] for r in results if r['ok']}
    failures = {r['jid']: r['error'] for r in results if not r['ok']}
    s0 = {(r['jid'], r['drive_kind']): r for r in (ideal_s0_rows() if s0_rows is None else s0_rows)}
    rec = {r['jid']: {row['rest_s']: row['gross'] for row in r['recovery']}
           for r in results if r['ok'] and r['recovery']}
    roots = roots or dict(phi_star={}, c_star=dict(c=1.37), m_star={}, errors={})
    return S.Run(cols, failures, s0, rec, roots, ideal_gates() if gates is None else gates)


def ideal_run(overrides=None, remove=(), **kw):
    table = ideal_table()
    table.update(overrides or {})
    results = ideal_results(table, remove=remove)
    return to_run(results, **kw)


def statuses(run):
    return {c.cid: c.status for c in S.score(run)['claims']}


def cell(run, cid, name_part, exact=False):
    claim = next(c for c in S.score(run)['claims'] if c.cid == cid)
    return next(x for x in claim.cells if (x.name == name_part if exact else name_part in x.name))


class ScorerPrimitives(unittest.TestCase):
    def test_retention_is_ratio_of_first_release_normalized_curves(self):
        wt = dict(gross=np.array([4., 2., 1.]))
        s = dict(gross=np.array([2., 1.5, .5]))
        self.assertTrue(np.allclose(S.retention_series(s, wt), [1., 1.5, 1.]))
        self.assertTrue(np.allclose(S.retention_series(wt, wt), 1.))

    def test_crossing_starts_at_pulse_11_and_none_is_infinite(self):
        R = np.ones(50)
        R[4] = .1                       # pulse 5 is inside the excluded window 1..10
        self.assertEqual(S.crossing(R, .9), math.inf)
        R[19] = .89
        self.assertEqual(S.crossing(R, .9), 20.)
        self.assertEqual(S.crossing(np.r_[np.ones(10), .5, 1.], .9), 11.)
        self.assertTrue(math.inf > 10 ** 9)

    def test_floor_metrics_recover_the_constructed_ratios(self):
        for F, s in ((.62, .82), (.4, .3), (1.2, .7)):
            wt = synth_train()
            sy = synth_train(D=.2, h=300, F=F, s=s)
            m = S.floor_metrics(sy, wt)
            self.assertAlmostEqual(m['F'], F, places=12)
            self.assertAlmostEqual(m['A_r'], F ** s, places=12)
            self.assertAlmostEqual(m['s'], s, places=9)
            self.assertAlmostEqual(m['lnF'], math.log(m['A_r']) - math.log(m['eps_r']), places=3)
            self.assertTrue(m['criterion'])

    def test_steady_floor_criterion_and_undefined_share(self):
        wt = synth_train()
        self.assertFalse(S.floor_metrics(synth_train(D=.2, h=300, F=.5, ext_frac=.02), wt)['criterion'])
        self.assertTrue(math.isnan(S.floor_metrics(synth_train(D=.2, h=300, F=.5, ext_frac=.02), wt)['s']))
        near = S.floor_metrics(synth_train(D=.0, h=300, F=1.002, s=.5), wt)
        self.assertTrue(near['criterion'])
        self.assertTrue(math.isnan(near['s']))

    def test_integer_ceiling_thresholds(self):
        self.assertEqual([S.ceil_frac(n, 9, 10) for n in (18, 20, 21, 22)], [17, 18, 19, 20])
        self.assertEqual([S.ceil_frac(n, 3, 4) for n in (18, 20, 21, 22)], [14, 15, 16, 17])

    def test_trapezoid_and_secant_exponent(self):
        self.assertAlmostEqual(S.trapezoid([0, 1, 3], [0, 2, 2]), 1 + 4, places=14)
        run = S.Run(dict(a=dict(gross=np.full(1000, .75 ** 1.5)), b=dict(gross=np.ones(1000))))
        self.assertAlmostEqual(S.secant_exponent(run, 'a', 'b'), 1.5, places=12)

    def test_recovery_area_uses_log10_time_trapezoid(self):
        g1 = 2.
        rec = {t: [g1 * .5] + [g1] * 9 for t in E.PROBE_REST_S}
        run = S.Run({'x': dict(gross=np.full(5, g1))}, recovery={'x': rec})
        self.assertAlmostEqual(S.recovery_area(run, 'x'), .5 * (math.log10(10800) - 1), places=12)

    def test_reference_of(self):
        self.assertEqual(S.reference_of('V0/d0.5'), 'V0/d1')
        self.assertEqual(S.reference_of('C/cstar'), 'V0/d1')
        self.assertEqual(S.reference_of('B/capacity_b0.5/wt'), 'V0/d1')
        self.assertEqual(S.reference_of('F3/d0.75'), 'F3/wt')
        self.assertEqual(S.reference_of('I0.5/d0.75'), 'I0.5/wt')
        self.assertEqual(S.reference_of('S/leak_x2/phi0.75'), 'S/leak_x2/wt')


class ScorerOnSyntheticArrays(unittest.TestCase):
    """Gate 8. Analytic arrays; every claim is flipped by a targeted change."""

    def test_the_ideal_dataset_meets_every_claim_and_survives(self):
        run = ideal_run()
        result = S.score(run)
        for c in result['claims']:
            self.assertEqual(c.status, S.MET, (c.cid, [(x.name, x.value, x.status, x.note) for x in c.cells]))
        self.assertEqual(result['outcome'], 'survived')
        self.assertEqual(result['surprises'], [])
        self.assertEqual(result['n_eval'], 22)
        self.assertEqual(len(result['claims']), 22)
        self.assertEqual(set(statuses(run)), set(S.PRIORS))

    def test_hand_checked_values_on_the_ideal_dataset(self):
        run = ideal_run()
        self.assertEqual(S.n_cross(run, E.v0_dat(.5), .9), 68.)
        self.assertEqual(S.n_cross(run, E.v0_dat(.6), .9), 135.)
        self.assertEqual(S.n_cross(run, E.v0_dat(.75), .9), 268.)
        self.assertEqual(S.n_cross(run, E.v0_dat(.9), .9), math.inf)
        self.assertAlmostEqual(S.R_at(run, E.v0_dat(.75), 300), 1 - .25 * 299 / 699, places=12)
        self.assertAlmostEqual(S.F_of(run, E.v0_dat(.75)), .62, places=12)
        self.assertAlmostEqual(cell(run, 'C5', 'supply share s (d=0.5)').value, .8, places=9)
        self.assertAlmostEqual(cell(run, 'C9a', 'capacity').value, .3, places=12)
        self.assertAlmostEqual(cell(run, 'C9b', 'capacity').value, .35, places=12)
        self.assertAlmostEqual(cell(run, 'C9c', 'competitive').value, .05, places=12)

    def test_scoring_is_deterministic_and_does_not_change_the_run(self):
        run = ideal_run()
        before = copy.deepcopy(run.cols)
        a, b = statuses(run), statuses(run)
        self.assertEqual(a, b)
        for jid in before:
            for k in before[jid]:
                self.assertTrue(np.array_equal(before[jid][k], run.cols[jid][k]))

    def test_c1_flat_step_or_missing_step_fails_the_claim_and_rejects(self):
        t = ideal_table()
        run = ideal_run({E.v0_dat(.6): t[E.v0_dat(.5)]})
        self.assertEqual(statuses(run)['C1'], S.NOT_MET)
        self.assertEqual(S.score(run)['outcome'], 'rejected')
        self.assertTrue(any('C1' in s for s in S.score(run)['surprises']))

    def test_c2_a_fade_for_gain_is_not_met(self):
        run = ideal_run({E.v0_dat(1.5): dict(D=.10, h=300, F=1.3)})
        self.assertEqual(statuses(run)['C2'], S.NOT_MET)
        self.assertEqual(S.score(run)['outcome'], 'rejected')

    def test_c3_ordering_cells(self):
        t = ideal_table()
        swapped = ideal_run({E.v0_dat(.5): t[E.v0_dat(.6)], E.v0_dat(.6): t[E.v0_dat(.5)]})
        self.assertEqual(cell(swapped, 'C3', 'n09(0.5) < n09(0.6)').status, S.NOT_MET)
        late = ideal_run({E.v0_dat(.5): dict(D=.5, h=800, F=.35)})
        self.assertEqual(cell(late, 'C3', 'n09(0.5)', exact=True).status, S.NOT_MET)
        self.assertEqual(statuses(late)['C3'], S.NOT_MET)
        self.assertEqual(S.score(late)['outcome'], 'rejected')
        both_none = ideal_run({E.v0_dat(.75): dict(D=.08, h=500, F=.8)})
        self.assertEqual(cell(both_none, 'C3', 'n09(0.75) < n09(0.9)').status, S.NOT_MET)
        self.assertEqual(cell(both_none, 'C4', 'n09(d=0.75)').status, S.NOT_MET)

    def test_c4_route_timing_gives_route_not_discriminated(self):
        run = ideal_run({E.v0_matched(.75): dict(D=.28, h=400, F=.85)})
        self.assertEqual(statuses(run)['C4'], S.NOT_MET)
        self.assertEqual(S.score(run)['outcome'], 'route')
        near = ideal_run({E.v0_matched(.6): dict(D=.4, h=800, F=.85)})
        self.assertEqual(cell(near, 'C4', 'TH*(0.6)').status, S.NOT_MET)

    def test_c5_criterion_failure_is_not_evaluable_and_low_share_is_not_met(self):
        bad = ideal_run({E.v0_dat(.5): dict(D=.55, h=300, F=.35, ext_frac=.02)})
        self.assertEqual(statuses(bad)['C5'], S.NOT_EVAL)
        low = ideal_run({E.v0_dat(.6): dict(D=.40, h=400, F=.45, s=.3)})
        self.assertEqual(statuses(low)['C5'], S.NOT_MET)
        self.assertAlmostEqual(cell(low, 'C5', 'supply share s (d=0.6)').value, .3, places=9)
        tiny = ideal_run({E.v0_dat(.6): dict(D=.0, h=400, F=1.002, s=.5)})
        self.assertEqual(statuses(tiny)['C5'], S.NOT_EVAL)

    def test_c6_and_c6n(self):
        self.assertEqual(statuses(ideal_run({E.arm_jid('F1', 'd0.75'): dict(D=.3, h=300, F=.80)}))['C6'], S.NOT_MET)
        self.assertEqual(statuses(ideal_run({E.arm_jid('F3', 'd0.75'): dict(D=.3, h=300, F=.84)}))['C6'], S.NOT_MET)
        self.assertEqual(statuses(ideal_run({E.arm_jid('F2', 'd0.75'): dict(D=.25, h=400, F=.65)}))['C6n'], S.NOT_MET)
        self.assertEqual(statuses(ideal_run({E.arm_jid('F2', 'd0.75'): dict(D=.25, h=400, F=.605)}))['C6n'], S.MET)

    def test_c7_early_phase_under_ablation(self):
        run = ideal_run({E.arm_jid('F1', 'd0.75'): dict(D=.1, h=300, F=.92)})
        self.assertEqual(statuses(run)['C7'], S.NOT_MET)
        self.assertEqual(S.score(run)['outcome'], 'conditional')
        self.assertTrue(any('C7' in n for n in S.score(run)['notes']))

    def test_c8a_persistence_conditional_and_vanishing_fade_rejects(self):
        mild = ideal_run({E.comp_jid('star'): dict(D=.1, h=200, F=.74)})
        self.assertEqual(statuses(mild)['C8a'], S.NOT_MET)
        self.assertEqual(S.score(mild)['outcome'], 'conditional')
        gone = ideal_run({E.comp_jid('star'): dict(D=.03, h=200, F=.74)})
        self.assertGreaterEqual(cell(gone, 'C8a', 'R300').value, .95)
        self.assertEqual(statuses(gone)['C1'], S.MET)
        self.assertEqual(S.score(gone)['outcome'], 'rejected')
        self.assertTrue(any('vanishes' in n for n in S.score(gone)['notes']))

    def test_c8a_late_fade_vanishing_alone_is_noted_and_does_not_reject(self):
        bump = lambda n: 1. - .12 * np.exp(-((n - 300.) / 150.) ** 2)       # dip near pulse 300, gone by 1000
        late = ideal_run({E.comp_jid('star'): dict(Rfun=bump, F=.74)})
        r300, r1000 = (cell(late, 'C8a', f'R{n}').value for n in (300, 1000))
        self.assertLess(r300, .9)
        self.assertGreaterEqual(r1000, .95)
        self.assertEqual(statuses(late)['C8a'], S.NOT_MET)
        result = S.score(late)
        self.assertEqual(result['outcome'], 'conditional')
        self.assertTrue(any('late fade vanished' in n for n in result['notes']))

    def test_c8b_steps_bracket_and_floor_level(self):
        flat = ideal_run({E.comp_jid(1.5): dict(D=.2, h=300, F=.702)})
        self.assertEqual(cell(flat, 'C8b', 'F(c=1.5) - F(c=1.25)').status, S.NOT_MET)
        low_star = ideal_run({E.comp_jid('star'): dict(D=.2, h=200, F=.69)})
        self.assertEqual(cell(low_star, 'C8b', 'largest fixed').status, S.NOT_MET)
        high_star = ideal_run({E.comp_jid('star'): dict(D=.2, h=200, F=.80)})
        self.assertEqual(cell(high_star, 'C8b', 'smallest fixed').status, S.NOT_MET)
        weak = ideal_run({E.comp_jid(2.): dict(D=.18, h=300, F=.79)})
        self.assertEqual(cell(weak, 'C8b', 'F(c=2)', exact=True).status, S.NOT_MET)
        self.assertEqual(cell(weak, 'C8b', 'F(c=2) - F(c=1.5)').status, S.MET)
        self.assertEqual(statuses(weak)['C8b'], S.NOT_MET)
        beyond = ideal_run(roots=dict(phi_star={}, c_star=dict(c=2.5), m_star={}, errors={}),
                           overrides={E.comp_jid('star'): dict(D=.18, h=300, F=.88)})
        self.assertEqual(cell(beyond, 'C8b', 'smallest fixed').status, S.MET)

    def test_c9_block_effects(self):
        def with_block(L_wt, dP, L_d):
            res = ideal_results()
            by = {r['jid']: r for r in res}
            by[E.block_jid('capacity', .5, 'wt')]['cols'] = blocked_from(by[E.WT]['cols'], L_wt, dP)
            by[E.block_jid('capacity', .5, 'd0.75')]['cols'] = blocked_from(by[E.v0_dat(.75)]['cols'], L_d, dP)
            return to_run(res)
        self.assertEqual(statuses(with_block(.35, .05, .40))['C9a'], S.NOT_MET)
        self.assertEqual(statuses(with_block(.15, .30, .20))['C9b'], S.NOT_MET)
        self.assertEqual(statuses(with_block(.35, .30, .60))['C9c'], S.NOT_MET)
        self.assertEqual(statuses(with_block(.35, .30, .40))['C9c'], S.MET)

    def test_c10_clearance_ranges_and_missing_s0(self):
        for jid, bad in ((E.v0_dat(.75), 1.5), (E.v0_dat(.5), 1.4), (E.v0_th(.5), 1.1)):
            rows = [dict(r) for r in ideal_s0_rows()]
            for r in rows:
                if r['jid'] == jid:
                    r['clearance_half_s'] = bad
            self.assertEqual(statuses(ideal_run(s0_rows=rows))['C10'], S.NOT_MET, jid)
        rows = [r for r in ideal_s0_rows() if r['jid'] != E.v0_dat(.5)]
        self.assertEqual(statuses(ideal_run(s0_rows=rows))['C10'], S.NOT_EVAL)
        rows = [dict(r) for r in ideal_s0_rows()]
        rows[1]['clearance_half_s'] = math.nan
        self.assertEqual(statuses(ideal_run(s0_rows=rows))['C10'], S.NOT_EVAL)

    def test_c11_recovery_ordering(self):
        res = ideal_results(recovery={})
        self.assertEqual(statuses(to_run(res))['C11'], S.NOT_EVAL)
        rec = ideal_recovery_rows()
        for t in rec[E.v0_matched(.75)]:
            t['gross'][0] *= 1.4
        res = ideal_results(recovery=rec)
        self.assertEqual(statuses(to_run(res))['C11'], S.NOT_MET)

    def test_c12_counts_use_integer_ceilings_and_need_18_evaluable_variants(self):
        names = list(E.VARIANT_NAMES)
        def weak(k):
            return {E.variant_jid(v, 'd0.75'): dict(D=.05, h=400, F=.62) for v in names[:k]}
        self.assertEqual(statuses(ideal_run(weak(2)))['C12a'], S.MET)          # 20 of 22 >= ceil(19.8) = 20
        self.assertEqual(statuses(ideal_run(weak(3)))['C12a'], S.NOT_MET)      # 19 of 22 < 20
        self.assertEqual(statuses(ideal_run(weak(3)))['C12b'], S.NOT_MET)
        gone = [E.variant_jid(v, 'wt') for v in names[-4:]]
        self.assertEqual(statuses(ideal_run(remove=gone))['C12a'], S.MET)      # N_eval = 18
        gone = [E.variant_jid(v, 'wt') for v in names[-5:]]
        run = ideal_run(remove=gone)
        for cid in ('C12a', 'C12b', 'C12d'):
            self.assertEqual(statuses(run)[cid], S.NOT_EVAL, cid)
        self.assertEqual(S.score(run)['n_eval'], 17)
        self.assertEqual(statuses(run)['C12c'], S.MET)           # needs only its own four arms

    def test_c12c_ladder_and_c12d_secant_ratio(self):
        flat = ideal_run({E.variant_jid('auto_amp_1.5', 'd0.75'): dict(D=.25, h=400, F=.702)})
        self.assertEqual(statuses(flat)['C12c'], S.NOT_MET)
        names = list(E.VARIANT_NAMES)
        def th_like(k):
            return {E.variant_jid(v, 'phi0.75'): dict(D=.25, h=400, F=.62) for v in names[:k]}
        self.assertEqual(statuses(ideal_run(th_like(5)))['C12d'], S.MET)       # 17 of 22 >= ceil(16.5) = 17
        self.assertEqual(statuses(ideal_run(th_like(6)))['C12d'], S.NOT_MET)   # 16 < 17

    def test_c13_interval_claims(self):
        fast_flat = ideal_run({E.interval_jid(.5, 'd0.75'): dict(N=N_SHORT, D=.05, h=100)})
        self.assertEqual(statuses(fast_flat)['C13a'], S.NOT_MET)
        self.assertEqual(statuses(fast_flat)['C13b'], S.NOT_MET)
        slow_early = ideal_run({E.interval_jid(3., 'd0.75'): dict(N=N_SHORT, D=.45, h=100)})
        self.assertEqual(statuses(slow_early)['C13c'], S.NOT_MET)
        late_fast = ideal_run({E.interval_jid(.5, 'd0.75'): dict(N=N_SHORT, D=.09, h=100)})
        self.assertEqual(cell(late_fast, 'C13c', '0.5 s').value, math.inf)
        self.assertEqual(statuses(late_fast)['C13c'], S.NOT_MET)

    def test_a_failed_job_makes_every_claim_that_needs_it_not_evaluable(self):
        run = ideal_run(remove=[E.v0_dat(.25)])
        st = statuses(run)
        self.assertEqual(st['C1'], S.NOT_EVAL)
        self.assertEqual(st['C3'], S.NOT_EVAL)
        self.assertEqual(st['C2'], S.MET)
        self.assertEqual(S.score(run)['outcome'], 'not_evaluable')
        gap = cell(run, 'C1', 'R300(d=0.5) - R300(d=0.25)')
        self.assertEqual(gap.status, S.NOT_EVAL)
        self.assertIn(E.v0_dat(.25), gap.note)
        t = ideal_table()
        mixed = ideal_run({E.v0_dat(.6): t[E.v0_dat(.5)]}, remove=[E.v0_dat(.25)])
        claim = next(c for c in S.score(mixed)['claims'] if c.cid == 'C1')
        self.assertEqual(claim.status, S.NOT_EVAL)                 # literal reading: a needed cell failed
        self.assertIn('NOT MET', claim.note)                        # but the NOT MET cell is reported
        self.assertEqual(S.score(mixed)['outcome'], 'not_evaluable')

    def test_a_train_that_breaks_acceptance_counts_as_failed(self):
        results = ideal_results()
        for r in results:
            if r['jid'] == E.v0_dat(.5):
                r['cols']['err'][3] = 2e-6
        self.assertEqual(statuses(to_run(results))['C1'], S.NOT_EVAL)
        results = ideal_results()
        for r in results:
            if r['jid'] == E.v0_dat(.5):
                r['cols']['min_state'][3] = -2e-9
        self.assertEqual(statuses(to_run(results))['C1'], S.NOT_EVAL)

    def test_a_missing_compensation_job_or_root_makes_its_claims_not_evaluable(self):
        run = ideal_run(remove=[E.comp_jid('star')])
        st = statuses(run)
        self.assertEqual((st['C8a'], st['C8b']), (S.NOT_EVAL, S.NOT_EVAL))
        self.assertEqual(S.score(run)['outcome'], 'conditional')
        no_root = ideal_run(roots=dict(phi_star={}, c_star=None, m_star={}, errors={}))
        st = statuses(no_root)
        self.assertEqual((st['C8a'], st['C8b']), (S.MET, S.NOT_EVAL))


class ScorerOnSyntheticArraysDecisionAndIO(unittest.TestCase):
    def fake(self, c8=(.8, .7), **st):
        claims = []
        for cid, _ in S.CLAIM_FUNCTIONS:
            status = st.get(cid, S.MET)
            if cid == 'C8a':
                cells = [S.Cell('R300', c8[0], '', status), S.Cell('R1000', c8[1], '', status)]
            else:
                cells = [S.Cell('x', None, '', status)]
            claims.append(S.Claim(cid, S.TEXT[cid], S.PRIORS[cid], cells))
        return claims

    def test_decision_table_rows_and_precedence(self):
        key = lambda **st: S.decide(self.fake(**st))[0]
        self.assertEqual(key(), 'survived')
        self.assertEqual(key(C1=S.NOT_MET), 'rejected')
        self.assertEqual(key(C2=S.NOT_MET), 'rejected')
        self.assertEqual(key(C3=S.NOT_MET), 'rejected')
        self.assertEqual(key(C1=S.NOT_MET, C2=S.NOT_EVAL), 'rejected')          # row 1 first
        self.assertEqual(key(C1=S.NOT_EVAL), 'not_evaluable')
        self.assertEqual(key(C3=S.NOT_EVAL, C4=S.NOT_MET), 'not_evaluable')      # row 2 before row 3
        self.assertEqual(key(C4=S.NOT_MET), 'route')
        self.assertEqual(key(C4=S.NOT_EVAL), 'route')
        self.assertEqual(key(C4=S.NOT_MET, C7=S.NOT_MET), 'route')               # row 3 before row 4
        for cid in ('C7', 'C8a', 'C12a', 'C13a'):
            self.assertEqual(key(**{cid: S.NOT_MET}), 'conditional', cid)
            self.assertEqual(key(**{cid: S.NOT_EVAL}), 'conditional', cid)
        for cid in ('C5', 'C6', 'C6n', 'C8b', 'C9a', 'C9b', 'C9c', 'C10', 'C11', 'C12b', 'C12c', 'C12d', 'C13b', 'C13c'):
            self.assertEqual(key(**{cid: S.NOT_MET}), 'survived', cid)           # descriptive claims only
        self.assertEqual(S.decide(self.fake())[1], S.REGISTRY['survived'])

    def test_vanishing_early_fade_rejects_at_the_frozen_threshold(self):
        self.assertEqual(S.decide(self.fake(c8=(.95, .7)))[0], 'rejected')
        self.assertEqual(S.decide(self.fake(c8=(.9499, .7)))[0], 'survived')
        self.assertEqual(S.decide(self.fake(c8=(.96, .5), C8a=S.NOT_MET))[0], 'rejected')
        notes = S.decide(self.fake(c8=(.8, .96), C8a=S.NOT_MET))[2]
        self.assertTrue(any('late fade vanished' in n for n in notes))

    def test_claim_status_rule_and_surprise_flags(self):
        mixed = S.Claim('X', '', .5, [S.Cell('a', 1, '', S.MET), S.Cell('b', 2, '', S.NOT_MET), S.Cell('c', 3, '', S.NOT_EVAL)])
        self.assertEqual(mixed.status, S.NOT_EVAL)
        self.assertIn('NOT MET', mixed.note)
        self.assertEqual(S.Claim('X', '', .5, [S.Cell('a', 1, '', S.MET)]).status, S.MET)
        self.assertEqual(S.Claim('X', '', .5, [S.Cell('a', 1, '', S.MET), S.Cell('b', 1, '', S.NOT_MET)]).status, S.NOT_MET)
        flagged = S.surprises(self.fake(C2=S.NOT_MET, C3=S.NOT_MET, C4=S.NOT_EVAL))
        self.assertEqual(len(flagged), 2)
        self.assertTrue(any(f.startswith('C2') for f in flagged))
        self.assertTrue(any(f.startswith('C4') for f in flagged))
        self.assertFalse(any(f.startswith('C3') for f in flagged))             # prior 0.60 < 0.75

    def test_priors_and_text_cover_the_22_frozen_claims(self):
        self.assertEqual(len(S.PRIORS), 22)
        self.assertEqual(set(S.PRIORS), set(S.TEXT))
        self.assertEqual(set(S.PRIORS), {c for c, _ in S.CLAIM_FUNCTIONS})

    def test_gate_enforcement(self):
        gates = ideal_gates()
        gates['5']['passed'] = False                                              # discrepancy only
        S.score(ideal_run(gates=gates))
        gates['4']['passed'] = False
        with self.assertRaises(S.GateFailure):
            S.score(ideal_run(gates=gates))
        gates = ideal_gates()
        del gates['8']
        with self.assertRaises(S.GateFailure):
            S.score(ideal_run(gates=gates))

    def test_files_round_trip_and_a_run_is_scored_once(self):
        results = ideal_results()
        roots = dict(phi_star={.75: dict(phi=.5), .6: dict(phi=.45), .5: dict(phi=.3)}, c_star=dict(c=1.37),
                     m_star={}, errors={})
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            gates = list(ideal_gates().values())
            RUN.write_run_files(tmp, results, roots, ideal_s0_rows(), gates)
            for name in ('pulses.npz', 'systems.csv', 'failures.csv', 'recovery.csv', 's0.csv', 'roots.json', 'gates.json'):
                self.assertTrue((tmp / name).exists(), name)
            loaded = S.Run.load(tmp)
            self.assertEqual(statuses(loaded), statuses(to_run(results)))
            self.assertEqual(S.score(loaded)['outcome'], 'survived')
            self.assertEqual(loaded.roots['phi_star'][.75]['phi'], .5)
            out = tmp / 'scored'
            out.mkdir()
            S.write_outputs(loaded, S.score(loaded), out)
            for name in ('claims.csv', 'cells.csv', 'metrics.csv', 'budgets.csv', 'verdict.json'):
                self.assertTrue((out / name).exists(), name)
            verdict = json.loads((out / 'verdict.json').read_text())
            self.assertEqual(verdict['outcome'], 'survived')
            with self.assertRaises(FileExistsError):
                S.write_outputs(loaded, S.score(loaded), out)
            with (out / 'claims.csv').open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 22)
            self.assertTrue(all(r['status'] == 'MET' for r in rows))

    def test_failures_survive_the_file_round_trip(self):
        results = ideal_results(remove=[E.v0_dat(.25)])
        with tempfile.TemporaryDirectory() as tmp:
            RUN.write_run_files(Path(tmp), results, dict(phi_star={}, c_star=dict(c=1.3), m_star={}, errors={}),
                                ideal_s0_rows(), list(ideal_gates().values()))
            loaded = S.Run.load(tmp)
            self.assertIn(E.v0_dat(.25), loaded.failures)
            self.assertEqual(S.score(loaded)['outcome'], 'not_evaluable')

    def test_metric_and_budget_tables_are_complete_for_the_ideal_run(self):
        run = ideal_run()
        rows = S.metrics_rows(run)
        self.assertEqual({r['jid'] for r in rows} >= {E.v0_dat(.75), 'S/leak_x2/d0.75', 'I3/d0.75'}, True)
        row = next(r for r in rows if r['jid'] == E.v0_dat(.75))
        self.assertAlmostEqual(row['F'], .62, places=12)
        self.assertEqual(row['n09'], 268.)
        budgets = S.budget_rows(run)
        self.assertEqual(len(budgets), 16 * len(S.BUDGET_WINDOWS))


if __name__ == '__main__':
    unittest.main()
