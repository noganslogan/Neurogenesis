# Phase 0.11 reproduction guide

Tissue-content anchoring audit of the coupled catecholamine model. Protocol: [PROTOCOL.md](PROTOCOL.md), frozen at 3f9697b (frozen-part hash in [FROZEN_SHA256.txt](FROZEN_SHA256.txt), errata 1 to 5 appended). Report: [docs/PHASE_0_11.md](../../docs/PHASE_0_11.md). Status: [CHECKPOINT.md](../../CHECKPOINT.md).

Environment: Python 3.13.18 (the repository pins 3.12), numpy 2.3.5 and scipy 1.17.0 and matplotlib 3.10.8 from `requirements-phase01-lock.txt`.

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-phase01-lock.txt
python -m unittest discover -s tests -v                       # whole suite; log in results/phase-0.11/suite_final.log
python -m experiments.phase011.design_time                     # design-time diagnostics (no measurement used)
```

Reproduce the numerical record from the committed evidence (fresh output paths; both refuse an existing directory):

```sh
python -m experiments.phase011.run  OUT_RAW                    # E0, E1, E2 on evidence/phase011/measurements.tsv (about 6 min, 4 workers)
python -m experiments.phase011.score results/phase-0.11/raw OUT_SCORES   # frozen scorer; byte-identical to results/phase-0.11/scores
python -m experiments.phase011.posthoc results/phase-0.11/raw OUT.csv     # labelled post hoc multipliers
python -m experiments.phase011.figure results/phase-0.11 OUT.png
sha256sum -c manifests/phase011-sha256.txt
```

Retrieval (network; not byte-reproducible because the sources change; every request is in `results/phase-0.11/retrieval_log.tsv` with its SHA-256):

```sh
export PHASE011_CACHE=/path/outside/the/repo
python -m experiments.phase011.evidence search Q-PFC      # also Q-STRM, Q-STRR
python -m experiments.phase011.evidence prefetch Q-PFC    # NCBI PMC Open Access Subset on AWS, Europe PMC fallback
python -m experiments.phase011.evidence lines Q-PFC 0 60  # feature counts, no decisions
python -m experiments.phase011.verify_evidence            # checks every extracted number against the cached text
```

Order of work, each a commit: freeze (3f9697b), evidence (ed9318b), raw runs (44cf6be), scores and post hoc (e6f1385), report and registry. Third-party article text is not stored in the repository; only numbers, short check phrases and hashes. All twelve values are from open-access articles; the license string of each is in `evidence/phase011/measurements.tsv`.
