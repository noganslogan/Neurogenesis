"""Phase 0.8 record tests (verification only): the evidence tables and the human dataset inventory are internally consistent,
use the allowed vocabularies, keep failed retrievals visible, and contain no participant-level data or contact details.
They check the records, not the biology; no norepinephrine model result exists in this phase."""
import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / 'evidence' / 'phase08'
RES = ROOT / 'results' / 'phase-0.8'


def tsv(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


class Sources(unittest.TestCase):
    def test_source_ids_are_unique_and_every_reference_resolves(self):
        src = {r['source_id'] for r in tsv(EV / 'sources.tsv')}
        self.assertEqual(len(src), len(tsv(EV / 'sources.tsv')))
        for r in tsv(EV / 'model_candidates.tsv'):
            self.assertIn(r['source_id'], src | {'project'}, r['candidate_id'])
        for d in json.loads((EV / 'human_datasets.json').read_text())['datasets']:
            for s in d['sources']:
                self.assertIn(s, src, d['id'])

    def test_verbatim_share_is_never_claimed_for_unread_pages(self):
        for r in tsv(EV / 'sources.tsv'):
            if r['verbatim_share'].startswith('0 percent'):
                self.assertNotIn('yes', r['script_verified'].split(':')[0].lower().split()[:1], r['source_id'])


class Candidates(unittest.TestCase):
    MECH = ('TH', 'L_DOPA', 'AADC', 'DBH', 'VMAT2', 'vesicular_NE_storage', 'NE_release', 'NET_reuptake', 'alpha2_autoreceptor', 'MAO_COMT', 'diffusion_clearance')

    def test_codes_are_from_the_declared_vocabulary(self):
        for r in tsv(EV / 'model_candidates.tsv'):
            for k in self.MECH:
                self.assertIn(r[k], {'Y', 'P', 'N', 'U'}, (r['candidate_id'], k))

    def test_goldstein_rows_do_not_claim_alpha2_and_only_the_2019_row_has_retrievable_parameters(self):
        for r in tsv(EV / 'model_candidates.tsv'):
            if r['family'] == 'F1 Goldstein':
                self.assertEqual(r['alpha2_autoreceptor'], 'U')
                if r['candidate_id'] == 'C01':
                    self.assertTrue(r['H2_parameters_published'].startswith('yes'))
                else:
                    self.assertTrue(r['H2_parameters_published'].startswith('no in this session'))
                self.assertEqual(r['S6'] in {'0', '1'}, True)

    def test_dopamine_analogues_are_not_scored(self):
        for r in tsv(EV / 'model_candidates.tsv'):
            if r['family'] == 'F5 dopamine analogue':
                self.assertEqual((r['H0_NE_modelled'], r['total']), ('N', ''))


class GoldsteinExtract(unittest.TestCase):
    def test_vocabulary_and_unique_ids(self):
        rows = tsv(EV / 'goldstein2019_text_extract.tsv')
        self.assertEqual(len({r['item_id'] for r in rows}), len(rows))
        for r in rows:
            self.assertIn(r['retrieval_level'], {'verbatim (tool)', 'summary (tool)', 'verbatim (tool) and summary (tool)', 'verbatim (script, publisher page)', 'verbatim (script, supplement PDF)'}, r['item_id'])

    def test_printed_arithmetic_of_the_source_is_consistent_within_rounding(self):
        # arithmetic on printed numbers only: this is not a model reproduction
        self.assertAlmostEqual(0.30 * 0.08 * 0.74, 0.019, delta=0.0015)       # printed product of percentages 1.9 percent
        self.assertAlmostEqual(1 - 0.0031 / 0.140, 0.98, delta=0.005)         # printed empirical decrease 98 percent
        self.assertAlmostEqual(1 - 0.74, 0.254, delta=0.007)                  # printed 25.4 percent against 74 percent of control
        self.assertTrue(0.295 * 0.075 * 0.735 <= 0.019 <= 0.305 * 0.085 * 0.745)   # printed 1.9 percent lies inside the rounding range of its printed inputs
        lo, hi = 0.2535 * 2.075, 0.2545 * 2.085
        self.assertFalse(lo <= 0.532 <= hi)                                    # printed 53.2 percent for 25.4 percent x 208 percent is outside the range: kept as a finding

    def test_rows_that_a_reconstruction_would_need_are_marked_not_retrieved(self):
        rows = {r['item_id']: r for r in tsv(EV / 'goldstein2019_text_extract.tsv')}
        self.assertIn('not retrieved', rows['E24']['note'])
        self.assertIn('not retrieved', rows['E25']['note'])


class VerificationTool(unittest.TestCase):
    """The verifier of the Goldstein statements, exercised on synthetic pages only (the real page is third-party content and is not stored)."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location('verify_phase08_sources', ROOT / 'tools' / 'verify_phase08_sources.py')
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)

    def page(self, drop=None, title=True):
        body = ''.join(f'<p>{ph}</p>' for k, ph in self.mod.PHRASES if k != drop)
        head = '<h1>Computational modeling reveals multiple abnormalities of myocardial noradrenergic function in Lewy body diseases</h1>' if title else ''
        return f'<html><head><script>var x = "captcha";</script></head><body>{head}{body}</body></html>'

    def run_on(self, html):
        import io
        import tempfile
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'page.html'
            f.write_text(html, encoding='utf-8')
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = self.mod.main(['--goldstein-html', str(f)])
        return code, buf.getvalue()

    def test_a_page_with_every_phrase_passes_and_reports_the_arithmetic_finding(self):
        code, out = self.run_on(self.page())
        self.assertEqual(code, 0)
        self.assertIn('FINDING the printed 53.2 percent', out)

    def test_a_missing_phrase_or_a_wrong_page_fails(self):
        self.assertEqual(self.run_on(self.page(drop='E04'))[0], 1)
        self.assertEqual(self.run_on(self.page(title=False))[0], 1)

    def test_every_phrase_id_exists_in_the_text_extract_and_is_marked_verified(self):
        import re
        rows = {r['item_id']: r for r in tsv(EV / 'goldstein2019_text_extract.tsv')}
        for k, _ in self.mod.PHRASES:
            base = re.match(r'E\d+', k).group(0)
            self.assertIn(base, rows, k)
            self.assertEqual(rows[base]['retrieval_level'], 'verbatim (script, publisher page)', k)


class CentralEvidence(unittest.TestCase):
    CLASSES = {'Direct measurement or assay estimate', 'Selected or transferred value', 'Calibrated or phenomenological input',
               'Inferred or derived value', 'Structural assumption or fixed input', 'Unresolved'}
    LEVELS = {'verbatim (tool)', 'verbatim (tool) for S03; summary (tool) for S01', 'verbatim (tool) for S06; search summary for S11 and S12',
              'search summary', 'not found', 'not read'}

    def test_vocabularies_and_unique_ids(self):
        rows = tsv(EV / 'central_ne_evidence.tsv')
        self.assertEqual(len({r['evidence_id'] for r in rows}), len(rows))
        for r in rows:
            self.assertIn(r['evidence_class'], self.CLASSES, r['evidence_id'])
            self.assertIn(r['read_level'], self.LEVELS, r['evidence_id'])

    def test_unfound_quantities_are_recorded_as_gaps_not_values(self):
        rows = {r['evidence_id']: r for r in tsv(EV / 'central_ne_evidence.tsv')}
        for k in ('CE04', 'CE14'):
            self.assertEqual(rows[k]['evidence_class'], 'Unresolved')
            self.assertEqual(rows[k]['status'], 'gap')
            self.assertEqual(rows[k]['read_level'], 'not found')

    def test_contradictory_human_net_results_are_kept(self):
        r = {x['evidence_id']: x for x in tsv(EV / 'central_ne_evidence.tsv')}['CE18']
        self.assertEqual(r['status'], 'contradictory evidence kept')


class HumanDatasets(unittest.TestCase):
    FIELDS = ('id', 'name', 'kind', 'evidence_level', 'available_measurements', 'sample_population', 'adhd_diagnostic_criteria', 'brain_regions',
              'medication_history', 'access_requirements', 'licensing_and_redistribution', 'potential_confounders', 'relevance_to_neurogenesis',
              'can_independently_constrain', 'retrieved_in_phase08', 'verification_needed', 'draft_request', 'approvals_needed')

    def setUp(self):
        self.inv = json.loads((EV / 'human_datasets.json').read_text())

    def test_every_record_has_every_required_field_and_a_known_evidence_level(self):
        levels = set(self.inv['meta']['record_evidence_levels'])
        self.assertEqual(len(self.inv['datasets']), 9)
        for d in self.inv['datasets']:
            for k in self.FIELDS:
                self.assertIn(k, d, (d['id'], k))
            self.assertIn(d['evidence_level'], levels, d['id'])
            self.assertEqual(set(d['can_independently_constrain']), {'parameter', 'prediction', 'limits'}, d['id'])

    def test_records_that_were_not_read_do_not_state_facts_as_verified(self):
        for d in self.inv['datasets']:
            if d['evidence_level'] == 'search summary only':
                self.assertTrue(d['verification_needed'], d['id'])

    def test_contradictory_counts_are_kept(self):
        d = {x['id']: x for x in self.inv['datasets']}['HD06']
        self.assertIn('947', d['sample_population'])
        self.assertIn('973', d['sample_population'])

    def test_controlled_access_records_name_what_approval_is_needed(self):
        d = {x['id']: x for x in self.inv['datasets']}
        for k in ('HD01', 'HD08'):
            self.assertTrue(d[k]['approvals_needed'], k)
        self.assertEqual(self.inv['meta']['policy'].count('No application'), 1)

    def test_no_participant_level_data_and_no_contact_details_are_stored(self):
        for p in list(EV.rglob('*')) + list(RES.rglob('*')):
            if p.is_file():
                self.assertFalse(re.match(r'participants.*\.tsv$', p.name), p)
                if p.suffix in {'.tsv', '.json', '.md', '.log', '.txt'}:
                    self.assertIsNone(re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}', p.read_text(errors='replace')), p)
        for d in self.inv['datasets']:
            for v in d.values():
                if isinstance(v, list):
                    self.assertLess(len(v), 20, d['id'])


class RetrievalLog(unittest.TestCase):
    def test_sequence_hashes_and_denials(self):
        rows = tsv(RES / 'retrieval_log.tsv')
        self.assertEqual([int(r['seq']) for r in rows], list(range(1, len(rows) + 1)))
        for r in rows:
            for h in filter(None, [x.strip() for x in r['sha256'].split(';')]):
                self.assertRegex(h, r'^[0-9a-f]{64}$', r['seq'])
            if 'DENIED' in r['outcome']:
                self.assertIn('not repeated', r['handling'])

    def test_failed_and_blocked_attempts_stay_visible(self):
        text = (RES / 'retrieval_log.tsv').read_text()
        for phrase in ('reCAPTCHA', 'DENIED by the session permission classifier', 'browser-verification page',
                       'TLS certificate name mismatch', 'redirected to idp.nature.com', 'sign-in shell'):
            self.assertIn(phrase, text)


class Documents(unittest.TestCase):
    DOCS = ('PHASE_0_8.md', 'PHASE_0_8_EXECUTIVE_SUMMARY.md', 'NOREPINEPHRINE_REFERENCE_AUDIT.md', 'NOREPINEPHRINE_PARAMETER_PROVENANCE.md',
            'HUMAN_ADHD_DATA_ACCESS.md', 'HUMAN_ADHD_DATA_REQUEST_DRAFTS.md')

    def text(self, name):
        return (ROOT / 'docs' / name).read_text()

    def test_documents_exist_have_no_contact_details_and_their_relative_links_resolve(self):
        for name in self.DOCS:
            t = self.text(name)
            self.assertIsNone(re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}', t), name)
            for target in re.findall(r'\]\((?!http|#)([^)#\s]+)', t):
                self.assertTrue((ROOT / 'docs' / target).resolve().exists(), (name, target))

    def test_draft_requests_are_marked_not_submitted(self):
        t = self.text('HUMAN_ADHD_DATA_REQUEST_DRAFTS.md')
        self.assertIn('NOTHING HERE HAS BEEN SUBMITTED, SIGNED OR SENT', t)
        for k in ('DR01', 'DR02', 'DR03', 'DR04'):
            self.assertIn(k, t)

    def test_audit_lists_every_candidate_and_names_the_target_and_the_sufficiency_outcome(self):
        t = self.text('NOREPINEPHRINE_REFERENCE_AUDIT.md')
        for r in tsv(EV / 'model_candidates.tsv'):
            self.assertIn(r['candidate_id'], t)
        self.assertIn('Selected target: Goldstein 2019 (stage A)', t)
        self.assertIn('The specification is sufficient for stage A', t)

    def test_report_numbers_agree_with_the_committed_verdict_and_the_next_phase_is_not_started(self):
        v = json.loads((ROOT / 'results' / 'phase-0.8' / 'reconstruction' / 'verdict.json').read_text())
        frozen = v['P1_frozen']['met'] + v['P2_frozen']['met']
        aware = v['P1b_rounding_aware']['met'] + v['P2b_rounding_aware']['met']
        total = v['P1_frozen']['of'] + v['P2_frozen']['of']
        t = self.text('PHASE_0_8.md')
        self.assertIn(f'{frozen} of {total}', t)
        self.assertIn(f'{aware} of {total}', t)
        self.assertEqual((v['decision_frozen_P1_P2'], v['decision_rounding_aware_P1b_P2b']), ('Not reproduced', 'Not reproduced'))
        self.assertIn('**Not reproduced**', t)
        self.assertIn('not started; owner approval needed', t)
        self.assertIn('does not import or modify `neurogenesis/`', t)
        s = self.text('PHASE_0_8_EXECUTIVE_SUMMARY.md')
        self.assertIn('wrong number', s)
        self.assertIn('submitted nothing', s)


if __name__ == '__main__':
    unittest.main()
