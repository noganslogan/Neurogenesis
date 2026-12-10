# Neurogenesis 0.3.0 — Phase 0.3 verification release (release candidate)

**Status: prepared for owner review. NOT published, NOT tagged, no DOI minted.**
Date prepared: 2026-12-10. Branch: `release/phase-0.3-verification` (base HEAD `c31e7963bb034a6d376affc254c69feec5fd6f38`).

> Version: no version number was documented anywhere in the repository
> before this audit, so 0.3.0 was initially the auditor's assumption.
> **The owner (Noah Logan) approved version 0.3.0 on 2026-12-10**; it is
> the owner-approved release version. The Zenodo DOI is still to be added
> to CITATION.cff after it is minted at deposit. Still NOT published and
> NOT tagged.

## What this release is

A computational reconstruction and numerical verification of the nine-state
dopamine homeostasis model of Best, Nijhout & Reed (2009,
doi:10.1186/1742-4682-6-21), scoped to the Phase 0.3 verification result,
including the Phase 0.4 correction. Later exploratory branches are excluded.

## Auditor-verified result (2026-12-10)

Four vesicular dopamine (vda) equilibrium values stated in Best et al. (2009),
p. 11, reproduced in a fresh Python 3.12.3 venv from
`requirements-phase01-lock.txt`:

| Genotype | DAT | Published µM | Reproduced µM (fresh run) | Relative deviation |
|---|---:|---:|---:|---:|
| DAT-tg | 1.5× | 98.9 | 98.906886 | +0.006963% |
| WT | 1.0× | 81 | 80.966213 | −0.041712% |
| DAT+/− | 0.5× | 59 | 59.288725 | +0.489365% |
| DAT−/− | 0.0× | 11.4 | 11.433929 | +0.297624% |

Maximum absolute relative deviation: **0.489365%**. Caveat: the DAT+/−
published value carries only two significant figures, so this deviation is
within the rounding of the printed value itself; it is evidence of numerical
reproduction of a published model, not of biological accuracy.

- Full test suite: **38/38 passed** before and after the correction below
  (`python -m unittest discover -s tests -v`; logs in
  `docs/release/verification-logs/`).
- Fresh reconstruction CSV differed from the archived
  `results/phase-0.3/reconstruction_check.csv` only at ~1e-11 µM.
- Algebraic cross-checks: the separately transcribed solver
  (`experiments/phase03/independent_equilibrium.py`) reproduced all four
  values (max residual 2.49e-13 µM/h). The in-package algebraic reduction
  (`neurogenesis/checks.py::reduced_equilibrium()`) matched the ODE
  equilibrium to ≤1.1e-10 µM in vda at DAT 1.5/1.0/0.5 but **failed at
  DAT 0.0** (brentq bracket error) — disclosed limitation.

## Known limitation — auxiliary algebraic solver (read before citing it)

`neurogenesis/checks.py::reduced_equilibrium()` is an **auxiliary,
nominal-point cross-check** of the ODE equilibrium — **not a general
algebraic solver, and it fails at DAT 0.0**:

- At DAT fraction 0.0 (DAT−/−) it raises
  `ValueError: f(a) and f(b) must have different signs` (redox `brentq`
  bracket). It must not be cited as covering the DAT-knockout genotype.
- It hard-codes the pterin total (`total=360.`), uses a cytosolic-DA
  bracket valid only for the nominal model checked there, assumes
  `remove > 0` for the extracellular bracket, and has an unguarded
  singularity at `q = aadc_v`.
- At DAT 1.5 / 1.0 / 0.5 it agreed with the ODE equilibrium to
  ≤1.1e-10 µM in vesicular store. The separately transcribed solver
  (`experiments/phase03/independent_equilibrium.py`) covers all four
  genotypes and is the algebraic check this release relies on.

## Release archive exclusions (third-party material)

Uncleared third-party material is excluded from release archives
(`git archive` / GitHub source tarball and zip) via `export-ignore` in
`.gitattributes`, **without deleting anything from the repository or its
history**:

- **Figure 7A underlying third-party panels** (Best et al. 2009, Fig 7A
  combines other publications' data; individual permissions for the
  underlying panels have **not been established** — see
  `docs/REDISTRIBUTION.md`). Precise scope, verified 2026-12-10: **no
  separate Fig 7A panel image file exists in this repository** —
  `evidence/figure_readings.csv` contains only the 7B / 7C / 7D model-panel
  series, and the digitization code extracts only those model panels. The
  Fig 7A panels exist only embedded in `evidence/Best2009.pdf`, which is
  distributed intact under that article's CC BY 2.0 licence and therefore
  **remains in the archive**. The `export-ignore` patterns in
  `.gitattributes` cover every separable path by which Fig 7A panel
  material could be distributed (e.g. `evidence/fig7a-panels/**`,
  `**/*fig7a*`, `**/*figure7a*`), so any such file added later is
  automatically excluded from archives until its permissions are cleared.
- Cleared third-party materials **remain in the archive**, verified by
  `git archive` listing in the finalization round: `evidence/Best2009.pdf`
  (CC BY 2.0), `evidence/MODEL1502230000_url.xml` (BioModels SBML, CC0),
  and `evidence/validation/West2024-Mouse_Data.xlsx` (West 2024, CC0).

## Change in this release candidate

- **Critical fix:** `experiments/phase03/reconstruction_check.py` no longer
  prints the retracted NG-011 "DISAGREES ON SIGN" tissue-direction verdict.
  It prints the model store ratios with the Phase 0.4 retraction / NG-013
  notice. Numerical outputs are unchanged (fresh CSVs before and after the
  fix are byte-identical).
- **Historical-output overwrite fix (finalization, 2026-12-10):**
  `experiments/phase03/reconstruction_check.py` no longer overwrites the
  archived `results/phase-0.3/reconstruction_check.csv` by default. It now
  writes `results/phase-0.3/reproduction-rerun.csv` by default, accepts
  `--output <path>`, and refuses (exit code 2) to write the historical
  file unless `--force` is also given. Guard test:
  `tests/test_phase03_output_guard.py`.
- Added `.gitattributes` archive exclusions for uncleared Fig 7A panel
  material (see "Release archive exclusions" above).
- `neurogenesis/checks.py`: documentation-only note (module and function
  docstrings) stating the `reduced_equilibrium()` DAT-0.0 limitation; no
  logic, equations or parameters were changed.
- `CITATION.cff`: added `version: 0.3.0` and `date-released: 2026-12-10`
  (version owner-approved 2026-12-10).
- Added `.zenodo.json` (BSD-3-Clause, creator Noah Logan, ORCID
  0009-0000-4737-2555), this file, and `docs/release/AUDIT_REPORT.md` with
  verification logs and fresh reproduction outputs under `docs/release/`.

## Known unresolved issues (do not publish without owner accepting these)

Figure 7 amplitude/peak-timing discrepancy unresolved; no held-out
biological validation; parameters not locally identifiable (NG-005);
NADPH/NADP inputs are from Yao & Kim (2025), not Best (2009); original
initial vector and MATLAB code unrecovered; Fig 7A underlying third-party
panel permissions not established; `reduced_equilibrium()` fails at DAT 0;
historical runs used Python 3.13.x in places against the 3.12 pin; this
audit's interpreter was Python 3.12.3, not the lock file's stated 3.12.16.
Full ranked list: `docs/release/AUDIT_REPORT.md`.

## Research direction and AI assistance

Noah Logan conceived Neurogenesis, originated the project's research questions and hypotheses, set its scientific objectives, directed the research, and made decisions about the investigation and its release. The work was human-directed and substantially AI-assisted. ChatGPT and Claude assisted with software implementation (including most coding), detailed experimental design, numerical methods and analysis, literature work, debugging, and documentation. Muse (Merlin) performed a separate AI-assisted software audit and reproduction check. AI tools are not credited as human authors or as the project's research director. Logan is responsible for the scientific claims and their limitations. This attribution does not imply that Logan personally wrote most of the code.

## License

Original software: BSD-3-Clause, © 2026 Noah Logan (root `LICENSE`).
Third-party materials retain their own terms; see `docs/REDISTRIBUTION.md`
and the audit report appendix.
