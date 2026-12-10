# Adversarial reviewer report — Neurogenesis manuscript (Phase 1.1)

**Manuscript:** "Computational Reconstruction and Partial Replication of the Best, Nijhout and Reed (2009) Model of Dopamine Homeostasis" (`manuscript/paper.md`, rendered `paper.pdf`, 10 pp., dated 10 December 2026)
**Target venue:** ReScience C
**Materials reviewed:** branch `publication/rescience-c` at `bf5f8b4`; frozen release tag `v0.3.0` = `1c408d1ef1946eabc504dac14c61b57fe4ff955b` (Zenodo DOI 10.5281/zenodo.25034987); `evidence/Best2009.pdf`; Yao & Kim (2025) article and code repository (`rubyshkim/YaoKim_DA` at `2885611`); Masoud et al. (2015); Salahpour et al. (2008); Jones et al. (1998); ReScience C author and about pages.
**Review date:** 2026-12-10
**Branch:** `review/adversarial-phase-1.1` (this file plus `manuscript/review-evidence/`). Nothing else was changed. The manuscript, archived software and historical results are untouched, and nothing was merged or published.

> **Status of this review: AI-assisted. Not independent human peer review.**
> This report was produced by Claude (Anthropic, model Claude Opus 5.5) acting as a skeptical reviewer at the owner's request. The project's own AI disclosure says Claude already contributed to the implementation, so this reviewer is **not independent of the work under review**. Nothing here substitutes for the two human reviewers ReScience C requires. Every computation reported here was actually executed. Logs, scripts and SHA-256 hashes are in `manuscript/review-evidence/`. Where I could not verify something, I say so.

---

## 1. Overall scientific assessment

The core numerical claim holds. In a clean environment, the archived v0.3.0 code reproduces the four printed vesicular-dopamine equilibria bit for bit: the output CSV's SHA-256 is identical to the archived file. The 42 tests pass. The manuscript's caution about rounding and identifiability is mostly well founded.

As written, though, the manuscript would very likely be returned or rejected. Seven of the problems are serious:

1. **It misreports its own Figure 7 evidence.** The project's own registry (NG-006, Phase 0.2A) shows that one release-amplitude scale, fitted to a single number (the WT peak in panel B), predicts the WT peak in panel C. I extended this to all genotypes. That one scale predicts 7 of 8 Figure 7 peak amplitudes within ±2.3% (absolute-peak convention). The outlier is panel C DAT−/− (+56%), which falls to −3% if the printed panel plots excess over baseline. That convention question is still open, and under it panel B DAT−/− becomes −7.9%. The scale also restores the panel C genotype ordering that Best et al. state in their text. The manuscript omits all of this and calls the candidate causes "not discriminated". The evidence does in fact discriminate between some of them (§5.3).
2. **It mislabels a steady-state discrepancy as a Figure 7 peak discrepancy.** The 13.78 ratio is the *basal* DAT-null/WT extracellular ratio (Best Results C), not a Figure 7 peak ratio. Best's own printed vda = 11.4 µM, together with the printed removal and catabolism terms, forces this ratio to about 13.7 in *any* faithful implementation. The discrepancy is an internal inconsistency in the original paper, not a reconstruction failure.
3. **It cites the wrong sources** for the 30–36% loss of dopamine neurons, and its project-level interpretation ("not a sign error") is wrong for one of the two per-terminal observables.
4. **The documented reproduction command fails** as printed (`ModuleNotFoundError`). ReScience C rejects a submission if either reviewer cannot reproduce the advertised results.
5. **The article is not self-contained.** The feedback terms g_T and g_E, the DRR, MAT, DAT, AADC and catabolism rate laws, and the parameter values are missing. There are no figures, two display equations render as raw TeX, the PDF has no author block, and the title lacks the [Re] prefix.
6. **The original authors have not been contacted.** ReScience C requires this when any part of a replication fails. The draft letter is marked NOT SENT.
7. **The replication evidence is both under-reported and partly non-diagnostic.** The four headline values are insensitive to about 40% of the parameters, and the WT value is a calibration target. Meanwhile, fourteen other printed scalar targets (fluxes, partitions, genotype ratios, α-MT and bolus half-lives) reproduce closely and are never reported.

Problems 1 and 7 cut in the owner's *favour*: the replication is stronger than the manuscript claims. Problems 2–6 are errors or deficiencies that a careful human reviewer would find. None of them is fatal. All of them must be fixed before submission.

**Recommendation: Major revision (do not submit in current form).** The full rationale is in §10.

My probability estimates. These are judgment calls with wide uncertainty, not calibrated forecasts.

| Scenario | P(desk reject or reviewer reject) |
|---|---|
| Submitted as is | ≈ 0.55–0.65 (failing command, missing figures, uncontacted authors, misreported Fig 7) |
| After the major revisions in §2 | ≈ 0.15–0.25 (residual risk: AI-eligibility policy, the "already replicated" judgement, a thin quantitative core) |

---

## 2. Major revisions required

Each item gives the issue, the evidence and a specific corrective action.

### M1. Figure 7 status is misreported, and the project's own discriminating evidence is omitted

**Issue.** The manuscript (Abstract; "Unresolved discrepancies") says the Figure 7 transients "disagree in amplitude and peak timing and remain unresolved". It says the candidate causes "could not be discriminated", and that a 150 ms pulse "reduced but did not resolve the mismatch".

**Evidence.**
- Phase 0.2A (`docs/PHASE_0_2A.md` l.9; NG-006 in `evidence/discoveries.json`) fits a pulse-drive factor of 0.558939 on WT panel B and *predicts* WT panel C at 0.139780 µM against a raster reading of 0.138525 µM. Fitting on C alone gives 0.555080. The 1-pixel apex intervals overlap. The manuscript never mentions this.
- My re-test (`review-evidence/scripts/e6_amp_scale.py`, `logs/e6.log`) uses the printed 300 ms pulse with fire_pulse multiplied by s = 0.558937, fitted on WT-B only:

| Panel | TG | WT | HET | KO |
|---|---|---|---|---|
| B, % error (absolute peak) | +0.7 | 0.0 (fitted) | +0.1 | −2.3 |
| C, % error (absolute peak) | +1.3 | +0.9 | +0.4 | +55.6 |
| Excess-over-baseline convention instead | +0.6 (B) | −0.1 (B) | −0.1 (B) | B: −7.9; C: −3.0 |
| C ordering | TG < WT < HET, as Best's text states | | | |

- The **width-scaling** hypothesis (shorter pulse at the printed amplitude) is disfavoured. In my sweep from 25 to 300 ms (`e4_fig7.py`, `logs/e4.log`), 150 ms fits panel B well (rms 6.1%). But no width reproduces panel C: at every width ≤175 ms the panel C ordering is TG > WT > HET, the reverse of what Best states, and at 200–300 ms it is non-monotone. Even at the best width the rms error is ≥18%.
- A **pure read-out gain** (multiplying the simulated eda by a constant) is also disfavoured. It cannot change the non-monotone panel C ordering at 300 ms.
- **"Peak timing"** rests on one raster probe of the KO subplot (`docs/PHASE_0_1.md` l.26). The project itself describes the ~10× horizontal mismatch there as "consistent with a plot-scale or label discrepancy". No time-to-peak values are digitized in `evidence/figure_readings.csv`. A model timing failure is therefore **not established**.

**What is established, and what is not.**
- *Established numerically:* one global release-amplitude factor of ≈0.556–0.559 reproduces seven of the eight Figure 7B/C peak amplitudes within ≈2% and both panel orderings. The eighth (DAT−/−) depends on an unresolved baseline convention. Pulse-width scaling and read-out gain cannot do this.
- *Plausible but untested:* the physical cause. Candidates are a legend error (the effective pulse fire ≈ 500/h and 50/h rather than 900/h and 90/h), a forcing implementation in the original MATLAB, a release-to-observation volume factor, or a figure-axis scale error. Review experiment E5 shows why the forcing implementation is a real degree of freedom. A stiff solver without breakpoints at the pulse edges steps over a 300 ms pulse entirely (delivered peak 0.002 µM against 5.18 µM with step control). That only shows sensitivity. It is not evidence that Best's code did this.
- *Do not over-interpret:* s ≈ 0.559 is numerically close to the substrate-inhibition constant 0.56 and to 1/(1+126/160). That is almost certainly coincidence, because it is a different flux. Do not build a hypothesis on it without original code.

**Corrective action.**
1. Report NG-006 and its all-genotype extension as a **post hoc one-parameter fit with seven held-out predictions**. Label it plainly as calibration, fitted on one value.
2. Reword the Figure 7 status from "unresolved" to: *amplitudes reproduced up to one global release-scale factor of unknown origin (≈0.56); the original absolute amplitude scale is unresolved; timing not quantitatively assessed.*
3. Remove the claim of a timing disagreement, or support it with digitized time-to-peak data.
4. State that width scaling and read-out gain were tested and fail panel C.
5. Ask the original authors about the factor (see M7).

### M2. The "13.78 vs ≈10" ratio is mislabeled and is an internal inconsistency of the original

**Issue.** The paper ("Unresolved discrepancies") and `CLAIM_EVIDENCE_MATRIX.md` #5 call 13.78 the "DAT-null/WT extracellular **peak** ratio" and list it under Figure 7.

**Evidence.**
- `docs/PHASE_0_1.md` l.30 gives 13.7837 as the **basal steady-state** EDA ratio. It is compared against Best's Results C sentence: "The steady state value of eda rises by a factor of 10 in the model when the DATs are turned off" (Best p.9). The same number appears as `extracellular_over_wt` in the equilibrium CSV.
- At DAT = 0, the eda balance reduces to fire·vda = k_rem·eda + V_cat·eda/(K_cat + eda). Plugging in Best's own printed vda = 11.4 µM, k_rem = 400/h, V_cat = 30, K_cat = 3 and fire = 1/h gives eda_KO = 0.02781 µM. That is 13.74× the WT reference of 0.002024 µM, or 13.91× the printed 0.002 (`logs/e1.log`). This holds whatever the rest of the model is. Best's "factor of 10" is therefore inconsistent with Best's own printed numbers.

**Corrective action.** Move this item out of Figure 7. Report it as a resolved inconsistency in the original paper: the printed "factor of 10" cannot follow from the printed vda = 11.4 µM and printed parameters, and any faithful implementation gives about 13.7. Correct the CLAIM_EVIDENCE_MATRIX row and LIMITATIONS item 2. It is the reverse of a replication failure: it is a finding about the original paper.

### M3. The headline evidence is partly non-diagnostic, while stronger printed targets go unreported

**Issue.** The positive result is four vda values. The manuscript treats their weakness as mainly a rounding issue. The deeper problems are calibration overlap and low diagnostic power. At the same time, the manuscript ignores many printed targets that the code already reproduces.

**Evidence on diagnostic power** (`e2_diagnostic.py`, `logs/e2.log`, `logs/e2_diagnostic.csv`):
- **±10% single-parameter perturbations:** 16 of 39 (×0.9) and 15 of 39 (×1.1) still round to all four printed values. At ×0.5 and ×2, 8 of 39 still pass. The insensitive set includes the whole DRR block, AADC, product inhibition (K_i,C), extracellular catabolism, HVA loss, k_rem, NADPH and NADP.
- **Removing TH product inhibition entirely** (K_i,C × 10⁶) gives a maximum deviation of 0.518%. It fails only by grazing the DAT-tg rounding bound (98.951 against ≤98.95). The four targets essentially do not test this mechanism.
- **The tests do discriminate some structure.** Removing autoreceptor feedback fails (DAT−/− vda 22.8 µM). Applying the substrate factor as Best's prose describes ("overall value one") fails (WT vda 110 µM). Fixing the substrate factor at its WT value fails (3.0%).
- **Calibration overlap.** WT vda = 81 µM is (a) the Figure 1 label used as the seed, (b) the target used to calibrate mat_v and k_out ("cda 2–3 µM", "97% vesicular"; `parameters.tsv`: `target_calibrated`), and (c) the p.11 WT value. It is not an independent test. The other three values differ from WT only through one parameter (dat_v × 1.5, 0.5, 0). So the four values carry roughly three degrees of freedom along one axis.

**Evidence that the concerns about initial conditions and cofactors are overstated** (`e3_seed.py`, `logs/e3.log`; `logs/e2.log`):
- Twenty random seeds, each ×0.2 to ×5 per state, on the pterin = 360 surface give vda identical to 9 decimal places for every genotype. The seed matters only through the conserved pterin total.
- The pterin total *is* constrained by the targets. DAT-tg 98.9 fails the rounding bound at totals of 340 and 380. 360 is consistent.
- Over NADPH/NADP values from 100/10 to 1000/1, the maximum deviation stays ≤0.60%, although strict DAT-tg rounding is lost. Only near-equal cofactors (50/50) break agreement (6.6%). "Conditional on a 2025 source" is accurate, but the conditionality is quantitatively weak.

**Evidence on unreported printed targets** (`e1_targets.py`, `logs/e1.log`). All of these come from the v0.3.0 reference, unchanged:

| Printed in Best 2009 | Printed value | Reconstruction | Note |
|---|---|---|---|
| TH flux (p.7) | 27.3 µM/h | 27.299 | |
| MAT flux | 81 µM/h | 80.966 | |
| DAT flux | 80.1 µM/h | 80.137 | |
| Cytosolic catabolism | 26.5 µM/h | 26.470 | |
| eda removal | 0.81 µM/h | 0.8095 | |
| eda catabolism | 0.02 µM/h | 0.0202 | |
| Tyrosine partition (p.7) | ≈10% DA / 80% pool / 10% catab. | 11.3 / 78.2 / 10.4% | |
| V_TYRin at btyr 97 (p.6) | "244 µM/hr" | 240.99 | Original arithmetic error: 400·97/161 = 241.0 |
| DAT+/− eda (p.9) | +50% | +45.6% | |
| DAT+/− vda (p.9) | −27% | −26.8% | |
| Autoreceptor factor at WT (p.6) | "equals one" | 1.0003 | |
| eda half-life after α-MT, WT (Fig 5) | 2 h 40 min | 2 h 39.6 min | Dynamic output |
| eda half-life after α-MT, DAT−/− | 37 min | 36.9 min | Dynamic output |
| Bolus (10× eda) half-life, WT (Fig 6) | 0.067 s | 0.0671 s (excess) | Dynamic output |
| Bolus half-life, DAT−/− | ≈6 s | 6.10 s (excess) | Dynamic output |

The α-MT and bolus half-lives are **dynamic** outputs, not calibration targets for this reconstruction. They are stronger replication evidence than three of the four headline values. (k_rem was tuned by Best against *experimental* half-lives. Recovering Best's *model* half-lives is still a model-to-model check.)

**Corrective action.**
1. Replace the four-value headline with a full table of printed scalar targets. Prespecify a tolerance (half the last printed digit, or a stated percentage for "≈" statements), and classify each target as *calibration-overlapping* or *non-calibrated*.
2. Report the diagnostic-power analysis (E2) and seed independence (E3) honestly in both directions.
3. Revise the Abstract and Discussion so that "conditional on 2025 inputs" is quantified.
4. Update `REPLICATION_COVERAGE.md`. It currently says Figures 2–6 have "no printed scalar targets", which is incorrect for Figures 5 and 6 and the p.7 flux balance.

### M4. Wrong citation for the 30–36% neuron loss, and an incorrect "not a sign error" interpretation

**Issue.** The Discussion attributes "a reported 30–36% loss of dopamine neurons" in DAT-tg mice to Salahpour et al. (2008) and Jones et al. (1998).

**Evidence.**
- *Jones et al. 1998* studies **DAT knockout** mice, not DAT overexpression. It cannot support any DAT-tg claim.
- *Salahpour et al. 2008* introduced the DAT-tg line. It reports about a 3-fold rise in total DAT, a 50% faster uptake rate and about 40% lower extracellular DA. It does not report the loss of dopamine neurons.
- The primary source is **Masoud et al. 2015**, Neurobiol Dis 74:66–75, doi:10.1016/j.nbd.2014.10.016, PMID 25447236, PMC4505366. Its stereology in adult (3–5-month) DAT-tg mice found TH⁺ neurons down **36% in SNc** and **28% in VTA**, and NeuN⁺ neurons down 32% in SNc and 30% in VTA. Striatal tissue DA was down 33% and evoked release was down 72% (46% under DAT blockade with PTT). Striatal VMAT2 was decreased. Masoud 2015 is absent from `references.bib` even though `PHASE_0_4.md` and NG-013 rely on it.
- "30–36%" matches no single reported measure. It mixes the NeuN VTA figure with the TH⁺ SNc figure. The TH⁺ range is 28–36%.
- **The interpretation is partly wrong.** NG-013 and `PHASE_0_4.md` §4 normalize by the surviving fraction (0.64–0.70):
  - *Tissue DA per terminal:* 0.96–1.05× against a model value of 1.222×. The interval includes values below 1, so "the per-terminal direction is not contradicted" really means *direction untested*. The model's +22% is outside the interval.
  - *Release under DAT blockade per terminal:* 0.77–0.84× against a model value of 1.222×. This is **opposite in direction relative to WT**. `PHASE_0_4.md` l.49 calls it "a magnitude disagreement … not a sign error", which is incorrect.
  - The normalization assumes striatal terminal density scales with midbrain soma loss. Masoud et al. did not measure that directly. For dorsal striatum, the SNc figure (36%) is the relevant one.
  - Masoud's reduced VMAT2 is a structural difference between DAT-tg mice and a model that varies only dat_v.

**Corrective action.**
1. Cite Masoud et al. 2015 for neuron loss, tissue DA, release and VMAT2. Keep Salahpour 2008 only for uptake rate, DAT level and extracellular DA. Remove Jones 1998 from this sentence.
2. Report the measures separately (TH⁺ SNc 36%, VTA 28%; NeuN 32/30%) and justify which one is used.
3. Revise the Discussion: the per-terminal store direction is *untested*; per-terminal release under blockade *disagrees in direction* (0.8× against 1.22×); the terminal-density assumption is unverified.
4. Correct NG-013 and `PHASE_0_4.md` in a new, separately committed note. Leave the historical text intact and append a correction, following the AGENTS.md rules.

### M5. The documented reproduction command fails

**Issue.** The "Reproducibility" section lists `python experiments/phase03/reconstruction_check.py`.

**Evidence.** In a clean worktree of v0.3.0 with the lock-file pins:
```
ModuleNotFoundError: No module named 'experiments'     (exit 1)
```
See `logs/recon-documented-command-FAILS.log`. The command works as `PYTHONPATH=. python experiments/phase03/reconstruction_check.py` or `python -m experiments.phase03.reconstruction_check` (`logs/recon-with-PYTHONPATH.log`, `logs/rerun-module-invocation.csv`). The two other listed commands work. In the PDF, the commands appear after an *empty* numbered list 1–9, which is a rendering defect. Also, `reconstruction_check.py` takes its genotype machinery from `experiments/phase02c1/engine.py`. At import time, that module runs `equilibrium()` and creates `results/phase-0.2C-1/`. This side effect, and the dependency on a phase-specific experiment module, are not disclosed. The manuscript presents `neurogenesis/model.py` as the implementation.

**Corrective action.**
1. Correct the command in the manuscript and README of the publication branch only. Do not change the archived release.
2. Say that a working directory at the repository root is required.
3. Fix the list rendering.
4. Disclose the phase02c1 import and its directory side effect, or point reviewers to a side-effect-free entry point.

### M6. The article is not self-contained (a ReScience C criterion)

**Issue.** ReScience C asks that readers be able to follow the article without the original. The manuscript gives J_TH but defines neither g_T (0.56/(1+tyr/K_i,tyr)) nor g_E (4.5/(1+8(eda/0.002024)⁴)+0.5). It gives no rate law for J_DRR (a bisubstrate forward-minus-reverse form inferred from Best's generic Michaelis–Menten forms), J_MAT, J_DAT, J_AADC, J_cat or J_in. It gives no parameter values and no figures. It defers to `docs/MODEL.md` and `parameters.tsv`.

**Corrective action.**
1. Add the complete equation set, including the inferred DRR form, flagged as such.
2. Add a 39-row parameter table (value, unit, evidence class) as a table or appendix.
3. Add at least the following figures:
   - (i) the model schematic;
   - (ii) the equilibrium comparison with printed rounding intervals;
   - (iii) Figure 7 B/C: digitized peaks against the printed-protocol model and the one-scale model;
   - (iv) the diagnostic-power / perturbation result;
   - (v) the coverage chart.

The scripts for (i), (ii) and (v) exist, but no figure appears in the PDF and none is committed.

### M7. The original authors have not been contacted

**Issue.** ReScience C requires that, for negative results, authors "have attempted to contact the original authors". Figure 7 is a partial negative result. `AUTHOR_CORRESPONDENCE.md` is marked "DRAFT — NOT SENT".

**Corrective action.** This is the owner's decision. Send the letter after updating it with the M1/M2 findings. A targeted question is more likely to get an answer: "Was the Figure 7 pulse effectively ≈500/h and ≈50/h?" and "Was the 'factor of 10' computed or approximated?" Record the date, address and any reply. Note that the current draft still frames the question as 300 ms against 150 ms, which M1 shows is the less likely explanation.

### M8. AI involvement and eligibility

**Evidence.** I found no generative-AI policy on the ReScience C pages I checked ("Write" and "About"). The closest guidance from the same publishing family is that of the Journal of Open Source Software (Open Journals). It permits generative AI with a mandatory AI-usage disclosure section and human-oversight requirements. ReScience C's criteria do include "original source code", and both reviewers must run it. A reviewer community may reasonably object to validating mostly AI-written code, as rOpenSci has stated publicly.

**Assessment.** The disclosure is unusually candid and is a strength. Under the published criteria it is not grounds for rejection. Several weaknesses remain:
1. "Muse (Merlin)" is not identified (vendor, model, version).
2. Tools and versions are not listed per task.
3. The manuscript does not say which *text* passages were AI-drafted.
4. "The author confirms that he … reviewed the AI-assisted outputs relied upon" is a blanket statement. There is no list of what the human personally verified (see §9).
5. This review is also AI-generated, by a model family that contributed to the code.

**Corrective action.**
1. Before submitting, open a pre-submission inquiry (GitHub issue) with the editors, using the questions in `JOURNAL_REQUIREMENTS.md`.
2. Bring the disclosure up to JOSS-style completeness: tools and versions, the scope of use for code, analysis and text, and the human verification performed.
3. Have the owner personally check, and sign off on, the items in §9.

### M9. Positioning against Yao & Kim (2025)

**Evidence.**
- Yao & Kim reduce Best's 9-state model to a 4-state model. They state that the reduced steady states are identical to the full model's, apart from vda (99.9% of the full value). This implies they had a working implementation of the full model.
- Their §4.1 supplies NADPH = 330 and NADP = 26.
- Their public repository (`rubyshkim/YaoKim_DA` at `2885611`, BSD-3) contains only `reducedDA_*.m` scripts. I found no full 9-state code.
- They do not attempt Best's genotype p.11 values or Figure 7.

**Assessment.** Neurogenesis is a **sufficiently distinct** contribution for ReScience C, for four reasons:
- it is, as far as I found, the first public, open-source implementation of the full 9-state model;
- it scores Best's genotype values and Figure 7;
- it documents parameter provenance;
- it identifies errata in the original (M2, M3 table, §5.2).

The editors' stated desk-rejection reason, "already replicated and publicly available", does not apply on present evidence. The manuscript must say so explicitly, though. At present Yao & Kim appear only as a source of cofactors.

**Corrective action.**
1. Add a "Related work" paragraph. Say that Yao & Kim implicitly reproduced Best's steady state but published neither full-model code nor a replication assessment, and state what Neurogenesis adds.
2. Consider a cross-implementation check against their reduced model (E-D in §8). ReScience C accepts Octave in place of MATLAB.
3. Consider asking Dr Kim whether the full-model code can be shared.

---

## 3. Minor revisions required

| # | Issue | Evidence | Corrective action |
|---|---|---|---|
| m1 | No ReScience title prefix | ReScience C asks for "[Re]" (or "[¬Re]") | e.g. "[Re] Homeostatic mechanisms in dopamine synthesis and release: a mathematical model". Discuss with the editor whether a partial replication takes [Re]. |
| m2 | PDF has no author, ORCID or affiliation block | PDF p.1 shows only title, date, abstract. YAML contains them, so the renderer dropped them | Render with the journal's template, or fix the Pandoc template |
| m3 | Display math printed as raw TeX; broken subscripts (B₂ split across a line; g_T rendered as "g\nT") | PDF pp.3; `logs/pdf-render.log` | Render with a TeX/MathJax-capable route |
| m4 | Self-contradiction: "A curated SBML encoding exists … but it is non-curated" | Introduction ¶1 | "A non-curated SBML encoding exists …" |
| m5 | Significant-figure statements inconsistent | Abstract: "two of the four … carry only two to three significant figures". In fact 81 and 59 have 2 s.f.; 98.9 and 11.4 have 3. Results mentions only 59. The archived script prints "Stated values carry 3 significant figures" | State it exactly and note the script's message as a known erratum (no change to the archive) |
| m6 | References cited in text but missing from the list | BioModels MODEL1502230000 and the "West 2024 dataset" are mentioned without citation keys. `west2024data` is incomplete and gives a Dryad DOI, while the audit names a Zenodo mirror (10630239) | Cite both properly; resolve the dataset's DOI, authors and title from the record |
| m7 | Masoud et al. 2015 missing | See M4 | Add |
| m8 | Original-paper errata not reported | Found by the project or this review: V_TYRin "244" (actually 241.0); HVA "half-life … approximately 15 hr" against k = 3.45/h (0.2 h); fire unit printed "µM/hr" (actually 1/h); k₁, k₋₁ printed "µM/hr" (actually 1/h); K_TH,bh4 model value 60 against a literature column of 13; "0.56 … so that … this term is one" is impossible for any positive K_i (the factor is 0.314 at steady state) | Add an "Errata in the original specification" table. This is exactly the "obstacles encountered" content ReScience C asks for |
| m9 | Internal jargon | "Phase 0.4", "NG-011/NG-013", "finalisation audit" are undefined for readers | Define them once or drop them; cite file paths in a supplement |
| m10 | Interpreter line | My run used Python 3.13.18 with the lock pins and gave byte-identical output (SHA-256 `9af3052a…b94b5` for both the archived and the fresh CSV) | Report this as additional evidence of cross-version reproducibility |
| m11 | `fig3_deviations` mentioned in `SUBMISSION_READINESS.md`, but there is no matching script name and no figure files are committed | `manuscript/figures/` | Reconcile |
| m12 | DAT-tg extracellular dopamine: the model gives 0.816× WT against 0.60× reported (Salahpour 2008) | `reconstruction_check.csv` | If the Discussion engages with the DAT-tg biology at all, report this too, or drop the biology comparison entirely as out of scope |

---

## 4. Claim-by-claim verification

Status key: **V** verified independently; **V\*** verified with a required qualification; **X** incorrect; **U** unverified, needs human or author confirmation.

| # | Manuscript claim | Status | Evidence / comment |
|---|---|---|---|
| 1 | Best et al. is a 9-state ODE model; original code not recovered | V | Best pp.5–7; none found by this review either |
| 2 | Four p.11 vda values reproduced, max abs rel dev 0.489365% | V | Clean rerun is byte-identical to the archive (`logs/rerun.csv`) |
| 3 | All four reconstructed values round to the printed values | V | 98.907, 80.966, 59.289, 11.434 |
| 4 | "59" has two significant figures; the deviation is below the rounding granularity | V\* | Also true of "81" (see m5) |
| 5 | Result conditional on initial conditions | X (overstated) | Seed-independent to 1e-9 on the conservation surface; only the pterin total matters (E3) |
| 6 | Conditional on 2025 cofactor inputs | V\* | True but weak: ≤0.60% over 100/10 to 1000/1 (E2) |
| 7 | 42 tests pass | V | `logs/tests.log`: "Ran 42 tests … OK" |
| 8 | Tests show internal consistency, not biological validity | V | Agreed |
| 9 | BDF, rtol 1e-9, atol 1e-12, 144 h blocks ×5, residual <1e-8 | V | `neurogenesis/model.py` |
| 10 | 39 tabulated inputs with evidence class | V | `parameters.tsv` has 39 rows |
| 11 | Auxiliary solver reproduces all four, residual 2.49e-13 | V | `logs/indep.log` |
| 12 | In-package reduction fails at DAT 0.0 with a root-bracket error | V | `logs/e3.log` |
| 13 | The listed reproduction commands reproduce the results | X | Command 2 fails as printed (M5) |
| 14 | Figure 7 WT peak 5.178 µM against ≈2.736 µM, +89.23% | V | Reproduced independently: 5.1775 µM (`logs/e4.log`) |
| 15 | A 150 ms pulse "reduced but did not resolve" the mismatch | V\* (misleading) | Panel B is nearly resolved at 150 ms (rms 6.1%); panel C is not, and its ordering reverses (M1) |
| 16 | Figure 7 candidate causes could not be discriminated | X | Amplitude scaling is sufficient; width scaling and read-out gain fail (M1) |
| 17 | Figure 7 peak *timing* disagrees | U | No digitized timing; the project calls the raster time axis a likely plot-scale issue |
| 18 | DAT-null/WT extracellular **peak** ratio 13.78 against ≈10 stated | X | It is the basal steady-state ratio, forced by Best's own printed values (M2) |
| 19 | SBML VMAT differs from the printed equation | U | Not re-audited here. Relies on the Phase 0.1 audit |
| 20 | `fire` is a fractional rate, not a firing frequency | V | Best p.6; the unit is misprinted as µM/hr |
| 21 | Autoreceptor reference normalized to the WT equilibrium; rescaling invariance | V | g_E depends only on w·ref⁻⁴, so it is invariant under (w, ref) → (w·kⁿ, k·ref) |
| 22 | DAT-tg: 30–36% neuron loss (Salahpour 2008; Jones 1998) | X | Wrong sources; Masoud 2015; figures differ (M4) |
| 23 | Per-terminal direction "not contradicted"; magnitude gap ≈20% | X / V\* | Direction is untested for the store and contradicted for release under blockade; "≈20%" is 1.222/1.0, i.e. 17–27% depending on normalization (M4) |
| 24 | Phase 0.3 script printed a withdrawn verdict and was corrected, numerical outputs unchanged | V | Fresh output prints the retraction note; CSV unchanged |
| 25 | NG-005: 8 summaries cannot identify 39 inputs | V\* | Registry entry present; I did not re-run the rank analysis. Consistent with E2 |
| 26 | West 2024 pilot insufficient for transient validation | U | Not re-assessed |
| 27 | Archived at Zenodo 10.5281/zenodo.25034987, commit 1c408d1, BSD-3 | V\* | Tag and commit hash verified in git. I could not load the Zenodo record (fetch rate limit), so the title and metadata need human checking |
| 28 | Best is CC BY 2.0; no third-party figure reproduced | V\* | The PDF contains no figures at all |
| 29 | No AI output presented as human work; no human review yet | V\* | Consistent with the documents. Authorship attestation needs the human (§9) |
| 30 | AI eligibility "not determinable from published guidelines" | V | No AI policy found on the ReScience C pages checked |

---

## 5. Mathematical and computational audit

### 5.1 Equations: Best 2009, manuscript and code

| Term | Best 2009 (printed) | Manuscript | `neurogenesis/model.py` | Verdict |
|---|---|---|---|---|
| d(bh2)/dt, d(bh4)/dt | ±(V_TH − V_DRR) | same | same | ✓ |
| d(tyr)/dt | V_TYRin − V_TH − k₁tyr + k₋₁pool − k_tyr·tyr | J_in − J_TH − J_exch − J_Tloss | same, exch = k₁tyr − k₋₁pool | ✓ |
| d(l-dopa)/dt | V_TH − V_AADC | same | same | ✓ |
| d(cda)/dt | V_AADC − V_MAT + V_DAT − k_cda·cda | same | same | ✓ |
| d(vda)/dt | V_MAT(cda,vda) − fire·vda | same | MAT = V·cda/(K+cda) − k_out·vda | ✓ (k_out from prose, p.6) |
| d(eda)/dt | fire·vda − V_DAT − V_CATAB − k_rem·eda | same | same | ✓ |
| d(hva)/dt | k_cda·cda + V_CATAB − k_hva·hva | same | same | ✓ |
| d(tyrpool)/dt | k₁tyr − k₋₁pool − k_pool·pool | same | same | ✓ |
| V_TH | [0.56/(1+tyr/K_i,tyr)]·[4.5/(8(eda/.002024)⁴+1)+0.5]·V·tyr·bh4/(tyr·bh4 + K_tyr·bh4 + K_tyr·K_bh4(1+cda/K_i,cda)) | main fraction only; g_T, g_E **undefined** | exact transcription | Code ✓; manuscript incomplete (M6) |
| V_DRR | Not written explicitly; only generic two-substrate MM forms and forward/backward Vmax and K values (Table 2) | not given | f·s(bh2)·s(NADPH) − b·s(bh4)·s(NADP) | Inferred form; must be flagged |
| V_TYRin | 400·btyr/(64+btyr) | not given | same | ✓ (Best's "244" is arithmetic error) |
| AADC, DAT, CATAB | MM by Table 2 | not given | MM | ✓ |

**Original-paper inconsistencies the code inherits correctly:**
1. **Substrate-inhibition normalization.** The prose says the 0.56 is "chosen so that at steady state the overall value of this term is one". With the printed form, the factor is 0.314. If Best's code had implemented the prose (factor = 1), the WT vda would be 110 µM (E2). So the *printed formula with printed V_TH* is what reproduces Best's numbers, and the prose is wrong. (0.56·(1+126/160) ≈ 1.001, which suggests the authors may have meant the reciprocal normalization while V_TH absorbed the difference. Only the product V_TH·gain is identifiable, consistent with NG-005.)
2. **"Factor of 10" basal eda** (M2).
3. **Units:** fire and k₁/k₋₁ are printed in µM/hr but must be 1/h.
4. **HVA:** "≈15 hr" half-life against k = 3.45/h.
5. **K_TH,bh4** model value 60 against a literature value of 13.

### 5.2 Execution record (this review)

| Step | Environment | Result | Log |
|---|---|---|---|
| Clean worktree of tag v0.3.0 | fresh venv, `requirements-phase01-lock.txt` pins, Python 3.13.18 (lock header says 3.12.16) | — | `python-version.txt`, `pip-freeze.txt` |
| `python -m unittest discover -s tests -v` | as above | 42 tests, OK, 6.6 s | `tests.log` |
| `python experiments/phase03/reconstruction_check.py` (as documented) | as above | **exit 1**, ModuleNotFoundError | `recon-documented-command-FAILS.log` |
| same with `PYTHONPATH=.` / `python -m …` | as above | OK; CSV SHA-256 identical to archive | `recon-with-PYTHONPATH.log`, `rerun.csv` |
| `python experiments/phase03/independent_equilibrium.py` | as above | 4/4, max 0.489365% | `indep.log` |
| `git status` after runs | — | clean (no tracked file modified) | — |

### 5.3 Review experiments (exploratory; not part of the archived software)

| ID | Question | Result |
|---|---|---|
| E1 | Are other printed targets reproduced? | Yes. Exact printed values agree within ≈0.2%. Statements marked "≈" agree within their stated approximation (largest: DAT+/− eda +45.6% against "+50%"; tyrosine-to-DA share 11.3% against "about 10%"). V_TYRin differs only because of Best's own arithmetic error |
| E2 | Diagnostic power of the 4 targets | Low for DRR, AADC, product inhibition, catabolism and cofactors. High for autoreceptor feedback and substrate-inhibition normalization |
| E3 | Initial-condition dependence | None beyond the pterin total; the pterin total is constrained to about 350–370 |
| E4 | Can pulse width explain Fig 7? | Panel B yes (150 ms, rms 6%). Panel C no; ordering reversed at all widths |
| E5 | Is the forcing implementation a live degree of freedom? | Yes. A breakpoint-free stiff solve steps over the pulse. This is a plausibility probe only |
| E6 | Does one amplitude scale explain Fig 7? | Largely. s = 0.5589 fitted on 1 value predicts 6 of the 7 held-out peaks within 1.3%, plus the panel C ordering. C DAT−/− is +56% (absolute) or −3% (excess); the convention is unresolved |

E1–E6 are post hoc exploratory analyses run by an AI reviewer. If they go into the manuscript, they need prespecified acceptance rules (AGENTS.md) and owner verification.

---

## 6. Citation audit

| Reference | Bibliographic accuracy | Supports the claim it is attached to? | Action |
|---|---|---|---|
| Best, Nijhout & Reed 2009, TBMM 6:21, doi:10.1186/1742-4682-6-21 | Correct (checked against the archived PDF) | Yes | — |
| Yao & Kim 2025, PLoS Comput Biol 21(9):e1013508 | Correct (journal page: published 25 Sep 2025) | Yes for cofactors (§4.1, after Eq 14). Under-used for novelty positioning | Expand (M9) |
| Salahpour et al. 2008, PNAS 105(11):4405–10 | Title, journal, volume and DOI correct (PMC2393812); full author list **not verified** in this review | **No** for neuron loss. Yes for uptake rate, DAT level and extracellular DA | Re-attach (M4) |
| Jones et al. 1998, PNAS 95(7):4029–34 | Correct | **No** for DAT-tg neuron loss (it is a DAT-KO paper) | Remove from that sentence |
| Logan 2026, Zenodo | Tag and commit verified; record metadata **not verified** (fetch limited) | Yes | Human check of title, creators and version |
| BioModels MODEL1502230000 | Present in .bib, **not cited** in text | — | Cite |
| West 2024 dataset | Incomplete; DOI inconsistency (Dryad against Zenodo 10630239) | Mentioned without citation | Complete or drop |
| **Masoud et al. 2015** | **Missing** | Primary source for the neuron-loss, tissue-DA, release and VMAT2 claims | Add |
| Missing: ReScience/Rougier et al. 2017 (optional) | — | Cite if the journal expects it | Optional |

---

## 7. Novelty and publication eligibility

- **Scope fit:** good. It is an independent Python implementation of a published computational study with partial replication and documented obstacles. That is the core ReScience C use case. Python is the journal's preferred language, and the code is BSD-3 and archived.
- **Distinctness from Yao & Kim (2025):** sufficient (M9), provided it is argued in the text.
- **"Own research" exclusion:** not triggered. There is no apparent collaboration with Best, Nijhout or Reed.
- **Negative-result requirement:** **not yet met.** The original authors have not been contacted (M7).
- **Reproducibility by reviewers:** **currently fails** on the documented command (M5). This is fixable in minutes.
- **AI eligibility:** not addressed by any published ReScience C policy I could find. Seek an editorial decision before submission (M8).
- **Strength of contribution:** stronger than the manuscript currently claims (M1, M3). The quantitative core is the steady-state and kinetic targets plus a one-parameter account of Figure 7, not "four rounded numbers".

---

## 8. Recommended additional experiments

Only scientifically justified, scoped experiments are listed. Each should be prespecified before scoring, per AGENTS.md.

| ID | Experiment | Justification | Prespecified acceptance rule (suggested) |
|---|---|---|---|
| E-A | Score **every** printed scalar target in Best 2009 (p.6–9 fluxes, partitions, genotype ratios, Fig 3B TH velocity range 23.5–28 against 27–28 µM/h with meals, Fig 5/6 half-lives) | Turns a 4-point replication into a roughly 18-point one. Separates calibration-overlap targets | Half the last printed digit; ±10% for "approximately"; report calibration overlap per target |
| E-B | Formal Figure 7 cross-validation: fit s on WT-B only, then score the 7 remaining peaks. Repeat with the fit on each single panel/genotype (leave-one-in) | Converts NG-006 into a testable claim; tests the stability of s | Freeze s before scoring; pass if all held-out peaks are within the digitization half-pixel plus 5% |
| E-C | Hypothesis discrimination for Fig 7: amplitude scale, width scale, read-out gain, extracellular-volume factor, DAT Km variant | Distinguishes established from untested explanations | Each hypothesis gets one free parameter, fitted on WT-B; compare held-out error and panel C ordering |
| E-D | Cross-implementation: run Yao & Kim's reduced model (Octave) and compare its steady state with Neurogenesis's reduced-state variables | The only available independently written code for the same equations | Agreement to Yao & Kim's stated 99.9% vda relation |
| E-E | Structural ablation table (no autoreceptors, no product inhibition, no substrate inhibition, alternative DRR forms) against all E-A targets | Shows which mechanisms the replication actually tests | Report pass/fail per target; no acceptance threshold needed |
| E-F | Digitize Figure 7 time-to-peak and decay intervals for all genotypes | Needed before any timing claim | Report with pixel resolution |

**Not justified for this article:** new biological validation, ADHD- or disease-level claims, connectome integration. These are out of scope, and adding them would weaken a replication paper.

---

## 9. Statements requiring explicit human verification or author confirmation

The owner should personally confirm or perform each item before submission, and record that he did.

1. That he has read the original Best 2009 Methods and checked the equation transcription in §5.1 against the PDF himself.
2. The four p.11 values and the page location ("Best 2009, p.11").
3. The raster readings of Figure 7 apex values (`evidence/figure_readings.csv`), ideally re-digitized by a second person.
4. The Zenodo record metadata: title, creators, ORCID, version, licence.
5. The Salahpour 2008 author list against PubMed.
6. The Masoud 2015 numbers in M4, read from the article itself, not from this review.
7. Whether "buildup of dopamine within each remaining dopaminergic cell" (PHASE_0_4 §4) is actually stated by Masoud et al. I could not confirm it.
8. The BioModels claims (non-curated status, missing initial concentrations, VMAT reaction difference).
9. The West dataset citation: DOI, authors, title.
10. The authorship statement: which research decisions were his, and which text passages he wrote rather than an AI.
11. The AI disclosure: the identity and version of "Muse (Merlin)", and the versions of ChatGPT and Claude used.
12. Whether and when the original authors were contacted, and any reply.
13. Any use of the findings of this AI review (E1–E6) in the manuscript, after his own check of the logs.
14. "No funding; no conflicts; no institutional affiliation", including whether his employer's tuition benefit or work time has any bearing. I am not suggesting it does. It is simply his attestation to make.

---

## 10. Final editorial recommendation

**MAJOR REVISION.**

**Why not reject.**
- The software reproduces its advertised headline result exactly in a clean environment.
- The equations are a faithful transcription.
- The project's own records hold substantially stronger replication evidence than the manuscript reports.
- The venue's scope fits.
- All identified defects are correctable without new science beyond the scoped experiments in §8.

**Why not minor revision.**
- The manuscript contains factual errors: the misattributed citation (M4), the mislabeled ratio (M2) and the omitted discriminating evidence (M1).
- A required submission condition is unmet (M7).
- A blocking reproducibility defect is present (M5).
- The article is not self-contained and has no figures (M6).
- AI eligibility is unresolved (M8).

**What would change this recommendation to *reject*.** If, after revision, (a) the one-scale Figure 7 result failed a prespecified cross-validation (E-B), **and** (b) the additional printed targets (E-A) showed systematic disagreement, then the remaining positive evidence would be the four calibration-overlapping values. In that case a reviewer could fairly judge the work insufficient for a Replication article. On the evidence gathered here, that outcome looks unlikely.

---

*Reviewer provenance: Claude (Anthropic), Claude Opus 5.5, AI-assisted adversarial review requested by the repository owner, 2026-12-10. All review computations: `manuscript/review-evidence/` (scripts, stdout logs, `SHA256SUMS.txt`). This is not a human peer review, and it is not independent of the AI systems that helped produce the work.*
