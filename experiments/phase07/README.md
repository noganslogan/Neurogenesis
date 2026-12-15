# Reproduce Phase 0.7

Frozen protocol: [PROTOCOL.md](PROTOCOL.md) (freeze commit c0f4a9c; Erratum 1 appended after the run). Evidence record: [../../docs/PHASE_0_7_EVIDENCE.md](../../docs/PHASE_0_7_EVIDENCE.md). Structural audit: [../../docs/PHASE_0_7_AUDIT.md](../../docs/PHASE_0_7_AUDIT.md). Report: [../../docs/PHASE_0_7.md](../../docs/PHASE_0_7.md).

```sh
python -m unittest discover -s tests -v                                    # whole suite, Phase 0.7 tests included
python -I tools/verify_phase07_sources.py --jones PAGE                      # evidence checks; PAGE is a copy you fetched of https://pmc.ncbi.nlm.nih.gov/articles/PMC19957/
python -m experiments.phase07.run   --out results/phase-0.7/run            # gates and grid (about 18 s)
python -m experiments.phase07.score --run results/phase-0.7/run            # frozen claims, arms, decision rows
python -m experiments.phase07.posthoc --run results/phase-0.7/run --out results/phase-0.7/posthoc
python -m experiments.phase07.figures --run results/phase-0.7/run --posthoc results/phase-0.7/posthoc --out results/phase-0.7/figures
python -m experiments.phase07.report_tables --run results/phase-0.7/run --posthoc results/phase-0.7/posthoc --out results/phase-0.7/report_tables.md
sha256sum -c manifests/phase07-sha256.txt                                   # code, data, results, figures, documents
```

To rerun the frozen grid, give `run` a fresh `--out` (it refuses a directory that already holds a run) and `score` the same path, then compare file hashes with the committed run; [rerun_comparison.log](../../results/phase-0.7/rerun_comparison.log) records such a comparison. The computation is deterministic and uses no random numbers. `run --smoke` runs three arms to check that files are written; it is for a scratch directory and is not part of any record.

Pinned environment: Python 3.13 line, numpy 2.3.5, scipy 1.17.0, matplotlib 3.10.8 (the evidence check uses only the standard library). `run_manifest.json` records the command, git HEAD, package versions, solver settings, the SHA-256 of every source file and every input file, and the protocol hash at freeze and now (the two differ after Erratum 1, which was appended after the run; the hash at freeze equals the one recorded at run time). `score` refuses a run directory whose `gates.json` holds a failed gate.

The page of Jones et al. (1998) is third-party content and is not redistributed here; `results/phase-0.7/verify_phase07_stdout.log` records the hash of the copy that was checked and the 26 printed phrases found in it.

## Files

| File | Role |
|---|---|
| `constants.py` | Every frozen constant (the 15 arms, the 12 claims with bands and priors, variants, tolerances), checked against the printed protocol by `tests/test_phase07_protocol.py`. |
| `engine.py` | Resting states, the store-compensation solve for the TH capacity multiplier, one pulse with a calibrated drive, the K+ window and the reuptake block, on the unchanged reference equations (the right-hand side comes from the Phase 0.6 engine; nothing is added to `neurogenesis/model.py`). |
| `run.py` | Gates 1 to 9, then the grid (15 arms, 3 bath variants, 9 pulse variants, 3 K+ windows, 4 block fractions); writes the raw files. Gate 8 runs the scorer's synthetic-array tests. |
| `score.py` | Applies the frozen claim table, the decision rows Q1 to Q6, the surprise rule and the applicability-dependence check to the raw files. Pure functions; never integrates the model. |
| `posthoc.py` | Labelled post hoc analyses written after the verdicts were read: 1 Hz trains and four K+ windows, the log-slope of extracellular dopamine against the clearance deficit, the Michaelis-constant sensitivity, and three items added after the surprise cell and the overshooting autoreceptor arms (block fractions, autoreceptor bounds, an exploratory two-parameter window). |
| `figures.py` | Three figures with their CSV table views, drawn from the scorer and post hoc outputs. |
| `report_tables.py` | The tables of `docs/PHASE_0_7.md` (T01 to T14), built from the committed outputs. |
| `../../evidence/phase07/` | `sources.tsv` (S01 to S10, how each was read), `measurements.tsv` (54 transcribed rows with locator, error, evidence class and check phrase), `derived.tsv` (ratios, standard errors and bands, recomputed by script). |
| `../../tools/verify_phase07_sources.py` | Recomputes the derived values and checks 26 printed phrases against a fetched copy of the Jones et al. page. |
| `../../tests/test_phase07_*.py` | Evidence consistency, protocol against constants, engine identities, scorer on synthetic arrays, report tables, figures. Verification only: no benchmark value computed from the model is asserted anywhere. |

## Outputs in `results/phase-0.7/run/`

Raw (committed before scoring): `systems.csv` one row per arm and bath variant (lesion, solved multipliers, resting state) · `observables.csv` long format, one row per arm, variant and observable (4950 rows) · `failures.csv` numerical failures, `none` if empty · `gates.json`, `gate8_scorer_tests.log` · `drives.json` the calibrated drive of each pulse variant · `run_manifest.json` · `../run_stdout.log` actual stdout.

Scored (committed before inspection): `claims.csv` every claim of every arm in every variant · `arms.csv` · `surprises.csv` the frozen surprise rule · `verdict.json` Q1 to Q6 and the NG-H5 row · `score_manifest.json` · `../score_stdout.log`.

Elsewhere in `results/phase-0.7/`: `posthoc/` (eight CSV files and `posthoc_manifest.json`; written after the verdicts were read; files marked `added` or `exploratory` were added after the surprise cell and the autoreceptor overshoot) · `figures/` (three figures, each with a CSV table view, and `figures_manifest.json`) · `report_tables.md` · `verify_phase07_stdout.log` · logs with the actual stdout and stderr: `posthoc_stdout.log`, `figures_stdout.log`, `report_tables_stdout.log`, `suite_pre_run.log` (340 tests before the grid ran), `suite_attempt1_one_test_failed.log` (the first full run after the report was assembled, one failing assertion in a test of the report tables, kept) · `suite_final.log` (all tests after the last edit) · `rerun_comparison.log` with `rerun_run_stdout.log`, `rerun_score_stdout.log` and `rerun_posthoc_stdout.log` (a second execution of the run, the scorer and the post hoc job: 17 data files byte-identical, only logs and manifests differ). The manifest `manifests/phase07-sha256.txt` lists the SHA-256 of the code, tests, protocol, evidence, results, figures and documents of the phase. Manifests of earlier phases list the shared documents (CHECKPOINT.md, DISCOVERIES.md, README.md, ROADMAP.md, `evidence/discoveries.json`) as they were when that phase ended, so those lines no longer verify after later edits; the phase-specific files still do.

## What a result here means

Agreement with a measurement is at most *benchmark agreement* (the lesion size was taken from the same or a sister study) or *mechanistic compatibility* (where a parameter such as the autoreceptor half-point was hypothesized) in a model that has no iron, no mouse and no rat: dimensionless lesions of printed parameters, one effective terminal, deterministic schedules, a drive calibrated on the control only. Most rat values were read at abstract level, and the heterozygote's evoked-release deficit is a verbal statement about a figure that was not read. Nothing here is independent biological validation, it supports no statement about a person, and no clinical analysis is made.
