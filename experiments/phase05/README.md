# Reproduce Phase 0.5 Stage A

Frozen protocol: [PROTOCOL.md](PROTOCOL.md) (commit d594e8c, with one dated erratum). Source hypothesis, unedited: [HYPOTHESIS.md](HYPOTHESIS.md).

```sh
python -m unittest discover -s tests -v                       # 54 tests, 16 of them new
python -m experiments.phase05.run --out results/phase-0.5     # 77 jobs, about 15 to 25 minutes on 4 cores
python -m experiments.phase05.score --run results/phase-0.5   # six frozen predictions
```

Pinned environment: Python 3.12 line, numpy 2.3.5, scipy 1.17.0, matplotlib 3.10.8, openpyxl 3.1.5 (see `requirements-phase01-lock.txt`). The run is deterministic and uses no random numbers. `run` refuses to write into a directory that already holds a run, so choose a fresh path for a rerun. `run_manifest.json` records the command, git HEAD, package versions, solver settings and the SHA-256 of every source file.

## Files

| File | Role |
|---|---|
| `engine.py` | Capacity scalings φ and d, extension E1, S0 single pulse, S1 sustained elevation, S2 pulse train. Imports the reference `fluxes` and `derivative` unchanged. |
| `run.py` | Runs 11 systems × 7 arms and writes the records below. |
| `score.py` | Scores P1 to P6 with thresholds copied from the protocol. |
| `../../tests/test_phase05.py` | Numerical gates and scorer-logic checks. Verification only. |

## Outputs in `results/phase-0.5/`

`systems.csv` resting state of each system · `s0.csv` single-pulse peak and clearance · `s1_trajectories.csv` sustained-elevation samples at 5 s and every 60 s · `s2_samples.csv` per-pulse records at 20 sampled pulses · `s2_pulses.npz` every pulse of every train · `failures.csv` numerical failures, `none` if empty · `metrics.csv` graded onset ratio O and retention R_T for every cell · `verdicts.csv` the six frozen verdicts · `run_manifest.json` · `run.log` actual stdout · `verification_tests.log` the pre-run suite log.

## What a result here means

A property of these equations under hypothetical schedules, with TH capacity as a dimensionless parameter and no iron in the model. It is not biological validation and says nothing about any person. E1 parameters are unknown and the grids are bounds.
