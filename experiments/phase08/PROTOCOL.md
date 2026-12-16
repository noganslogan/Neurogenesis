# Phase 0.8 protocol: norepinephrine reference selection, specification test and reconstruction criteria

Status: frozen when this file is committed. Dated errata are appended at the end and never edit the text above them.

## A. Scope, authorization and separation

* Authorization: the owner approved a separately scoped norepinephrine reference track on 2026-12-15 ([roadmap](../../docs/CATECHOLAMINE_RESEARCH_ROADMAP.md)). This phase makes no clinical, diagnostic, treatment or patient-prediction claim. DDRI (NG-H5) is not assumed true and no choice below depends on it.
* The dopamine reference (`neurogenesis/model.py`, `neurogenesis/data/parameters.tsv`), its archived outputs, release v0.3.0 and the publication branches are not modified. Any future norepinephrine code goes into its own package, not into `neurogenesis/`.
* Evidence classes are those of the [scientific charter](../../SCIENTIFIC_CHARTER.md). Established knowledge, computational verification, reproduction of a published result, independent validation, exploratory findings, candidate predictions and unvalidated hypotheses are reported separately. PET binding is not functional transporter capacity and gene expression is not enzyme activity.
* Access rules for this phase. No access control is bypassed. A request that the session network, a certificate check, a browser-verification page or the session permission classifier refuses is recorded in `results/phase-0.8/retrieval_log.tsv` and is not repeated in smaller steps, with another tool or with a script. No application, agreement, payment or contact with researchers is made without the owner. No participant-level data from a controlled source is requested, stored or committed.

## B. Selection of the reconstruction target (written after the candidate facts were collected)

The candidate facts in `evidence/phase08/model_candidates.tsv` were collected first. The rubric below was then written and the scores in the same table were computed with it; both are committed together, so this is a declared rubric and not a pre-registration of the scores. The decision does not depend on the weights (section B4).

**B1. Mechanisms counted.** Eleven: tyrosine hydroxylase (TH); L-DOPA formation; aromatic L-amino acid decarboxylase (AADC); dopamine beta-hydroxylase (DBH); VMAT2; vesicular NE storage; NE release; NET reuptake; alpha-2 autoreceptor regulation; MAO or COMT metabolism; extracellular diffusion or clearance. Code Y (explicit in the published equations or reaction list) = 1 point, P (partial or phenomenological) = 0.5, N = 0, U (unknown: not verifiable from what was read) = 0.

**B2. Hard requirements.**

| Id | Requirement |
|---|---|
| H0 | Norepinephrine is a modeled species with its own state. |
| H1 | Equations or a complete reaction network are published. |
| H2 | Parameters and initial or steady-state amounts are published. |
| H3 | Published numerical results exist for a reimplementation to be compared with. |
| H4 | At least 7 mechanism points. |
| H5 | The reuse terms allow transcribing equations and parameter values with attribution into this repository (BSD-3-Clause) without copying code or tables; third-party licences stay attached to any copied file. |

H1 to H5 are judged as published. Eligibility as a target needs H0, H3, H4 and H5 (H5 may be "conditional" or "unresolved"). H1 and H2 are judged again in section C as retrieved in this session: they decide whether a reconstruction can start, not which model is the target.

**B3. Scores (0 to 2 each, total 14).**

| Id | Criterion | 0 | 1 | 2 |
|---|---|---|---|---|
| S1 | mechanism coverage | under 3 points | 3 to 6.5 points | 7 or more points |
| S2 | central nervous system applicability | peripheral, systemic or generic | central but circuit-level, soma-level or phenomenological | central terminal biochemistry with central data |
| S3 | parameter provenance | none documented | partly documented | every parameter has a source |
| S4 | dynamic benchmarking | none | steady-state or partly dynamic | time-dependent outputs compared with time-resolved data |
| S5 | independence of calibration and test data | fitted to the data it reproduces | partly independent | stated independent |
| S6 | code | none | stated but not inspected or unlicensed | available and licensed |
| S7 | compatibility with the dopamine reference structure | none | partial | amount-based mass balance with shared catecholamine synthesis steps |

**B4. Decision rule.** Candidates from the same group in which one extends the other form a family. The earliest member whose specification is complete enough is the reconstruction target and the extensions are later stages. The target family is the eligible family with the highest total. Sensitivity: doubling or tripling the weight of S2 does not change the decision, because only the Goldstein family reaches 7 mechanism points (H4). If no eligible family can be reconstructed because the specification is insufficient (section C), the output is a gap analysis and a decision request, and nothing is invented.

## C. Specification-sufficiency test

A reconstruction starts only if all six items are met from retrieved primary text, tables or supplement:

1. R1 the full reaction network with stoichiometry;
2. R2 the rate law of every reaction;
3. R3 every rate constant, or the amounts and rates from which each is computed, with units;
4. R4 initial or steady-state amounts;
5. R5 at least one numerical output at printed precision to compare with;
6. R6 species, tissue and conditions of every input.

If any item is missing, no equation, parameter or initial condition is invented, inferred from a different model or transferred from another tissue, and the missing items are listed.

## D. Reconstruction acceptance criteria (frozen before any norepinephrine equation exists)

These apply only when section C is met for the target. No reproduction result exists at freeze.

**D1. Verification gates (numerical claims only).**

| Gate | Check | Tolerance |
|---|---|---|
| G1 | total catecholamine-ring balance: change of the summed amounts equals the net boundary flux | relative residual at most 1e-10 over a 1000 minute integration |
| G2 | steady-state residual at the control constants | at most 1e-9 nmol per minute |
| G3 | nonnegative amounts | minimum at least -1e-9 nmol |
| G4 | solver agreement of LSODA, Radau and the algebraic steady state | relative 1e-6 on every state |
| G5 | rate constants recomputed from the printed amounts and rates equal the printed constants | printed precision |
| G6 | first-order network: linear-solve steady state equals the long-time integration | relative 1e-8 |
| G7 | normalized sensitivities equal finite differences | 1 percent |
| G8 | all eigenvalues of the steady-state Jacobian have negative real part | strict |

**D2. Reproduction targets (publication reproduction, not validation).**

| Id | Target | Criterion |
|---|---|---|
| P1 | printed reactant amounts and reaction rates (Tables 3 to 6) recomputed from the printed rate constants (Table 7) | relative error at most half a unit of the last printed digit |
| P2 | ratios and percentages printed in the text (E04 to E07, E11 to E14 of `goldstein2019_text_extract.tsv`) | within the rounding of the printed values |
| P3 | one-at-a-time curves of Figure 3 | direction and the paper's stated conclusion only; digitized numbers are approximate and are not scored |
| P4 | postmortem comparisons of Figures 4 and 5 | not numerically reproduced unless the supplementary data are retrieved |

**D3. Decision categories.** Reproduced: every P1 and P2 target met and all gates pass. Partly reproduced: at least 80 percent of P1 and P2 targets met. Not reproduced: otherwise. Discrepancies are tabulated with their size. A gate that fails at its frozen tolerance is reported as failed; tolerances are not loosened afterwards, and any correction is a dated erratum.

## E. Human dataset inventory rules

Each record carries: available measurements, sample population, ADHD diagnostic criteria, brain regions, medication history, access requirements, licensing and redistribution, potential confounders, relevance to Neurogenesis, whether it can independently constrain a parameter or a prediction, what was retrieved, what must be verified, and the evidence level of the record (official page read, paper read in part, search summary only, not read). Unknown fields say so. Contradictory facts are kept side by side.

## F. Outputs and commands

```
python -m unittest tests.test_phase08_records tests.test_phase08_protocol -v
python -m unittest discover -s tests            # whole suite, log results/phase-0.8/suite_final.log
sha256sum -c manifests/phase08-sha256.txt
```

Documents: `docs/NOREPINEPHRINE_REFERENCE_AUDIT.md`, `docs/NOREPINEPHRINE_PARAMETER_PROVENANCE.md`, `docs/HUMAN_ADHD_DATA_ACCESS.md`, `docs/HUMAN_ADHD_DATA_REQUEST_DRAFTS.md`, `docs/PHASE_0_8.md`, `docs/PHASE_0_8_EXECUTIVE_SUMMARY.md`. Records: `evidence/phase08/`. Retrieval log: `results/phase-0.8/retrieval_log.tsv`.

## Errata

None at freeze.

**Erratum 1 (2026-12-16; written after the Goldstein 2019 specification was retrieved and transcribed and before any reconstruction result was computed).**

1. *What changed in the specification status.* With the owner's permission for one download run and the owner's approval of the publisher's content host, the article's text, the supplement (Appendix 1: the equilibrium problem; Appendix 2: assumptions, the nine differential equations, the 17 reaction definitions) and the JPEG images of Tables 1 to 7 were retrieved ([retrieval log](../../results/phase-0.8/retrieval_log.tsv) rows 17 to 29). The table values were transcribed by reading the images and are cross-checked by the identities listed in `neurogenesis_ne/data/SOURCE.md`. Section C is met for stage A (R1 to R6; see the [audit](../../docs/NOREPINEPHRINE_REFERENCE_AUDIT.md)). The step that turns empirical medians into the 17 estimated rates is not fully specified in what was retrieved (arterial concentrations, extraction fraction) and is not reconstructed.
2. *A flaw in the frozen tolerances, noticed from the printed numbers while transcribing and before any model was run.* P1 and G5 compare at half a unit of the last printed digit of the target. Table 7 prints the constants to two significant digits (for example 0.00020, 0.011, 56), so amounts and rates recomputed from them cannot match targets printed to three or four digits at that tolerance. P1, P2 and G5 are kept as frozen and are reported as frozen. Added before any result, and reported next to them: **P1b**, **P2b** and **G5b**: half a unit of the last printed digit is propagated through the model for every input (all vertices of the box of the printed inputs plus 20,000 random interior points; the interval is the minimum and maximum), and the target passes if its printed value, widened by half a unit of its own last printed digit, overlaps that interval. A target that fails P2b is called *source-inconsistent*: its printed value contradicts the paper's own printed Table 7 beyond rounding. The decision categories of D3 are applied to P1 and P2 as frozen and, separately, to P1b and P2b; neither verdict replaces the other.
3. *Interpretation fixed before the run.* "Half a unit of the last printed digit" is an absolute difference (|model - printed| at most 0.5 x 10^-d with d the number of decimals printed, trailing zeros counted). The P2 targets are the 19 numbers of rows E04 to E07, E11 to E14 of `goldstein2019_text_extract.tsv` (E04 one, E05 one, E06 one, E07 two, E11 one, E12 eight, E13 four, E14 one), each compared with the value implied by the printed Table 7, at half a unit of its last printed digit ("about 7" and "about 11" and "about 5" count as one digit).
4. *Additional checks, reported separately and not part of the decision categories.* P3 (Figure 3 conclusion, computed rather than digitized): for each of kVMAT_DA, kLAAAD, kU1 and kTH changed alone from its control to its Lewy body value, the claim "no single change reproduces the pattern" holds if at least one of the nine reactants has a modeled over observed ratio (Lewy body over control amounts, Table 5 over Table 3) with |log2| above 1. P5 (derived amounts): DAv, NEv, DOPAc, DOPACc and DHPGc equal Table 2 concentration x 545 g (density 1.0 g/mL), and DAc = DOPACc/41.6 and NEc = DHPGc/33.8 (Appendix 2), each against Tables 3 and 5 at half a unit of the last printed digit. P6 (derived rates): MAO_DA = DOPAC spillover, NEe_Loss = 2.135 x NE spillover, MAO_NE = 1.5789 x DHPG spillover (Table 1), TYR_Uptake = 55.575 nmol/min (95 mL/min x 65 nmol/mL x 1% x 90%) in controls and 0.256 times that in Lewy body disease, and the leakage rates 1.14 percent (controls) and 2.33 percent (Lewy body) per minute x DAv or NEv, against Tables 4 and 6. P4 is not attempted.
5. *Printed inconsistencies recorded before computing* (from reading the text and the tables): the Results give kMAO_DA in Lewy body disease as 27 percent of control while Table 7 prints 1.10 against 0.30 (367 percent; 27 percent is the reciprocal); "about 7 times" (kVMAT_DA over kMAO_DA) and "about 11 times" (kVMAT_NE over kMAO_NE) against Table 7 values that give 12.5 and 12.0; Appendix 2 sets Lewy body DAc from a DOPACc of 2 nmol while Table 5 prints DOPACc 5.5; NEc = DHPGc/33.8 does not give the printed NEc in either group; the Discussion prints a 53.2 percent drop for 25.4 percent x 208 percent (52.8 percent). They are not corrected.
