# Prospective comparison freeze • Phase 0.2C-2 • 6 December 2026

Acute reuptake reduction applied to the hidden-turnover pair of Phase 0.2C-1. Baseline e2072bd supplies all biological equations. One effective terminal, equal model volumes, deterministic hypothetical schedules. No parameter is fitted and no independent biological recording is scored. This is a computational perturbation study of the Best (2009) reference. No drug pharmacokinetics, dose, occupancy mapping, species transfer or clinical interpretation is represented or claimed.

## Systems compared

Turnover pair from Phase 0.2C-1: scale forward MAT capacity by s and set leak = s(leak_WT + tonic fire) − tonic fire, for s = 0.6 (low) and s = 1.4 (high). Both share the common WT resting state. Verify own equilibria within 1e-6 µM against WT before perturbation, and verify unblocked first and tenth pulse amounts against the archived control within 1e-5 µM.

## Perturbation

Reuptake reduction fraction b ∈ {0, 0.25, 0.5, 0.75}. Primary implementation scales DAT capacity: dat_v → (1 − b) × dat_v. Structural alternative, run as a separate one-factor probe: competitive form dat_k → dat_k / (1 − b) at unchanged capacity. The two forms are not interchangeable; report both separately and do not average them.

Blockade is applied **acutely**, at the system's own unblocked resting equilibrium, at train onset. The resting state is therefore not re-equilibrated under blockade. A re-equilibrated comparator at b = 0.5 is run as a separate limiting case. An acute parameter switch, a re-equilibrated parameter set and a lifelong genotype are three distinct experiments.

## Schedules

300 ms active phase at 900/h with 1 s onset interval, 1000 pulses, as in the 0.2C-1 control. The 0.5 s interval is run as a separate one-factor probe. Save every pulse record and the sampled state trajectory. Onset interval includes active time. No conversion from the fractional release coefficient to spikes, firing frequency or stimulation current is attempted; the drive remains a hypothetical coefficient.

## Frozen predictions

Contrasts are high minus low relative to low unless stated. Gap means the low-versus-high difference in integrated pulse release. Reference comparisons use the b = 0 run of the same system and schedule.

* **P1 — gap compression.** Increasing b reduces the largest relative turnover gap over the train by at least 10% of its b = 0 value, monotonically in b.
* **P2 — depletion cost.** At pulse 1000, integrated release under b = 0.75 is at least 10% below the b = 0 value in both systems.
* **P3 — divergent observables.** At pulse 100 there exists a b for which extracellular peak excess rises by at least 10% above b = 0 while integrated gross release falls by at least 10%. This is the preregistered dissociation test between an extracellular readout and gross release.
* **P4 — asymmetry.** The relative change at pulse 1000 from b = 0 to b = 0.75 differs between the low and high systems by at least 10% of the low system's change.

A prediction is scored on the primary capacity implementation. Record the competitive form, the re-equilibrated comparator and the 0.5 s probe descriptively. Report failures and sign reversals. A satisfied prediction is a property of these equations under these schedules, not evidence about tissue.

## Numerical acceptance

LSODA against an independent DOP853 recomputation of selected trains, largest active-phase release discrepancy < 1e-5 µM-equivalent. Total DA balance error < 1e-6 µM per segment. Minimum solver-node state ≥ −1e-9 µM. Record solver settings, package versions and actual stdout. Preserve every failed or censored case.

## Out of scope

No drug concentration, dose, administration route, timing, occupancy level or treatment inference. No behavioral, cognitive or clinical endpoint. No claim that any b corresponds to any real intervention. Biological validation of this model's reuptake handling remains open and unaddressed by this phase.
