# Reproduce the L-DOPA atlas

From the repository root on Linux, use Python 3.12 and a C99 compiler called `cc`. The pulse runner generates its right-hand side from the reference Python expressions and compiles it locally. The reference package and its data files are unchanged. No external downloads or credentials are needed after dependency installation.

```bash
python -m pip install -r experiments/phase05b1/requirements.txt
bash experiments/phase05b1/run_all.sh /tmp/neurogenesis-05b1
python -m unittest discover -s tests -v
```

The shell script takes an output directory and defaults to a fresh temporary directory. Use a fresh path to preserve prior executions. To run individual stages, set `NG05B1_OUT` to the same directory throughout. The ordering, commands, log names and final hash inventory are executable in [run_all.sh](run_all.sh). The [frozen design](PROTOCOL.md), [scientific report](../../docs/PHASE_0_5B_1.md) and [archived results](../../results/phase-0.5B-1/) accompany the source.

## How to read the outputs

| File | Unit of observation and interpretation |
|---|---|
| phenotype_atlas.csv | One fingerprint per primary train prefix or auxiliary challenge. Filter `record_class=primary` for the planned train screens. The same arm at nine prefixes shares its early trajectory. Other classes identify cycle, elapsed-time, threshold, feedback, kinetic settled-rescue, matched-time, matched-pair and controller-gain diagnostics. |
| parameter_sensitivity.csv, acute_rest.csv.gz, acute_onset.csv | Resting concentrations and directional fluxes, WT differences, unstimulated time course and exact derivative differences at the acute switch. Fixed-feedback control uses the WT multiplier. |
| *_pulse_release.npz, diagnostic_pulses.npz, probe_pulses.npz | Every active-pulse gross amount, keyed by arm. NPZ arrays use zero-based indexing, so index 999 is pulse 1,000. |
| *_states.csv.gz, *_recovery.csv.gz | Nine-state raw vectors at start/offset and at recovery checkpoints, keyed by arm and train length. No interpolation across pulse boundaries. |
| directional_snapshots.csv.gz | All nine concentrations, directional fluxes and WT deviations at primary start and offset. At offset the fluxes use the left-hand active drive. |
| compensation_analysis.csv | Integrated directional flows through the last active offset, counterfactual proportional-TH comparison and dopamine, L-DOPA and vesicular mass-balance residuals. |
| recovery_analysis.csv | First passage in seconds toward own or WT resting V, and V after 900 s. The additional raw times include 1, 5, 15, 30, 60, 120 and 360 minutes. |
| interaction_analysis.csv, factorial_equilibria.csv | Unscaled and normalized late-release interactions and single controls, plus full factorial equilibrium screen. A refined cell is identified by TH=0.625. |
| rescue_analysis.csv, rescue_treatment.csv.gz | Rescue challenge outcomes and pretreatment histories. Seconds at 900 appear on both sides of the transient-input switch. |
| hypothesis_verdicts.csv, hidden_threshold_sensitivity.csv | Locked scores and sensitivity to the near-reference and impairment cutoffs. |
| threshold_probes.csv, threshold_brackets.csv | Actual bisection evaluations and final operational crossing brackets. |
| cycle_analysis.csv, cycle_time_controls.csv, schedule_controls.csv | Repeated-train outcomes, elapsed-time controls, equal-time/equal-count contrast. |
| matched_phenotypes.csv, matched_pair_sensitivity.csv, upstream_pairs.csv, acute_aadc_controls.csv | Matched resting E contrasts, drive/parameter sensitivity, upstream comparisons and immediate kinetic controls. |
| settled_rescue_controls.csv, controller_sensitivity.csv | Holding L after equilibration vs a frozen resting target in WT, and controller-gain dependence. These diagnostic series carry their own parameter and observable fields. |
| publication_replay.csv.gz, publication_raster.csv | Auxiliary Figure 3/5/9/11 trace replays and errors against available publication raster points. |
| baseline.csv, verification.csv, independent_checks.csv, tests.log, manifest.json | Publication and archive checks, independent adaptive solver, recovery and cycle checks, actual unit test output, source/data digests and package versions. |

States are µM, instantaneous fluxes µM/h, drive and leakage constants h⁻¹, and integrated transfers µM-equivalent in the reference effective-volume convention. Concentrations in the atlas use the state IDs in [states.tsv](../../neurogenesis/data/states.tsv). `rest_*` in a cyclic or rescue challenge means the state **at that challenge's onset**. `th` in a rescue identifies the original deficiency. `modifications` gives the parameters active during stimulation, so endogenous restoration has WT TH at the challenge. The step or bolus and its duration are retained in the treatment history.

`late_release` means the final active-pulse amount at that prefix. `peak_eda` is the largest sampled E through that offset, including gaps. `clearance_half_s` is the first half-excess clearance after branching the first pulse into tonic rest. `cumulative_active_release` excludes gaps. `integral_gross` includes tonic release during completed gaps. `integral_AADC` and `integral_DAT` are throughput. A molecule may be recaptured more than once. True molecular provenance would require labeling. `net_DA_loss` is irreversible disposal; net change in the DA stock equals AADC minus that disposal. The externally supplied input first enters L. `compensation_flux` is the signed difference between actual TH flux and proportional WT flux at the nominal deficient capacity. Read that metric alongside actual parameters when TH is restored.

`own_t*_s` and `reference_t*_s` use absolute distance to the respective target at train offset. They report the first observed bracketed crossing through six hours. A missing time denotes a zero initial excursion or a crossing outside the observed window. Compare offset V and target to distinguish them. `first_abnormal_pulse` uses the first >5% difference in integrated release. First-state crossing uses 1% of matched control. Blank divergence fields indicate no detected crossing in the prefix or an auxiliary timing measurement that was not resolved between saved states. Equilibrated arms may differ at t=0. Internal-state flags use 20%, the overshoot flag uses 5%, and the matched-E flag compares pairs at 1,000 pulses. Undefined ratios and missing fields are preserved.

The source law in the rescue extension is U = max(0, AADC − TH + k(Lref − L)) µM/h with k=3,600 h⁻¹ in the targeted arm. The one-second tracking time is an analyst-selected controller implementation. At target it supplies exactly the missing endogenous flux if that is positive. When endogenous synthesis exceeds consumption the source turns off and L may rise. The sensitivity series varies k from zero to 36,000 h⁻¹. The constant and transient arms instead use (1−TH fraction) times reference TH at WT concentrations. Neither source implies transport across a blood-brain barrier.

The RK4 mesh is at most 5 ms, refined 64-fold at low E during stimulation. Edge restarts handle the discontinuous drive. Long rests use LSODA, with a log coordinate for L on complete blockade from positive L. One-sided rescue equilibrium uses Radau. Verification uses the separate adaptive DOP853 implementation calling the Python derivative and half-step RK4. No negative concentrations are clipped. Three archived exclusions are a failed uniform-step gate, a failed rescue equilibrium residual check, and a compiler-cache diagnostic for controller sensitivity. None contributes to hypothesis scores.
