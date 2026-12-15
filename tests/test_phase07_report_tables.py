"""The committed Phase 0.7 report tables equal a fresh build from the committed outputs, and the report holds them.

Verification only: the tables are formatting of committed scorer and post hoc outputs.
"""
import json
import re
import unittest
from pathlib import Path

from experiments.phase07 import report_tables as RT

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'results' / 'phase-0.7' / 'run'
POSTHOC = ROOT / 'results' / 'phase-0.7' / 'posthoc'


class ReportTables(unittest.TestCase):
    def test_the_committed_file_equals_a_fresh_build(self):
        committed = (ROOT / 'results' / 'phase-0.7' / 'report_tables.md').read_text()
        self.assertEqual(committed, RT.build(RUN, POSTHOC))

    def test_every_table_has_consistent_column_counts(self):
        text = RT.build(RUN, POSTHOC)
        blocks = re.findall(r'((?:^\|.*\n)+)', text, re.M)
        self.assertGreaterEqual(len(blocks), 13)
        for b in blocks:
            counts = {len(re.split(r'(?<!\\)\|', line.strip())) for line in b.strip().split('\n')}
            self.assertEqual(len(counts), 1, b[:80])

    def test_the_decision_rows_in_the_verdict_match_the_primary_cell_rows(self):
        verdict = json.loads((RUN / 'verdict.json').read_text())
        d = verdict['decisions']
        self.assertEqual(d['Q1']['outcome'], 'Not reproduced: neither J1 nor J2 met')
        self.assertEqual(d['Q2']['outcome'], 'Structural gap confirmed: no arm meets J1 and J2 together')
        self.assertEqual(d['Q5']['row'], 'P-ii')
        self.assertEqual(d['Q4']['arms']['datID70']['held_met'], ['R1', 'R2', 'R3'])

    def test_the_gates_all_passed_at_their_frozen_tolerances(self):
        gates = json.loads((RUN / 'gates.json').read_text())
        self.assertEqual(len(gates), 9)
        self.assertTrue(all(g['passed'] for g in gates))

    def test_the_report_holds_the_committed_tables_verbatim(self):
        report = ROOT / 'docs' / 'PHASE_0_7.md'
        if not report.exists():
            self.skipTest('report not yet written')
        text = report.read_text()
        sections, cur = {}, None
        for line in (ROOT / 'results' / 'phase-0.7' / 'report_tables.md').read_text().split('\n'):
            m = re.match(r'### (T\d+) ', line)
            if m:
                cur = m.group(1)
                sections[cur] = []
            elif cur:
                sections[cur].append(line)
        self.assertEqual(set(sections), {f'T{i:02d}' for i in range(1, 15)})
        in_prose = {'T02', 'T06'}      # single-row tables that the report states in words (sections 5.1 and 6)
        for tid, lines in sections.items():
            if tid not in in_prose:
                self.assertIn('\n'.join(lines).strip(), text, tid)

if __name__ == '__main__':
    unittest.main()
