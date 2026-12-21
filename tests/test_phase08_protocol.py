"""Phase 0.8 protocol tests (verification only): the frozen text is unchanged, its thresholds match the rubric used by the
candidate table, and the selection decision follows from the table by the written rule. A passing test says nothing about
norepinephrine biology and no norepinephrine equation exists in this phase."""
import csv
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / 'experiments' / 'phase08' / 'PROTOCOL.md'
CANDIDATES = ROOT / 'evidence' / 'phase08' / 'model_candidates.tsv'
FROZEN_SHA256 = 'd600fca7f1d792b3d7a548fdcf1549ed2ba27511b365c881bad41d80d68082d7'


def frozen_text():
    t = PROTOCOL.read_text()
    return t[:t.index('\n## Errata')]


def rows():
    with open(CANDIDATES, newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


class ProtocolFrozen(unittest.TestCase):
    def test_the_text_above_the_errata_is_the_frozen_text(self):
        self.assertEqual(hashlib.sha256(frozen_text().encode()).hexdigest(), FROZEN_SHA256)

    def test_sections_and_gates_are_present(self):
        t = frozen_text()
        for s in ('## A. Scope', '## B. Selection', '## C. Specification-sufficiency', '## D. Reconstruction acceptance',
                  '## E. Human dataset inventory', '## F. Outputs'):
            self.assertIn(s, t)
        for g in ('G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8', 'P1', 'P2', 'P3', 'P4', 'R1', 'R6', 'H0', 'H5', 'S7'):
            self.assertIn(g, t)
        for tol in ('1e-10', '1e-9', '-1e-9', '1e-6', '1e-8', '1 percent', 'half a unit of the last printed digit', '80 percent'):
            self.assertIn(tol, t)
        self.assertIn('No reproduction result exists at freeze.', t)

    def test_the_errata_section_exists(self):
        self.assertIn('\n## Errata', PROTOCOL.read_text())


class DecisionFollowsFromTheTable(unittest.TestCase):
    def test_rubric_thresholds_are_applied_to_every_scored_row(self):
        for r in rows():
            pts = sum({'Y': 1, 'P': 0.5}.get(r[k], 0) for k in ('TH', 'L_DOPA', 'AADC', 'DBH', 'VMAT2', 'vesicular_NE_storage', 'NE_release',
                                                                  'NET_reuptake', 'alpha2_autoreceptor', 'MAO_COMT', 'diffusion_clearance'))
            self.assertEqual(float(r['mechanism_points']), pts, r['candidate_id'])
            if r['H0_NE_modelled'] == 'Y':
                self.assertEqual(int(r['S1']), 0 if pts < 3 else (1 if pts < 7 else 2), r['candidate_id'])
                self.assertEqual(int(r['total']), sum(int(r[k]) for k in ('S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7')), r['candidate_id'])
                self.assertTrue(r['H4_mechanisms_ge_7'].startswith('yes' if pts >= 7 else 'no'), r['candidate_id'])
            else:
                self.assertEqual(r['total'], '')

    def test_only_the_goldstein_family_is_eligible_and_it_is_the_target(self):
        eligible = [r for r in rows() if r['H0_NE_modelled'] == 'Y' and r['H4_mechanisms_ge_7'].startswith('yes')
                    and r['H3_results_to_reproduce'].startswith('yes') and not r['H5_reuse_terms'].startswith('no')]
        self.assertEqual({r['family'] for r in eligible}, {'F1 Goldstein'})
        totals = {}
        for r in rows():
            if r['H0_NE_modelled'] == 'Y':
                totals[r['family']] = max(totals.get(r['family'], 0), int(r['total']))
        self.assertEqual(max(totals, key=totals.get), 'F1 Goldstein')

    def test_decision_is_insensitive_to_heavier_central_weighting(self):
        for w in (2, 3):
            best = {}
            for r in rows():
                if r['H0_NE_modelled'] != 'Y':
                    continue
                tot = int(r['total']) + (w - 1) * int(r['S2'])
                best[r['family']] = max(best.get(r['family'], 0), tot)
            ranked = sorted(best, key=best.get, reverse=True)
            eligible_best = max((f for f in best if f == 'F1 Goldstein'), key=best.get)
            self.assertEqual(eligible_best, 'F1 Goldstein')
            # any family that outranks or ties the target on weighted total still fails the mechanism threshold H4
            for f in ranked:
                if best[f] >= best['F1 Goldstein'] and f != 'F1 Goldstein':
                    for r in rows():
                        if r['family'] == f and r['H0_NE_modelled'] == 'Y':
                            self.assertTrue(r['H4_mechanisms_ge_7'].startswith('no'), r['candidate_id'])


if __name__ == '__main__':
    unittest.main()
