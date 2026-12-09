# A chronic TH cap lowers onset and sustained output together, and the readouts that suggested otherwise depend on pulse amplitude

9 December 2026. Stage A of the owner's draft hypothesis ([source text](../experiments/phase05/HYPOTHESIS.md)). The [protocol](../experiments/phase05/PROTOCOL.md) was frozen at d594e8c before any engine code or run existed. Six predictions, scored below exactly as frozen. One of six was met.

Everything here is a property of the Best (2009) equations in one adult terminal under hypothetical drive schedules, with TH capacity as a dimensionless parameter. There is no iron in the model, no development, no noradrenergic half and no biological data scored. Nothing here is evidence about iron status, ADHD or any person.

## 1. Frozen verdicts

The signature SIG was an analyst operationalization of the draft's "normal at onset, dwindling by 15 to 30 minutes, a fraction by about 60": onset ratio O ≥ 0.80, retention R₁₈₀₀ ≤ 0.80 and R₃₆₀₀ ≤ 0.50. The thresholds are conventions.

| Prediction | Frozen criterion | Result | Verdict |
|---|---|---|---|
| P1 reference structure | A chronic TH-only cap satisfies SIG on some schedule | 0 of 12 cells, also 0 at O ≥ 0.9 and at O ≥ 0.7 | **Not met** |
| P2 extension E1 | Same, with E1 activation | 0 of 72 cells; no A_max on the grid, 2 to 20, meets it | **Not met** |
| P3 monotonicity | R_T does not rise as TH capacity falls | 78 violations, largest R_T = 1.42 | **Not met** |
| P4 discrimination | Clearance half-excess time unchanged by a TH cap (±10%) and ≥ 1.20 for a 25% DAT cut | TH-only 0.846 and 0.708; DAT-only 1.151 | **Not met** |
| P5 competing route | DAT-only has R₁₈₀₀ ≤ 0.95 and an early peak above reference | R₁₈₀₀ = 0.748 met; early peak 0.884 not | **Not met** |
| P6 acute bound | Acute complete block lower-bounds retention | 0 violations | **Met** |

The frozen falsification condition for NG-H3 (P1 and P2 both unmet, or P4 unmet) is satisfied for the variant tested. The scope of that statement is in section 6.

![Onset ratio against retention](../results/phase-0.5/onset_vs_retention.png)

## 2. Onset and sustained output fall together

A chronic cap re-equilibrates the terminal, and the autoreceptor feedback compensates only part of it. From `systems.csv`:

| TH capacity φ | TH flux, µM/h | Resting store | Resting EDA, nM | Onset ratio O, pulse train | O, sustained 3× |
|---|---:|---:|---:|---:|---:|
| 1 | 27.30 | 1.000 | 2.024 | 1.000 | 1.000 |
| 0.75 | 23.70 | 0.924 | 1.869 | 0.917 | 0.922 |
| 0.5 | 19.72 | 0.828 | 1.673 | 0.811 | 0.823 |
| 0.25 | 14.66 | 0.682 | 1.376 | 0.652 | 0.674 |
| 0.1 | 9.56 | 0.498 | 1.004 | 0.453 | 0.489 |

Onset stays at or above 0.80 only down to φ = 0.5, and there the extra waning in the reference structure is small: under sustained 3× drive R₁₈₀₀ = 0.982 and R₃₆₀₀ = 0.955. Where waning becomes large (pulse train, φ ≤ 0.25, R₃₆₀₀ = 0.585 and 0.417) the onset has already fallen to 0.65 and 0.45. The model does not dissociate the two through TH capacity alone, because the same cap that limits sustained output also lowers the store the onset draws on. An earlier extrapolation by the analyst from the ±10% archived runs, a store elasticity of about 0.28, implied a store near 0.86 at φ = 0.5. The actual 0.828 shows the autoreceptor compensation saturates.

The draft's own step 4 assumes the stores load adequately at rest despite a capped TH. Holding the resting store at reference needs an extra compensating term that is not in the model. That case was not tested (section 6).

## 3. Where TH capacity does matter

Applied acutely at onset, so the store is intact by construction (O = 1), TH capacity has a real effect on sustained output in the reference structure, but it is large only under the most intense drive:

| Acute φ | Sustained 3×, R₁₈₀₀ / R₃₆₀₀ | Pulse train, R₁₈₀₀ / R₃₆₀₀ |
|---|---|---|
| 0.5 | 0.941 / 0.879 | 0.699 / 0.635 |
| 0.1 | 0.894 / 0.781 | 0.388 / 0.187 |
| 0 | 0.882 / 0.756 | 0.299 / 0.030 |

Complete TH block costs 12% of sustained output at 30 min and 24% at 60 min under mild drive, consistent with the store's roughly 3 h turnover by synthesis (80.97 µM / 27.3 µM/h). The earlier archived-budget reading is borne out: in the intense train the late floor depends on synthesis. This is why the schedule sweep was frozen, and an earlier statement by the analyst that TH cannot matter at 15 to 60 minutes was too strong.

The pulse train is not a 15 to 60 minute process, though. The archived Phase 0.2C-2 control shows per-pulse release at 17% of pulse 1 by pulse 100. In this run the reference's pulse-900 peak is 5.7% of pulse 1 even with TH intact (W₉₀₀ = 0.057), so the S2 retention values compare late floors of two systems that have already collapsed. The sustained schedules S1 are the ones on the draft's timescale: the reference wanes to 0.87 and 0.81 of onset at 30 min under 3× and 10× drive, and to 0.77 and 0.69 at 60 min.

## 4. Extension E1

Activity-dependent TH activation, as designed, makes TH capacity limiting under sustained elevation, and the effect grows with A_max. Under sustained 3× drive with A_max = 20, R₁₈₀₀ is 0.804, 0.629 and 0.506 at φ = 0.5, 0.25 and 0.1. But the onset ratios at those caps are 0.82, 0.67 and 0.49, so SIG is not reached at any onset floor tested. E1's parameters are unknown and the grid is a bound, so this says what activation the hypothesis would need and not that the activation exists. The reference's own `th_ki_c` of 110 µM against a reported nanomolar high-affinity dopamine site on TH is a preserved conflict and was not reconciled.

## 5. A competing route, and two readouts that failed on the observable

**Chronic DAT reduction.** A 25% cut in DAT capacity (d = 0.75) gives, on the pulse train, onset 0.884 with R₁₈₀₀ = 0.748 and R₃₆₀₀ = 0.757. It is the only lesion tested that has both onset at or above 0.80 and R₁₈₀₀ at or below 0.80. It does not satisfy SIG because R₃₆₀₀ is far above 0.50. Under sustained elevation DAT-only has little extra waning, with O = 1.16 to 1.24 and R between 0.94 and 1.06. This reading of the frozen metric columns was not a frozen prediction. The NG-009 direction of a raised early peak was derived for an acute reduction and does not carry over to the chronic case on the pulse train (0.884).

**P4 failed on its observable.** Post-hoc, across the TH-only systems the half-excess time follows C/C_ref ∝ (peak ratio)^0.81, so it tracks pulse amplitude through the saturable clearance (Km 0.2 µM against peaks of 2 to 5 µM). A smaller store gives a smaller pulse and a shorter apparent clearance. Correcting the DAT-only value for amplitude gives about 1.27 against an analytic 1.33. The frozen measure was mis-specified. It is reported as failed and not re-scored.

**P3 mixes artifact and effect.** Post-hoc, the extracellular readout departs from store-based retention by up to 0.117 on the sustained schedules (30× drive, φ = 0.1, 60 min) and 0.113 on the pulse train (φ = 0.1, 30 min). For example, under 10× and 30× sustained drive, at φ = 0.1 and 1800 s, R is 1.010 and 1.177 by EDA excess and 1.001 and 1.079 by store. A real residual of up to +8% remains, because a smaller store depletes proportionally less under strong drive. On the pulse train at φ = 0.1 and 3600 s, peak-excess R is 0.417 against 0.525 by gross release. The P3 violation stands as scored, and about half of its size on the sustained schedules is the readout. On the pulse train the violation is a crossing: capped systems retain more than the reference at 15 min (R₉₀₀ up to 1.42 at φ = 0.1, 1.45 by store) and less by 30 min, because a smaller store reaches its floor from lower down. The same shape of reversal was found for turnover in NG-007.

## 6. What this leaves for the hypothesis

The frozen falsification condition is met for **the variant tested**: an uncompensated chronic TH cap, with the thresholds above and the E1 grid tried. That is the NG-H1 convention, a status that applies to the tested variant and preregistered criteria. It does not falsify the biological hypothesis, which this model cannot address. It also leaves open the variant the draft actually describes, where the resting store is held at reference by some compensation while TH capacity is capped. That variant needs a new frozen protocol, and I would expect it to fail in the reference structure under sustained drive. Even complete acute block costs 12% at 30 min under 3× drive, so the case would rest on E1 or an equivalent mechanism with no source.

Proposed Stage A2, not frozen and not run: (1) a compensating arm that holds the resting store at reference using the matched-state machinery of Phases 0.2A and 0.2B; (2) the sustained schedules only, since they are on the draft's timescale; (3) store or gross-release observables and an amplitude-matched clearance in place of peak excess and half-excess time; (4) DAT-only and TH-only as separate arms scored against matched-onset criteria. The noradrenergic Stage C trigger, a TH-limited regime under a sourced extension, is not met, so noradrenaline stays unmotivated.

## 7. Verification record and deviations

* 54 of 54 tests pass: the 38 existing unchanged and 16 new gates ([log](../results/phase-0.5/verification_tests.log)). These support numerical claims only.
* The grid ran 77 jobs with 0 numerical failures ([manifest](../results/phase-0.5/run_manifest.json), [stdout](../results/phase-0.5/run.log)). Scores: [score.log](../results/phase-0.5/score.log).
* **Erratum.** The gate "a = 0 at rest" was too literal and failed once on a 3.1e-15 solver artifact. It was restated as `a < 1e-12`, recorded in PROTOCOL.md. No equation, threshold or prediction changed.
* **Python version.** The pinned environment is the 3.12 line. These runs used Python 3.13.18 with the pinned numpy 2.3.5 and scipy 1.17.0. The whole suite passed on it.
* **Observed before the run.** A plumbing smoke test printed the φ = 0.5 resting store, 0.828, before the grid. It did not change any threshold or design.
* **Deviation from the proposal.** The pooled-vesicle extension was deferred, with the reason recorded in PROTOCOL.md.
* The post-hoc diagnostics ([script](../experiments/phase05/posthoc.py), [log](../results/phase-0.5/posthoc.log)) were written after the verdicts were read and change none of them.

Reproduction commands are in [experiments/phase05/README.md](../experiments/phase05/README.md).
