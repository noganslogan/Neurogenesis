# Phase 1.2 — Frozen protocol and acceptance criteria

**Status:** FROZEN. This file is committed *before* any Phase 1.2 experiment script is run. Any later change must be appended as a dated amendment, with its reason, below the line at the end. The commit hash of this file is recorded in every Phase 1.2 output manifest.

**Owner approval:** Noah Logan approved the Phase 1.2 investigations on 2026-12-10 (chat instruction). The protocol was drafted by Claude (AI-assisted).

## 0. Prior exposure — these are NOT blind predictions

Some of the outcomes tested here have already been seen, so this phase does not test blind predictions. The prior exposure is:

- **Review experiments E1–E6** (`manuscript/review-evidence/`, Phase 1.1) were run before this protocol existed. The outcomes already seen include:
  - the Best 2009 text-printed steady-state, flux and half-life targets in E1;
  - the four p.11 vda values and their perturbation sensitivity (E2);
  - seed independence (E3);
  - Figure 7 B/C peaks under pulse-width scaling (E4);
  - Figure 7 B/C peaks under a single amplitude scale fitted on WT-B (E6);
  - the archived Phase 0.2A result NG-006.
- **The Figure 7 raster image** (all panels, including D) was viewed by eye before this protocol was frozen. **No model simulation of panel D has been run** by this reviewer, and none is recorded in the archived results that this reviewer has read.
- **Yao & Kim (2025) code** was read (rate functions and ODE assembly) before freezing. Its steady-state outputs have **not** been computed.

The status vocabulary below therefore labels every result by its exposure.

## 1. Status vocabulary (applied to every scored quantity)

| Label | Meaning |
|---|---|
| **CALIBRATED** | The printed value was used, by Best et al. or by this project, to choose a parameter or input. Agreement is expected and is weak evidence. |
| **CALIBRATION-OVERLAP (unknown)** | An input came from a source (e.g. Yao & Kim cofactors) that may itself have been tuned to this target. |
| **HELD-OUT (exposed)** | Not used for fitting, but the outcome was seen before this protocol was frozen. |
| **HELD-OUT (unexposed)** | Not used for fitting, and the model outcome had not been computed before freezing. The closest thing to a prediction in this phase. |
| **STRUCTURAL** | Follows algebraically from printed equations and printed values, whatever the implementation. It tests the *paper's internal consistency*, not the reconstruction. |
| **UNRESOLVED** | Fails its acceptance rule, or cannot be scored. |

## 2. Computational environment

- Model code: `neurogenesis/` exactly as in tag `v0.3.0` (`1c408d1`). Every script asserts `git diff --quiet v0.3.0 -- neurogenesis` and records the result. Experiment-specific variants are implemented in `experiments/phase12/` as wrappers. The archived model is never edited.
- Python venv with the pins in `requirements-phase01-lock.txt`, plus PyMuPDF (digitization only) and SymPy (analytic checks only). Interpreter and package versions are recorded.
- GNU Octave 8.4.0 (E-D only).
- Solvers: archived defaults (BDF, rtol 1e-9, atol 1e-12) for equilibria. Radau (rtol 1e-10, atol 1e-13) for pulse transients, with the pulse integrated as its own segment so that no step can cross a forcing discontinuity.
- Outputs go to `results/phase-1.2/<experiment>/` only. No historical file is overwritten.

## 3. Tolerance rules for printed targets (E-A)

| Rule | Applies to | Pass condition |
|---|---|---|
| **T1 rounding** | Numbers printed without qualifiers | \|model − printed\| ≤ half a unit in the last printed digit |
| **T2 approximate** | Numbers qualified as "approximately", "about", "almost exactly", "roughly", "≈", or percentages in prose | relative deviation ≤ 10% (for percentages, relative to the percentage itself) |
| **T3 loose** | Multiplicative or temporal phrases: "a factor of N", "triples", "over a nine hour period", "about 90" (ratio) | relative deviation ≤ 25% |
| **Q ordering** | Qualitative orderings stated in the text | exact ordering |

Where a target is a range ("from 23.5 to 28"), each endpoint is scored separately by T1.

## 4. Experiments

### E-A — Every printed numerical target in Best et al. (2009)

**Scope.** Every number in the Best 2009 text, Figure 1 labels and figure legends that refers to a *model* output or model arithmetic. Excluded, with reasons logged:
- experimental literature values (e.g. the measured 2.5 h half-life, the measured 1/20 tissue DA);
- raster curves without printed numbers (Figures 2–4, 8–10 curves), already scored in Phase 0.1;
- Figure 7 peak amplitudes (scored in E-B).

**Inventory.** Frozen in `experiments/phase12/targets.tsv`, committed with this protocol. It holds the ID, location, printed value, quantity definition, rule (T1/T2/T3/Q), protocol assumptions and calibration status.

**Protocol assumptions (frozen).**
- Meal windows 07–10, 12–15, 18–21 h with multipliers 1.75/1.75/3.25 and 0.25 otherwise, as in archived `evidence/protocols.tsv`. "Without substrate inhibition" means the substrate factor is fixed at its WT steady-state value (Best: "the steady states with and without substrate inhibition will be the same").
- α-MT means V_TH = 0 from t = 0.
- Bolus means eda × 10 at t = 0, with the half-life taken on the excess over baseline.
- Figure 11 means fire 1 → 3 /h at t = 1 h (5 → 15 Hz, fire ∝ frequency, archived `protocols.tsv`). "eda immediately triples" is the eda ratio 60 s after the step. "Gradual decline over a nine hour period" is operationalized as t90, the time after the step at which vda has completed 90% of its decline to the new steady state; T3 applies to 9 h.

**Inconsistency audit (I1–I11).** Each suspected inconsistency in the original gets an analytic (SymPy or closed-form) check and an implementation-independent derivation. Each is classified as one of:
- *internal inconsistency of the original*;
- *printed-value rounding*;
- *unexplained model choice* (e.g. K_TH,bh4 = 60 against a literature value of 13);
- *not an inconsistency*.

For K_TH,bh4 a variant run (60 → 13) shows which value reproduces Best's printed outputs.

**Decision rule.** The replication claim lists every target with its status. A target "supports replication" only if it passes **and** is not CALIBRATED or STRUCTURAL.

### E-B — Figure 7 cross-validation with one global release-amplitude factor

**Readings.**
- B and C apexes: archived Phase 0.1 readings (`evidence/figure_readings.csv`, frozen before this phase).
- D apexes: new readings from the digitizer in §5, extracted **before** any panel D simulation.
- The digitizer is validated by re-reading B and C. Agreement with the archived readings within 1.5 px is required for the D readings to be used. If it is not met, D is reported as UNRESOLVED.

**Model.** Printed protocol: 300 ms pulse; fire 900/h (B, D) and 90/h (C); DAT Km 0.2 µM (B, C) and 1.6 µM (D); dat_v × 1.5/1/0.5/0. During the pulse, fire is replaced by s × fire_pulse.
- *Primary D convention:* Km = 1.6 applies throughout, so the D equilibrium is recomputed.
- *Secondary D convention:* Km switched at pulse onset (reported, not decisive).

**Fit.** s is solved exactly on WT-B (absolute peak). That is one parameter on one datum.

**Held-out set.** Eleven peaks:
- B: TG, HET, KO — HELD-OUT (exposed);
- C: TG, WT, HET, KO — HELD-OUT (exposed);
- D: TG, WT, HET, KO — HELD-OUT (unexposed).

**Tolerance per peak.** tol = 0.05 × reading + 0.5 × (µM per pixel of that panel).

**Peak convention.** Primary: absolute apex. Secondary: excess over pre-pulse baseline (reported).

**Orderings (Q).**
- B: TG > WT > HET > KO.
- C: TG < WT < HET, with KO lowest.
- D: WT > TG, WT > HET, with KO lowest.

These are stated in Best's legend and text.

**Leave-one-in stability.** s is refitted on each of the 12 readings separately. Stability criterion: coefficient of variation of s across the 9 non-KO fits < 5%.

**Claim rule.**
- "One global factor reproduces Figure 7 peak amplitudes" is accepted only if all 11 held-out peaks pass and all orderings hold.
- Otherwise the claim is restricted to the subset that passes, and the failures are listed as UNRESOLVED.

### E-C — Discrimination between explanations for the Figure 7 amplitude discrepancy

Each hypothesis has exactly one free parameter, fitted on WT-B only, then scored on the same 11 held-out peaks and 3 orderings as E-B.

| ID | Hypothesis | Free parameter |
|---|---|---|
| H1 | Release amplitude mis-specified | s multiplies fire during the pulse |
| H2 | Pulse duration mis-specified | w multiplies the 300 ms width |
| H3 | Observation / read-out gain | g multiplies plotted eda (dynamics unchanged) |
| H4 | Extracellular volume ≠ cytosolic volume | Ve: dE/dt = fire·vda/Ve − J_DAT − J_cat − k_rem·E; dC/dt receives Ve·J_DAT. Equilibrium recomputed |
| H5 | DAT Km mis-specified | Km (B/C use the fitted Km; D uses 8 × fitted Km to keep the printed 1.6/0.2 ratio). Equilibrium recomputed |

**Scores.** rms of log(model/reading) over the held-out peaks; the number passing tolerance; orderings correct.

**Decision.**
- A hypothesis is **disfavoured** if it violates any ordering, or if its held-out rms is > 2 × the best hypothesis's rms.
- It is **supported** only if it is non-disfavoured and passes ≥ 9 of 11 peaks.
- "Supported" means numerically sufficient. It never means the physical cause is established.

### E-D — Cross-implementation with Yao & Kim (2025)

- **D1.** Yao & Kim's rate functions (`VTH`, `VAADC`, `VCATAB`, `VDAT`, `VMAT`) are copied *byte-for-byte* from `Methods4.3/reducedDA_autoreceptors.m` (repo commit `2885611`, BSD-3, licence attached), extracted programmatically by line range, with the extraction hash recorded. Their ODE assembly (`msc`) is reproduced with `sdat` exposed as an argument; this is the only change. It runs in Octave (`ode15s`, RelTol 1e-10, AbsTol 1e-13, 5000 h; superseded by Amendment 3) for sdat ∈ {1.5, 1, 0.5, 0}, autoreceptors on and off. The comparator is Neurogenesis with tyr and bh4 clamped at 126 and 319 (wrapper only). **Pass:** max relative difference of l-dopa, cda, vda and eda ≤ 1e-4 in every case.
- **D2.** Yao & Kim state that the reduced vda is 99.9% of the full model's vda. Compute Octave-reduced WT vda / Neurogenesis-full WT vda. **Pass:** within 99.9% ± 0.05 percentage points.
- **D3.** Yao & Kim's stated full steady state (PMC12494296 §4.1: tyrpool 910.61, hva 7.69) is compared against Neurogenesis and against the analytic relations tyrpool = k₁·tyr/(k₋₁ + k_pool) and hva = (k_cda·cda + V_cat(eda))/k_hva. This is STRUCTURAL.

### E-E — Structural ablation and diagnostic power

**Variants.**
- a. no autoreceptors (g_E ≡ 1);
- b. no product inhibition (K_i,C × 10⁶);
- c. substrate factor fixed at its WT value;
- d. substrate factor ≡ 1 (prose reading);
- e. K_TH,bh4 = 13 (literature column);
- f. NADPH = NADP = 50;
- g. no extracellular catabolism (V_cat = 0);
- h. linear DAT with the same initial slope (V/K·E);
- i. no tyrosine pool (k₁ = k₋₁ = k_pool = 0).

Each variant is scored against every computable E-A target, and against the Figure 7 B/C peaks using the E-B value of s, *not refitted*. **Output:** a pass/fail matrix.

**Diagnostic power.**
- Every one of the 39 parameters is perturbed by ×0.9 and ×1.1. For each parameter, count how many E-A targets leave their tolerance.
- Local identifiability: compute the Jacobian of log(targets) with respect to log(parameters), by central differences at h = 1e-3, over the continuous, computable E-A targets. Numerical rank = number of singular values > 1e-3 × σ_max. Compare with NG-005 (8 summaries).

### E-F — Quantitative stimulation timing

Timing is digitized with the §5 digitizer for all 12 subplots of panels B, C and D:
- onset (first column ≥ 2 px above the pre-stimulus baseline);
- apex column;
- half-decay column (first column after the apex at which excess ≤ half the apex excess);
- rise = apex − onset and decay½ = half − apex, in axis units, with the pixel resolution reported.

**Model.** Same protocols as E-B, both unscaled and with s.
- Model rise = time from pulse onset to apex.
- Model decay½ = time from apex to half excess.

**Time-axis hypotheses.**
- HT1: axis units are seconds (k = 1).
- HT10: axis units are 0.1 s (k = 10).
- HTk: a free common factor.

Here k_i = axis_units_i / model_seconds_i, and k is the geometric mean of the decay½ ratios over all 12 subplots.

**Decision.**
- HT10 is supported if 10/1.3 ≤ k ≤ 13 **and** ≥ 10 of 12 decay ratios lie within ±30% of k.
- HT1 is supported under the same rule with 1.
- If neither holds, timing is UNRESOLVED.

Rise times are reported but are not decisive (only 3–8 px).

## 5. Digitizer (frozen)

- **Raster.** PDF page 12, the single embedded image, rendered by PyMuPDF at Matrix(2,2) (789 × 1229 px), as in the archived `tools/fig7_time_probe.py`.
- **Curve mask.** Blue: B > 140 and max(R, G) < 100.
- **Ordinate zero rows** (long dark horizontal axis runs): B 495, C 832, D 1144.
- **Subplot x-origins** (start of each axis run): B 82, 182, 284, 403; C 80, 181, 283, 401; D 78, 178, 280, 400.
- **Ordinate scales** from inward y-ticks:
  - B: ticks at rows 351/423/495 = 2/1/0 µM, so 72 px/µM;
  - C: ticks 587/649/710/772/832 = 0.20/0.15/0.10/0.05/0 µM, so (832 − 587)/0.20 px/µM;
  - D: ticks 899/960/1021/1082/1144 = 4/3/2/1/0 µM, so 61.25 px/µM.
- **Abscissa scales** from the DAT−/− subplot's inward x-ticks, applied to every subplot of that panel:
  - B: ticks 474 → 759 = 40 → 200 units;
  - C: 560 → 718 = 40 → 120;
  - D: 479 → 717 = 40 → 160.
- **Line centre.** For each column of a subplot, the median row of blue pixels between (zero row − 270) and (zero row + 2). Columns with a blue span > 14 px are skipped.
- **Pre-stimulus baseline.** Median centre of the first 8 columns that have blue pixels.
- **Apex.** The column with the smallest centre row; the value is (zero row − centre row) / px-per-µM.

## 6. What this phase will not do

- It does not modify `v0.3.0`, historical results or historical text. Corrections are appended.
- It fits no condition-specific parameters. Every fit above is one global parameter on one datum.
- It does not use biological data for validation.
- It does not contact anyone, publish, submit or merge.

---
*Amendments (dated, appended below this line only):*

### Amendment 1 — 2026-12-10, digitizer line-centre rule (committed before any panel D simulation)

**What happened.** The frozen §5 digitizer was run (`results/phase-1.2/digitize/`, log `results/phase-1.2/logs/digitize_fig7.log`) and **failed** its own validation. For the TG, WT and HET subplots of B and C, it disagreed with the archived Phase 0.1 apexes by 7.5–220 px. It agreed for DAT−/− (0.2–1.0 px).

**Cause.** The rule "skip columns whose blue span exceeds 14 px" removes every column near a steep, narrow apex, so the "apex" fell on residual baseline columns. This is a defect in the frozen rule itself, not a calibration choice. The failed output is preserved as `fig7_digitized_FAILED_rule_v1.csv`.

**Amended rule.**
- For each column, record the **top edge** (smallest blue row). Do not skip steep columns.
- Line half-thickness h = median over the first 8 columns of (median row − top edge).
- Apex row = min(top edge) + h. Apex column = mean of the columns attaining min(top edge).
- Baseline row = median top edge of the first 8 columns + h.
- Timing uses top edges throughout (h cancels):
  - onset = first column where top edge ≤ baseline top − 2 px;
  - half-decay = first column after the apex column where top edge ≥ (apex top + baseline top)/2.

**Unchanged.** The validation criterion (≤ 1.5 px against archived B/C readings) and the consequence of failure (D reported UNRESOLVED) are unchanged. This amendment changes measurement only. No panel D model output had been computed when it was written.

### Amendment 2 — 2026-12-10, line-thickness and hidden-baseline rule (committed before any panel D simulation)

**What happened.** The Amendment 1 digitizer validated panel C (all four within 0.6 px) and DAT−/− in panel B (1.0 px). It **failed** for TG, WT and HET in panel B (−29 to −42 px). Output preserved as `fig7_digitized_FAILED_rule_v2.csv`.

**Cause** (diagnosed by printing raw columns). In panel B the plotted pre-stimulus baseline coincides with the black axis line. The first blue columns are therefore already the steep rise, and the thickness estimate h (taken from the first 8 columns) measured the rise instead of the line width.

**Amended rule.**
- h = median of (median row − top edge) over all columns of the subplot whose blue span is ≤ 6 px (flat line segments).
- Baseline top = median top edge of the first 8 columns with span ≤ 6 px that occur **before** the apex column. If the first blue column of the subplot already has span > 6 px (no visible pre-stimulus line), the baseline is taken to coincide with the axis: baseline top = zero row − h.
- Everything else as in Amendment 1. The validation criterion and the consequence of failure are unchanged.

**Disclosure.** Two measurement amendments were needed to meet a validation target that is itself a prior digitization. The agreement therefore validates the two digitizations against each other, not against an independent ground truth. Panel D model outputs had still not been computed.

### Amendment 3 — 2026-12-10, E-D solver (before any E-D result was obtained)

**What happened.** Octave 8.4 `ode15s` (SUNDIALS IDA) failed at t = 0 ("error test failed repeatedly") with RelTol 1e-10 and AbsTol 1e-13. No steady state was produced.

**Change.** Use `ode23s`, the solver Yao & Kim used, with RelTol 1e-8 and AbsTol 1e-12 over 5000 h. Then polish with `fsolve` (TolFun and TolX 1e-14) as already specified. The final precision is set by `fsolve`; the residual is recorded.

**Unchanged.** The acceptance criterion.
