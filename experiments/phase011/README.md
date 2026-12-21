# Phase 0.11 reproduction guide

Tissue-content anchoring audit of the coupled catecholamine model. The protocol is [PROTOCOL.md](PROTOCOL.md), frozen before any extraction or anchored run; its frozen-part hash is in [FROZEN_SHA256.txt](FROZEN_SHA256.txt). Status of the work is in [CHECKPOINT.md](../../CHECKPOINT.md).

Environment: Python 3.13.18 (the repository pins 3.12), numpy 2.3.5, scipy 1.17.0 from `requirements-phase01-lock.txt`.

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-phase01-lock.txt
python -m unittest discover -s tests -v          # baseline 429 of 429 on the merged tree
python -m experiments.phase011.design_time        # design-time diagnostics, no measurement used
```

Files are added to this guide as each step is committed. Order of work (each a separate commit): protocol freeze, evidence retrieval and screening, engine and verification tests, raw anchored runs, scoring, post hoc analyses and report.
