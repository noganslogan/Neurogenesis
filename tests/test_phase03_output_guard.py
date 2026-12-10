"""Guard tests for the Phase 0.3 historical-output overwrite fix (2026-12-10).

The archived results/phase-0.3/reconstruction_check.csv must never be the
default output, and writing to it must require an explicit --force.
"""
import unittest
from pathlib import Path

from experiments.phase03.reconstruction_check import (
    DEFAULT_OUTPUT,
    HISTORICAL_OUTPUT,
    resolve_output,
)


class TestPhase03OutputGuard(unittest.TestCase):
    def test_default_is_not_historical(self):
        self.assertNotEqual(DEFAULT_OUTPUT.resolve(),
                            HISTORICAL_OUTPUT.resolve())
        self.assertEqual(resolve_output(None), DEFAULT_OUTPUT)

    def test_historical_without_force_refused(self):
        with self.assertRaises(SystemExit) as cm:
            resolve_output(HISTORICAL_OUTPUT)
        self.assertEqual(cm.exception.code, 2)
        with self.assertRaises(SystemExit):
            resolve_output(str(HISTORICAL_OUTPUT))

    def test_historical_with_force_allowed(self):
        self.assertEqual(resolve_output(HISTORICAL_OUTPUT, force=True),
                         Path(HISTORICAL_OUTPUT))

    def test_fresh_path_allowed_without_force(self):
        fresh = Path('results/phase-0.3/some-fresh-run.csv')
        self.assertEqual(resolve_output(fresh), fresh)


if __name__ == '__main__':
    unittest.main()
