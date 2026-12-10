# Phase 0.5 Stage A3, the DAT route

**Status: protocol frozen at 1c0ceea; engine, gates, runner, scorer and tests written and tested on synthetic arrays; the grid has not been run.** The frozen predictions, systems, observables and decision rules are in [PROTOCOL.md](PROTOCOL.md). The read-only audit that preceded it is in [docs/PHASE_0_5_A3_AUDIT.md](../../docs/PHASE_0_5_A3_AUDIT.md). The hypothesis is registered as NG-H4 in `evidence/discoveries.json`.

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
| `../../results/phase-0.5A3/` | Audit log, audit test log, literature search log, and two full-suite logs (before the freeze and at the registry commit, 66 of 66 passing in each). |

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

`--smoke` exercises the runner on three seen systems for 40 pulses into a scratch directory and is never scored. The first command above ran before the grid; the second and third have not been run as of this status line.

## What a result here will mean

A property of the Best (2009) equations under hypothetical schedules, with DAT and TH capacity as dimensionless parameters and no iron in the model. It will not be biological validation and will say nothing about any person. Clinical comparison is outside project scope (AGENTS.md).
