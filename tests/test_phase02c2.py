"""Phase 0.2C-2 regression checks against the archived reuptake-reduction records."""
import csv
import unittest
from pathlib import Path

import numpy as np

from experiments.phase02c1.engine import params, step
from experiments.phase02c2.trains import blocked
from neurogenesis.model import EDA, equilibrium

RESULTS = Path('results/phase-0.2C-2')


def pulses(name):
    with (RESULTS / f'pulses_{name}.csv').open() as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


class ArchivedRecords(unittest.TestCase):
    def test_unblocked_reproduces_phase02c1_control(self):
        """b=0 must recover the archived 0.2C-1 control train, not merely resemble it."""
        for factor in (.6, 1.4):
            new = pulses(f'control_capacity_{factor}_b0.0')['gross']
            with (Path('results/phase-0.2C-1') / f'pulses_control_{factor}.csv').open() as f:
                old = np.array([float(r['gross']) for r in csv.DictReader(f)])
            self.assertLess(float(np.max(np.abs(new - old))), 1e-5)

    def test_only_the_instantaneous_onset_flux_is_reuptake_invariant(self):
        """Onset flux is fire x store, so it is exactly invariant under an acute DAT change.

        The 300 ms integral is not: cytosolic dopamine, and through it vesicular
        loading, already respond within the active phase. The first written version
        of this test asserted invariance of the integral and failed at 4.8e-5 uM.
        """
        reference = pulses('control_capacity_0.6_b0.0')
        for b in (.25, .5, .75):
            trial = pulses(f'control_capacity_0.6_b{b}')
            self.assertAlmostEqual(trial['onset_release'][0],
                                   reference['onset_release'][0], places=10)
            self.assertNotAlmostEqual(trial['gross'][0], reference['gross'][0], places=6)
            self.assertLess(abs(trial['gross'][0] - reference['gross'][0]), 1e-3)

    def test_blockade_lowers_cumulative_release_monotonically(self):
        for factor in (.6, 1.4):
            totals = [pulses(f'control_capacity_{factor}_b{b}')['gross'].sum()
                      for b in (0., .25, .5, .75)]
            self.assertEqual(totals, sorted(totals, reverse=True))

    def test_extracellular_peak_crosses_over_within_the_train(self):
        """Higher early peak excess, lower late: the sign change is the scored result."""
        base = pulses('control_capacity_0.6_b0.0')['peak_excess']
        test = pulses('control_capacity_0.6_b0.5')['peak_excess']
        self.assertGreater(test[9], base[9])
        self.assertLess(test[-1], base[-1])
        crossing = np.where(test < base)[0]
        self.assertTrue(len(crossing))
        self.assertEqual(int(crossing[0]) + 1, 259)

    def test_recapture_fraction_falls_with_blockade(self):
        with (RESULTS / 'verification.csv').open() as f:
            rows = {r['run']: float(r['recapture_fraction']) for r in csv.DictReader(f)}
        self.assertGreater(rows['control_capacity_0.6_b0.0'], .95)
        self.assertLess(rows['control_capacity_0.6_b0.75'], .70)
        self.assertGreater(rows['control_competitive_0.6_b0.5'],
                           rows['control_capacity_0.6_b0.5'])

    def test_balances_and_positivity_hold_in_every_archived_run(self):
        for path in sorted(RESULTS.glob('pulses_*.csv')):
            data = pulses(path.name[len('pulses_'):-len('.csv')])
            self.assertLess(float(data['pulse_balance_error'].max()), 1e-6, path.name)
            self.assertLess(float(data['gap_balance_error'].max()), 1e-6, path.name)
            self.assertGreater(float(data['min_pulse_state'].min()), -1e-9, path.name)
            self.assertGreater(float(data['min_gap_state'].min()), -1e-9, path.name)

    def test_verdicts_record_one_failed_prediction(self):
        with (RESULTS / 'verdicts.csv').open() as f:
            verdicts = {r['prediction']: r['met'] for r in csv.DictReader(f)}
        self.assertEqual(verdicts['P4_asymmetry'], 'False')
        self.assertEqual(verdicts['P1_gap_compression'], 'True')


class FreshIntegration(unittest.TestCase):
    def test_acute_blockade_leaves_the_resting_state_untouched(self):
        """The run starts from the unblocked equilibrium by design; no silent re-equilibration."""
        base = params(.6)
        rest = equilibrium(base)
        held = step(rest.copy(), blocked(base, .5), 1e-6)[0]
        self.assertLess(float(np.max(np.abs(held - rest))), 1e-6)

    def test_reequilibrated_blockade_raises_extracellular_rest(self):
        base = params(.6)
        self.assertGreater(equilibrium(blocked(base, .5))[EDA], equilibrium(base)[EDA])

    def test_ten_pulses_match_the_archive_under_an_independent_solver(self):
        p = blocked(params(.6), .5)
        y = equilibrium(params(.6))
        archived = pulses('control_capacity_0.6_b0.5')['gross']
        for n in range(10):
            y, total = step(y, p._replace(fire=900), .3, 'Radau')[:2]
            self.assertLess(abs(total - archived[n]), 1e-5)
            y = step(y, p, .7, 'Radau')[0]


if __name__ == '__main__':
    unittest.main()
