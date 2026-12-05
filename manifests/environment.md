# Execution environment

The Phase 0.1 core runs use Python 3.12 and the versions in [requirements-phase01-lock.txt](../requirements-phase01-lock.txt). This file pins Python packages and their direct transitive versions for the recorded Python 3.12 Linux x86-64 run. The interpreter patch release, OS, architecture, full installed package list and hashes are stored with the output. Wheel builds and native system libraries may differ across platforms. Compare numerical tolerances across environments. The archived PNG hashes identify the exact renderings in the repository.

## Archived SBML audit

Install the additional dependencies with `python -m pip install -r requirements-audit.txt`. On Linux, make sure the Python shared library for the active interpreter is on the dynamic loader path for libRoadRunner. Then execute:

```sh
python tools/audit_sbml.py --out /tmp/neurogenesis-sbml-recheck
```

The script preserves the archived native SBML numbers and runs a separate matched-number probe in memory. It reports CVODE, version, tolerances and parse/unit diagnostics. If optional dependencies are missing, the ordinary Python model and core suite still run with the Phase 0.1 lock.

## Test output

`python -m unittest discover -s tests -v` writes the actual unittest output to stderr. The CI workflow preserves combined output and its environment in an artifact. The reports in [results/phase-0.1/verification](../results/phase-0.1/verification/) contain the local baseline and expanded suite logs. The old test log remains in the historical results.

For the optional Figure 7 raster timing diagnostic:

```sh
python -m tools.fig7_time_probe /tmp/neurogenesis-fig7-ko-time.csv
```

This diagnostic reads the archived PDF through PyMuPDF. Its measured x-axis units are retained as printed. It uses the frozen Python reference for the comparison decay intervals.
