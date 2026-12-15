"""The Phase 0.7 scorer on synthetic arrays, written before any model output was scored.

Verification only: the arrays are made up, so no benchmark value computed from the model is asserted here.
"""
import csv
import json
import math
import tempfile
import unittest
from pathlib import Path

from experiments.phase07 import constants as K
from experiments.phase07 import score as S


def labels():
    return dict(pulse=[f'w={w:g};P={p:g}' for w, p in K.PULSES], kplus=[f'm={m:g}' for m in K.KPLUS_M],
                block=[f'b={b:g};t={t:g}' for b, t in K.BLOCKS])


REST = ('E', 'TISSUE', 'CATAB', 'DOPAC', 'HVA', 'KTOT')


def synthetic(ratios=None, per_cell=None, arms=None):
    """Long-format rows: the control is 1 in every quantity; an arm is `ratios[(arm, key)]` times the control
    (default 1), `per_cell[(arm, key, bath, variant)]` overriding one cell."""
    ratios, per_cell = ratios or {}, per_cell or {}
    arms = arms or [a for a in K.ARMS]
    lab = labels()
    keys = [('rest', '', q, q) for q in REST]
    keys += [('pulse', v, q, k) for v in lab['pulse'] for q, k in (('G', 'G'), ('peak', 'PEAK'), ('tau', 'TAU'))]
    keys += [('kplus', v, 'F1', 'F1') for v in lab['kplus']]
    keys += [('block', v, 'FOLD', 'FOLD') for v in lab['block']]
    rows = []
    for arm in ['ref'] + [a for a in arms if a != 'ref']:
        for bath in K.BATHS:
            for kind, variant, quantity, key in keys:
                r = 1.0 if arm == 'ref' else per_cell.get((arm, key, bath, variant), ratios.get((arm, key), 1.0))
                rows.append(dict(arm=arm, bath=bath, kind=kind, variant=variant, quantity=quantity, value=r))
    return rows


def claim_rows(rows):
    idx = S.index([{**r, 'bath': str(r['bath']), 'value': str(r['value'])} for r in rows])
    arms = {a: (s['prep'], s['P']) for a, s in K.ARMS.items() if s['prep'] != 'ref'}
    return idx, S.claim_rows(idx, arms)


def status(rows, arm, claim):
    return S.primary_status(rows, arm, claim)


class ScorerOnSyntheticArrays(unittest.TestCase):
    def test_bands_are_closed_intervals_and_nan_is_not_evaluable(self):
        for lo, hi in ((1.411806, 2.098986), (0.0, 0.99)):
            self.assertEqual(S.status_of(lo, lo, hi), 'MET')
            self.assertEqual(S.status_of(hi, lo, hi), 'MET')
            self.assertEqual(S.status_of(hi + 1e-9, lo, hi), 'NOT MET')
            self.assertEqual(S.status_of(lo - 1e-9, lo, hi), 'NOT MET')
        self.assertEqual(S.status_of(math.nan, 0, 1), 'NOT EVALUABLE')
        self.assertEqual(S.status_of(None, 0, 1), 'NOT EVALUABLE')

    def test_a_claim_value_is_the_ratio_of_the_arm_to_the_control(self):
        _, rows = claim_rows(synthetic({('datJ', 'E'): 1.7, ('datJ', 'G'): 0.5}))
        st, v = status(rows, 'datJ', 'J1')
        self.assertAlmostEqual(v, 1.7)
        self.assertEqual(st, 'MET')
        self.assertEqual(status(rows, 'datJ', 'J2')[0], 'MET')
        self.assertEqual(status(rows, 'datJ', 'J3')[0], 'NOT MET')    # CATAB ratio 1 is below its band

    def test_claims_are_evaluated_only_on_their_preparation(self):
        _, rows = claim_rows(synthetic())
        self.assertEqual(status(rows, 'datJ', 'R1')[0], 'NOT EVALUABLE')
        self.assertEqual(status(rows, 'datID70', 'J1')[0], 'NOT EVALUABLE')
        self.assertEqual(status(rows, 'datK', 'K1')[0], 'NOT MET')
        self.assertEqual(status(rows, 'datJ', 'K1')[0], 'NOT EVALUABLE')

    def test_q1_wording_covers_the_four_cases(self):
        cases = {(True, True): (1.7, 0.5), (True, False): (1.7, 0.9), (False, True): (1.2, 0.5), (False, False): (1.2, 0.9)}
        for key, (e, g) in cases.items():
            idx, rows = claim_rows(synthetic({('datJ', 'E'): e, ('datJ', 'G'): g}))
            self.assertEqual(S.decisions(rows, idx)['Q1']['outcome'], K.Q1_WORDING[key])

    def test_q2_confirms_the_gap_only_when_no_arm_meets_both(self):
        idx, rows = claim_rows(synthetic({('datJ', 'E'): 1.7, ('datJ', 'G'): 0.9, ('datJ_D2a', 'E'): 1.2, ('datJ_D2a', 'G'): 0.5}))
        self.assertEqual(S.decisions(rows, idx)['Q2']['outcome'], K.Q2_CONFIRMED)
        idx, rows = claim_rows(synthetic({('datJ_comp', 'E'): 1.7, ('datJ_comp', 'G'): 0.5}))
        d = S.decisions(rows, idx)['Q2']
        self.assertTrue(d['outcome'].startswith(K.Q2_NOT_CONFIRMED))
        self.assertEqual(d['arms_meeting_both'], ['datJ_comp'])

    def test_q3_names_the_arm_with_the_most_claims_and_lists_ties(self):
        idx, rows = claim_rows(synthetic({('datJ_D2a', 'E'): 1.7, ('datJ_D2a', 'CATAB'): 1.7, ('datJ_D2a', 'TISSUE'): 0.8,
                                          ('datJ', 'TISSUE'): 0.8}))
        q3 = S.decisions(rows, idx)['Q3']
        self.assertEqual(q3['leaders'], ['datJ_D2a'])
        self.assertEqual(q3['arms']['datJ_D2a']['met'], ['J1', 'J3', 'J6'])
        self.assertEqual(q3['arms']['datJ']['met'], ['J6'])

    def test_q4_and_q5_rows_follow_the_count_of_held_out_rat_claims(self):
        base = {('datID70', 'E'): 1.3, ('datID70', 'TISSUE'): 0.85, ('datID70', 'F1'): 1.0, ('datID70', 'FOLD'): 0.9,
                ('datID70', 'KTOT'): 0.7}
        expected = [(base, 'P-i', 4), ({**base, ('datID70', 'FOLD'): 1.01}, 'P-ii', 3),
                    ({**base, ('datID70', 'FOLD'): 1.01, ('datID70', 'E'): 1.0}, 'P-ii', 2),
                    ({**base, ('datID70', 'FOLD'): 1.01, ('datID70', 'E'): 1.0, ('datID70', 'F1'): 2.0}, 'P-iii', 1)]
        for ratios, row, n in expected:
            idx, rows = claim_rows(synthetic(ratios))
            d = S.decisions(rows, idx)
            self.assertEqual(d['Q5']['row'], row)
            self.assertEqual(d['Q5']['n_held_met'], n)
            self.assertIn('sustained release untested', d['Q5']['status_text'])
            self.assertEqual(d['Q4']['arms']['datID70']['R5'], 'MET')     # structural, not counted

    def test_r5_is_structural_and_never_counted_in_the_row(self):
        idx, rows = claim_rows(synthetic({('datID70', 'KTOT'): 1.2}))
        d = S.decisions(rows, idx)
        self.assertEqual(d['Q4']['arms']['datID70']['R5'], 'NOT MET')
        self.assertEqual(K.CLAIMS['R5']['cls'], 'STRUCT')
        self.assertNotIn('R5', K.HELD_RAT)

    def test_surprises_use_the_priors_and_only_the_primary_arms(self):
        # J1 prior 0.03: MET is a surprise; J3 prior 0.85: NOT MET is a surprise; a non-primary arm is not examined
        _, rows = claim_rows(synthetic({('datJ', 'E'): 1.7, ('datJ_D2a', 'E'): 1.7, ('datJ', 'CATAB'): 1.0}))
        found = {(r['arm'], r['claim']) for r in S.surprises(rows)}
        self.assertIn(('datJ', 'J1'), found)
        self.assertIn(('datJ', 'J3'), found)
        self.assertNotIn(('datJ_D2a', 'J1'), found)

    def test_applicability_flags_a_status_that_changes_with_a_variant(self):
        pulse = labels()['pulse'][3]
        _, rows = claim_rows(synthetic({('datJ', 'G'): 0.5}, per_cell={('datJ', 'G', 10.0, pulse): 0.9}))
        app = S.applicability(rows)
        self.assertIn('datJ:J2', app)
        self.assertEqual(app['datJ:J2']['primary'], 'MET')
        self.assertTrue(any('bath 10' in d for d in app['datJ:J2']['differs_in']))
        self.assertNotIn('datJ:J1', app)

    def test_the_primary_cell_is_unique_per_arm_and_claim(self):
        _, rows = claim_rows(synthetic())
        for arm in ('datJ', 'datK', 'datID70'):
            for claim in K.CLAIMS:
                n = [r for r in rows if r['arm'] == arm and r['claim'] == claim and r['primary']]
                self.assertLessEqual(len(n), 1)

    def test_files_are_written_and_a_failed_gate_stops_the_scorer(self):
        rows = synthetic({('datJ', 'E'): 1.5})
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / 'run'
            run.mkdir()
            with open(run / 'observables.csv', 'w', newline='') as f:
                w = csv.DictWriter(f, fieldnames=['arm', 'bath', 'kind', 'variant', 'quantity', 'value'])
                w.writeheader()
                w.writerows(rows)
            with open(run / 'systems.csv', 'w', newline='') as f:
                w = csv.DictWriter(f, fieldnames=['arm', 'bath', 'unreachable'])
                w.writeheader()
                w.writerow(dict(arm='datID70_comp', bath=1.0, unreachable='target outside bracket'))
            (run / 'gates.json').write_text(json.dumps([dict(gate='1', passed=True)]))
            S.write_all(run)
            for name in ('claims.csv', 'arms.csv', 'surprises.csv', 'verdict.json', 'score_manifest.json'):
                self.assertTrue((run / name).exists(), name)
            verdict = json.loads((run / 'verdict.json').read_text())
            self.assertIn('datID70_comp@1', verdict['unreachable'])
            with open(run / 'claims.csv', newline='') as f:
                comp = [r for r in csv.DictReader(f) if r['arm'] == 'datID70_comp' and r['primary'] == 'True' and r['claim'] == 'R1']
            self.assertEqual(comp[0]['status'], 'NOT EVALUABLE')
            (run / 'gates.json').write_text(json.dumps([dict(gate='1', passed=False)]))
            with self.assertRaises(SystemExit):
                S.write_all(run, out=Path(td) / 'out2')

    def test_claim_table_matches_the_frozen_structure(self):
        self.assertEqual(set(K.CLAIMS), {'J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'K1', 'R1', 'R2', 'R3', 'R4', 'R5'})
        for spec in K.CLAIMS.values():
            self.assertLess(spec['lo'], spec['hi'])
            self.assertGreaterEqual(spec['prior'], 0.0)
            self.assertLessEqual(spec['prior'], 1.0)
        self.assertEqual(len(K.ARMS), 15)
        self.assertEqual(K.PRIMARY_ARM, {'J': 'datJ', 'K': 'datK', 'R': 'datID70'})


if __name__ == '__main__':
    unittest.main()
