# Phase 0.2A computational experiments

See [the frozen protocol](PREREGISTRATION.md) and [external evidence](../../docs/PHASE_0_2A_LITERATURE.md). Start at the repository root using Python 3.12. Read the current scientific report before interpreting the data. The main model path is unchanged.

```bash
python -m pip install -r requirements-phase01-lock.txt PyMuPDF==1.26.6
export NEUROGENESIS_02A_OUT="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
python -m unittest discover -s tests -v
python -m experiments.phase02a.external
python -m experiments.phase02a.figure7
python -m experiments.phase02a.recovery
python -m experiments.phase02a.scenarios
python -m experiments.phase02a.diagnostics
python -m experiments.phase02a.plots
```

Use the same output directory for every command. The archived run records actual package versions in results/phase-0.2A/environment.txt; the clean-install recipe uses the established transitive pins for the core environment. Figure digitization also needs PyMuPDF. The deterministic sampling design uses no random seed. Internal hours convert to seconds by 3600. Use the archived outputs and hashes for comparisons. Missing first crossings are recorded as NaN. Tiny signed roundoff on extinct branches is retained. `recovery.csv` labels imposed depletions separately from pulse-driven depletion. All peak and recovery values are concentrations on the experiment's stated basis. Only the no-volume-change H1 terminal uses equal effective volumes. Use the donor-volume balances in neurogenesis/discrepancy.py for geometric scenarios.
