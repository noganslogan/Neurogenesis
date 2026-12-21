# Reproduce Phase 0.6

Frozen protocol: [PROTOCOL.md](PROTOCOL.md) (freeze commit 03d8008, with dated errata). Evidence record: [../../docs/PHASE_0_6_EVIDENCE.md](../../docs/PHASE_0_6_EVIDENCE.md). Structural audit: [../../docs/PHASE_0_6_AUDIT.md](../../docs/PHASE_0_6_AUDIT.md). Report: [../../docs/PHASE_0_6.md](../../docs/PHASE_0_6.md).

```sh
python -m unittest discover -s tests -v                                   # whole suite, Phase 0.6 tests included
python -m experiments.phase06.audit                                        # Experiment A (no benchmark schedule)
python -m experiments.phase06.run   --out results/phase-0.6/run --workers 4    # gates, grid, scenarios, replays
python -m experiments.phase06.score --run results/phase-0.6/run                # frozen claims, arms, decisions
python -m experiments.phase06.posthoc --run results/phase-0.6/run --out results/phase-0.6/posthoc --workers 4
python -m experiments.phase06.figures --run results/phase-0.6/run --posthoc results/phase-0.6/posthoc --out results/phase-0.6/figures
python -m experiments.phase06.report_tables --run results/phase-0.6/run --posthoc results/phase-0.6/posthoc --out results/phase-0.6/report_tables.md
sha256sum -c manifests/phase06-sha256.txt                                  # code, data, results, figures, documents
```

To rerun the frozen grid, give `run` a fresh `--out` (it refuses a directory that already holds a run) and `score` the same path with an `--out` of its own, then compare file hashes with the committed run; `results/phase-0.6/rerun_comparison.log` records such a comparison (seven raw data files and eight of ten scored files byte-identical; the other files differ in recorded hashes, paths and timings, and `verdict.json` in the key order of one dictionary).

Pinned environment: Python 3.13 line, numpy 2.3.5, scipy 1.17.0, matplotlib 3.10.8. The run is deterministic and uses no random numbers. `run` refuses to write into a directory that already holds a run, so choose a fresh path for a rerun. `run_manifest.json` records the command, git HEAD, package versions, solver settings, the SHA-256 of every source file and every input file, and the protocol hash at freeze and now. `score` refuses a run directory whose `gates.json` holds a failed gate.

## Files

| File | Role |
|---|---|
| `protocol_constants.py` | Every frozen constant (schedule, grids, bands, priors, penalties, tolerances), checked against the printed protocol by `tests/test_phase06_protocol.py`. |
| `reference_data.py` | Loader of the benchmark's measurements and derived quantities with their provenance (`evidence/phase06/`). |
| `arms.py` | Lesions as multipliers of printed `Params` values; no reference equation is added or changed. |
| `audit.py` | Experiment A: structural and measurement-compatibility audit, run before any benchmark schedule. |
| `engine.py` | The four-stimulation schedule on the unchanged reference, the exocytotic extension C4 as a wrapper, its two-state subsystem (closed form and ODE), the pore and onset root finds, rest segments. |
| `catalog.py` | The 67 arms (plus the recorded unreachable DAT arm and the unchanged control), the rule-R1 store-setter solves, the conditions C, I, R. |
| `cells.py` | One cell (arm, bath variant, schedule reading) at every drive multiplier; scenarios D (persistence, state lag, parameter lag) and rescue E. |
| `gates.py` | Verification gates 1 to 7. Gate 8 is the scorer's synthetic-array tests. |
| `run.py` | Runs the gates, the grid, the scenarios and the replays and writes the raw files. |
| `score.py` | Applies the frozen claim table, drive rule R2, restoration rule R3, penalties and decision rows to the raw files. Pure functions; never integrates the model. |
| `posthoc.py` | Labelled post hoc analyses (fine drive grid, store against transmission with concealment pairs, state and parameter lags, interval dependence, 22 reference-parameter variants). Read the scorer outputs and the frozen cells; change no verdict. |
| `figures.py` | Six figures with their CSV table views, drawn from the scorer and post hoc outputs. |
| `report_tables.py` | The tables of `docs/PHASE_0_6.md` (T01 to T18), built from the committed outputs, including the first-window algebra against the model (T01b) and the per-stimulation traces (T01c). |
| `provenance.py` | Hash and command manifests of the post hoc and figure jobs (git HEAD, package versions, SHA-256 of inputs and sources, uncommitted paths). |
| `../../tests/test_phase06_*.py` | Reference data, audit, protocol, engine identities, scorer on synthetic arrays, post hoc, provenance, figures, and the closed form of the first-window algebra with the committed report tables. Verification only: no benchmark value computed from the model is asserted anywhere. |

## Outputs in `results/phase-0.6/run/`

Raw (committed before scoring): `systems.csv` one row per arm and bath variant (lesion, solved multipliers, parameter counts, unreachable reasons) · `schedules.csv` per-stimulation arrays of every run · `calibrations.csv` extension pore rates and onset fractions with their achieved targets · `failures.csv` numerical failures, `none` if empty · `scenario_schedules.csv` scenario and rescue runs · `reference_drive.csv` the multiplier at which the control releases 56% of its pool (reference only) · `drive_selection.json` the drive multiplier chosen by rule R2 for each arm · `gates.json`, `gate8_scorer_tests.log` · `run_manifest.json` · `../run_stdout.log` actual stdout.

Scored: `claims.csv` every claim of every arm in every cell, both readings of the plus/minus · `arms.csv` T, P, H and the penalized totals · `severity_table.csv` the severity tables of the grid families · `observables.csv` derived observables per run · `scenarios.csv`, `rescue.csv` · `robustness.csv` · `surprises.csv` the frozen surprise rule · `verdict.json` Q1 to Q7 and the NG-H5 row for the primary cell, every applicability variant and the strict reading · `score_manifest.json`.

Elsewhere in `results/phase-0.6/`: `posthoc/` (seven CSV files and `posthoc_manifest.json`; written after the verdicts were read) · `figures/` (six figures, each with a CSV table view, and `figures_manifest.json`) · `report_tables.md` (the tables of the report) · `audit/` and `evidence/` (Experiment A and the evidence checks) · logs with the actual stdout and stderr: `run_stdout.log`, `score_stdout.log`, `score_tests_after_guard.log`, `suite_pre_run.log` (259 tests before the grid ran), `suite_final.log` (292 tests after all edits), `posthoc_*.log`, `figures_stdout.log`, `report_tables_stdout.log` · `rerun_comparison.log`, `rerun_run_stdout.log`, `rerun_score_stdout.log` (a second run of the frozen grid compared with the committed one). The manifest `manifests/phase06-sha256.txt` lists the SHA-256 of the code, tests, protocol, reference data, results, figures and documents of the phase.

## What a result here means

Agreement with the benchmark is at most *benchmark agreement* or *mechanistic compatibility* in a model that has no iron and no PC12 cell: dimensionless lesions of printed parameters, one effective terminal, deterministic schedules, a drive multiplier calibrated on the control only. It is not independent biological validation, it supports no statement about a person, and no clinical analysis is made.
