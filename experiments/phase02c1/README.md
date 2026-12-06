# Reproduce the hidden-turnover comparisons

Run from the repository root with its requirements installed. Set NG02C_OUT to an empty directory to preserve archived results. The baseline suite was run at the protocol freeze before adding the new tests. The final suite additionally checks the reversal from saved states.

```sh
export NG02C_OUT=/tmp/neurogenesis-c1-run
export OPENBLAS_NUM_THREADS=1
export MPLBACKEND=Agg
python -m experiments.phase02c1.engine
python -m experiments.phase02c1.trains
python -m experiments.phase02c1.balances
python -m experiments.phase02c1.interventions
python -m experiments.phase02c1.score
python -m experiments.phase02c1.followup
python -m experiments.phase02c1.clamps
python -m experiments.phase02c1.resolution
python -m unittest discover -s tests -v
```

## Data dictionary

- Each states NPZ holds float64 concentrations in model order (BH2, BH4, tyrosine, L-DOPA, cytosolic DA, vesicular DA, extracellular DA, HVA, tyrosine pool). Index by pulse minus one, active/gap, fractional time within phase, state. Both sides of every switch are retained. All nine states and the known drive determine every flux. The files are finite samples of continuous solver trajectories.
- Each pulses CSV stores the integrated release during the active 300 ms, three concentrations at offset, instantaneous onset release per second, and per-phase positivity and balance diagnostics. The two factor suffixes denote low and high turnover. Cumulative amount is concentration-equivalent on the equal reference volume basis. Absolute molecules per terminal are unknown.
- The budget CSVs are independent integrated flux measurements (µM-equivalent per segment); chronology contains absolute concentrations (µM), fluxes (µM/s), a dimensionless feedback multiplier, and paired signed differences. Concentration percentages use WT resting levels. Instantaneous flux percentages use the low comparator. Pulse percentages divide by the low pulse amount.
- The recovery CSVs branch independently at pulse offset. Long-rest files add separate branches, and recovery_paths includes the uninterrupted tonic path. Intervention recovery includes the final 0.7 s inter-pulse gap before the 300 s rest. state_replay distinguishes parameter and state effects.
- Detector signals have scenario-dependent units. Synthetic noise uses fixed seeds. Sham tests use independent standardized noise. Threshold crossings are upper bounds on continuous crossing times at the specified grid resolution. NaN means no crossing in that file's observation window.
- Cumulative contrasts are high minus low from the common initial condition through the indicated offset, including intervening tonic release. Clamp runs impose one low flux on the high trajectory; boundary_stop flags censored simulations. Amount accumulated up to a stop is a partial segment.
- The predeclared scoring rules are in PROTOCOL.md. Long rest, refined sampling, cumulative attribution, flux clamps and numerical shams are supplementary diagnostics. Numerical verification and sensitivity experiments use the published reference equations; clamps are explicitly imposed counterfactuals.
