# Phase 1.2 — Replication expansion and corrective investigation

**Branch:** `publication/phase-1.2`, created from `review/adversarial-phase-1.1` (`b866a16`).
**Frozen protocol:** `experiments/phase12/PROTOCOL.md`, committed at `2cc0219` before any experiment ran and pushed to the remote. Three dated amendments followed (§1.2).
**Archived release:** `v0.3.0` (`1c408d1`) is untouched. Every script asserts `git diff --quiet v0.3.0 -- neurogenesis` and records the result in its manifest; all manifests record `true`.
**Authorship:** owner-approved (Noah Logan, 2026-12-10). Protocol, code, analysis and this report were produced by Claude (AI-assisted). **This is not human peer review, and it is not independent of the AI systems that built the software.**

---

## 0. Answer to the question this phase was asked

> *What is the strongest scientifically defensible replication claim the evidence supports?*

> **Proposed claim.** An independent Python reconstruction of the printed specification of Best, Nijhout & Reed (2009) depends on three conditional inputs: two cofactor concentrations taken from Yao & Kim (2025), and a pterin total read from Figure 1. With those inputs it reproduces **25 of the 27** printed numerical targets that are neither calibration targets nor algebraic consequences of other printed numbers, under tolerances fixed before scoring. These include:
> - steady-state concentrations and fluxes (Fig. 1, pp. 6–7);
> - the four genotype vesicular stores (p. 11);
> - genotype ratios (p. 9);
> - meal-driven TH velocity ranges (Fig. 3);
> - α-MT and bolus clearance half-lives (Figs 5–6).
>
> The rate laws it shares with Yao & Kim's independently written MATLAB code agree with that code to ≤ 1.1 × 10⁻¹² relative error across four DAT levels, with and without autoreceptors. **Figure 7 is not reproduced as printed.** The panel B and C peak amplitudes are jointly consistent with one release-amplitude factor (s = 0.559, fitted on one peak; 6 of 7 held-out B/C peaks within tolerance). That factor fails on panel D, which was not simulated before its readings were frozen. No single-parameter explanation tested accounts for all three panels. Seven printed statements in the original are internally inconsistent or approximate. The reconstruction identifies each one; none is a reconstruction error.

**Not supported by the evidence:**
- that one global factor explains Figure 7. *This falsifies the wording that the Phase 1.1 adversarial review recommended for M1.*
- that the Figure 7 time axis is settled;
- any biological validation;
- that the parameters are the original authors' values.

The results were **not blind**. Most targets had been examined in the Phase 1.1 review (§1.1).

---

## 1. Conduct of the investigation

### 1.1 Prior exposure (declared in the frozen protocol, §0)

The following had already been seen when the protocol was frozen:
- Review experiments E1–E6 (Phase 1.1): text-printed steady states, fluxes and half-lives; p.11 sensitivity; seed independence; Fig 7 B/C under width and amplitude scaling.
- The archived result NG-006.
- The Figure 7 raster image, viewed by eye.

Not computed before freezing:
- panel D model outputs;
- the Figure 11 targets (A48, A49);
- Yao & Kim's numerical steady states.

The Figure 3 targets (A31–A34) had been computed in the archived Phase 0.1 run, but this reviewer had not looked at them.

### 1.2 Amendments to the frozen protocol (all dated and committed before the affected result)

| # | What failed | Change | Commit |
|---|---|---|---|
| 1 | Frozen digitizer failed its own validation (7.5–220 px off on steep peaks) | Top-edge rule instead of skipping steep columns | `99d8f6c` |
| 2 | Amended digitizer still failed on panel B (baseline hidden by the axis line) | Line thickness from flat segments; axis-coincident baseline rule | `ed8cb9c` |
| 3 | Octave `ode15s` (IDA) failed at t = 0 | `ode23s` (Yao & Kim's own solver) + `fsolve` polish | in git log |

Both failed digitizer outputs are preserved (`results/phase-1.2/digitize/*_FAILED_rule_v*.csv`). Two measurement amendments were needed to agree with a prior digitization. That agreement validates the two digitizations against each other, not against ground truth. Panel B readings sit systematically 1 px below the Phase 0.1 readings. The primary B/C readings remain the Phase 0.1 values, as frozen.

### 1.3 Status labels

Every scored quantity carries one of the following labels (protocol §1):
- **CALIBRATED**: used to set a parameter;
- **STRUCTURAL**: forced by other printed numbers, so it tests the original paper's internal consistency;
- **HELD-OUT (exposed / archived-unseen / unexposed)**: not fitted; the qualifier records prior exposure;
- **UNRESOLVED**: fails, or cannot be scored.

---

## 2. E-A — Every printed numerical target in Best et al. 2009

**Command:** `python -m experiments.phase12.ea_targets`
**Inventory:** `experiments/phase12/targets.tsv` (52 targets, frozen)
**Output:** `results/phase-1.2/ea/targets_scored.csv`
**Figure:** `results/phase-1.2/figures/fig1_printed_targets.png`

| Status | Pass | Fail |
|---|---|---|
| CALIBRATED | 6 | 0 |
| STRUCTURAL | 14 | 5 |
| HELD-OUT (exposed) | 20 | 1 (A19) |
| HELD-OUT (archived, not seen) | 4 | 0 |
| HELD-OUT (unexposed) | 1 (A48) | 1 (A49) |
| **Total** | **45** | **7** |

**Targets supporting replication** (pass, and neither calibrated nor structural): **25 of 27**. Two of these (bh2 41 µM and bh4 319 µM) carry *unknown* calibration overlap through the Yao & Kim cofactors, which leaves 23 without that caveat.

The targets are not independent. A36 (11 µM) and A47 (11.4 µM) are the same quantity at different rounding. A41–A43 share the bolus protocol. A31–A34 share the meal protocol.

**Highlights.**
- Half-lives after α-MT: 159.6 min against 2 h 40 min, and 36.9 min against 37 min.
- Bolus half-lives: 0.0670 s against 0.067 s, and 6.10 s against ≈ 6 s.
- Meal-driven TH: 23.46–28.02 against 23.5–28 without substrate inhibition, and 26.72–28.03 against 27–28 with it.
- Figure 11 "eda immediately triples": 3.05×.

**Failures, all preserved:**
- **A19** "only about 10%" of tyrosine input goes to DA (reconstruction 11.3%). Best's own Figure 1 labels give 27.3/241 = 11.3% (I8), so this is a printed approximation, scored as a FAIL under T2.
- **A49** "gradual decline … over a nine hour period" (Fig 11). Under the frozen operationalization (t90 = 9 h ± 25%), the reconstruction gives **t90 = 4.76 h: FAIL**. Secondary description, not decisive: t95 = 6.2 h, t99 = 9.8 h; 98.6% of the decline is complete at 9 h. The prose is consistent with "essentially complete within ~9 h" but not with a 9 h time constant. The frozen result stands as UNRESOLVED (operational ambiguity of the original wording, plus the assumed fire ∝ frequency mapping).
- **A12, A22, A25, A35, A51**: structural inconsistencies of the original (below).

### 2.1 Inconsistency audit (implementation-independent)

**Command:** `python -m experiments.phase12.ea_inconsistencies`
**Output:** `results/phase-1.2/ea/inconsistencies.csv`

| ID | Printed statement | Independent derivation | Verdict |
|---|---|---|---|
| I1 | "0.56 … so that at steady state the overall value of this term is one" | sup₍ₓ≥0₎ 0.56/(1+x) = 0.56 < 1, so it is impossible for any K_i. The factor is 0.3133 at tyr = 126. The printed form with printed V_TH reproduces TH 27.3, and **Yao & Kim's code also implements the printed form** | Internal inconsistency in the prose; the formula as printed is what was computed |
| I2 | eda rises "by a factor of 10" at DAT = 0 | With printed vda = 11.4: eda_KO = 0.02781 µM, so the ratio is **13.74** (13.91 against 0.002) | Internal inconsistency |
| I3 | V_TYRin(97) = 244 | 400·97/161 = **240.99**. Best's own Figure 1 prints 241 | Arithmetic error in the text |
| I4 | tyrpool "approximately 10×" tyr | Steady state gives k₁/(k₋₁ + k_pool) = **7.5**; the ratio is 10 only if k_pool = 0 | Approximation that omits k_pool |
| I5 | HVA half-life "approximately 15 hr" gives k = 3.45/hr | ln2/3.45 = 0.201 h = **12.1 min**. A 15 h half-life would give k = 0.046/h. Cited ref 69: ~13 min | Unit typo (hr for min) |
| I6 | fire "1 µM/hr"; k₁ "6 µM/hr" | Dimensional analysis requires 1/h | Unit misprint |
| I7 | Table 2 K_TH,bh4 model value 60, literature 13 | K = 60 passes **6/6** T1 Figure 1 targets; K = 13 passes **2/6** | Unexplained but confirmed model choice |
| I8 | "only about 10%" | 27.3/241 = 11.3% from Best's own figure | Printed approximation |
| I9 | DAT+/− eda "+50%" | With printed vda = 59: ratio **1.449** | Printed approximation |
| I10 | KO vda "81 to 11" against 11.4 | Rounding | Consistent |
| I11 | Yao & Kim 2025: tyr 126, tyrpool 910.61 | Their stated equations give 7.5 × 126 = **945.0** | Inconsistency in the later paper (needs author confirmation) |
| I12–I14 | 24.2; −27%; ratio ≈ 90 | 24.25; 27.2%; 89.6 | Consistent |

---

## 3. E-B — Figure 7 cross-validation with one release-amplitude factor

**Command:** `python -m experiments.phase12.fig7`
**Outputs:** `results/phase-1.2/fig7/`
**Figure:** `fig2_fig7_crossvalidation.png`

The factor s was fitted exactly on WT-B: **s = 0.558939**, matching the archived NG-006 value 0.558939. Scoring of the 11 held-out peaks used the frozen tolerance (5% plus half a pixel):

| Panel | TG | WT | HET | KO | Ordering stated by Best |
|---|---|---|---|---|---|
| B | +0.7% ✓ | fitted | +0.1% ✓ | −2.3% ✓ | ✓ |
| C | +1.3% ✓ | +0.9% ✓ | +0.4% ✓ | **+55.6% ✗** | ✓ |
| D (unexposed) | **−47.5% ✗** | **−50.0% ✗** | **−52.6% ✗** | **−41.3% ✗** | **✗** |

**6 of 11 held-out peaks pass.** The frozen claim rule ("all 11 peaks and all orderings") **fails**.

Leave-one-in fits:
- B and C (non-KO): s ranges over 0.5537–0.5589, a spread of 1%.
- C-KO: s = 0.244.
- D: s = 0.99–1.19.
- Coefficient of variation across the 9 non-KO fits: **38%**, against a criterion of < 5%, so the stability criterion **fails**.

Under the *printed* protocol (s = 1), panel D is within −3.8%, −9.7%, −15.8% and +0.8% (2 of 4 pass), with WT < TG, which violates the stated ordering. The secondary D convention (Km switched at pulse onset) does not change the conclusion (`fig7_summary.json`).

**Conclusion.**
- Panels B and C are mutually consistent under one release-scale factor, with the C-KO exception.
- Panel D is consistent with roughly the printed release amplitude, not with the B/C factor.
- The Figure 7 discrepancy is **not** one global factor. **UNRESOLVED.**

## 4. E-C — Discrimination between explanations

**Figure:** `fig3_hypothesis_discrimination.png`

Each hypothesis has one parameter, fitted on WT-B.

| Hypothesis | Fitted value | Held-out pass | rms log error | Orderings B / C / D | Frozen verdict |
|---|---|---|---|---|---|
| H1 release amplitude | s = 0.559 | 6/11 | 0.419 | ✓ / ✓ / ✗ | Disfavoured (D ordering) |
| H2 pulse width | w = 0.509 | 2/11 | 0.476 | ✓ / ✗ / ✗ | Disfavoured |
| H3 read-out gain | g = 0.528 | 3/11 | 0.447 | ✓ / ✗ / ✗ | Disfavoured |
| H4 extracellular volume | Ve = 2.71 | 2/11 | 0.640 | ✗ / ✓ / ✗ | Disfavoured |
| H5 DAT Km | 2.04 µM | 1/11 | 0.616 | ✓ / ✗ / ✗ | Disfavoured |

All five are disfavoured. H1 is the only one consistent with both B and C. H2 and H3 cannot reproduce the panel C ordering that Best states (the pulse-width explanation is therefore disfavoured for C, as in the review's E4). **Established:** none of the five single-parameter mechanisms explains Figure 7. **Untested:** combinations of mechanisms, and panel-specific protocols.

### 4.1 Exploratory, post hoc (not in the frozen protocol; hypothesis-generating only)

`python -m experiments.phase12.x1_fig7d_exploratory`, outputs in `results/phase-1.2/exploratory/`.

After E-B showed the panel D failure, one idea was probed: Best's Km = 1.6 µM runs may have held the linear uptake slope Vmax/Km fixed (Vmax × 8). With the **printed** amplitude, panel D peaks then agree to **+0.5%, +0.4%, 0.0% and +0.8%**, and the stated D ordering holds. With the B/C factor they fail (−41% to −57%).

This was chosen after seeing the data and adds a new assumption, so **it is not evidence**. It is a specific, testable question for the original authors, and a candidate to prespecify in any later phase.

## 5. E-D — Cross-implementation with Yao & Kim (2025)

**Command:** `python -m experiments.phase12.ed_yaokim` (GNU Octave 8.4.0)
**Outputs:** `results/phase-1.2/ed/`
**Figure:** `fig6_yaokim_crossimplementation.png`

Yao & Kim's rate functions were extracted byte-for-byte (SHA-256 in `experiments/phase12/yaokim/EXTRACTION_SHA256.txt`, BSD-3 licence attached).

- **D1: PASS.** Their code and Neurogenesis (tyr and bh4 clamped at 126 and 319) agree on l-dopa, cda, vda and eda to a maximum relative difference of **1.1 × 10⁻¹²** at DAT 1.5, 1, 0.5 and 0, with and without autoreceptors. Two independently written codebases implement the same TH, AADC, MAT (with linear leak), DAT, catabolism and feedback laws, including the printed 0.56/(1+tyr/K_i) substrate term that the prose contradicts (I1). This is the strongest code-level evidence available in the absence of Best's code.
- **D2: FAIL.** Yao & Kim's reduced WT vda / Neurogenesis full WT vda = **99.991%**, against their stated "99.9%" (frozen tolerance ± 0.05 pp). Their reduced model starts from vda = 81.03, and 80.959/81.03 = 99.91%. This suggests their unpublished full model gave ≈ 81.03 µM, about 0.08% above Neurogenesis (80.966). The cause cannot be determined without their full-model code. **UNRESOLVED.**
- **Further observation (structural).** The reduced model (tyr and bh4 clamped) gives p.11 vda values of 98.79, 80.96, 59.42 and 11.51. Two of the four (98.9 and 11.4) fall outside the printed rounding. The full model passes all four. The p.11 values therefore carry information about the tyrosine and pterin dynamics, and they favour the full 9-state structure as what Best computed.
- **D3.** Yao & Kim's hva of 7.69 is consistent with the analytic value at the rounded cda (7.687). Their tyrpool of 910.61 is inconsistent with their own stated equations (I11).

## 6. E-E — Structural ablation and diagnostic power

**Command:** `python -m experiments.phase12.ee_ablation` (+ `ee_rank_conservative`)
**Outputs:** `results/phase-1.2/ee/`
**Figure:** `fig4_ablation_matrix.png`

Ablation (targets passed out of 51; Fig 7 B/C peaks out of 8 at the frozen s):

| Variant | Targets | Fig 7 B/C | Targets lost against the reference |
|---|---|---|---|
| reference | 44 | 7 | — |
| a. no autoreceptors | 36 | 2 | Fig 3 ranges, genotype stores, DAT+/− ratios |
| b. no product inhibition | 42 | 7 | A15 (DAT flux), A44 (98.9) only |
| c. substrate factor fixed | 38 | 7 | Fig 3 with-SI range, genotype stores |
| d. substrate factor = 1 (prose reading) | 14 | 0 | 31 targets |
| e. K_TH,bh4 = 13 | 21 | 7 | 23 targets |
| f. NADPH = NADP = 50 | 23 | 5 | 22 targets |
| g. no extracellular catabolism | 41 | 7 | A15, A18, A31 |
| h. linear DAT | 33 | 1 | 11 targets incl. half-lives and stores |
| i. no tyrosine pool | — | — | **COMPUTE FAILED**: the archived `seed()` divides by zero when the pool rates are 0. Preserved as a negative result |

Diagnostic power at ±10% (39 parameters): **5 parameters move no target out of tolerance**: K_i,C (product inhibition), K_DRR,bh4, V_cat, K_cat and k_hva. Product inhibition is therefore essentially untested by any printed number (variant b loses only 2 marginal targets). The DRR and cofactor block is tested only through the bh2/bh4 split (A01, A02), which carries unknown calibration overlap.

**Local identifiability.** Log–log Jacobian over the parameter-dependent targets:
- numerical rank **25/39** at a relative tolerance of 10⁻³;
- conservative count, excluding parameter-echo and duplicate targets: **22/39**, so **17 null directions**.

NG-005 had found at least 31 null directions from 8 summaries. The expanded target set narrows the non-identifiability substantially but does not remove it. Parameters must still not be read as the original authors' values.

## 7. E-F — Stimulation timing

**Outputs:** `results/phase-1.2/fig7/fig7_timing.csv`, `digitize/fig7_digitized.csv`
**Figure:** `fig5_timing.png`

Ratios of figure axis units to model seconds (s-scaled model):

| | B | C | D |
|---|---|---|---|
| Rise (onset → apex; model = 0.3 s pulse) | 10.3, 11.2, 10.3, 12.2 | 9.3, 10.1, 11.0, 13.5 | 9.2, 10.1, 10.9, 13.4 |
| Decay½, TG/WT/HET | 12.3, 11.9, 10.5 | 29.6, 16.2, 14.6 | 3.4, 2.7, 2.5 |
| Decay½, KO (≈ 120 px) | 9.90 | 9.97 | 10.01 |

Frozen decision:
- the geometric-mean decay ratio is k = 8.88, with only 4 of 12 within ±30%;
- **HT10 is not supported**, and HT1 is rejected (0 of 12 near 1);
- timing is **UNRESOLVED** under the frozen rule.

Secondary observation (not decisive):
- All 12 rise ratios (9.2–13.5) and all three well-resolved KO decays (9.90–10.01) are consistent with the Figure 7 time axis being labelled in units of **0.1 s**. That is consistent with the printed 300 ms pulse, and inconsistent with "seconds".
- The panel-dependent non-KO decay disagreement matches the amplitude result: C decays slower than the model, D decays faster. It is partly limited by resolution (3–20 px, ±0.5 px).
- Under the exploratory Vmax × 8 variant, the D decay ratios move to 11.7–18.

## 8. NG-013 — appended correction (NG-013-C1)

**Command:** `python -m experiments.phase12.ng013_correction`
**Figure:** `fig7_ng013_correction.png`
**Records:** registry entry NG-013-C1 (`evidence/discoveries.json`, appended); `docs/PHASE_0_4.md` §7 (appended); `DISCOVERIES.md` row. NG-013's original text is preserved.

Normalised by each cell-loss measure that Masoud et al. (2015) report:
- tissue DA per terminal: 1.05×, 0.93×, 0.99× and 0.96× (three of four below WT);
- evoked release under DAT blockade: 0.75–0.84× under every measure;
- model store: 1.222×.

Corrected record:
- the tissue comparison is **directionally untested**;
- release under blockade **disagrees in direction**, with the caveat that release is not a pure store measurement;
- NG-013's "not a sign error" is withdrawn;
- the cited sources were wrong (Masoud 2015, not Salahpour 2008 / Jones 1998);
- Masoud et al. infer per-cell accumulation but do not measure it, and they did not measure striatal terminal density in untreated animals.

## 9. Results by category

| Category | Results |
|---|---|
| **Calibrated** | A05 cda, A06/A45 vda (WT), A07 eda, A23 97% storage, A24 g_E = 1; s = 0.559 (Fig 7, fitted on WT-B) |
| **Held-out outputs (exposed / archived)** | 24 of 25 pass (A19 fails as a printed approximation); Fig 7 B/C 6 of 7 |
| **Structural consequences** | 14 consistent; 5 inconsistencies in Best 2009 (I1, I2, I3, I4, I5) plus unit misprints (I6); 1 in Yao & Kim (I11). D1 code-level identity with Yao & Kim |
| **Independent predictions** (unexposed; none blind) | A48 Fig 11 "triples" **pass** (3.05×); A49 "nine hour" **fail** (t90 4.76 h); Fig 7 panel D under s **fail** (0/4); panel D under the printed protocol 2/4 (not a prespecified claim) |
| **Unresolved discrepancies** | Fig 7 as a whole (B/C against D); C-KO peak; timing (frozen rule); A49 wording; D2 (Yao & Kim's 99.9%); variant i compute failure; physical cause of s; 17 null parameter directions |

## 10. Negative results preserved

- Digitizer rule v1 and v2 validation failures.
- Octave `ode15s` failure.
- E-B claim rule and stability criterion failures.
- All five E-C hypotheses disfavoured.
- A49 failure.
- D2 failure.
- Variant i compute failure.
- HT10 not supported.
- NG-013 interpretation withdrawn.

## 11. Limitations

- **Not blind.** Most targets were seen in Phase 1.1.
- **Correlated targets.** "25 of 27" counts correlated quantities.
- **Digitization.** The B readings carry a systematic 1 px offset between the two digitizations. Panel D readings come from a digitizer that needed two amendments to validate. The non-KO timing readings span 3–20 px.
- **Protocol assumptions** (meal windows, fire ∝ frequency, α-MT as V_TH = 0) are reconstruction choices.
- **No biological validation** was attempted.
- **AI conduct.** The analysis was conducted by an AI system that also built the software under test.

## 12. Reproduction

From the repository root, with the lock-file environment plus `pymupdf` and `sympy`, and GNU Octave for E-D. Order:

```
python -m experiments.phase12.digitize_fig7
python -m experiments.phase12.ea_targets
python -m experiments.phase12.ea_summary
python -m experiments.phase12.ea_inconsistencies
python -m experiments.phase12.ea_a49_secondary
python -m experiments.phase12.fig7
python -m experiments.phase12.x1_fig7d_exploratory      # exploratory
python -m experiments.phase12.ed_yaokim                 # needs octave-cli
python -m experiments.phase12.ee_ablation               # ~10 min
python -m experiments.phase12.ee_rank_conservative
python -m experiments.phase12.ng013_correction
python -m experiments.phase12.make_figures
```

Stdout logs: `results/phase-1.2/logs/`. Manifests (environment, git head, protocol commit, model-unchanged check): `results/phase-1.2/*/manifest_*.json`.

**Clean-clone check (2026-12-10).** A fresh clone of `publication/phase-1.2` (`3dace25`) re-ran `digitize_fig7`, `ea_targets`, `ea_inconsistencies`, `fig7`, `ed_yaokim` and `ng013_correction`. Every result CSV was byte-identical to the committed outputs; only the manifest timestamps differed. `neurogenesis/` was identical to `v0.3.0`. `ee_ablation` (~10 min) was not re-run in the clean clone.
