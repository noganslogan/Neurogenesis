"""Phase 0.6 scorer tests on synthetic arrays (gate 8) and on the run-file round trip.

These tests support a numerical claim only: the scorer applies the rules printed in
experiments/phase06/PROTOCOL.md to arrays it is given. No model output enters them, and no benchmark claim
value computed from the model is asserted anywhere in the Phase 0.6 tests.

    python -m unittest tests.test_phase06_score -v
"""
import json
import math
import tempfile
import unittest
from pathlib import Path

from experiments.phase06 import protocol_constants as K
from experiments.phase06 import score as S

MS = ('20', '40', '80', '160', '320', '640')


def info(arm='x', family='C4', cls='d', mode='ext', mapping='P', ext=True, n_solves=0, n_severity=0, n_params=8,
         groups=('exo',), has_dat=False, grid_family='', without_dat='', dat_mult=math.nan, unreachable=''):
    return dict(arm=arm, bath=1., family=family, cls=cls, mode=mode, mapping=mapping, ext=ext, ext_params=None,
                n_solves=n_solves, n_severity=n_severity, n_params=n_params, groups=groups, has_dat=has_dat,
                grid_family=grid_family, without_dat=without_dat, unreachable=unreachable, dat_mult=dat_mult)


def summ(v41=1., f=(0.56, 0.56, 0.56, 0.56), g=(1., 1., 1., 1.), ebar=None, v0=80.):
    return dict(V0=v0, resid=0., V_pre=[1., 1., 1., v41], G=list(g), F=list(f),
                Ebar=None if ebar is None else list(ebar), V_end=[1., 1., 1., 1.], err=0., minimum=1.)


def targets_cell(ext=True, drive='80', mapping='P'):
    """A cell whose conditions sit exactly on the printed targets at one drive multiplier."""
    eb = (1., .8, .6, .5) if ext else None
    c = summ(v41=0.805, f=(.56, .8, 1., .87), g=(1., 1., 1., 1.), ebar=eb, v0=80.)
    i = summ(v41=1.0, f=(.61, .5, .5, .44), g=(1., .9, .8, .7), ebar=eb, v0=80. * (1.2485 if mapping == 'P' else .5618))
    r = summ(v41=1.0, f=(.54, .6, .6, .57), g=(1., 1., 1., 1.), ebar=eb,
             v0=80. * (1.0888 if mapping == 'P' else .7186))
    obs = {}
    for m in MS:
        if m == drive:
            obs[m] = {'C': c, 'I': i, 'R0.25': r, 'R0.5': r, 'R0.75': r}
        else:
            far = summ(v41=0.30, f=(.56, .56, .56, .56), ebar=eb)
            obs[m] = {k: far for k in ('C', 'I', 'R0.25', 'R0.5', 'R0.75')}
    return dict(arm='x', bath=1., period=120., status='ok', reason='', obs=obs,
                calib={m: {k: dict(status='ok') for k in obs[m]} for m in MS}, failures=[])


def scored_stub(aid, family, cls, T, P, mode='ext', has_dat=False, dat_mult=math.nan, met=(), grid_family='',
                without_dat=''):
    """A scored-arm record with the fields the ranking and decision rules read."""
    inf = info(arm=aid, family=family, cls=cls, mode=mode, ext=cls != 'REF', n_params=P, has_dat=has_dat,
               dat_mult=dat_mult, grid_family=grid_family, without_dat=without_dat)
    claims = {c: dict(claim=c, status=S.MET if c in met else S.NOT_MET, cls='HELD', counted=True, value=1.,
                      band=(0., 2.)) for c in S.ALL_CLAIMS}
    return dict(status='OK', info=inf, T=T, P=P, T_lam={lam: T - lam * P for lam in K.PENALTY_GRID}, claims=claims,
                m_cal=80., mkey='80', rkey='R0.5', H=math.nan)


class ScorerOnSyntheticArrays(unittest.TestCase):
    """Gate 8: every rule of the scorer on arrays whose answer is known by construction."""

    # ------------------------------------------------------------------ bands and boundaries
    def test_bands_are_closed_intervals(self):
        b = (0.61, 0.84)
        self.assertTrue(S.inside(0.61, b))
        self.assertTrue(S.inside(0.84, b))
        self.assertFalse(S.inside(0.6099999, b))
        self.assertFalse(S.inside(0.8400001, b))
        self.assertFalse(S.inside(math.nan, b))
        self.assertTrue(S.inside(5., K.BANDS['K6c']))

    def test_sem_bands_follow_the_frozen_rule_from_the_data(self):
        self.assertEqual(S.sem_bands_from_data(), {k: K.BANDS[k] for k in S.D_OF})

    def test_strict_reading_bands_are_narrower_and_centred(self):
        sem, sd = S.bands('SEM'), S.bands('SD19')
        for claim in list(S.D_OF) + ['K7', 'K7R']:
            self.assertGreater(sd[claim][1] - sd[claim][0], 0.)
            self.assertLessEqual(sd[claim][1] - sd[claim][0], sem[claim][1] - sem[claim][0] + 1e-12, claim)
        for claim in ('K6', 'K6c', 'K8', 'K12', 'K13'):
            self.assertEqual(sd[claim], sem[claim])
        with self.assertRaises(ValueError):
            S.bands('other')

    # ------------------------------------------------------------------ drive rule R2
    def test_drive_picks_the_closest_multiplier(self):
        cell = targets_cell(drive='160')
        self.assertEqual(S.calibrate_drive(cell)[0], '160')

    def test_drive_tie_goes_to_the_smaller_multiplier(self):
        obs = {m: {'C': summ(v41=v)} for m, v in zip(MS, (0.755, 0.855, 0.2, 0.2, 0.2, 0.2))}
        self.assertEqual(S.calibrate_drive(dict(obs=obs))[0], '20')
        obs = {m: {'C': summ(v41=v)} for m, v in zip(MS, (0.2, 0.2, 0.2, 0.2, 0.855, 0.755))}
        self.assertEqual(S.calibrate_drive(dict(obs=obs))[0], '320')

    def test_drive_ignores_missing_controls(self):
        obs = {m: {'C': None} for m in MS}
        obs['40'] = {'C': summ(v41=0.5)}
        self.assertEqual(S.calibrate_drive(dict(obs=obs))[0], '40')
        self.assertIsNone(S.calibrate_drive(dict(obs={m: {'C': None} for m in MS}))[0])

    # ------------------------------------------------------------------ claims on the printed targets
    def test_every_claim_is_met_on_the_printed_targets(self):
        inf = info(cls='d', n_params=8)
        r = S.score_arm(inf, targets_cell(), S.bands('SEM'))
        self.assertEqual(r['status'], 'OK')
        self.assertEqual(r['m_cal'], 80.)
        for c in S.counted_claims(inf):
            self.assertEqual(r['claims'][c]['status'], S.MET, c)
        self.assertEqual(r['T'], 14)
        self.assertEqual(S.counted_claims(inf).__len__(), 14)

    def test_reference_arm_has_thirteen_counted_claims_and_k12_not_representable(self):
        inf = info(family='C1', cls='REF', mode='grid', ext=False, n_params=3, groups=('dat',))
        self.assertEqual(len(S.counted_claims(inf)), 13)
        cell = targets_cell(ext=False)
        r = S.score_arm(inf, cell, S.bands('SEM'))
        self.assertEqual(r['claims']['K12']['status'], S.NOT_REP)
        self.assertNotIn('K12', S.counted_claims(inf))
        self.assertEqual(r['claims']['K13']['cls'], 'STRUCT')
        self.assertFalse(r['claims']['K13']['counted'])

    def test_k13_not_applicable_to_extension_arms(self):
        r = S.score_arm(info(), targets_cell(), S.bands('SEM'))
        self.assertEqual(r['claims']['K13']['status'], S.NOT_APP)

    def test_a_target_arm_counts_the_aggregate_claims(self):
        inf = info(family='C3', cls='REF', mode='R1', ext=False, mapping='A', n_solves=1, n_params=3,
                   groups=('load',))
        counted = S.counted_claims(inf)
        self.assertIn('K1A', counted)
        self.assertIn('K11A', counted)
        self.assertNotIn('K1', counted)
        self.assertNotIn('K11', counted)
        r = S.score_arm(inf, targets_cell(ext=False, mapping='A'), S.bands('SEM'))
        self.assertEqual(r['claims']['K1A']['status'], S.MET)
        self.assertEqual(r['claims']['K11A']['status'], S.MET)
        self.assertEqual(r['claims']['K1']['status'], S.NOT_MET)          # reported, not counted
        self.assertFalse(r['claims']['K1']['counted'])

    def test_one_claim_moved_outside_its_band_is_not_met(self):
        cell = targets_cell()
        cell['obs']['80']['C'] = summ(v41=0.805, f=(.56, .8, 1., .70), ebar=(1., .8, .6, .5))   # K4 = 1.25
        r = S.score_arm(info(cls='d'), cell, S.bands('SEM'))
        self.assertEqual(r['claims']['K4']['status'], S.NOT_MET)
        self.assertAlmostEqual(r['claims']['K4']['value'], .70 / .56)
        met = sum(v['status'] == S.MET for k, v in r['claims'].items() if v['counted'])
        self.assertEqual(r['T'], met)
        self.assertLess(r['T'], 14)

    # ------------------------------------------------------------------ missing data
    def test_unreachable_calibration_is_not_met_and_failure_is_not_evaluable(self):
        cell = targets_cell()
        cell['obs']['80']['I'] = None
        cell['calib']['80']['I'] = dict(status='unreachable')
        r = S.score_arm(info(), cell, S.bands('SEM'))
        for c in ('K1', 'K2', 'K5', 'K6c', 'K7', 'K8'):
            self.assertEqual(r['claims'][c]['status'], S.NOT_MET, c)
        self.assertEqual(r['claims']['K4']['status'], S.MET)
        cell['calib']['80']['I'] = dict(status='ok')
        r = S.score_arm(info(), cell, S.bands('SEM'))
        for c in ('K1', 'K2', 'K5', 'K6c', 'K7', 'K8'):
            self.assertEqual(r['claims'][c]['status'], S.NOT_EVAL, c)
        self.assertEqual(r['n_not_eval'], 6 + 1)       # K12 needs I as well

    def test_unreachable_arm_has_no_score(self):
        r = S.score_arm(info(unreachable='target outside bounds'), dict(status='unreachable', obs={}), S.bands('SEM'))
        self.assertEqual(r['status'], 'UNREACHABLE')

    def test_no_control_run_means_no_drive(self):
        cell = targets_cell()
        for m in MS:
            cell['obs'][m]['C'] = None
        self.assertEqual(S.score_arm(info(), cell, S.bands('SEM'))['status'], 'NO DRIVE')

    # ------------------------------------------------------------------ r* selection (R3)
    def test_r_star_prefers_most_claims_then_closest_to_half_then_smaller(self):
        cell = targets_cell()
        good = cell['obs']['80']['R0.5']
        bad = summ(v41=1.0, f=(.54, .5, .5, .54), ebar=(1., .8, .6, .5), v0=80. * 2.)
        cell['obs']['80'].update({'R0.25': bad, 'R0.5': good, 'R0.75': bad})
        self.assertEqual(S.select_r(info(), cell, '80', S.bands('SEM'))[0], 'R0.5')
        cell['obs']['80'].update({'R0.25': good, 'R0.5': bad, 'R0.75': good})
        self.assertEqual(S.select_r(info(), cell, '80', S.bands('SEM'))[0], 'R0.25')   # tie, equally far, smaller
        cell['obs']['80'].update({'R0.25': bad, 'R0.5': bad, 'R0.75': bad})
        self.assertEqual(S.select_r(info(), cell, '80', S.bands('SEM'))[0], 'R0.5')    # nothing met, closest to 0.5
        cell['obs']['80'].update({'R0.25': bad, 'R0.5': good, 'R0.75': good})
        self.assertEqual(S.select_r(info(), cell, '80', S.bands('SEM'))[0], 'R0.5')

    # ------------------------------------------------------------------ totals, penalties, held-out score
    def test_penalized_totals_and_held_out_score(self):
        inf = info(cls='d', n_params=8)
        r = S.score_arm(inf, targets_cell(), S.bands('SEM'))
        self.assertEqual(r['P'], 8)
        for lam in K.PENALTY_GRID:
            self.assertAlmostEqual(r['T_lam'][lam], 14 - lam * 8)
        self.assertEqual(r['H'], 1.)
        self.assertEqual(r['H_n'], 5)                        # K1, K6c, K7, K7R, K12 are HELD for sub-arm d
        inf_b = info(cls='b')
        self.assertEqual(S.claim_class(inf_b, 'K4'), 'FIT')
        self.assertEqual(S.claim_class(inf_b, 'K8'), 'DERIVED')
        cell = targets_cell()
        cell['obs']['80']['I'] = summ(v41=2.0, f=(.61, .5, .5, .44), ebar=(1., .8, .6, .5), v0=80. * 1.2485)
        r = S.score_arm(inf, cell, S.bands('SEM'))
        self.assertEqual(r['claims']['K7']['status'], S.NOT_MET)
        self.assertEqual(r['claims']['K6c']['status'], S.MET)
        self.assertAlmostEqual(r['H'], 4 / 5)                 # K1, K6c, K7R, K12 met; K7 not

    def test_claim_classes_follow_the_frozen_table(self):
        ref = info(family='C1', cls='REF', mode='grid', ext=False)
        a = info(cls='a')
        d = info(cls='d')
        self.assertEqual([S.claim_class(ref, c) for c in ('K2', 'K3', 'K4', 'K5', 'K8', 'K12')],
                         ['HELD', 'HELD', 'HELD', 'HELD', 'HELD', 'NR'])
        self.assertEqual([S.claim_class(a, c) for c in ('K2', 'K3', 'K4', 'K5', 'K8', 'K12')],
                         ['FIT', 'FIT', 'HELD', 'HELD', 'HELD', 'HELD'])
        self.assertEqual([S.claim_class(d, c) for c in ('K2', 'K3', 'K4', 'K5', 'K8', 'K12')],
                         ['FIT', 'FIT', 'FIT', 'FIT', 'DERIVED', 'HELD'])
        for c in ('K6', 'K9', 'K10', 'K11'):
            self.assertEqual(S.claim_class(d, c), 'FIT')
        for c in ('K6c', 'K7', 'K7R'):
            self.assertEqual(S.claim_class(d, c), 'HELD')
        solved = info(family='C2', cls='REF', mode='R1', ext=False, n_solves=1)
        self.assertEqual(S.claim_class(solved, 'K1'), 'FIT')
        self.assertEqual(S.claim_class(ref, 'K1'), 'HELD')
        solved_a = info(family='C2', cls='REF', mode='R1', ext=False, n_solves=1, mapping='A')
        self.assertEqual(S.claim_class(solved_a, 'K1A'), 'FIT')
        self.assertEqual(S.claim_class(solved_a, 'K1'), 'HELD')

    # ------------------------------------------------------------------ ranking
    def test_best_severity_of_a_grid_family_ties_to_lowest_p_then_first(self):
        scored = {
            'datx0.75': scored_stub('datx0.75', 'C1', 'REF', 5, 3, mode='grid', grid_family='dat'),
            'datx0.6': scored_stub('datx0.6', 'C1', 'REF', 7, 3, mode='grid', grid_family='dat'),
            'datx0.5': scored_stub('datx0.5', 'C1', 'REF', 7, 3, mode='grid', grid_family='dat'),
            'thx0.5': scored_stub('thx0.5', 'C2', 'REF', 4, 3, mode='grid', grid_family='th'),
            'xd': scored_stub('xd', 'C4', 'd', 9, 8)}
        reps = S.representatives(scored)
        self.assertEqual(sorted(reps), ['datx0.6', 'thx0.5', 'xd'])

    def test_q2_robustly_best_depends_on_penalty_and_ties(self):
        reps = {'a': scored_stub('a', 'C4', 'd', 10, 8), 'b': scored_stub('b', 'C2', 'REF', 6, 3, mode='R1'),
                'c': scored_stub('c', 'C3', 'REF', 5, 3, mode='R1')}
        res = S.q2(reps)
        self.assertEqual(res['per_lambda']['0']['classes'], ['C4'])
        self.assertEqual(res['per_lambda']['1']['classes'], ['C2'])          # 10 - 8 = 2 < 6 - 3 = 3
        self.assertTrue(res['verdict'].startswith('depends on the penalty'))
        reps = {'a': scored_stub('a', 'C4', 'd', 12, 8), 'b': scored_stub('b', 'C2', 'REF', 6, 3, mode='R1')}
        self.assertEqual(S.q2(reps)['verdict'], 'robustly best: C4')
        reps = {'a': scored_stub('a', 'C4', 'd', 6, 3), 'b': scored_stub('b', 'C2', 'REF', 6, 3, mode='R1')}
        self.assertTrue(S.q2(reps)['verdict'].startswith('not distinguished'))
        reps = {'a': scored_stub('a', 'C4', 'd', 6, 3), 'b': scored_stub('b', 'C2', 'REF', 5.6, 3, mode='R1')}
        self.assertTrue(S.q2(reps)['verdict'].startswith('not distinguished'))           # within 0.5 claims
        reps = {'a': scored_stub('a', 'C4', 'd', 6, 3), 'b': scored_stub('b', 'C2', 'REF', 5.4, 3, mode='R1')}
        self.assertEqual(S.q2(reps)['verdict'], 'robustly best: C4')

    def test_q3_dat_sufficiency_and_necessity(self):
        e = ('K4', 'K5', 'K7', 'K9', 'K10')
        scored = {
            'datx0.5': scored_stub('datx0.5', 'C1', 'REF', 3, 3, mode='grid', has_dat=True, dat_mult=.5,
                                   met=('K4', 'K5')),
            'datx1.5': scored_stub('datx1.5', 'C1', 'REF', 3, 3, mode='grid', has_dat=True, dat_mult=1.5, met=e),
            'xd_s1800_p3600': scored_stub('xd_s1800_p3600', 'C4', 'd', 9, 8, met=e),
            'dat0.5+xd': scored_stub('dat0.5+xd', 'C5', 'd', 10, 9, mode='combo', has_dat=True, dat_mult=.5, met=e,
                                     without_dat='xd_s1800_p3600')}
        res = S.q3(scored)
        self.assertEqual(res['sufficient_by_endpoint']['E1'], ['datx0.5', 'datx1.5'])
        self.assertEqual(res['sufficient_by_endpoint_insufficiency_arms']['E3'], [])
        self.assertEqual(res['sufficient_jointly'], ['datx1.5'])
        pair = res['pairs'][0]
        self.assertEqual(pair['without'], 'xd_s1800_p3600')
        self.assertFalse(pair['necessary'])              # +1 claim, +1 parameter: 0.0 < 1 - 1 at lambda = 1
        self.assertAlmostEqual(pair['diff']['0'], 1.)
        self.assertAlmostEqual(pair['diff']['1'], 0.)

    def test_ng_h5_decision_rows_and_never_falsified(self):
        e = ('K4', 'K5', 'K7', 'K9', 'K10')
        base = {'datx0.5': scored_stub('datx0.5', 'C1', 'REF', 3, 3, mode='grid', has_dat=True, dat_mult=.5)}
        res = S.ng_h5_status(base, S.q3(base))
        self.assertEqual(res['row'], 'ii')
        self.assertIn('Inconclusive', res['status'])
        part = {'dat0.5+xd': scored_stub('dat0.5+xd', 'C5', 'd', 10, 9, mode='combo', has_dat=True, dat_mult=.5,
                                         met=('K4', 'K5'), without_dat='xd')}
        part['xd'] = scored_stub('xd', 'C4', 'd', 9, 8)
        self.assertEqual(S.ng_h5_status(part, S.q3(part))['row'], 'iii')
        full = {'dat0.5+xd': scored_stub('dat0.5+xd', 'C5', 'd', 10, 9, mode='combo', has_dat=True, dat_mult=.5,
                                         met=e, without_dat='xd'),
                'xd': scored_stub('xd', 'C4', 'd', 9, 8)}
        res = S.ng_h5_status(full, S.q3(full))
        self.assertEqual(res['row'], 'iii')                # +1 claim, +1 parameter: not better at lambda = 1
        full['dat0.5+xd'] = scored_stub('dat0.5+xd', 'C5', 'd', 18, 9, mode='combo', has_dat=True, dat_mult=.5,
                                        met=e, without_dat='xd')
        res = S.ng_h5_status(full, S.q3(full))
        self.assertEqual(res['row'], 'i')
        gain = {'datx1.5': scored_stub('datx1.5', 'C1', 'REF', 3, 3, mode='grid', has_dat=True, dat_mult=1.5, met=e)}
        self.assertEqual(S.ng_h5_status(gain, S.q3(gain))['row'], 'ii')             # a gain arm is not DDRI
        for r in (res, S.ng_h5_status(base, S.q3(base))):
            self.assertNotIn('Falsified', r['status'])

    def test_q1_reproduced_only_if_k4_and_k6_are_met(self):
        inf = info(arm='control', family='REF0', cls='REF', mode='control', ext=False, n_params=1, groups=())
        cell = dict(obs={m: {'C': summ(v41=.3, f=(.56, .56, .56, .56))} for m in MS})
        cell['obs']['80'] = {'C': summ(v41=.805, f=(.56, .56, .56, .56))}
        r = S.score_control(inf, cell, S.bands('SEM'))
        self.assertEqual(r['claims']['K6']['status'], S.MET)
        self.assertEqual(r['claims']['K4']['status'], S.NOT_MET)
        self.assertEqual(r['claims']['K5']['status'], S.NOT_EVAL)
        self.assertEqual(r['claims']['K9']['status'], S.NOT_EVAL)
        self.assertTrue(S.q1(r)['outcome'].startswith('Not reproduced'))
        cell['obs']['80'] = {'C': summ(v41=.805, f=(.56, .8, 1., .87))}
        self.assertEqual(S.q1(S.score_control(inf, cell, S.bands('SEM')))['outcome'], 'Reproduced')

    # ------------------------------------------------------------------ surprises
    def test_surprise_rule_uses_the_frozen_priors(self):
        r = S.score_arm(info(cls='d'), targets_cell(), S.bands('SEM'))
        # on the printed targets the held-out K1 of an extension arm is MET against a prior of 0.01
        self.assertEqual([x['claim'] for x in S.surprises({'x': r})], ['K1'])
        ref = info(family='C1', cls='REF', mode='grid', ext=False, n_params=3, groups=('dat',))
        cell = targets_cell(ext=False)
        rr = S.score_arm(ref, cell, S.bands('SEM'))
        found = {(s['claim'], s['direction']) for s in S.surprises({'ref': rr})}
        self.assertIn(('K4', 'expected not met, met'), found)       # prior 0.02, MET
        self.assertIn(('K5', 'expected not met, met'), found)
        self.assertNotIn(('K2', 'expected met, not met'), found)
        cell['obs']['80']['C'] = summ(v41=.805, f=(.56, .56, .56, .56))
        rr = S.score_arm(ref, cell, S.bands('SEM'))
        found = {(s['claim'], s['direction']) for s in S.surprises({'ref': rr})}
        self.assertNotIn(('K4', 'expected not met, met'), found)

    def test_prior_is_none_for_calibration_targets(self):
        d = info(cls='d')
        self.assertIsNone(S.prior_of(d, 'K4'))
        self.assertEqual(S.prior_of(info(cls='a'), 'K4'), 0.02)
        self.assertIsNone(S.prior_of(info(family='C2', cls='REF', mode='R1', ext=False, n_solves=1), 'K1'))
        self.assertEqual(S.prior_of(info(family='C1', cls='REF', mode='grid', ext=False), 'K1'), 0.01)

    # ------------------------------------------------------------------ scenarios and rescue
    def test_restoration_pattern_needs_all_four_claims(self):
        inf = info(cls='d')
        c = summ(v41=.805, f=(.56, .8, 1., .87), v0=80.)
        r_ok = summ(v41=1.0, f=(.54, .6, .6, .57), v0=80. * 1.0888)
        res = S.restoration_pattern(inf, c, r_ok, S.bands('SEM'))
        self.assertTrue(res['reproduces'])
        r_all = summ(v41=.805, f=(.56, .8, 1., .87), v0=80.)               # everything normalized
        res = S.restoration_pattern(inf, c, r_all, S.bands('SEM'))
        self.assertFalse(res['reproduces'])
        self.assertEqual(res['claims']['K9']['status'], S.NOT_MET)

    def test_rescue_fractions_degeneracy_and_undefined(self):
        c = summ(v41=.8, f=(.5, .5, .5, .8))
        i = summ(v41=1.0, f=(.5, .5, .5, .4))
        full = summ(v41=.8, f=(.5, .5, .5, .8))
        part = summ(v41=.95, f=(.5, .5, .5, .45))
        fr = S.rescue_fractions(c, i, full, False)
        self.assertAlmostEqual(fr['F41'], 1.)
        self.assertAlmostEqual(fr['V41'], 1.)
        self.assertTrue(S.full_rescue(fr))
        fr2 = S.rescue_fractions(c, i, part, False)
        self.assertAlmostEqual(fr2['F41'], (.45 / .5 - .4 / .5) / (.8 / .5 - .4 / .5))
        self.assertFalse(S.full_rescue(fr2))
        same = summ(v41=.8, f=(.5, .5, .5, .4))
        undefined = S.rescue_fractions(summ(v41=.8, f=(.5, .5, .5, .4)), summ(v41=.81, f=(.5, .5, .5, .4)), same, False)
        self.assertIsNone(undefined['V41'])
        self.assertIsNone(undefined['F41'])
        self.assertIsNone(S.full_rescue(undefined))
        self.assertTrue(S.degenerate(dict(F41=1., V41=0.), dict(F41=.85, V41=.1)))
        self.assertFalse(S.degenerate(dict(F41=1., V41=0.), dict(F41=.7, V41=.1)))
        self.assertTrue(S.degenerate(dict(F41=1., V41=None), dict(F41=.9, V41=.1)))
        self.assertIsNone(S.degenerate(dict(F41=None), dict(F41=None)))

    def test_extension_rescue_uses_event_counts(self):
        c = summ(v41=.8, f=(.5, .5, .5, .8), ebar=(1., 1., 1., .5))
        i = summ(v41=.8, f=(.5, .5, .5, .4), ebar=(1., 1., 1., .9))
        fr = S.rescue_fractions(c, i, c, True)
        self.assertEqual(sorted(fr), ['E41', 'F41', 'V41'])
        self.assertAlmostEqual(fr['E41'], 1.)
        self.assertIsNone(fr['V41'])

    # ------------------------------------------------------------------ applicability and priors table
    def test_priors_table_and_endpoint_definition_match_the_protocol(self):
        self.assertEqual(S.ENDPOINTS, {'E1': ('K4',), 'E2': ('K5',), 'E3': ('K7',), 'E4': ('K9', 'K10')})
        self.assertEqual(K.PRIORS['K9']['d'], 0.70)
        self.assertEqual(K.PRIORS['K13']['REF'], 0.90)
        self.assertEqual(S.PRIMARY, (1., 120.))


class ScorerFiles(unittest.TestCase):
    """The round trip of the run files and the end-to-end writer on a tiny synthetic run."""

    def make_run(self, tmp):
        from experiments.phase06 import run as R
        tmp = Path(tmp)
        arms = [('control', 'REF0', 'REF', 'control', ''), ('datx0.5', 'C1', 'REF', 'grid', '{"dat": 0.5}'),
                ('xd', 'C4', 'd', 'ext', '')]
        systems, cells = [], {}
        for bath in K.BATH_GRID:
            for aid, family, cls, mode, lesion in arms:
                ext = '{"sub": "d", "q": 1.0, "pore": true, "tau_p": 3600.0, "tau_s": 1800.0, "kappa_I": 1.0, "a_I": 1.0}' \
                    if cls == 'd' else ''
                systems.append(dict(arm=aid, bath=bath, family=family, cls=cls, mode=mode, mapping='P',
                                    lesion=lesion or '{}', ext=ext, n_solves=0, n_severity=int(mode == 'grid'),
                                    n_params=8 if ext else 3, groups='exo' if ext else ('dat' if lesion else ''),
                                    has_dat='1' if lesion else '0', dat_mult=.5 if lesion else '',
                                    grid_family='dat' if mode == 'grid' else '', without_dat='', unreachable='',
                                    store_target='', store_ratio=1.))
                for period in K.PERIOD_PRIMARY, K.PERIOD_ALT:
                    cell = targets_cell(ext=bool(ext))
                    if cls == 'REF':
                        for m in MS:
                            for k in cell['obs'][m]:
                                cell['obs'][m][k] = dict(cell['obs'][m][k], Ebar=None)
                    cell.update(arm=aid, bath=bath, period=period)
                    for m in MS:
                        for k, s in cell['obs'][m].items():
                            s['resid'] = 1e-9
                    cell['calib'] = {m: {k: dict(status='ok', eps=0.1, x0=.2, F1=.56, F41=1.5, message='')
                                         for k in cell['obs'][m]} for m in MS}
                    cells[(aid, bath, period)] = cell
        R.write_csv(tmp / 'systems.csv', systems)
        R.write_csv(tmp / 'schedules.csv', R.schedule_rows(cells))
        R.write_csv(tmp / 'calibrations.csv', R.calibration_rows(cells))
        R.write_csv(tmp / 'failures.csv', [dict(arm='', bath='', period='', m='', cond='', error='none')],
                    ['arm', 'bath', 'period', 'm', 'cond', 'error'])
        (tmp / 'gates.json').write_text(json.dumps(self.gates()))
        return cells

    @staticmethod
    def gates(failed=(), failed_frozen=('2b',)):
        """A gate record: `failed` did not pass at the recorded tolerance, `failed_frozen` only at the frozen one."""
        names = ('8', '1a', '2a', '2b', '3a', '3b', '1b', '4', '5', '6-Radau', '7')
        return [dict(gate=g, name='synthetic', passed=g not in failed, measured=0., tolerance=1.,
                     frozen_tolerance=1., passed_frozen=g not in failed and g not in failed_frozen, detail='')
                for g in names]

    def test_round_trip_is_lossless(self):
        with tempfile.TemporaryDirectory() as tmp:
            cells = self.make_run(tmp)
            back, systems = S.read_cells(tmp)
            self.assertEqual(len(systems), 9)
            a = cells[('xd', 1., 120.)]['obs']['80']['C']
            b = back[('xd', 1., 120.)]['obs']['80']['C']
            for k in ('V0', 'V_pre', 'G', 'F', 'Ebar', 'V_end'):
                self.assertEqual(a[k], b[k], k)
            self.assertIsNone(back[('datx0.5', 1., 120.)]['obs']['80']['C']['Ebar'])
            self.assertEqual(back[('xd', 1., 120.)]['calib']['80']['I']['status'], 'ok')

    def test_a_failed_gate_stops_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_run(tmp)
            (Path(tmp) / 'gates.json').write_text(json.dumps(self.gates(failed=('3a',))))
            with self.assertRaises(SystemExit) as cm:
                S.write_all(tmp)
            self.assertIn('3a', str(cm.exception))
            self.assertFalse((Path(tmp) / 'verdict.json').exists())

    def test_a_run_without_its_gate_record_is_not_scored(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_run(tmp)
            (Path(tmp) / 'gates.json').unlink()
            with self.assertRaises(SystemExit):
                S.write_all(tmp)
            self.assertFalse((Path(tmp) / 'claims.csv').exists())

    def test_a_gate_that_passed_only_at_an_adopted_tolerance_is_scored_and_listed(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_run(tmp)
            (Path(tmp) / 'gates.json').write_text(json.dumps(self.gates(failed_frozen=('2b', '3b'))))
            self.assertEqual(S.write_all(tmp), 0)
            man = json.loads((Path(tmp) / 'score_manifest.json').read_text())
            self.assertEqual(man['gates_failed'], [])
            self.assertEqual(man['gates_failed_at_frozen_tolerance'], ['2b', '3b'])
            self.assertIn('gates.json', man['inputs'])

    def test_end_to_end_writer_on_synthetic_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_run(tmp)
            self.assertEqual(S.write_all(tmp), 0)
            for name in ('arms.csv', 'claims.csv', 'observables.csv', 'severity_table.csv', 'scenarios.csv',
                         'rescue.csv', 'robustness.csv', 'surprises.csv', 'verdict.json', 'score_manifest.json'):
                self.assertTrue((Path(tmp) / name).exists(), name)
            v = json.loads((Path(tmp) / 'verdict.json').read_text())
            self.assertEqual(v['primary_cell'], dict(bath=1., period=120.))
            self.assertIn('Q2', v['primary'])
            self.assertEqual(v['primary']['Q1']['outcome'], 'Not reproduced (control facilitation, K4)'
                             if v['primary']['Q1']['K4']['status'] != 'MET' else 'Reproduced')
            # the synthetic DAT grid arm sits on the printed targets, so it meets E1 to E4 by construction
            self.assertEqual(v['primary']['NG_H5']['row'], 'i')


if __name__ == '__main__':
    unittest.main()
