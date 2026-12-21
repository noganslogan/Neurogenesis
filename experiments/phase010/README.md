# Reproduce Phase 0.10

[Quantitative report](../../docs/PHASE_0_10.md) · [PI briefing](../../docs/PHASE_0_10_PI.pdf) · [Workbook](../../evidence/phase010/registry.xlsx) · [Study registry](../../evidence/phase010/registry.csv) · [Protocol](PROTOCOL.md) · [Post hoc register](POSTHOC.md)

This analysis extends the local phase010 branch based on [4c9ce8def3f94e86bbee9015c8cc7225e3362f59](https://github.com/noganslogan/Neurogenesis/tree/4c9ce8def3f94e86bbee9015c8cc7225e3362f59). The ZIP contains a working subset for this phase, including all 203 files checked by the Phase 0.9 integrity manifest. Use the full local Git checkout for earlier phases, history-dependent tests and original documents. Nothing was pushed.

## Offline validation

From the top-level folder with Python 3.12 on Linux, Bash, sha256sum and cmp installed, run the following. The first step that installs packages needs an index or local wheels. The subsequent scoring, simulation and tests work offline.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r experiments/phase010/requirements.txt
export OPENBLAS_NUM_THREADS=1
sha256sum -c manifests/phase010-sha256.txt
python -m unittest discover -s tests -p 'test_phase010.py' -v
bash experiments/phase010/replay.sh ../fresh-phase010
```

Supply a new destination every time. The script verifies the upstream manifest and merged registry, then runs the model grid, scoring, regional kinetic transfers, fine sampling and additional geometry tests. It compares all 302 numerical files byte for byte, including trajectories, summaries and scores. Platform and library differences can change floating point values or serialization. A failed byte check requires reviewing numerical drift. The [successful replay](../../results/phase-0.10/replay.log) used Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. [Package inventory](../../results/phase-0.10/packages.txt). No stochastic sampling.

For a quick recomputation on archived runs, use `python -m experiments.phase010.score results/phase-0.10/raw ../fresh-scores`. This also executes the genotype diagnoses. For the full project verification use `python -m unittest discover -s tests -v` in the full checkout, which needs the historical branches. The untouched [baseline](../../results/phase-0.10/baseline.log) passed 419 tests. The [final suite](../../results/phase-0.10/final_suite.log) passed 429. Neither test count establishes biological validity.

## Data retrieval

```bash
bash experiments/phase010/sources.sh ../fresh-sources
```

This separate command copies the source modules to a new staging folder, downloads publicly accessible inputs, checks hashes or source landmarks, and compares 22 numerical source tables. Allow curl and about 2 GB of downloads, mainly the six Allen donor archives. For an existing cache of module subdirectories with raw/ folders, set SOURCE_CACHE to its absolute path. The cached route skips the online prior-paper lookup. The [source replay log](../../results/phase-0.10/source_replay.log) records cached extraction and comparisons. For a newly accessible ZIP or updated publication, keep the snapshot fixed and review differences in a fresh folder. Scripted checks of a printed number cannot independently confirm a manually assigned condition or figure reading. Use the links and locators.

| Source module | Data and access |
|---|---|
| [Microdialysis](sources/dialysis/README.md) | Absolute observations, probe recovery and dialysate exclusions |
| [Historical inputs](sources/prior/README.md) | Prior Q1, Q2, Q4 and Jones controls |
| [Zenodo](sources/zen/README.md) | Mouse CC0 workbook and linked papers. Both APIs returned 403. Optional acquire.py --deposits retry for archives up to 100 MB |
| [DANDI and Dryad](sources/dry/README.md) | NWB subset and authors’ MATLAB examples. Separate deposit.py verifies Dryad v5 ZIPs if available. Anonymous access failed |
| [Atlases](sources/atlas/README.md) | PET, SPECT and human microarray context. Research use and attribution conditions apply |
| [Transport, release, recovery](sources/evoked/README.md) | Kinetics, cargo and activity data with worksheet and paper locators |
| [Anatomy](sources/anatomy/README.md) | Adult rat density and diameter estimates |
| [NET fate](sources/fate/README.md) | Search queries, radioactivity, competing exits and origin calculations |

Registry fields source_file and methods are relative to experiments/phase010/sources. The registry is an annotated study inventory, not a pooled statistical dataset. Six requested records are flagged. Blank fields in analysis tables indicate an inapplicable, missing or censored quantity. An empty compatibility subset never represents a success. Numerical calibration uses the preserved PAN95 extract and verifies equality with the independent re-extraction. The scorer alone consumes the held-out ENG06 observation.

Third-party rights remain attached. The West et al. mouse workbook, DOI 10.5061/dryad.sf7m0cgcn, is CC0 1.0 per the mirror. Hansen summaries retain [CC BY-NC-SA 4.0](sources/atlas/HANSEN_LICENSE.md). See [Allen terms](https://alleninstitute.org/legal/terms-of-use), [project redistribution record](../../docs/REDISTRIBUTION.md), and individual registry rows. Treat this as a research package. Do not assume public access grants republication rights. The ZIP excludes the new third-party raw caches, article texts and figure images. It includes generated summaries, data locators, primary links, code, historical inputs and simulated arrays.

## Files and units

* raw/ contains an individual JSON record per regional configuration and compressed float arrays for each mode. Load NPZs using allow_pickle=False. Zero-based columns 0, 1–2, 3–24, 25–47, 48–70 and 71 give seconds, drive multipliers, states, rates, cumulative flux and live amount residual. raw/schema.json lists state and flux names. Rates use µmol/L tissue/h, cumulative quantities use µmol/L tissue. Host stores are µM per host volume. In scores/arms.csv ed and en are µM. DA, NE and str_DA in pairs.csv and diagnostic tables are nM.
* scores/default.csv compares the original point. flux.csv gives the instantaneous balances. arms.csv records 842 traces including matched Radau checks. pairs.csv contains 126 comparisons, with reuse of striatal controls across cortical Km settings. counts.csv separates panels and eligible subsets. inverse.csv and agreement.csv audit the numerical solves. D, N and ECS are fractions, kn and kx are µM. partition 0 is the Phase 0.9 share pair. Partition 1 uses 0.45 and 0.76. f is dimensionless. label_NE is the steady fraction originating in DA-terminal synthesis.
* The host-volume inverse uses scipy.optimize.least_squares in log coordinates, tolerance 1e-13, up to 1,000 evaluations. The original pterin total, uncoupled precursor subsystem and downstream product compartments permit reducing the steady equations to 12 residuals. The unclamped replay checks the complete system. The positivity floor exp(−35) is numerical only. See run.py. Rest uses 48 h integrations and root polish with relative and absolute tolerances 2e-9 and 2e-12. Dynamics use LSODA 2e-8 and 2e-11 or Radau 2e-10 and 2e-13. The sampling times are specified by SUSTAIN in experiments/phase09/common.py.
* diagnostics/ and anatomy/ are post hoc and excluded from the frozen decisions. onset.csv uses a finer early grid and later stored samples. paired.csv contains six regional kinetic transfers. anatomy/results.csv contains twelve additional structural cases. Prior fate calculations use the historical NPZs.
* Rebuild reader files in a fresh location with `python -m experiments.phase010.workbook ../registry.xlsx` and `python -m experiments.phase010.brief ../brief.pdf`. The briefing combines computed values and written interpretation for the archived run.

## Chronology

| Local commit | Milestone |
|---|---|
| 4c9ce8d | Historical branch point |
| a26004e and 05719f5 | Rules and auxiliary affinity addendum before simulation or estimation |
| 527c4f8 | Engine wrapper and inverse |
| 3e2c4bb | Archived runs and concentration inputs before scoring |
| 72f2e83 | Frozen decisions |
| 03aa011 | Post hoc onset and paired regional constraints |
| fcd6c08 | Integrated sources, verification and first replay workflow |
| bc2b53d | Additional geometry comparisons specified before execution |

No upstream reference code has been modified. The machine-readable [discovery addendum](../../evidence/phase010/discoveries.json) is separate because the Phase 0.9 digest includes the previous discovery file.

The browser-readable [report](../../docs/PHASE_0_10.html) has inline styles and relative links within the package. To regenerate it with Pandoc installed, run `python -m experiments.phase010.report`.
