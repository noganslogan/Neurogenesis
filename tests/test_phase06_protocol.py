"""Checks that the frozen constants, the protocol text, the provenance table and the evidence record agree.

Verification of internal consistency only: a pass says the numbers in experiments/phase06/protocol_constants.py
are the numbers printed in experiments/phase06/PROTOCOL.md and follow the stated band rule from the
evidence record. It supports no biological claim.
"""
import csv
import math
import re
import unittest
from pathlib import Path

from experiments.phase06 import protocol_constants as K
from experiments.phase06 import reference_data as rd

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = (ROOT / 'experiments/phase06/PROTOCOL.md').read_text(encoding='utf-8')
EVIDENCE = ROOT / 'evidence/phase06'


def tsv(name):
    with (EVIDENCE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def table_rows(text, first_cell_pattern):
    """Rows of markdown tables whose first cell matches the pattern, as lists of stripped cells."""
    rows = []
    for line in text.splitlines():
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if re.fullmatch(first_cell_pattern, cells[0]):
            rows.append(cells)
    return rows


def parse_band(text):
    text = text.strip()
    m = re.fullmatch(r'at least ([0-9.]+)', text)
    if m:
        return float(m.group(1)), math.inf
    m = re.fullmatch(r'([0-9.]+) to ([0-9.]+)', text)
    if m:
        return float(m.group(1)), float(m.group(2))
    raise ValueError(text)


class FrozenText(unittest.TestCase):
    def test_grids_and_schedule_in_text(self):
        self.assertIn('20, 40, 80, 160, 320, 640', PROTOCOL.replace('**', ''))
        for text in ('0.75, 0.6, 0.5, 0.4, 0.25', '1.25, 1.5', '0.25, 0.5, 0.75, 1.25, 1.5, 2',
                     '1.5, 2, 4, 8', '0.5, 0.75, 1.5, 2', '0.5, 2, 4', '120 s (primary)', '125 s'):
            self.assertIn(text, PROTOCOL)
        self.assertEqual(K.M_GRID, (20., 40., 80., 160., 320., 640.))
        self.assertEqual((K.PERIOD_PRIMARY, K.PERIOD_ALT, K.STIM_S, K.N_STIM), (120., 125., 5., 4))
        self.assertEqual(K.BATH_GRID, (1., 10., 100.))
        self.assertIn('1, 10, 100', PROTOCOL)

    def test_extension_constants_in_text(self):
        flat = PROTOCOL.replace('**', '')
        self.assertIn('τ_s ∈ {300, 1800} s', flat)
        self.assertIn('τ_p ∈ {900, 3600, 14400} s', flat)
        self.assertIn('κ_h ∈ {0.25, 0.5, 2}', flat)
        self.assertIn('a ∈ {1, 4}', flat)
        self.assertEqual(K.TAU_S_GRID, (300., 1800.))
        self.assertEqual(K.TAU_P_GRID, (900., 3600., 14400.))
        self.assertEqual(K.KAPPA_H_GRID, (0.25, 0.5, 2.))
        self.assertEqual(K.AVAIL_SLOW, (1., 4.))
        self.assertEqual((K.TAU_S_CENTRAL, K.TAU_P_CENTRAL), (1800., 3600.))
        self.assertIn('[−5, 5]', flat)
        self.assertEqual(K.EPS_BOUNDS, (-5., 5.))

    def test_scenario_constants_in_text(self):
        flat = PROTOCOL.replace('**', '')
        self.assertIn('T_obs = 0.25, 0.5, 1, 2, 4, 8, 24 h', flat)
        self.assertIn('τ_param = 2, 6, 12, 24, 48, 96 h', flat)
        self.assertEqual(K.T_OBS_H, (0.25, 0.5, 1., 2., 4., 8., 24.))
        self.assertEqual(K.TAU_PARAM_H, (2., 6., 12., 24., 48., 96.))
        self.assertEqual(K.OBSERVE_H, 24.)
        self.assertEqual(K.R_INTERIOR, (0.25, 0.5, 0.75))
        self.assertEqual(K.RESTORATION_GRID, (0., 0.25, 0.5, 0.75, 1.))
        self.assertIn('at least 0.8', flat)
        self.assertEqual(K.RESCUE_FULL, 0.8)

    def test_penalty_and_ties_in_text(self):
        flat = PROTOCOL.replace('**', '')
        self.assertIn('0, 0.25, 0.5, 1', flat)
        self.assertEqual(K.PENALTY_GRID, (0., 0.25, 0.5, 1.))
        self.assertIn('0.5 claims', flat)
        self.assertEqual(K.TIE_CLAIMS, 0.5)

    def test_family_bounds_in_text(self):
        rows = table_rows(PROTOCOL, r'Bounds on the multiplier')
        self.assertEqual(len(rows), 1)
        cells = rows[0][1:]
        self.assertEqual(cells, ['0.05 to 4', '1 to 16', '0.1 to 4', '0.1 to 16', '0.1 to 16', '0.05 to 1'])
        printed = dict(zip(('th', 'auto', 'vmat', 'km', 'leak', 'dat'), (parse_band(c) for c in cells)))
        self.assertEqual(printed, K.FAMILY_BOUNDS)

    def test_targets_in_text(self):
        flat = PROTOCOL.replace('**', '')
        for text in ('1.2485', '0.5618', '1.5536', '0.7213', '1.0556', '0.56 (C), 0.61 (I), 0.54 (R)'):
            self.assertIn(text, flat)


class Bands(unittest.TestCase):
    def test_every_band_is_printed_in_the_claim_table(self):
        rows = table_rows(PROTOCOL, r'\*\*K[0-9A-Za-z]+\*\*( \(E[0-9]\))?')
        printed = {}
        for cells in rows:
            claim = re.match(r'\*\*(K[0-9A-Za-z]+)\*\*', cells[0]).group(1)
            printed[claim] = parse_band(cells[2])
        self.assertEqual(set(printed), set(K.BANDS))
        for claim, band in K.BANDS.items():
            self.assertEqual(printed[claim], band, claim)

    def test_data_claim_lists(self):
        self.assertEqual(len(K.DATA_CLAIMS), 14)
        self.assertEqual(len(K.DATA_CLAIMS_A), 14)
        self.assertNotIn('K13', K.DATA_CLAIMS)
        self.assertIn('K1A', K.DATA_CLAIMS_A)
        self.assertIn('K11A', K.DATA_CLAIMS_A)
        self.assertEqual(set(K.DATA_CLAIMS) | {'K1A', 'K11A', 'K13'}, set(K.BANDS))

    def test_resolved_bands_follow_the_two_se_rule(self):
        d = {r['id']: r for r in rd.derived('SEM')}

        def two_se(rid):
            v, se = d[rid]['value'], d[rid]['se']
            return round(v - 2 * se, 2), round(v + 2 * se, 2)

        for claim, rid in (('K1A', 'D20'), ('K2', 'D08'), ('K3', 'D09'), ('K4', 'D10'), ('K5', 'D11'),
                           ('K9', 'D14'), ('K10', 'D12'), ('K11', 'D05'), ('K11A', 'D21')):
            lo, hi = two_se(rid)
            self.assertAlmostEqual(K.BANDS[claim][0], lo, places=2, msg=claim)
            self.assertAlmostEqual(K.BANDS[claim][1], hi, places=2, msg=claim)
        # K1 keeps the 2 SE upper end and clips the lower end to exclude the null
        self.assertAlmostEqual(K.BANDS['K1'][1], two_se('D04')[1], places=2)
        self.assertGreater(K.BANDS['K1'][0], 1.0)
        # K8 is 0.72 plus two standard errors of D11; K7 is 1 +/- 2 sqrt(2) times the relative error of one IVIEC mean
        self.assertAlmostEqual(K.BANDS['K8'][1], round(0.72 + 2 * d['D11']['se'], 2), places=2)
        m = rd.load()
        rel = float(m['W05']['pm']) / rd.val(m, 'W05')
        half = 2 * math.sqrt(2) * rel
        self.assertAlmostEqual(K.BANDS['K7'][0], round(1 - half, 2), places=2)
        self.assertAlmostEqual(K.BANDS['K7'][1], round(1 + half, 2), places=2)

    def test_bands_contain_their_data_points(self):
        d = {r['id']: r['value'] for r in rd.derived('SEM')}
        for claim, rid in (('K1', 'D04'), ('K1A', 'D20'), ('K2', 'D08'), ('K3', 'D09'), ('K4', 'D10'),
                           ('K5', 'D11'), ('K9', 'D14'), ('K10', 'D12'), ('K11', 'D05'), ('K11A', 'D21')):
            lo, hi = K.BANDS[claim]
            self.assertTrue(lo <= d[rid] <= hi, claim)
        self.assertFalse(K.BANDS['K1'][0] <= 1.0 <= K.BANDS['K1'][1])    # the null is excluded
        self.assertFalse(K.BANDS['K4'][0] <= 1.0 <= K.BANDS['K4'][1])
        self.assertFalse(K.BANDS['K5'][0] <= 1.0 <= K.BANDS['K5'][1])
        self.assertTrue(K.BANDS['K10'][0] <= 1.0 <= K.BANDS['K10'][1])   # replete cells: no significant change
        lo, hi = K.BANDS['K6']
        self.assertLess(hi, 1.0)
        self.assertGreaterEqual(lo, 0.659)                               # derived lower bound D22
        self.assertTrue(lo < K.K6_CENTRE < hi)
        self.assertAlmostEqual(K.K6_CENTRE, (lo + hi) / 2, places=2)


class DataInputs(unittest.TestCase):
    def test_fraction_inputs_match_the_measurement_rows(self):
        m = rd.load()
        for cond, rid1, rid4 in (('C', 'W07', 'W08'), ('I', 'W09', 'W10'), ('R', 'W11', 'W12')):
            self.assertAlmostEqual(K.FRACTION_1[cond], rd.val(m, rid1) / 100., places=9)
            self.assertAlmostEqual(K.FRACTION_4[cond], rd.val(m, rid4) / 100., places=9)
            self.assertAlmostEqual(K.F4_OVER_F1[cond], rd.val(m, rid4) / rd.val(m, rid1), places=4)

    def test_content_and_aggregate_targets(self):
        d = {r['id']: r['value'] for r in rd.derived('SEM')}
        self.assertAlmostEqual(K.CONTENT_RATIO['I'], d['D04'], places=4)
        self.assertAlmostEqual(K.CONTENT_RATIO['R'], d['D05'], places=4)
        self.assertAlmostEqual(K.AGGREGATE_RATIO['I'], d['D20'], places=4)
        self.assertAlmostEqual(K.AGGREGATE_RATIO['R'], d['D21'], places=4)
        self.assertEqual(K.TARGET_P['I'], K.CONTENT_RATIO['I'])
        self.assertEqual(K.TARGET_A['I'], K.AGGREGATE_RATIO['I'])
        m = rd.load()
        self.assertEqual((K.N_RATIO_A['I'], K.N_RATIO_A['R']), (rd.val(m, 'W13') / 100., rd.val(m, 'W14') / 100.))


class Priors(unittest.TestCase):
    def test_priors_table_matches_constants(self):
        rows = table_rows(PROTOCOL, r'K[0-9A-Za-z]+')
        printed = {}
        for cells in rows:
            if len(cells) == 6 and all(re.fullmatch(r'[0-9.]+|–', c) for c in cells[1:]):
                printed[cells[0]] = [None if c == '–' else float(c) for c in cells[1:]]
        self.assertEqual(set(printed), set(K.PRIORS))
        for claim, row in K.PRIORS.items():
            self.assertEqual(printed[claim], [row[c] for c in ('REF', 'a', 'b', 'c', 'd')], claim)

    def test_priors_are_probabilities(self):
        for claim, row in K.PRIORS.items():
            for cls, p in row.items():
                self.assertTrue(p is None or 0. <= p <= 1., (claim, cls))
        self.assertEqual(set(K.PRIORS), set(K.BANDS))


class ProvenanceTable(unittest.TestCase):
    def test_columns_and_ids(self):
        rows = tsv('protocol_inputs.tsv')
        self.assertGreaterEqual(len(rows), 27)
        ids = [r['id'] for r in rows]
        self.assertEqual(len(ids), len(set(ids)))
        for r in rows:
            for col in ('input', 'value', 'source_locator', 'evidence_class', 'applicability'):
                self.assertTrue(r[col].strip(), (r['id'], col))

    def test_referenced_rows_exist(self):
        known = {r['id'] for r in tsv('wang2022_measurements.tsv')}
        known |= {r['id'] for r in tsv('wang2022_derived.tsv')}
        known |= {r['id'] for r in tsv('pc12_applicability.tsv')}
        for r in tsv('protocol_inputs.tsv'):
            for token in re.findall(r'\b(?:[WQPD]\d\d|A\d\d)\b', r['source_locator'] + ' ' + r['applicability']):
                self.assertIn(token, known, (r['id'], token))

    def test_every_grid_in_the_table_is_a_constant(self):
        text = ' '.join(r['value'] for r in tsv('protocol_inputs.tsv'))
        self.assertIn('20, 40, 80, 160, 320, 640', text)
        self.assertIn('900, 3600, 14400', text)
        self.assertIn('300, 1800', text)
        self.assertIn('0.25, 0.5, 2', text)


if __name__ == '__main__':
    unittest.main()
