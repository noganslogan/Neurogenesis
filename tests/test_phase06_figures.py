"""Figure tests (verification only): the figures regenerate from the committed frozen outputs and each table view
holds exactly the plotted numbers. A passing test says nothing about the biology the figures illustrate."""
import csv
import json
import math
import tempfile
import unittest
from pathlib import Path

from experiments.phase06 import figures as F
from experiments.phase06 import score as S

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'results' / 'phase-0.6' / 'run'
POST = ROOT / 'results' / 'phase-0.6' / 'posthoc'
PRIMARY = (1.0, 120.0)


def read(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


@unittest.skipUnless((RUN / 'verdict.json').exists() and (POST / 'watch.csv').exists(),
                     'frozen run and post hoc outputs not present')
class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        F.main(['--run', str(RUN), '--posthoc', str(POST), '--out', str(cls.out)])
        cls.names = ['fig1_endpoints_vs_bands', 'fig2_fraction_of_release', 'fig3_claim_scorecard',
                     'fig4_store_transmission_signatures', 'fig5_restoration_state_vs_parameter_lag',
                     'fig6_interval_dependence_posthoc']

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_figure_has_a_png_and_a_table_view(self):
        for name in self.names:
            png = (self.out / f'{name}.png').read_bytes()
            self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n', name)
            self.assertGreater(len(png), 20000, name)
            self.assertGreater(len(read(self.out / f'{name}.csv')), 0, name)

    def test_manifest_records_command_and_hashes_of_what_was_written(self):
        rec = json.loads((self.out / 'figures_manifest.json').read_text())
        self.assertIn('experiments.phase06.figures', rec['command'])
        self.assertEqual(set(rec['figures']), set(self.names))
        self.assertEqual(len([k for k in rec['output_sha256'] if k.endswith('.png')]), len(self.names))
        self.assertTrue(all(len(v) == 64 for v in rec['output_sha256'].values()))

    def test_fig1_table_values_are_the_claim_values(self):
        claims = {(r['arm'], r['claim']): r for r in S.read_csv(RUN / 'claims.csv')
                  if (float(r['bath']), float(r['period'])) == PRIMARY}
        rows = read(self.out / 'fig1_endpoints_vs_bands.csv')
        self.assertGreater(len(rows), 100)
        for r in rows:
            rec = claims[(r['arm'], r['claim'])]
            self.assertAlmostEqual(float(r['value']), float(rec['value']), places=12)
            self.assertEqual(r['status'], rec['status'])

    def test_fig3_table_status_is_the_claim_status(self):
        claims = {(r['arm'], r['claim']): r for r in S.read_csv(RUN / 'claims.csv')
                  if (float(r['bath']), float(r['period'])) == PRIMARY}
        for r in read(self.out / 'fig3_claim_scorecard.csv'):
            self.assertEqual(r['status'], claims[(r['arm'], r['claim'])]['status'])

    def test_fig4_table_is_the_watch_table(self):
        watch = {r['arm']: r for r in read(POST / 'watch.csv')}
        rows = read(self.out / 'fig4_store_transmission_signatures.csv')
        self.assertEqual({r['arm'] for r in rows}, set(watch))
        for r in rows:
            self.assertAlmostEqual(float(r['G4_ratio']), float(watch[r['arm']]['G4_ratio']), places=12)
            self.assertAlmostEqual(float(r['K6c_ratio']), float(watch[r['arm']]['K6c_ratio']), places=12)

    def test_fig5_points_are_the_scenario_rows(self):
        scen = {(r['arm'], r['kind'], r['param']): r for r in read(RUN / 'scenarios.csv')}
        rows = read(self.out / 'fig5_restoration_state_vs_parameter_lag.csv')
        self.assertGreater(len(rows), 30)
        for r in rows:
            key = (r['arm'], r['kind'], f"{float(r['parameter']):g}")
            match = [v for k, v in scen.items() if k[0] == key[0] and k[1] == key[1] and float(k[2]) == float(r['parameter'])]
            self.assertEqual(len(match), 1, key)
            self.assertAlmostEqual(float(match[0][r['quantity']]), float(r['value']), places=12)

    def test_fig6_interval_values_are_the_post_hoc_table(self):
        isi = {(r['arm'], r['cond'], float(r['period'])): r for r in read(POST / 'isi.csv')}
        rows = read(self.out / 'fig6_interval_dependence_posthoc.csv')
        self.assertGreater(len(rows), 30)
        for r in rows:
            self.assertTrue(math.isfinite(float(r['value'])))
            if r['panel'].startswith('E4/E1'):
                field, cond = 'E41', 'C'        # one series: the control, equal to iron deficient to 3e-10 in these arms
            else:
                field, cond = 'F41', 'I' if 'iron deficient' in r['panel'] else 'C'
            self.assertAlmostEqual(float(isi[(r['arm'], cond, float(r['interval_s']))][field]), float(r['value']), places=12)


class StyleTests(unittest.TestCase):
    def test_class_colours_are_the_five_validated_hues_in_fixed_order(self):
        self.assertEqual(list(F.CLASS_COLOR.values()), ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac'])
        self.assertEqual(F.CLASSES, ('C1', 'C2', 'C3', 'C4', 'C5'))

    def test_fnum_reads_numbers_and_returns_nan_for_anything_else(self):
        self.assertEqual(F.fnum('1.5'), 1.5)
        for bad in ('x', None, ''):
            self.assertTrue(math.isnan(F.fnum(bad)))


if __name__ == '__main__':
    unittest.main()
