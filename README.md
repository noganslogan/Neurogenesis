# Neurogenesis

**Experimental branch • December 19, 2026.** Separate central norepinephrine and coupled dopamine scenarios are available in neurogenesis_ca. Numerical verification passed. Biological scale checks failed. The reference packages remain unchanged.

**Phase 0.11 • December 21, 2026.** Anchoring the coupled model's host fractions to sourced tissue content lifts striatal resting dopamine to the dopamine reference's own error, but does not repair prefrontal dopamine, where the model sits 22 to 49 times below the observed value for three of four tissue sources. The coupled model does not yet meet the owner's yardstick (no worse than the dopamine reference) in the prefrontal cortex. [Report](docs/PHASE_0_11.md) · [Protocol](experiments/phase011/PROTOCOL.md) · [Reproduce](experiments/phase011/README.md)

[PI briefing](docs/PHASE_0_9_EXECUTIVE_SUMMARY.md) · [Technical report](docs/PHASE_0_9.md) · [Equations](docs/PHASE_0_9_SPEC.md) · [Run the experiments](experiments/phase09/README.md) · [Raw archive](results/phase-0.9/)


Neurogenesis reproduces the nine-state dopaminergic nerve terminal model of Best, Nijhout & Reed (2009). It models one effective terminal and a well-mixed local extracellular compartment using published kinetics and documented reconstruction assumptions. The reference results are preserved on GitHub at `05b742bf1a5469d0fc60adbc29703a3d2f436369`.

| Read | Purpose |
|---|---|
| [CHECKPOINT.md](CHECKPOINT.md) | Version, experiments run and unresolved work |
| [Mathematical reference](docs/MODEL.md) | Equations, units, initial conditions and balances |
| [Phase 0.1 report](docs/PHASE_0_1.md) | Discrepancies, sensitivity and independent evidence |
| [Phase 0.2A report](docs/PHASE_0_2A.md) | Figure 7, controlled recovery, external comparison and NG-H1 falsification |
| [Phase 0.2B report](docs/PHASE_0_2B.md) | Matched resting states, release flux, clearance and measurement timing |
| [Phase 0.2C-2 report](docs/PHASE_0_2C_2.md) | Acute reuptake reduction, the recycling budget and the turnover-contrast reversal |
| [Phase 0.4 report](docs/PHASE_0_4.md) | Attribution of the store's capacity response, and why tissue ratios cannot test a single-terminal model |
| [Phase 0.5 report](docs/PHASE_0_5.md) | A chronic TH-capacity cap tested against the draft iron hypothesis, onset against sustained output, and amplitude-dependent readouts |
| [Phase 0.5 Stage A3 audit](docs/PHASE_0_5_A3_AUDIT.md) | Read-only audit of the DAT-only fade in archived data, its sign conflict with knockout reports, and the frozen stress-test protocol |
| [Phase 0.5 Stage A3 report](docs/PHASE_0_5_A3.md) | The frozen stress tests run and scored once: NG-H4 rejected through its DAT-gain claim, the early swing shown to be a store-size effect shared by DAT and TH, and the late fade robust across 22 parameter variants |
| [Phase 0.6 evidence record](docs/PHASE_0_6_EVIDENCE.md) | The independent iron-deficiency benchmark (Wang, Gu and Ewing 2022) transcribed with provenance, its applicability to the model and what was not read |
| [Phase 0.6 structural audit](docs/PHASE_0_6_AUDIT.md) | What the reference equations can and cannot represent in a repeated-stimulation benchmark, written before any benchmark schedule was integrated |
| [Phase 0.6 report](docs/PHASE_0_6.md) | The frozen benchmark run and scored once: the unchanged model cannot show control facilitation, a fitted exocytotic extension can, DAT-capacity insufficiency is neither sufficient nor necessary, and the DDRI hypothesis stays unvalidated and not falsified |
| [Phase 0.7 evidence record](docs/PHASE_0_7_EVIDENCE.md) | Measurements in DAT heterozygous mice and iron-deficient rat striatum transcribed with provenance, the lesion sizes taken from them, their applicability to the model and what was not read |
| [Phase 0.7 structural audit](docs/PHASE_0_7_AUDIT.md) | Why no store-proportional arm of the reference can meet both the basal extracellular rise and the evoked-release deficit of the heterozygote, with the algebra, written before any run |
| [Phase 0.7 report](docs/PHASE_0_7.md) | The frozen benchmark run and scored once: the reference ties tonic and evoked release to one store, a transporter-only lesion of the measured size meets three of four held-out rat features, the sustained-release deficit it predicts is small, and the DDRI hypothesis stays unvalidated and not falsified |
| [Phase 0.8 report](docs/PHASE_0_8.md) | The norepinephrine reference audit and the stage A reconstruction of the only fully mechanistic model found (human cardiac, Goldstein 2019): control values reproduced within the rounding of the printed constants, frozen decision Not reproduced because of one inconsistent printed constant; no central terminal model found; frozen criteria, evidence inventories and human dataset map |
| [Phase 0.8 executive summary](docs/PHASE_0_8_EXECUTIVE_SUMMARY.md) | The same in plain English, with the decisions needed from the owner |
| [Norepinephrine reference audit](docs/NOREPINEPHRINE_REFERENCE_AUDIT.md) | Candidate models, mechanism coverage, selection rubric and the specification-sufficiency test |
| [Norepinephrine parameter provenance](docs/NOREPINEPHRINE_PARAMETER_PROVENANCE.md) | Class, source and applicability of every quantity that could be read, and what is unknown |
| [Human ADHD data access](docs/HUMAN_ADHD_DATA_ACCESS.md) | Nine human datasets: measurements, samples, access, licences, confounders and whether any can constrain a model |
| [Scientific charter](SCIENTIFIC_CHARTER.md) | Evidence and acceptance standards |
| [Redistribution](docs/REDISTRIBUTION.md) | Rights, attribution and license scope |
| [Roadmap](ROADMAP.md) | Scientific milestone sequence |

## Reproduce the results

From the repository root, using Python 3.12:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-phase01-lock.txt
python -m unittest discover -s tests -v
python -m neurogenesis.reproduce --out /tmp/neurogenesis-reference-repro
python -m neurogenesis.phase01 discrepancy /tmp/neurogenesis-discrepancy
python -m neurogenesis.phase01 sensitivity /tmp/neurogenesis-sensitivity
python -m neurogenesis.phase01 validation /tmp/neurogenesis-validation
```

Choose fresh destinations for reruns. Historical results are directly under [results/](results/). Phase 0.1 experiments, execution manifests and actual test logs are under [results/phase-0.1/](results/phase-0.1/). Optional SBML execution instructions are in the [environment manifest](manifests/environment.md).

Best JA, Nijhout HF, Reed MC. *Homeostatic mechanisms in dopamine synthesis and release: a mathematical model*. Theoretical Biology and Medical Modelling 6, 21 (2009). [DOI 10.1186/1742-4682-6-21](https://doi.org/10.1186/1742-4682-6-21)

[Phase 0.2C-1 scientific report](docs/PHASE_0_2C_1.md) · [Pulse records and verification outputs](results/phase-0.2C-1) · [Reproduction commands](experiments/phase02c1/README.md)

[Phase 0.2C-2 scientific report](docs/PHASE_0_2C_2.md) · [Reuptake-reduction outputs](results/phase-0.2C-2) · [Reproduction commands](experiments/phase02c2/README.md)

[Phase 0.7 scientific report](docs/PHASE_0_7.md) · [Phase 0.7 outputs](results/phase-0.7) · [Reproduction commands](experiments/phase07/README.md)

[Phase 0.8 report](docs/PHASE_0_8.md) · [Phase 0.8 records](evidence/phase08) · [Norepinephrine reconstruction outputs](results/phase-0.8/reconstruction) · [Reproduction commands](experiments/phase08/README.md)

## Archived scientific software release

[Neurogenesis v0.3.0 — Zenodo DOI 10.5281/zenodo.25034987](https://doi.org/10.5281/zenodo.25034987) · [GitHub release](https://github.com/noganslogan/Neurogenesis/releases/tag/v0.3.0)

Published December 10, 2026; Noah Logan (ORCID: [0009-0000-4737-2555](https://orcid.org/0009-0000-4737-2555)). This DOI identifies the archived v0.3.0 numerical verification release, not the evolving main branch or later experimental research. Cite the original Best et al. model separately.

## License

Original Neurogenesis software is available under the [BSD 3-Clause License](LICENSE), to the extent the project owner holds licensing rights. Third-party materials remain subject to their respective terms; see [redistribution and attribution](docs/REDISTRIBUTION.md). Cite the software using [CITATION.cff](CITATION.cff) and separately credit the original model and external research.
