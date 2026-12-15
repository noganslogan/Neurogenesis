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
