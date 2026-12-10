# Neurogenesis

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


## Archived scientific software release

[Neurogenesis v0.3.0 — Zenodo DOI 10.5281/zenodo.25034987](https://doi.org/10.5281/zenodo.25034987) · [GitHub release](https://github.com/noganslogan/Neurogenesis/releases/tag/v0.3.0)

Published December 10, 2026; Noah Logan (ORCID: [0009-0000-4737-2555](https://orcid.org/0009-0000-4737-2555)). This DOI identifies the archived v0.3.0 numerical verification release, not the evolving main branch or later experimental research. Cite the original Best et al. model separately.

## License

Original Neurogenesis software is available under the [BSD 3-Clause License](LICENSE), to the extent the project owner holds licensing rights. Third-party materials remain subject to their respective terms; see [redistribution and attribution](docs/REDISTRIBUTION.md). Cite the software using [CITATION.cff](CITATION.cff) and separately credit the original model and external research.
