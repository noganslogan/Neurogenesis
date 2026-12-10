# Phase 0.5 Stage A3, the DAT route

**Status: protocol frozen at 1c0ceea; the grid was run once and scored once (22 claims, 16 met; outcome rejected, registry status "Falsified hypothesis (tested variant: chronic DAT-capacity lesion)"). A labelled post hoc inspection followed and changed no verdict. Report: [docs/PHASE_0_5_A3.md](../../docs/PHASE_0_5_A3.md).** The frozen predictions, systems, observables and decision rules are in [PROTOCOL.md](PROTOCOL.md). The read-only audit that preceded it is in [docs/PHASE_0_5_A3_AUDIT.md](../../docs/PHASE_0_5_A3_AUDIT.md). The hypothesis is registered as NG-H4 in `evidence/discoveries.json`.

## What exists

| File | Role |
|---|---|
| `PROTOCOL.md` | The freeze. Later changes are dated errata at its end. |
| `audit_archive.py` | Read-only audit of the Stage A archive and the `phase-0.5b-1` tables. No model is integrated. |
| `../../tests/test_phase05a3_audit.py` | 12 tests that pin every number the audit note quotes. Verification only. |
| `engine.py` | Systems, the 22 variants, feedback arms, compensation, blocks, the train loop with a state snapshot, recovery probes and the root finds. Parameter replacement only; the Stage A integrator and balance check are imported unchanged. |
| `gates.py` | Verification gates 1 to 7 of the protocol and gate 1d (system construction, added by erratum). |
| `run.py` | Runs gate 8, the pre-flight gates, the roots, the 118 train jobs, the Radau replays and the post-grid gates into a fresh directory, with a manifest of hashes, versions and settings. |
| `score.py` | Scores the 22 frozen claims and the decision table exactly as written; refuses to score when a gate failed and refuses to overwrite an earlier scoring. |
| `../../tests/test_phase05a3.py` | 67 tests: algebra, a literal job table, engine checks on seen cells only, root and gate regressions, and the scorer on analytic synthetic arrays (gate 8). Verification only. |
| `POSTHOC.md` | The post hoc register, committed before any new integration: hypotheses H-A to H-C, predictions PA1 to PD1, replays RA to RC, and a dated addendum for a diagnostic written after PB2 was seen. Nothing in it changes a verdict. |
| `posthoc_tables.py` | Read-only tables from the stored arrays (T1 to T9) and the table-only predictions PA2, PA3, PB1, PC1. |
| `posthoc_runs.py` | The new integrations: PA1, PD1, PB2 and the numerical replays RA, RB, RC. |
| `posthoc_pb2_check.py` | Diagnostic of the capacity-block jump with LSODA and Radau and a per-pulse trace. No pass or fail rule. |
| `posthoc_plot.py` | The post hoc figure `results/phase-0.5A3/posthoc/retention_vs_pulse.png` (retention against pulse number, gain and loss systems). Reads the stored arrays and re-integrates one 400-pulse TH gain train, checked against the PA1 record. |
| `../../tests/test_phase05a3_posthoc.py` | 13 tests of the post hoc helpers, including the figure's helpers. Verification only. |
| `../../results/phase-0.5A3/` | Audit logs, the literature search log, full-suite logs (66 of 66 at the freeze and the registry commit; 126 of 126 before the aborted launch and 133 of 133 before the grid that was scored; 144 of 144 at f207b92 and 146 of 146 at the report commit), `run/` (the scored run and its arrays), `run_attempt1_aborted/` (the stopped first launch, kept), `posthoc/` (post hoc logs and prediction tables). |

```sh
python -I experiments/phase05a3/audit_archive.py > results/phase-0.5A3/audit_archive.log
python -m unittest discover -s tests -v
```

The audit needs the atlas branch fetched as `origin/phase-0.5b-1`; without it the three atlas-dependent tests skip.

## Commands

```sh
python -m unittest discover -s tests -v                                   # whole suite
python -m experiments.phase05a3.run --out results/phase-0.5A3/run --workers 4   # the frozen grid, run once
python -m experiments.phase05a3.score results/phase-0.5A3/run             # scored once
```

`--smoke` exercises the runner on three seen systems for 40 pulses into a scratch directory and is never scored. The run directory `results/phase-0.5A3/run` now exists, so the run command refuses to write into it; use a fresh path for any rerun, and `score` refuses to overwrite an earlier scoring. Post hoc, from the repository root:

```sh
python -m experiments.phase05a3.posthoc_tables   > results/phase-0.5A3/posthoc/tables.log   # read-only on the stored arrays
python -m experiments.phase05a3.posthoc_runs                                                  # new integrations, about 135 s
python -m experiments.phase05a3.posthoc_pb2_check                                             # diagnostic, a few tens of seconds
python -m experiments.phase05a3.posthoc_plot                                                  # the figure, about 20 s
```

## What a result here will mean

A property of the Best (2009) equations under hypothetical schedules, with DAT and TH capacity as dimensionless parameters and no iron in the model. It is not biological validation and says nothing about any person. Clinical comparison is outside project scope (AGENTS.md).
