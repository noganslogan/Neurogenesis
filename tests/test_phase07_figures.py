"""Phase 0.7 figure tests (verification only): the figures regenerate from the committed frozen scorer and post hoc
outputs, each table view holds exactly the plotted numbers, and the regenerated table views equal the committed ones.
A passing test says nothing about the biology the figures illustrate."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from experiments.phase07 import constants as K
from experiments.phase07 import figures as F

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'results' / 'phase-0.7' / 'run'
POST = ROOT / 'results' / 'phase-0.7' / 'posthoc'
COMMITTED = ROOT / 'results' / 'phase-0.7' / 'figures'
NAMES = ['fig1_heterozygote_plane', 'fig2_rat_plane', 'fig3_sustained_release_posthoc']
ARMS3 = ('datJ', 'datJ_comp', 'datJ_D2a', 'datID70', 'datID70_comp', 'datID70_D2a')


def read(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


@unittest.skipUnless((RUN / 'claims.csv').exists() and (POST / 'posthoc1_trains.csv').exists(),
                     'frozen run and post hoc outputs not present')
class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        F.main(['--run', str(RUN), '--posthoc', str(POST), '--out', str(cls.out)])
        cls.claims = {(r['arm'], r['claim']): float(r['value']) for r in read(RUN / 'claims.csv') if r['primary'] == 'True'}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_figure_has_a_png_and_a_table_view(self):
        for name in NAMES:
            png = (self.out / f'{name}.png').read_bytes()
            self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n', name)
            self.assertGreater(len(png), 20000, name)
            self.assertGreater(len(read(self.out / f'{name}.csv')), 0, name)

    def test_manifest_records_command_and_hashes_of_what_was_written(self):
        rec = json.loads((self.out / 'figures_manifest.json').read_text())
        self.assertIn('experiments.phase07.figures', rec['command'])
        self.assertEqual(len([k for k in rec['outputs'] if k.endswith('.png')]), len(NAMES))
        self.assertEqual(len([k for k in rec['outputs'] if k.endswith('.csv')]), len(NAMES))
        self.assertTrue(all(len(v) == 64 for v in rec['outputs'].values()))

    def test_fig1_points_are_the_primary_claim_values(self):
        rows = {r['item']: r for r in read(self.out / 'fig1_heterozygote_plane.csv')}
        self.assertAlmostEqual(float(rows['measured']['extracellular_ratio']), 12.2 / 6.95, places=12)
        self.assertAlmostEqual(float(rows['measured']['evoked_ratio']), 0.5625, places=12)
        for a in K.J_ARMS:
            self.assertAlmostEqual(float(rows[a]['evoked_ratio']), self.claims[(a, 'J2')], places=12)
            self.assertAlmostEqual(float(rows[a]['extracellular_ratio']), self.claims[(a, 'J1')], places=12)

    def test_fig1_evoked_factor_points_sit_at_the_measured_ratio_and_keep_the_extracellular_value(self):
        rows = {r['item']: r for r in read(self.out / 'fig1_heterozygote_plane.csv')}
        for a in ('datJ_D2a', 'datJ_comp'):
            r = rows[a + ' with evoked factor (post hoc)']
            self.assertAlmostEqual(float(r['evoked_ratio']), 0.5625, places=12)
            self.assertAlmostEqual(float(r['extracellular_ratio']), self.claims[(a, 'J1')], places=12)

    def test_fig2_points_and_sweep_are_the_scored_and_post_hoc_rows(self):
        rows = read(self.out / 'fig2_rat_plane.csv')
        rat_arms = [a for a, d in K.ARMS.items() if d['prep'] == 'R']
        for a in rat_arms:
            r = [x for x in rows if x['item'] == a][0]
            self.assertAlmostEqual(float(r['tissue_ratio']), self.claims[(a, 'R2')], places=12)
            self.assertAlmostEqual(float(r['extracellular_ratio']), self.claims[(a, 'R1')], places=12)
        sweep = [r for r in read(POST / 'posthoc6_autobound_added.csv') if r['lesion'] == 'rat 0.70']
        got = [x for x in rows if x['item'].startswith('autoreceptor sweep')]
        self.assertEqual(len(got), len(sweep))
        for g, s in zip(got, sweep):
            self.assertAlmostEqual(float(g['tissue_ratio']), float(s['TISSUE']), places=12)
            self.assertAlmostEqual(float(g['extracellular_ratio']), float(s['E']), places=12)

    def test_fig3_table_is_the_post_hoc_train_and_window_rows(self):
        rows = read(self.out / 'fig3_sustained_release_posthoc.csv')
        trains = {(r['arm'], int(r['pulse'])): float(r['G_ratio']) for r in read(POST / 'posthoc1_trains.csv')}
        windows = {(r['arm'], int(r['stimulation'])): float(r['G_ratio']) for r in read(POST / 'posthoc2_kplus4.csv')}
        n1 = n2 = 0
        for r in rows:
            if r['panel'] == '1 Hz train':
                self.assertAlmostEqual(float(r['G_ratio']), trains[(r['arm'], int(r['pulse']))], places=12)
                n1 += 1
            else:
                self.assertEqual(r['panel'], '5 s windows')
                self.assertAlmostEqual(float(r['G_ratio']), windows[(r['arm'], int(r['stimulation']))], places=12)
                n2 += 1
        self.assertEqual({r['arm'] for r in rows}, set(ARMS3))
        self.assertGreater(n1, n2)
        self.assertEqual(n2, 4 * len(ARMS3))

    def test_regenerated_table_views_equal_the_committed_ones(self):
        for name in NAMES:
            self.assertEqual((self.out / f'{name}.csv').read_bytes(), (COMMITTED / f'{name}.csv').read_bytes(), name)


if __name__ == '__main__':
    unittest.main()
