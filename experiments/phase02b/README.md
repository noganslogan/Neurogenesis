# Execute Phase 0.2B

From the repository root use a Python 3.12 environment with requirements-phase01-lock.txt. For the separately verified upstream model install autograd==1.9.1 and alive-progress==3.3.0. Core runs use NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8.

```sh
export NG02B_OUT="$(mktemp -d)"
python -m unittest discover -s tests -v
python -m experiments.phase02b.run
python -m experiments.phase02b.audit
python -m experiments.phase02b.shape
python -m experiments.phase02b.analysis
python -m experiments.phase02b.checks
git clone https://github.com/DSulzerLab/DARELA /tmp/darela-02b
git -C /tmp/darela-02b checkout 125c27bc59b0c493c902c8724f58fa3d9d8b354d
python -m experiments.phase02b.sur /tmp/darela-02b
```

Core segment solver LSODA, relative tolerance 1e-8, absolute tolerance 1e-12. Reference equilibrium uses the archived BDF method and fixed pterin total. Radau independently checks the WT pulse. Integrals use auxiliary solver states. Unit volumes unless explicitly varied; report amounts per unit reference cytosolic volume, never moles without an absolute volume. The CSV trace includes both one-sided values at discontinuities; use case and segment keys. Time in seconds, concentrations µM, fluxes µM/s, cumulative release/sinks µM on their own basis, excess AUC µM·s. NaN indicates a missing crossing or undefined ratio. Early trace values are numerical interpolants. The synthetic noise seed is 20261206. The source-example grid and optional packages are distinct from the Best solver.

[Scientific report](../../docs/PHASE_0_2B.md) · [Mechanism evidence](../../docs/PHASE_0_2B_EVIDENCE.md) · [Frozen protocol](PROTOCOL.md) · [External timing protocol](EXTERNAL.md)
