# Phase 0.5 Stage A3, the DAT route

**Status: protocol frozen at 1c0ceea, no model run yet.** The frozen predictions, systems, observables and decision rules are in [PROTOCOL.md](PROTOCOL.md). The read-only audit that preceded it is in [docs/PHASE_0_5_A3_AUDIT.md](../../docs/PHASE_0_5_A3_AUDIT.md). The hypothesis is registered as NG-H4 in `evidence/discoveries.json`.

## What exists

| File | Role |
|---|---|
| `PROTOCOL.md` | The freeze. Later changes are dated errata at its end. |
| `audit_archive.py` | Read-only audit of the Stage A archive and the `phase-0.5b-1` tables. No model is integrated. |
| `../../tests/test_phase05a3_audit.py` | 12 tests that pin every number the audit note quotes. Verification only. |
| `../../results/phase-0.5A3/` | Audit log, audit test log, literature search log, and two full-suite logs (before the freeze and at the registry commit, 66 of 66 passing in each). |

```sh
python -I experiments/phase05a3/audit_archive.py > results/phase-0.5A3/audit_archive.log
python -m unittest discover -s tests -v
```

The audit needs the atlas branch fetched as `origin/phase-0.5b-1`; without it the three atlas-dependent tests skip.

## Not yet written

The engine (`engine.py`), runner (`run.py`), scorer (`score.py`) and their tests are post-freeze work. They are not in the repository, no command for them exists, and nothing here reports them as executed. The protocol requires the scorer to be tested on synthetic arrays before any model output exists.

## What a result here will mean

A property of the Best (2009) equations under hypothetical schedules, with DAT and TH capacity as dimensionless parameters and no iron in the model. It will not be biological validation and will say nothing about any person. Clinical comparison is outside project scope (AGENTS.md).
