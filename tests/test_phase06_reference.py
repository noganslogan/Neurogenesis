"""Tests of the Phase 0.6 reference-data record (evidence/phase06) and its checker.

Verification only: these tests check transcription consistency, algebra and reproducibility of
derived tables. They say nothing about the biology of iron deficiency.
"""
import csv
import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

from experiments.phase06 import reference_data as R

ROOT = Path(__file__).resolve().parents[1]


def load_tool():
    spec = importlib.util.spec_from_file_location('verify_wang2022', ROOT / 'tools/verify_wang2022.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class MeasuredTable(unittest.TestCase):
    def setUp(self):
        self.rows = R.load()

    def test_ids_unique_and_statuses_known(self):
        with R.MEASURED.open(encoding='utf-8', newline='') as f:
            ids = [r['id'] for r in csv.DictReader(f, delimiter='\t')]
        self.assertEqual(len(ids), len(set(ids)))
        for row in self.rows.values():
            self.assertTrue(row['status'].startswith('printed in text'), row['id'])
            self.assertTrue(row['source_locator'], row['id'])
            self.assertTrue(row['evidence_class'], row['id'])

    def test_numeric_rows_parse_and_positive(self):
        for rid in list(R.SCA1.values()) + list(R.IVIEC0.values()) + list(R.FRAC.values()):
            self.assertGreater(R.val(self.rows, rid), 0)
            self.assertGreater(R.err(self.rows, rid), 0)

    def test_fraction_of_release_is_the_ratio_of_printed_means_within_error(self):
        # Document claim: the printed 1st-stimulation fraction equals SCA/IVIEC within its own error.
        for c in R.CONDITIONS:
            a, sa = R.val(self.rows, R.SCA1[c]), R.err(self.rows, R.SCA1[c])
            b, sb = R.val(self.rows, R.IVIEC0[c]), R.err(self.rows, R.IVIEC0[c])
            r, sr = R.ratio(a, sa, b, sb)
            printed = R.val(self.rows, R.FRAC[(c, 1)])
            self.assertLess(abs(100 * r - printed), math.hypot(100 * sr, R.err(self.rows, R.FRAC[(c, 1)])))

    def test_the_four_stimulation_schedule_facts(self):
        self.assertIn('5 s', self.rows['P03']['value'])
        self.assertIn('every 2 min', self.rows['P04']['value'])
        self.assertIn('24 h', self.rows['P02']['value'])

    def test_source_record_is_consistent_with_checker(self):
        src = json.loads((ROOT / 'evidence/phase06/wang2022_source.json').read_text(encoding='utf-8'))
        self.assertEqual(len(src['retrieval']['sha256_of_downloaded_html']), 64)
        self.assertEqual(src['citation']['doi'], '10.1002/anie.202200716')
        self.assertIn('CC BY-NC-ND', src['license']['statement_in_source'].replace('Creative Commons Attribution-NonCommercial-NoDerivs 4.0 License (', '').replace(')', '') or 'CC BY-NC-ND')
        self.assertTrue(src['read_status']['not_read'])


class Algebra(unittest.TestCase):
    def test_ratio_and_difference(self):
        r, s = R.ratio(6., .6, 3., .3)
        self.assertAlmostEqual(r, 2.)
        self.assertAlmostEqual(s, 2. * math.hypot(.1, .1))
        d, sd = R.difference(5., 3., 2., 4.)
        self.assertEqual((d, sd), (3., 5.))

    def test_restoration_fraction_is_one_when_replete_equals_control(self):
        q, _ = R.restoration(i=2., si=.1, r=1., sr=.1, c=1., sc=.1)
        self.assertAlmostEqual(q, 1.)
        q, _ = R.restoration(i=2., si=.1, r=2., sr=.1, c=1., sc=.1)
        self.assertAlmostEqual(q, 0.)

    def test_sd_reading_is_smaller_by_root_n(self):
        m = R.load()
        self.assertAlmostEqual(R.err(m, 'W07', 'SD19'), R.err(m, 'W07', 'SEM') / math.sqrt(19))


class DerivedTable(unittest.TestCase):
    def test_committed_derived_table_regenerates_exactly(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'derived.tsv'
            R.write(out)
            self.assertEqual(out.read_text(encoding='utf-8'), R.DERIVED.read_text(encoding='utf-8'))

    def test_pinned_values_quoted_in_the_evidence_document(self):
        rows = {r['id']: r for r in R.derived('SEM')}
        self.assertAlmostEqual(rows['D04']['value'], 1.2485, places=4)
        self.assertAlmostEqual(rows['D06']['value'], 1.3209, places=4)
        self.assertAlmostEqual(rows['D10']['value'], 1.5536, places=4)
        self.assertAlmostEqual(rows['D11']['value'], 0.7213, places=4)
        self.assertAlmostEqual(rows['D18']['value'], 0.3023, places=4)
        self.assertAlmostEqual(rows['D20']['value'], 0.5618, places=4)
        self.assertAlmostEqual(rows['D22']['value'], 0.6590, places=4)

    def test_incomplete_restoration_of_the_4th_fraction_is_resolved_only_under_both_readings(self):
        for reading in R.READINGS:
            row = {r['id']: r for r in R.derived(reading)}['D18']
            self.assertLess(row['value'] + 3 * row['se'], 1.0)


class CheckerTool(unittest.TestCase):
    """The checker accepts a page carrying the printed patterns and rejects one that misses them."""

    def make_page(self, drop=None):
        rows = R.load()
        parts = ['<html><body><p>']
        for rid in [f'W{k:02d}' for k in range(1, 13)]:
            if rid == drop:
                continue
            parts.append(f"{rows[rid]['value']}±{rows[rid]['pm']} ")
        parts.append('where the number of vesicles decreased to 45 % in iron‐deficient cells and partially reversed to 66 % ')
        parts.append('</p></body></html>')
        return ''.join(parts)

    def run_tool(self, html):
        tool = load_tool()
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / 'page.html'
            page.write_text(html, encoding='utf-8')
            import contextlib
            import io
            import sys
            buf = io.StringIO()
            argv = sys.argv
            sys.argv = ['verify_wang2022.py', str(page)]
            try:
                with contextlib.redirect_stdout(buf):
                    code = tool.main()
            finally:
                sys.argv = argv
            return code, buf.getvalue()

    def test_numeric_rows_found_in_a_page_that_prints_them(self):
        _, out = self.run_tool(self.make_page())
        for k in range(1, 15):
            self.assertIn(f'PASS  W{k:02d}', out)

    def test_missing_value_is_reported_as_failure(self):
        code, out = self.run_tool(self.make_page(drop='W08'))
        self.assertEqual(code, 1)
        self.assertIn('FAIL  W08', out)

    def test_squash_maps_unicode_dashes_and_markup(self):
        tool = load_tool()
        self.assertEqual(tool.squash('iron‐deficient K^+ 1^st'), 'iron-deficientK+1st')


if __name__ == '__main__':
    unittest.main()
