"""The Phase 0.7 constants against the printed, frozen protocol (experiments/phase07/PROTOCOL.md).

Verification only: no benchmark value computed from the model is asserted here.
"""
import re
import unittest
from pathlib import Path

from experiments.phase07 import constants as K

ROOT = Path(__file__).resolve().parents[1]
TEXT = (ROOT / 'experiments' / 'phase07' / 'PROTOCOL.md').read_text(encoding='utf-8')


class Protocol(unittest.TestCase):
    def test_claim_bands_classes_and_priors_equal_the_printed_table(self):
        for claim, spec in K.CLAIMS.items():
            row = re.search(rf'^\| {claim} \|(.*)$', TEXT, re.M)
            self.assertIsNotNone(row, claim)
            cells = [c.strip() for c in row.group(1).split('|')]
            band = re.match(r'([0-9.]+) to ([0-9.]+)$', cells[1])
            self.assertIsNotNone(band, (claim, cells))
            self.assertAlmostEqual(float(band.group(1)), spec['lo'], places=6, msg=claim)
            self.assertAlmostEqual(float(band.group(2)), spec['hi'], places=6, msg=claim)
            self.assertTrue(cells[2].startswith(spec['cls']), (claim, cells[2]))
            self.assertAlmostEqual(float(cells[3]), spec['prior'], places=6, msg=claim)

    def test_arms_equal_the_printed_table(self):
        listed = re.findall(r'^\| `([A-Za-z0-9_]+)` \|', TEXT.split('## 3. Arms')[1].split('## 4.')[0], re.M)
        self.assertEqual(sorted(listed), sorted(K.ARMS))
        for aid, spec in K.ARMS.items():
            row = re.search(rf'^\| `{aid}` \|(.*)$', TEXT, re.M).group(1)
            for comp, mult in spec['lesion'].items():
                token = f'{comp} {mult:.6g}' if comp != 'dat' or mult in (0.7, 0.8, 0.5) else None
                if comp == 'dat' and aid.startswith('datJ'):
                    token = 'dat 0.5625'
                elif comp == 'dat' and aid.startswith('datK'):
                    token = 'dat 0.631173'
                elif comp == 'dat':
                    token = f'dat {mult:.2f}'
                elif comp == 'auto':
                    token = 'auto 2.0' if abs(mult - 2.0) < 1e-9 else 'auto 3.333333'
                elif comp == 'th':
                    token = 'th 0.41'
                self.assertIn(token, row, (aid, token, row))
            self.assertEqual('solved' in row, spec['comp'], aid)

    def test_lesion_scales_follow_the_printed_values(self):
        self.assertAlmostEqual(K.S_J, 0.5625, places=12)
        self.assertAlmostEqual(K.S_K, 0.631173, places=6)
        self.assertAlmostEqual(K.D2_B, 3.333333, places=6)
        self.assertEqual((K.S_ID70, K.S_ID80, K.S_ID50, K.D2_A, K.TH_PROTEIN), (0.70, 0.80, 0.50, 2.0, 0.41))

    def test_the_primary_cell_and_variants_equal_the_printed_ones(self):
        self.assertEqual(K.PRIMARY_PULSE, (0.1, 0.5))
        self.assertEqual(K.PRIMARY_KPLUS, 320.)
        self.assertEqual(K.PRIMARY_BLOCK, (0.5, 600.))
        self.assertEqual(set(K.BATHS), {0.1, 1.0, 10.0})
        self.assertEqual({w for w, _ in K.PULSES}, {0.05, 0.1, 0.3})
        self.assertEqual({p for _, p in K.PULSES}, {0.25, 0.5, 1.0})
        self.assertEqual(len(K.PULSES), 9)
        self.assertEqual(set(K.KPLUS_M), {160., 320., 640.})
        self.assertEqual(set(K.BLOCKS), {(0.5, 600.), (0.9, 600.), (0.5, 60.), (0.5, 1800.)})
        for token in ('{0.05, 0.1, 0.3}', '{0.25, 0.5, 1.0}', '{160, 320, 640}'):
            self.assertIn(token, TEXT)

    def test_gate_tolerances_equal_the_printed_ones(self):
        self.assertEqual(K.GATE_TOLERANCE['g2'], 1e-9)
        self.assertEqual(K.GATE_TOLERANCE['g3'], 1e-3)
        self.assertEqual(K.GATE_TOLERANCE['g4'], 1e-9)
        self.assertEqual(K.GATE_TOLERANCE['g6'], 0.015)
        self.assertEqual(K.GATE_TOLERANCE['g7'], 1e-6)
        self.assertEqual(K.GATE_TOLERANCE['g9'], 1e-8)
        self.assertEqual(K.BALANCE_TOL, 1e-6)
        self.assertEqual(K.RESIDUAL_TOL, 1e-8)
        self.assertEqual(K.SOLVER, dict(method='LSODA', rtol=2e-9, atol=1e-12))

    def test_decision_wording_is_the_frozen_wording(self):
        for s in K.Q1_WORDING.values():
            self.assertIn(s, TEXT)
        self.assertIn(K.Q2_CONFIRMED, TEXT)
        self.assertIn('"premise compatible"', TEXT)
        self.assertIn('"premise partly compatible"', TEXT)
        self.assertIn('"premise not reproduced"', TEXT)

    def test_the_freeze_commit_names_a_real_commit_with_this_protocol(self):
        import subprocess
        out = subprocess.run(['git', 'cat-file', '-t', K.FREEZE_COMMIT], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(out.stdout.strip(), 'commit')
        shown = subprocess.run(['git', 'show', f'{K.FREEZE_COMMIT}:{K.PROTOCOL}'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(shown.returncode, 0)
        self.assertIn('Phase 0.7 protocol', shown.stdout)


if __name__ == '__main__':
    unittest.main()
