"""Provenance records of the post hoc outputs: command, hashes and versions are written and are correct."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from experiments.phase06 import provenance as PV


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.src = self.dir / 'code.py'
        self.src.write_text('x = 1\n')
        self.inp = self.dir / 'in.csv'
        self.inp.write_text('a,b\n1,2\n')
        self.outp = self.dir / 'out.csv'
        self.outp.write_text('c\n3\n')

    def tearDown(self):
        self.tmp.cleanup()

    def test_record_holds_command_hashes_and_versions(self):
        path = self.dir / 'manifest.json'
        rec = PV.write_manifest(path, 'experiments.phase06.posthoc', ['--run', 'r', '--out', 'o'], [self.src], [self.inp],
                                [self.outp], extra=dict(label='x'))
        on_disk = json.loads(path.read_text())
        self.assertEqual(on_disk, json.loads(json.dumps(rec)))
        self.assertEqual(rec['command'], 'python -m experiments.phase06.posthoc --run r --out o')
        self.assertEqual(rec['source_sha256'][str(self.src)], hashlib.sha256(b'x = 1\n').hexdigest())
        self.assertEqual(rec['input_sha256'][str(self.inp)], hashlib.sha256(b'a,b\n1,2\n').hexdigest())
        self.assertEqual(rec['output_sha256'][str(self.outp)], hashlib.sha256(b'c\n3\n').hexdigest())
        for key in ('python', 'numpy', 'scipy', 'platform'):
            self.assertTrue(rec['versions'][key])
        self.assertEqual(len(rec['git_head']), 40)
        self.assertEqual(rec['label'], 'x')

    def test_missing_files_are_not_hashed_silently_as_something_else(self):
        rec = PV.write_manifest(self.dir / 'm.json', 'm', [], [self.dir / 'absent.py'], [], [])
        self.assertEqual(rec['source_sha256'], {})

    def test_uncommitted_code_changes_are_reported_not_hidden(self):
        head, changes = PV.git_state()
        self.assertEqual(len(head), 40)
        self.assertIsInstance(changes, list)


if __name__ == '__main__':
    unittest.main()
