# Neurogenesis: computational reconstruction of Best, Nijhout and Reed (2009)

**Release candidate summary for owner review; not a manuscript submission or a peer-reviewed result.**
Project creator: Noah Logan. Scientific baseline: `714fec41d8c0d9eb00d9f6f91340873038437112` (Phase 0.4, including the correction to Phase 0.3). This branch deliberately excludes later exploratory research.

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

Run from the repository root:
```sh
python -m unittest discover -s tests -v
python experiments/phase03/independent_equilibrium.py
```
The [actual algebraic check log](../results/phase-0.3/independent_equilibrium.log) is preserved. The historical Phase 0.4 report documents 38 passing tests. A fresh full-suite run in a clean checkout of this release candidate has **not** yet been completed by this review; the direct GitHub checkout was unavailable in the execution environment.

## Unresolved discrepancies and corrections

- Figure 7B amplitude and peak timing remain unresolved. In Phase 0.1, the WT 300 ms simulation peak was 5.177505 µM versus approximately 2.736111 µM digitized; a 150 ms pulse reduced this mismatch, but the exact stimulation protocol and sensor/geometry mapping remain unverified. Figure 7C and the distinct archived SBML kinetics also require qualification. These results do not license condition-specific fitting.
- Phase 0.3 sections 3–4 and NG-011 were withdrawn in Phase 0.4: whole-tissue dopamine was inappropriately compared with per-terminal modeled stores. The corrected direction is not contradicted; a magnitude gap and independent biological validation remain unresolved. See [Phase 0.4](PHASE_0_4.md).
- No clinical claims, ADHD mechanism or DDRI hypothesis is established by this release.

## Reproducibility and attribution

Reference: Best, J. A., Nijhout, H. F., & Reed, M. C. (2009). Homeostatic mechanisms in dopamine synthesis and release: A mathematical model. *Theoretical Biology and Medical Modelling, 6*, 21. https://doi.org/10.1186/1742-4682-6-21

Sources: [Phase 0.1](PHASE_0_1.md), [Phase 0.3](PHASE_0_3.md), [Phase 0.4](PHASE_0_4.md), [original reconstruction command](../experiments/phase03/README.md), [checkpoint](../CHECKPOINT.md), [rights register](REDISTRIBUTION.md). Cite the original authors and Neurogenesis separately.

AI assistance (ChatGPT and Claude) was substantial in implementation, experimental design, analysis, literature work and drafting. The project owner must review and take responsibility for final scientific claims and disclose the tools' roles according to venue policies. This is a draft, not an assertion of completed human review.

## Before tagging or archiving

1. **Completed:** Owner approved BSD-3-Clause for original software within his licensing rights; copyright notice 2026, Noah Logan. Root LICENSE and redistribution scope are recorded.
2. Audit exact release contents and attribution against REDISTRIBUTION.md; exclude uncleared third-party material rather than applying the project license to it.
3. **ORCID recorded:** 0009-0000-4737-2555 in CITATION.cff; add version metadata when the version is agreed.
4. Fresh checkout in pinned environment, full suite and reproduction run, preserve logs and hashes without overwriting historical results; ensure archived corrections are prominent.
5. Owner reviews summary and approves release. Configure Zenodo before publishing a new GitHub release; record the resulting version DOI. No release or DOI has been created by this preparation.
