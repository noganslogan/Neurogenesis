# Phase 0.7 protocol: the DAT-capacity mapping of the reference model against DAT-expressing striatum (heterozygous mice and iron-deficient rats)

Frozen 15 December 2026, before any Phase 0.7 model run. Evidence: [evidence record](../../docs/PHASE_0_7_EVIDENCE.md) and [evidence/phase07](../../evidence/phase07/). Structural audit: [audit](../../docs/PHASE_0_7_AUDIT.md). The freeze commit is the commit that adds this file; later changes appear only as dated errata at the end. The model is `neurogenesis/model.py` of the published release v0.3.0 (the file and `parameters.tsv` are byte-identical to the Phase 0.5 and 0.6 code). No equation is added or changed in any arm. Clinical applicability is outside project scope.

## 1. Questions and the hypotheses registered before the run

Phase 0.6 could not test the transporter route of the Developmental Dopamine Recycling Insufficiency (DDRI) hypothesis (NG-H5, proposed by Noah Logan) because its benchmark cells reportedly have no DAT. This phase tests the DAT-capacity mapping of the reference in preparations that have the transporter, using lesion sizes that were measured in the same or sister studies, and then asks what the mapping implies for repeated stimulation.

* **NG-H6 (structural prediction, registered before the run).** Within the reference structure (release first order in the store; DAT capacity, TH, autoreceptor and loading as the only parameter changes), no arm meets both the printed basal extracellular dopamine rise (J1) and the printed evoked-release deficit (J2) of the DAT heterozygous mouse, because their bands are disjoint on the store ratio (audit section 3). Prior that some arm meets both: 0.01. Falsified if any arm of section 3 meets J1 and J2 together at the primary cell.
* **NG-H7 (premise test, registered before the run).** The DAT capacity lesion measured in post-weaning iron-deficient rat striatum (-30 percent), with nothing else changed in the unchanged reference, reproduces four of the measured steady-state features: raised extracellular dopamine (R1), tissue dopamine not raised (R2), unchanged fractional potassium-evoked release (R3) and an attenuated response to reuptake block (R4). Prior that all four are met by arm `datID70`: 0.40 (product of the section 5 priors). Status when not all four are met: "Falsified hypothesis (tested variant: DAT-only lesion at the measured size)".

Neither hypothesis can return "Falsified" for DDRI, which is a hypothesis about sustained neurotransmission that no benchmark here measures.

## 2. Inputs (all from the evidence record; no benchmark value is fitted)

| Input | Value | Source row |
|---|---|---|
| DAT scale, Jones heterozygote `s_J` | 9/16 = 0.5625 | M02, M01, D03 |
| DAT scale, Kramer heterozygote `s_K` | 0.409/0.648 = 0.631173 | M32, D04 |
| DAT scale, rat caudate putamen `s_ID70`; nucleus accumbens `s_ID80`; stress `s_ID50` | 0.70; 0.80; 0.50 (unmeasured) | M40, M41, D18 |
| D2 remaining fraction a, b | 0.5; 0.3, entering as `auto_ref` x 2.0 and x 3.333333 | M70, M71, D15, D16 |
| TH protein scale (contradictory arm) | 0.41 | M19, D17 |

A capacity lesion multiplies `dat_v` and leaves `dat_k` unchanged (ligand affinity unchanged in the rat, M42; k = Vmax/Km in the mouse, M25). The autoreceptor lesion multiplies `auto_ref` (the Phase 0.5 and 0.6 `auto` convention: a larger half-point lowers sensitivity). Both are parameter-only; the arms call `experiments.phase06.arms.lesion_params`.

## 3. Arms (15)

| Arm | Lesion (multipliers) | Free or hypothesized parameters P | Evaluated on |
|---|---|---|---|
| `ref` | none | 0 | the control of every ratio |
| `datJ` | dat 0.5625 | 0 | J1 to J6 (primary of the heterozygote) |
| `datJ_D2a` | dat 0.5625, auto 2.0 | 1 (D2 fraction, hypothesized) | J1 to J6 |
| `datJ_D2b` | dat 0.5625, auto 3.333333 | 1 | J1 to J6 |
| `datJ_TH41` | dat 0.5625, th 0.41 | 0 (measured protein; activity reported unaltered) | J1 to J6 |
| `datJ_comp` | dat 0.5625, th solved so that the resting store equals the control's | 1 (solve, target 1.0 is a hypothesis) | J1 to J6 |
| `datK` | dat 0.631173 | 0 | K1 (primary of the second heterozygote) |
| `datK_D2a` | dat 0.631173, auto 2.0 | 1 | K1 |
| `datID70` | dat 0.70 | 0 | R1 to R5 (primary of the rat) |
| `datID70_D2a` | dat 0.70, auto 2.0 | 0 (measured, presynaptic share assumed to be all) | R1 to R5 |
| `datID70_D2b` | dat 0.70, auto 3.333333 | 0 | R1 to R5 |
| `datID70_comp` | dat 0.70, th solved to the control's store | 1 | R1 to R5 |
| `datID80` | dat 0.80 | 0 | R1 to R5 |
| `datID80_D2a` | dat 0.80, auto 2.0 | 0 | R1 to R5 |
| `datID50` | dat 0.50 | 1 (unmeasured stress) | R1 to R5 |

A store-setter solve (`_comp`) finds the multiplier x of `th_v` by Brent's method on log x in [-3, 3] with absolute tolerance 1e-10 on the resting store; if the target is outside the bracket the arm is recorded UNREACHABLE and scored NOT EVALUABLE.

## 4. Observables (frozen definitions)

Concentrations are in µM of the model's normalized compartment, amounts in µM-equivalent at equal weights, rates per hour unless stated; a transfer between compartments conserves the amount, and every integration segment checks d(C + V + E)/dt against AADC - cda_loss - CATAB - removal (section 7). Resting values are the equilibrium of `neurogenesis.model.equilibrium` with a residual below 1e-8 µM/h.

| Name | Definition | Used by |
|---|---|---|
| E | resting extracellular dopamine | J1, R1 |
| tissue | C + V (resting) | J6, R2 |
| CATAB | cat_v E/(cat_k + E) at rest | J3 |
| DOPAC index | loss_c C divided by tissue | J4 |
| HVA index | the HVA state divided by tissue | J5 |
| k_tot | (DAT + removal + CATAB)/E at rest, per hour | R5, audit |
| pulse | the release rate fire is set to m fire0 for w seconds from rest, then back; the extracellular excess is E(t) - E(rest) for 2 s; **G** = integral of (fire(t) - fire0) V dt over the pulse; **peak** = max of the excess. The drive m is set on `ref` so that its peak equals P, then the same m is used for every arm in that bath and pulse variant | J2, K1 |
| K+ window | 5 s at m = 320 from rest, pool fraction F1 = G/V(at onset) via `experiments.phase06.engine.run_schedule` | R3 |
| block response | dat_v multiplied by 1 - b from rest, all other parameters fixed, state read at time t; fold = E(t)/E(rest) | R4 |
| tau (descriptive) | decay time of the post-pulse excess between 50 and 10 percent of the peak, from the logarithmic ratio | diagnostic only |

## 5. Claims, bands and priors

A claim is MET when the arm's value lies in the closed band. Bands are computed in [derived.tsv](../../evidence/phase07/derived.tsv) from printed values and rules recorded there. Class HELD means the arm was not fitted to it; STRUCT means it follows from the lesion by construction. Priors are the analyst's for the primary arm, set after the audit (section 6 of the audit) and before the run.

| Claim | Quantity (arm over `ref`) | Band | Class | Prior (primary arm) |
|---|---|---|---|---|
| J1 | E ratio | 1.411806 to 2.098986 | HELD | 0.03 |
| J2 | G ratio | 0.393750 to 0.731250 | HELD (text-level) | 0.05 |
| J3 | CATAB ratio | 1.089232 to 2.660768 | HELD | 0.85 |
| J4 | DOPAC index ratio | 1.153846 to 1.545455 | HELD | 0.10 |
| J5 | HVA index ratio | 2.631579 to 4.117647 | HELD | 0.02 |
| J6 | tissue ratio | 0.597059 to 0.916667 | HELD (derived) | 0.80 |
| K1 | peak ratio | 1.160000 to 1.480000 | HELD | 0.12 |
| R1 | E ratio | 1.150000 to 1.680000 | HELD | 0.55 |
| R2 | tissue ratio | 0.700000 to 1.100000 | HELD | 0.85 |
| R3 | F1 ratio at m = 320 | 0.850000 to 1.150000 | HELD | 0.92 |
| R4 | fold ratio (arm over `ref`) at b = 0.5, t = 600 s | 0 to 0.990000 | HELD | 0.92 |
| R5 | k_tot ratio | 0 to 0.990000 | STRUCT | 0.99 |

J2 reads the words "similar extent" and K1 has no printed error term; both are flagged text-level in the evidence record and reported separately so that their bands cannot hide a verdict.

## 6. Primary cell and applicability variants

Primary cell: bath (`remove`) x 1; pulse w = 0.1 s with a control peak of 0.5 µM; K+ drive m = 320; block b = 0.5 read at 600 s. Variants: bath x 0.1 and x 10; pulse w in {0.05, 0.1, 0.3} s and control peak in {0.25, 0.5, 1.0} µM; K+ m in {160, 320, 640}; block (b, t) in {(0.5, 600), (0.9, 600), (0.5, 60), (0.5, 1800)}. A verdict is "applicability-dependent" when any variant changes the status of a claim for a primary arm.

## 7. Verification gates (run before any claim is scored)

| Gate | Check | Tolerance |
|---|---|---|
| 1 | every resting equilibrium has residual below | 1e-8 µM/h |
| 2 | `ref` equals the committed Phase 0.6 control (V = 80.96621304812626, E = 0.0020236842793727263) | 1e-9 relative |
| 3 | the model's low-concentration clearance constant of `ref`, k_tot, equals its algebra from the printed parameters | 1e-3 relative |
| 4 | `ref` K+ pool fraction at m = 320 equals the committed Phase 0.6 value in `results/phase-0.6/run/observables.csv` column F1 | 1e-9 relative |
| 5 | total-dopamine balance error of every pulse, window and block integration | 1e-6 µM-equivalent, minimum state above -1e-9 |
| 6 | G of a pulse equals (m - 1) fire V w to | 1.5 percent for w up to 0.3 s |
| 7 | Radau replay of every primary-cell pulse agrees with LSODA on G and peak | 1e-6 relative |
| 8 | the scorer's synthetic-array tests pass (run by the runner, log kept) | all |
| 9 | each store-setter solve returns a store within | 1e-8 µM of the target |

A failed gate stops the scorer. Solver LSODA, rtol 2e-9, atol 1e-12 (as Phase 0.6); no random numbers.

## 8. Scoring and decision rows (wording is frozen)

Per arm and cell, claims are MET, NOT MET or NOT EVALUABLE. The decision rows use the primary cell.

* **Q1 (heterozygote, `datJ`).** "Reproduced: J1 and J2 met", or "Partly reproduced: J1 met, J2 not met", or "Partly reproduced: J2 met, J1 not met", or "Not reproduced: neither J1 nor J2 met". The values of J3 to J6 are listed.
* **Q2 (NG-H6).** "Structural gap confirmed: no arm meets J1 and J2 together" when no arm of `datJ`, `datJ_D2a`, `datJ_D2b`, `datJ_TH41`, `datJ_comp` meets both; otherwise "Structural gap not confirmed" with the arms.
* **Q3 (competing readings of the heterozygote lesion).** The J claims met by each of the five arms and the arm with the most; ties listed.
* **Q4 (rat, `datID70`).** "DAT-only lesion reproduces k of the four held-out rat claims (R1 to R4)" with the claims named; the same for the other rat arms.
* **Q5 (NG-H7 and the premise row of NG-H5).** Row P-i "premise compatible": `datID70` meets R1, R2, R3 and R4. Row P-ii "premise partly compatible": two or three of them. Row P-iii "premise not reproduced": at most one. Whatever the row, the status text for NG-H5 keeps "Unvalidated mechanistic hypothesis" and adds that sustained release is untested; NG-H5 is never "Falsified" by this phase.
* **Q6 (second heterozygote).** K1 for `datK` and `datK_D2a`, stated with the model's tau ratio against the measured 1.584 as a diagnostic.

## 9. Surprise rule

For the primary arm of each preparation (`datJ`, `datK`, `datID70`): a claim MET with prior at most 0.25, or NOT MET with prior at least 0.75, is a surprise cell. Each surprise is inspected in the actual traces for numerical artefact, equation structure, bounds, measurement definition and prior literature, with a prospective falsifier, before any claim is made.

## 10. Post hoc list (declared now; none changes a verdict)

1. **Sustained release** at the measured lesions: gross release per pulse over a 1 Hz train of 300 pulses of 0.3 s (the Phase 0.5A3 protocol, drive set on `ref`), as ratios to `ref`, for `datJ`, `datJ_comp`, `datJ_D2a`, `datID70`, `datID70_comp` and `datID70_D2a`; and four 5 s K+ windows 120 s apart (the Phase 0.6 procedure) for the same arms. These are the model's predictions for experiments that have not been done; they are registered as candidate predictions, not scored.
2. **Log-slope** of extracellular dopamine against reciprocal clearance, ln(E ratio)/ln(1/k ratio), for data and arms (audit section 6).
3. **Km sensitivity** of Q1 with `dat_k` x 1.6 and x 2.
4. **Tonic and evoked split.** An exploratory wrapper multiplies only the evoked part (m - 1) fire of the release rate by a factor g in (0, 1], leaving the tonic fire V unchanged; g is fitted to J2 alone. It is accepted as compatible with the heterozygote data only if the arm `datJ_D2a` or `datJ_comp` with that g meets J1, J2, J3 and J6 together, with g the only fitted parameter. The wrapper is a labelled extension, never a reference arm, and is kept in a separate module.

## 11. What a result can and cannot say

A MET claim is benchmark agreement for the lesion sizes that were measured and mechanistic compatibility only where a hypothesized parameter was involved. The model has no iron, the heterozygote is a genetic reduction, the rat values are abstract-level, and no benchmark measures repeated stimulation. Nothing here validates DDRI or any clinical statement. Calibration overlap: the clearance constant of the Jones heterozygote is both an input and the denominator of the tonic-flux argument; J1 and J3 come from different experiments of the same paper than k. The analyst saw the benchmark values and the committed audit rows when setting bands and priors; the bands follow printed values by the rules in `derived.tsv`, not from any model result.

## 12. Outputs and commands

```
python -I tools/verify_phase07_sources.py --jones PAGE         # evidence checks
python -m experiments.phase07.run --out results/phase-0.7/run --workers 1
python -m experiments.phase07.score --run results/phase-0.7/run
python -m experiments.phase07.posthoc --run results/phase-0.7/run --out results/phase-0.7/posthoc
python -m unittest discover -s tests
```

Raw outputs (systems, observables, gates, manifest) are committed before scoring; the scorer's outputs are committed before they are inspected.

## Errata

**Erratum 1 (15 December 2026, appended after the frozen run, about a difference noticed while the engine was written and before the run).** Section 3 states a Brent tolerance of 1e-10 "on the resting store" for the store-compensation solves. The implemented root solve uses `xtol` = 1e-12 on log x (`constants.COMP_XTOL`), and the acceptance test is gate 9 of section 7 (the store within 1e-8 µM of the target; measured 5.2e-12 µM). No verdict depends on the difference. Separately, the primary block fraction of R4 (b = 0.5) was an arbitrary choice: the printed cocaine effect in slices (Jones 1998, Table 1: clearance reduced 21 to 22-fold, b of about 0.95) was not used to set it. The frozen choice stands and the report states the consequence; b = 0.9 is a frozen variant and b = 0.95 and 0.99 were added post hoc.
