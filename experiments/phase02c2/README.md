# Reproduce the acute reuptake-reduction comparisons

Run from the repository root with the Phase 0.1 locked requirements installed. Set `NG02C_OUT` to an empty directory to preserve the archived results. Scoring and verification read the pulse records written by `trains`, so run them in order.

```sh
export NG02C_OUT=/tmp/neurogenesis-c2-run
export OPENBLAS_NUM_THREADS=1
export MPLBACKEND=Agg
python -m experiments.phase02c2.trains
python -m experiments.phase02c2.balances
python -m experiments.phase02c2.score
python -m unittest discover -s tests -v
```

The regression tests in `tests/test_phase02c2.py` read `results/phase-0.2C-2` directly, not `NG02C_OUT`, so they check the archived records rather than a fresh run.

## Design

Sixteen trains of 1,000 pulses. Two turnover factors (0.6 low, 1.4 high) crossed with four reduction fractions on the primary capacity form; the competitive Km form, a re-equilibrated start and a 0.5 s onset interval are separate one-factor probes at `b` = 0.5. Eight of those trains are recomputed by `balances` under DOP853 with nine directional flux integrals.

## Data dictionary

- `pulses_<schedule>_<form>_<factor>_b<b>[_eq].csv` holds, per active phase: integrated release during the 300 ms (`gross`, µM-equivalent on the equal reference volume basis), absolute and excess extracellular peaks from a 301-point grid within the phase, the three dopamine concentrations at offset, the instantaneous onset release per second, and positivity and balance diagnostics for the active phase and the following gap. `peak_excess` subtracts that run's own starting extracellular level, so it includes dopamine accumulated across earlier pulses and is not a per-pulse release measure.
- `states_<tag>.npz` holds float64 concentrations in model order, indexed by pulse minus one, phase, fractional time within phase, state. It also stores the starting state, the starting extracellular level and the verified distance of that system's own equilibrium from the common WT state.
- `budget_<tag>.csv` gives independently integrated directional amounts per segment: vesicular loading and leak, release, DAT recapture, AADC synthesis, TH, cytosolic loss, extracellular catabolism and removal, with vesicular and total mass balance residuals.
- `verification.csv` summarises each audited train: release discrepancy against LSODA, worst balance residual, cumulative amounts and the recaptured-over-released fraction.
- `scores.csv` and `verdicts.csv` hold the quantities behind each frozen prediction and its met or not-met decision. Predictions were scored on the capacity form only; the other forms are descriptive.

`b` is a dimensionless reduction of a model transport parameter. It is not a dose, an occupancy, a drug concentration or any clinical quantity, and the two implementations of it are not interchangeable.
