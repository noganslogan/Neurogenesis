# Neurogenesis: computational reconstruction of Best, Nijhout and Reed (2009)

**Release candidate summary for owner review; not a manuscript submission or a peer-reviewed result.**
Project originator and research lead: Noah Logan. Scientific baseline: `714fec41d8c0d9eb00d9f6f91340873038437112` (Phase 0.4, including the correction to Phase 0.3). This branch deliberately excludes later exploratory research.

## Objective and method

Reconstruct the published nine-state dopamine terminal model using the documented equations and parameters, preserve the reference evidence, and assess numerical agreement without conflating publication reproduction with independent biological validation. The original MATLAB code and precise stimulation mapping were not recovered. The reconstruction uses a conserved pterin total inferred from printed states and fixed NADPH/NADP inputs from a later reconstruction; see [parameter provenance](../neurogenesis/data/parameters.tsv) and [Phase 0.1](PHASE_0_1.md).

## Principal result

Four vesicular dopamine equilibrium values stated in the original paper (p. 11, Figure 7 discussion) were reproduced without digitization or drive fitting:

| Condition | Published µM | Reconstructed µM | Relative deviation |
|---|---:|---:|---:|
| DAT-tg | 98.9 | 98.906886 | +0.006963% |
| WT | 81 | 80.966213 | −0.041712% |
| DAT+/− | 59 | 59.288725 | +0.489365% |
| DAT−/− | 11.4 | 11.433929 | +0.297624% |

Maximum absolute relative deviation: 0.489365% across these four endpoints only. All round to the printed values. This is not an accuracy percentage for all trajectories or a validation of human dopamine physiology.

The [archived integration results](../results/phase-0.3/reconstruction_check.csv) were cross-checked by a separately written algebraic equilibrium solver in Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0. The independently executed calculation reproduced all four to the displayed precision; maximum reported reduced-equation residual was 2.49e-13 µM/h. The algebraic check shares the model's equations and parameters and is not independent biological validation.

**Auditor verification, 10 December 2026 (this release branch, `c31e796` base):** a fresh checkout in a Python 3.12.3 venv built from `requirements-phase01-lock.txt` (NumPy 2.3.5, SciPy 1.17.0, matplotlib 3.10.8) was executed by the independent auditor (Merlin/Muse). The full suite passed **38/38** before and after the Phase 0.3 script correction described in the [audit report](release/AUDIT_REPORT.md). Re-running the reconstruction check reproduced all four values; the fresh CSV differed from the archived CSV only at ~1e-11 µM (floating-point last digits), and the recomputed maximum absolute relative deviation was **0.489365%** (DAT+/−), confirming the claim above. The separately transcribed algebraic solver (`experiments/phase03/independent_equilibrium.py`) reproduced all four values in this environment with maximum residual 2.49e-13 µM/h. The in-package algebraic reduction (`neurogenesis/checks.py::reduced_equilibrium()`) agreed with the ODE equilibrium to ≤1.1e-10 µM in vesicular store at DAT fractions 1.5, 1.0 and 0.5, but **failed at DAT fraction 0.0** (brentq bracket error) — a disclosed solver-generality limitation, not a model error. Full logs: [release verification logs](release/verification-logs/).

Run from the repository root:
```sh
python -m unittest discover -s tests -v
python experiments/phase03/independent_equilibrium.py
```
The [actual algebraic check log](../results/phase-0.3/independent_equilibrium.log) is preserved.

> **Auxiliary solver limitation (do not omit when citing the algebraic check):** the in-package `neurogenesis/checks.py::reduced_equilibrium()` is an auxiliary, nominal-point cross-check only. It **fails at DAT fraction 0.0** (`ValueError: f(a) and f(b) must have different signs`, redox `brentq` bracket), hard-codes the pterin total (360 µM), uses a nominal-model-only cytosolic-DA bracket, and has an unguarded singularity at `q = aadc_v`. The four-genotype algebraic coverage comes from the separately transcribed `experiments/phase03/independent_equilibrium.py`, not from `reduced_equilibrium()`.

**Finalization (2026-12-10):** the Phase 0.3 reconstruction script no longer overwrites the historical archived CSV by default — it writes `results/phase-0.3/reproduction-rerun.csv`, accepts `--output`, and requires `--force` to touch the historical file. Uncleared Fig 7A underlying panel material is excluded from release archives via `.gitattributes` `export-ignore` (no separate panel file exists in the repository; the panels are embedded only in the CC BY 2.0 `Best2009.pdf`, which remains — see the audit report finalization addendum).

## Unresolved discrepancies and corrections

- Figure 7B amplitude and peak timing remain unresolved. In Phase 0.1, the WT 300 ms simulation peak was 5.177505 µM versus approximately 2.736111 µM digitized; a 150 ms pulse reduced this mismatch, but the exact stimulation protocol and sensor/geometry mapping remain unverified. Figure 7C and the distinct archived SBML kinetics also require qualification. These results do not license condition-specific fitting.
- Phase 0.3 sections 3–4 and NG-011 were withdrawn in Phase 0.4: whole-tissue dopamine was inappropriately compared with per-terminal modeled stores. The corrected direction is not contradicted; a magnitude gap and independent biological validation remain unresolved. See [Phase 0.4](PHASE_0_4.md).
- No clinical claims, ADHD mechanism or DDRI hypothesis is established by this release.

## Reproducibility and attribution

Reference: Best, J. A., Nijhout, H. F., & Reed, M. C. (2009). Homeostatic mechanisms in dopamine synthesis and release: A mathematical model. *Theoretical Biology and Medical Modelling, 6*, 21. https://doi.org/10.1186/1742-4682-6-21

Sources: [Phase 0.1](PHASE_0_1.md), [Phase 0.3](PHASE_0_3.md), [Phase 0.4](PHASE_0_4.md), [original reconstruction command](../experiments/phase03/README.md), [checkpoint](../CHECKPOINT.md), [rights register](REDISTRIBUTION.md). Cite the original authors and Neurogenesis separately.

Noah Logan conceived Neurogenesis, originated the project's research questions and hypotheses, set its scientific objectives, directed the research, and made decisions about the investigation and its release. The work was human-directed and substantially AI-assisted. ChatGPT and Claude assisted with software implementation (including most coding), detailed experimental design, numerical methods and analysis, literature work, debugging, and documentation. Muse (Merlin) performed a separate AI-assisted software audit and reproduction check. AI tools are not credited as human authors or as the project's research director. Logan is responsible for the scientific claims and their limitations. This attribution does not imply that Logan personally wrote most of the code. The original model remains attributable to Best, Nijhout and Reed (2009). See the historical [audit report](release/AUDIT_REPORT.md) for the detailed tool-role disclosure.

## Before tagging or archiving

1. **Completed:** Owner approved BSD-3-Clause for original software within his licensing rights; copyright notice 2026, Noah Logan. Root LICENSE and redistribution scope are recorded.
2. **Completed (auditor, 2026-12-10):** file-level redistribution audit of the exact release-branch contents is appended to the [audit report](release/AUDIT_REPORT.md); uncleared third-party material (Fig 7A underlying panels) is identified and must be excluded rather than covered by the project license.
3. **ORCID recorded:** 0009-0000-4737-2555 in CITATION.cff. **Version metadata added:** version 0.3.0, date-released 2026-12-10. No version number was documented anywhere in the repository before the audit, so 0.3.0 was initially the auditor's assumption; **the owner (Noah Logan) approved version 0.3.0 on 2026-12-10**, so it is now the owner-approved release version. The Zenodo DOI is still to be added to CITATION.cff after it is minted at deposit.
4. **Completed (auditor, 2026-12-10):** fresh checkout in the pinned environment, full suite (38/38 in the initial audit; 42/42 in the final clean-clone check) and reproduction run, logs and hashes preserved under `docs/release/` without overwriting historical results; the Phase 0.3 script's retracted NG-011 verdict was corrected so archived corrections are no longer contradicted by executable code.
5. Owner communicated approval of the release candidate on 2026-12-10 and clarified his role as originator and research lead; the attribution above reflects that clarification. Zenodo integration was enabled by the owner. No release or DOI has been created by this preparation. The final version DOI is to be recorded after deposit.
