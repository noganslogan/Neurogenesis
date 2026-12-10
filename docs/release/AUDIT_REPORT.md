# Independent Audit Report — Neurogenesis Phase 0.3 verification release

**Auditor:** Merlin (Muse Spark), acting as an independent skeptical reviewer,
not as a collaborator of the original implementation work.
**Approval basis:** owner (Noah Logan) explicitly approved running this
repository's code on 2026-12-10: "Yes — run the repo code and complete the
audit". That approval covered git operations in the clone, venv creation and
pip installation of pinned requirements, the full test suite, the Phase 0.3
reproduction script, the algebraic solver cross-check, and a second
clean-clone pass. It did **not** cover publishing a GitHub release or
creating a tag; neither was done.
**Branch:** `release/phase-0.3-verification` — it **already existed** on the
remote (it was not created by this audit). Base HEAD before audit changes:
`c31e7963bb034a6d376affc254c69feec5fd6f38` (clean checkout). Remote heads at
audit start: main `8b83d0a`, phase-0.5b-1 `e693cb0`, claude/charming-brown
`7bfb094`. No other branch was modified.
**Environment actually used:** Python **3.12.3** (system python3.12 on this
Linux x86-64 VM), venv `.venv-audit/`, `pip install -r
requirements-phase01-lock.txt` succeeded (exit 0). Installed: numpy 2.3.5,
scipy 1.17.0, matplotlib 3.10.8, contourpy 1.3.3, cycler 0.12.1,
fonttools 4.61.1, kiwisolver 1.4.9, openpyxl 3.1.5, packaging 26.4,
pillow 13.0.0, pyparsing 3.3.2, python-dateutil 2.9.0.post0,
et_xmlfile 2.0.0, six 1.17.0 (`verification-logs/pip-freeze.txt`).
**Pin discrepancy (disclosed):** the lock file header states "Python 3.12.16";
this audit ran 3.12.3, the archived algebraic check ran 3.13.5, the summary
records other runs on 3.13.x, and Phase 0.5 (on another branch) used 3.13.18.
Package versions matched the lock exactly; the interpreter patch level did
not and, across the project's history, has not consistently.

## 1. Verified by execution (this audit)

| Check | Result | Log |
|---|---|---|
| Full test suite, before fix | **38 ran, 38 passed, exit 0** (8.6 s) | `verification-logs/tests-before-fix.log` |
| Full test suite, after fix | **38 ran, 38 passed, exit 0** (8.0 s) | `verification-logs/tests-after-fix.log` |
| Phase 0.3 reconstruction, before fix | Reproduced all four values; printed retracted NG-011 verdict (see §3.1) | `verification-logs/reconstruction-check-before-fix.log` |
| Phase 0.3 reconstruction, after fix | Same numbers; retraction notice printed instead | `verification-logs/reconstruction-check-after-fix.log` |
| Fresh vs archived CSV | Differ only at ~1e-11 µM (last floating-point digits); archived file restored untouched (sha256 `9af3052a…f22ea0fd` matches the preserved copy) | `verification-logs/sha256-fresh-vs-archived.txt`, `reproduction-fresh/` |
| Independent algebraic solver (`experiments/phase03/independent_equilibrium.py`) | All four values reproduced; max residual 2.49e-13 µM/h | `verification-logs/independent-equilibrium-fresh.log` |
| In-package algebraic reduction vs ODE (`checks.py::reduced_equilibrium` vs `model.py::equilibrium`) | Agree ≤1.1e-10 µM (vda), ≤4.24e-8 µM (any state) at DAT 1.5/1.0/0.5; **FAILED at DAT 0.0** | `verification-logs/solver-crosscheck.log` (+ preserved failed attempts) |
| Second clean-clone reproduction | See §5 | `verification-logs/second-clone-*.log` |

### Reproduction table (auditor-recomputed from the fresh run)

| Genotype | DAT | Published vda (µM) | Fresh reproduced (µM) | Abs. diff. | Rel. deviation |
|---|---:|---:|---:|---:|---:|
| DAT-tg | 1.5× | 98.9 | 98.906886008 | +0.006886 | +0.006963% |
| WT | 1.0× | 81 | 80.966213048 | −0.033787 | −0.041712% |
| DAT+/− | 0.5× | 59 | 59.288725306 | +0.288725 | **+0.489365%** |
| DAT−/− | 0.0× | 11.4 | 11.433929168 | +0.033929 | +0.297624% |

Maximum absolute relative deviation **0.489365%** — the ~0.489% claim is
**confirmed as a statement about these four printed endpoints**.
Skeptical qualification: DAT+/− is printed as "59" (two significant figures)
and DAT−/− as "11.4" (three), so a 0.489% deviation is within the rounding of
the printed values themselves. This verifies numerical reproduction of the
published model; it is not a measurement of biological accuracy, and the
repo's own Phase 0.3 §1 concedes the precision limit.

## 2. Verified by reading (not execution)

- LICENSE is BSD-3-Clause, "Copyright (c) 2026, Noah Logan"; CITATION.cff
  author Noah Logan, ORCID 0009-0000-4737-2555 — both from the repository,
  not assumed.
- Central citation is internally consistent everywhere checked: Best,
  Nijhout & Reed, *Theor Biol Med Model* 6:21 (2009),
  DOI 10.1186/1742-4682-6-21. The remaining 100+ records in
  `evidence/bibliography.csv` were **not** independently verified against
  external sources in this audit.
- `docs/PHASE_0_3.md` §§3–4 carry an explicit withdrawal banner; the
  historical text is preserved, which is correct practice.

## 3. Findings, ranked by severity

### 3.1 CRITICAL — executable code contradicted the Phase 0.4 retraction (FIXED in this audit)
`experiments/phase03/reconstruction_check.py` printed "DAT-tg … DISAGREES ON
SIGN" by scoring whole-tissue dopamine against a single-terminal store —
exactly the comparison retracted as NG-011 in `docs/PHASE_0_4.md` §5 and
replaced by NG-013 in `DISCOVERIES.md`. Anyone running the documented
Phase 0.3 command reproduced a retracted conclusion.
**Fix applied (release branch only):** the script now prints the model store
ratios with the retraction/NG-013 notice and a code comment citing Phase 0.4
§5; the `OBSERVED` table is retained, labelled provenance-only;
`experiments/phase03/README.md` updated to match. Numerical outputs are
unchanged (fresh CSVs before/after are byte-identical, sha256
`1013338f…1699f`). Tests after fix: 38/38.

### 3.2 HIGH — `reduced_equilibrium()` is not a general algebraic solver, and fails at DAT 0 (NEW, found by execution)
At DAT fraction 0.0 the redox sub-bracket in `neurogenesis/checks.py` raises
`ValueError: f(a) and f(b) must have different signs` (preserved in
`solver-crosscheck-attempt2-crashed-at-KO.log`). Further limits visible on
reading: hard-coded pterin total (`total=360.`), a cDA bracket commented
"Bracket valid for the nominal model checked here" (0.1–7), an extracellular
bracket assuming `remove > 0`, and `ld = aadc_k·q/(aadc_v − q)` singular at
q = aadc_v with no guard. It is a nominal-point cross-check. The reference
model itself was **not** modified (per audit scope); the separately
transcribed `independent_equilibrium.py` does cover all four genotypes.
Any publication text must describe this solver accordingly.

### 3.3 HIGH — Figure 7 discrepancy unresolved
Phase 0.1/0.3/0.4 all leave it open: Fig 7B WT peak 5.178 µM simulated vs
≈2.736 µM digitized (+89% at 300 ms pulse); Fig 7C disagrees at both pulse
widths; reconstructed DAT-null/WT extracellular ratio 13.78 vs ~10 stated;
the archived SBML uses different VMAT kinetics/units. No condition-specific
fitting is licensed by the data, per the project's own reports.

### 3.4 HIGH — no independent biological validation; identifiability is negative
Validation "remains open" in the charter/checkpoint; the West 2024 pilot is
explicitly insufficient for full-transient validation; NG-005: eight
summaries cannot locally identify 39 inputs. Claims beyond "numerical
reproduction of a published model" are unsupported by this release.

### 3.5 MEDIUM — the reproduction is conditional on non-Best inputs
`evidence/unresolved.tsv` (12 entries): NADPH/NADP (330/26 µM) are from
Yao & Kim (2025), not Best (2009); the original initial vector is unknown
(seven states seeded from rounded Figure 1 outputs, two inferred from
balance equations); autoreceptor Ki is blank in Best Table 2; compartment
volumes, Fig 7D Km timing, and the original MATLAB code/solver/raw traces
were never recovered.

### 3.6 MEDIUM — release metadata was incomplete (FIXED; version now owner-approved)
CITATION.cff had no version/date/DOI; no `.zenodo.json` or release notes
existed; REDISTRIBUTION.md self-describes as "not a completed release-content
audit". This audit added version/date to CITATION.cff, a `.zenodo.json`, and
release notes. Version 0.3.0 was initially an auditor assumption — no
version was documented anywhere in the repo — but **the owner approved
version 0.3.0 on 2026-12-10** (finalization round), so it is now the
owner-approved release version. No DOI exists until Zenodo mints one at
deposit; the DOI must still be added to CITATION.cff after minting.

### 3.7 MEDIUM — environment/pin inconsistency
Lock states Python 3.12.16; archived runs used 3.12.x, 3.13.5 and 3.13.18 in
different places; this audit used 3.12.3. Package pins held in every case
checked, but "pinned environment" claims must be scoped to package versions,
not interpreter patch level.

### 3.8 LOW — documented instructions had reproducibility friction (overwrite FIXED in finalization)
README reproduction writes outputs to `/tmp/...`; the Phase 0.3 command
overwrote `results/phase-0.3/reconstruction_check.csv` in place, against the
repo's own AGENTS.md fresh-destination rule (this audit preserved the
archived file and restored it after each run). An external researcher
following the docs literally would dirty a historical result file.
**Finalization fix (2026-12-10, owner-ordered):** the script now defaults
to the fresh destination `results/phase-0.3/reproduction-rerun.csv`, takes
`--output` for an explicit fresh path, and refuses (exit code 2) to write
the historical CSV unless `--force` is also given; a guard test was added
(`tests/test_phase03_output_guard.py`). Verification: the archived CSV
sha256 was unchanged after the finalization run and the new output
reproduced the verified values (see the finalization addendum, section 7).
The `/tmp/...` paths elsewhere in the README were not changed.

### 3.9 LOW — failed/premature runs preserved
An auditor test run started before the venv finished installing (missing
scipy/matplotlib) and an initial cross-check script run with a wrong
`sys.path`, plus the DAT-0 crash, are all preserved in `verification-logs/`
and labelled as such, per AGENTS.md ("keep numerical failures visible").
They are not audit results.

## 4. AI contributions disclosure

AI assistance in this project is **substantial**, as the repository itself
already states (`docs/REDISTRIBUTION.md`, CITATION.cff abstract,
`docs/REPRODUCTION_SUMMARY.md`): ChatGPT and Claude contributed to
implementation, experimental design, analysis, literature work and drafting
of the original work. This audit was performed by Merlin (Muse Spark),
including executing the suite and reproduction, the solver cross-check
script in this directory, the §3.1 script correction, and drafting this
report, the release notes, `.zenodo.json` and the CITATION.cff version
fields. The project owner must review and take responsibility for all final
scientific claims and confirm tool-role disclosure against venue policy.
No AI contribution is asserted as human work anywhere in this package.

## 5. Second clean-clone reproduction

A fresh clone of the finalized local release branch with a fresh venv,
following only the README/documented commands, was run after the audit
commit; commands, exit codes and outputs are in
`verification-logs/second-clone-*.log`, and the outcome is stated in the
commit-follow-up record in this directory (`SECOND_CLONE.md`). Gaps found by
reading, before running: the `/tmp` output paths and the in-place Phase 0.3
CSV overwrite in §3.8.

## 6. Unresolved issues list (owner decision required before any tag/release)

1. ~~Confirm or change the assumed version **0.3.0**~~ — RESOLVED
   2026-12-10: the owner approved version **0.3.0**. Remaining: mint the
   Zenodo DOI at deposit and add it to CITATION.cff.
2. Figure 7 amplitude/peak-timing discrepancy (§3.3) — unresolved.
3. No held-out biological validation; NG-005 identifiability (§3.4).
4. Conditional inputs: Yao & Kim cofactors, inferred seed/pterin total,
   unrecovered MATLAB originals (§3.5).
5. `reduced_equilibrium()` DAT-0 failure and nominal-only brackets (§3.2) —
   report-only; fixing the reference code was out of audit scope.
6. Fig 7A underlying third-party panel permissions not established —
   exclude separate panel images from any distribution (Appendix).
   Finalization (2026-12-10): the separable files that could carry such
   panels are excluded from release archives via `.gitattributes`
   export-ignore; see section 7. No separate Fig 7A panel image file
   exists in the repository (see section 7 for the precise scope).
7. West 2024 workbook is present in this branch
   (`evidence/validation/West2024-Mouse_Data.xlsx`, CC0) — attribution in
   Appendix; its pilot status (§3.4) stands.
8. Interpreter patch-level inconsistency vs the 3.12.16 lock header (§3.7).
9. Bibliography beyond the central Best et al. reference not externally
   verified (§2).
10. Push/release: see the audit handoff — no GitHub release and no tag were
    created, per instructions.

## Appendix — file-level redistribution & attribution audit

Scope: every file tracked on `release/phase-0.3-verification` at the audit
commit, plus the release files added by this audit (371 files). Basis:
`docs/REDISTRIBUTION.md`, embedded rights statements, and the root LICENSE.
This is a provenance record, not a legal determination. Third-party rows
must **not** be treated as covered by the project BSD-3-Clause licence.

| File | Category | Terms / attribution |
|---|---|---|
| `.github/workflows/verification.yml` | Project CI configuration | Project material (BSD-3-Clause); GitHub Actions referenced by pinned SHA, not vendored |
| `.gitignore` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `.zenodo.json` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `AGENTS.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `CHECKPOINT.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `CITATION.cff` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `DISCOVERIES.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `LICENSE` | Project licence | BSD-3-Clause, © 2026 Noah Logan |
| `README.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `ROADMAP.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `SCIENTIFIC_CHARTER.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/BSD-3-Clause-proposal.txt` | Archived licence draft (provenance) | Historical draft; operative licence is root LICENSE |
| `docs/MODEL.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_1.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_2A.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_2A_LITERATURE.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_2B.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_2B_EVIDENCE.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_2C_1.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_2C_2.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_3.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/PHASE_0_4.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/REDISTRIBUTION.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/REPRODUCTION_SUMMARY.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/VALIDATION.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/RELEASE_NOTES.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/reproduction-fresh/archived-reconstruction_check.csv` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/reproduction-fresh/independent_equilibrium-fresh.csv` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/reproduction-fresh/reconstruction_check-fresh-after-fix.csv` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/reproduction-fresh/reconstruction_check-fresh-before-fix.csv` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/solver_crosscheck.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/independent-equilibrium-fresh.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/independent-equilibrium-fresh.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/pip-freeze.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/pip-install-lock.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/python-version.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/reconstruction-check-after-fix.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/reconstruction-check-after-fix.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/reconstruction-check-before-fix.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/reconstruction-check-before-fix.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/sha256-fresh-vs-archived.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/solver-crosscheck-attempt1-failed.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/solver-crosscheck-attempt1-failed.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/solver-crosscheck-attempt2-crashed-at-KO.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/solver-crosscheck-attempt2-crashed-at-KO.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/solver-crosscheck.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/solver-crosscheck.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/tests-after-fix.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/tests-after-fix.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/tests-before-fix.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/tests-before-fix.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/tests-premature-incomplete-venv.exit` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `docs/release/verification-logs/tests-premature-incomplete-venv.log` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `evidence/Best2009.pdf` | Third-party publication | © Best, Nijhout & Reed 2009, CC BY 2.0; keep intact, cite DOI 10.1186/1742-4682-6-21 |
| `evidence/MODEL1502230000_url.xml` | Third-party model (BioModels SBML) | CC0 1.0 per embedded rights statement; preserve metadata verbatim |
| `evidence/assay_scenarios.tsv` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `evidence/bibliography.csv` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `evidence/discoveries.json` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `evidence/figure_readings.csv` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `evidence/protocols.tsv` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `evidence/studies.tsv` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `evidence/unresolved.tsv` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `evidence/validation/West2024-Mouse_Data.xlsx` | Third-party dataset | CC0 1.0 (Zenodo mirror 10630239); cite data DOI 10.5061/dryad.sf7m0cgcn |
| `evidence/validation_datasets.tsv` | Project-compiled evidence register | Project material (BSD-3-Clause); underlying sources cited in evidence/bibliography.csv and docs/REDISTRIBUTION.md |
| `experiments/phase02a/PREREGISTRATION.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/README.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/common.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/diagnostics.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/external.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/figure7.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/h1.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/plots.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/recovery.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02a/scenarios.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/EXTERNAL.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/PROTOCOL.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/README.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/analysis.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/audit.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/checks.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/run.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/shape.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02b/sur.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/PROTOCOL.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/README.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/balances.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/clamps.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/engine.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/followup.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/interventions.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/resolution.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/score.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c1/trains.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c2/PROTOCOL.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c2/README.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c2/__init__.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c2/balances.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c2/score.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase02c2/trains.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase03/README.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase03/__init__.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase03/independent_equilibrium.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase03/reconstruction_check.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase04/PROTOCOL.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase04/README.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase04/__init__.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase04/attribution.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `experiments/phase04/recycling_robustness.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `manifests/environment.md` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `manifests/experiments.tsv` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `manifests/phase02a-sha256.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `manifests/phase02b-sha256.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `manifests/phase02c1.json` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/__init__.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/checks.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/data/parameters.tsv` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/data/states.tsv` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/discrepancy.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/model.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/phase01.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/protocols.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/reproduce.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/sensitivity.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `neurogenesis/validation.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `requirements-audit.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `requirements-phase01-lock.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `requirements-validation.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `requirements.txt` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `results/curve_errors.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/curve_scores.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig01_equilibrium.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig02_kinetics.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig03_meals.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig04_stimulation.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig05_06_decay.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig07_DAT_pulses.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig08_limits.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig09_feedback.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig10_spikes.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/fig11_habituation.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/metrics.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/numerics.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/discrepancy/fig7_ko_time_probe.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/discrepancy/fig7_peaks.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/discrepancy/fig7_pulse_width.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/discrepancy/fig7_traces.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/discrepancy/genotype_balance.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/discrepancy/manifest.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/discrepancy/volume_scenarios.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/phase01-manifest.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/curve_errors.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/curve_scores.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig01_equilibrium.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig02_kinetics.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig03_meals.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig04_stimulation.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig05_06_decay.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig07_DAT_pulses.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig08_limits.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig09_feedback.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig10_spikes.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/fig11_habituation.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/metrics.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/run.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/reproduction/traces.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sbml/sbml_audit.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sbml/sbml_expression_probe.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sbml/sbml_unmodified.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/assay_endpoints.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/baseline.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/interaction_corners.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/interactions.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/joint_design.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/joint_summary.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/local.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/local_sensitivity.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/manifest.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/singular_metric_vectors.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/singular_parameter_vectors.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/singular_values.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/sensitivity/step_check.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/validation/animal_predictions.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/validation/comparison.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/validation/manifest.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/validation/observed_slices.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/validation/west2024_uptake.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/verification/github-actions-tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/verification/packages.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/verification/test_baseline.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.1/verification/tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/baseline-tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/diagnostics.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/drive_volume_conditioning.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/environment.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/external_reference.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/figure7.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/figure7.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/figure7_fit_pixel.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/figure7_jacobian.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/figure7_peaks.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/figure7_ratios.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/figure7_scores.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1-corrected-score.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1-initial-failure.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1-interrupted.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_competitors.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_failures.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_initial_conditions.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_predictions.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_recovery_interactions.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_roots.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_scenarios.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/h1_wt_dynamics.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/instantaneous_capacity.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/recovery.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/recovery.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/recovery.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/recovery_elasticities.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/starting-sha256.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/tests-initial-failure.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2A/tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/analysis.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/baseline.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/cases.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/checks.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/clamped_release.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/detectors.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/early.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/external_timing.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/first_effect.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/fluxes.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/identifiability.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/interaction.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/local.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/matched_dynamics.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/matching.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/pulse_shape.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/run.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/segment_audit.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/start.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/store_equivalents.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/sur.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/sur.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/tests-final.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2B/traces.csv.gz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/baseline.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/budget_control_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/budget_control_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/budget_short_gap_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/budget_short_gap_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/chronology.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/chronology_thresholds.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/clamp_DAT.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/clamp_TH.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/clamp_cda_loss.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/clamp_leak.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/clamp_loading.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/clamp_removal.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/clamps.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/control.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/cumulative_contrasts.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/detector_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/detector_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/detector_power.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/divergence.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/early_crossings_0p5ms.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/followup.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/interventions.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/interventions.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/long_rest.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_control_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_control_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_long_gap_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_long_gap_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_short_gap_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_short_gap_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_weak_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/pulses_weak_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/recovery_0.6.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/recovery_1.4.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/recovery_paths.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/recovery_scores.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/rescue_scores.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/resolution.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/schedule_summary.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/score.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/sham.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/solver_audit.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/state_replay.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_control_0.6.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_control_1.4.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_long_gap_0.6.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_long_gap_1.4.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_short_gap_0.6.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_short_gap_1.4.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_weak_0.6.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/states_weak_1.4.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/thresholds.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-1/trains.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/blockade.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_capacity_0.6_b0.0.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_capacity_0.6_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_capacity_0.6_b0.75.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_capacity_1.4_b0.0.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_capacity_1.4_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_capacity_1.4_b0.75.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_competitive_0.6_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/budget_control_competitive_1.4_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_0.6_b0.0.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_0.6_b0.25.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_0.6_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_0.6_b0.5_eq.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_0.6_b0.75.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_1.4_b0.0.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_1.4_b0.25.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_1.4_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_1.4_b0.5_eq.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_capacity_1.4_b0.75.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_competitive_0.6_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_control_competitive_1.4_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_short_gap_capacity_0.6_b0.0.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_short_gap_capacity_0.6_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_short_gap_capacity_1.4_b0.0.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/pulses_short_gap_capacity_1.4_b0.5.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/recapture.png` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/scores.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_0.6_b0.0.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_0.6_b0.25.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_0.6_b0.5.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_0.6_b0.5_eq.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_0.6_b0.75.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_1.4_b0.0.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_1.4_b0.25.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_1.4_b0.5.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_1.4_b0.5_eq.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_capacity_1.4_b0.75.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_competitive_0.6_b0.5.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_control_competitive_1.4_b0.5.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_short_gap_capacity_0.6_b0.0.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_short_gap_capacity_0.6_b0.5.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_short_gap_capacity_1.4_b0.0.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/states_short_gap_capacity_1.4_b0.5.npz` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/verdicts.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.2C-2/verification.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.3/check.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.3/independent_equilibrium.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.3/reconstruction_check.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.4/attribution.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.4/attribution.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.4/recycling.log` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/phase-0.4/verdicts.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/run.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/sbml_audit.json` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/sbml_expression_probe.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/sbml_unmodified.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/tests.txt` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `results/traces.csv` | Project output (model-derived / logs) | Project material (BSD-3-Clause); plots/data derived from Best et al. (2009) retain attribution to the original authors |
| `tests/test_model.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tests/test_phase01.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tests/test_phase02a.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tests/test_phase02b.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tests/test_phase02c1.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tests/test_phase02c2.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tools/audit_sbml.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tools/digitize.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
| `tools/fig7_time_probe.py` | Original project material | BSD-3-Clause, © 2026 Noah Logan, to the extent the owner holds rights (docs/REDISTRIBUTION.md) |
## 7. Finalization addendum (2026-12-10, owner-ordered)

Owner decisions and orders executed in this round: version **0.3.0
approved by the owner on 2026-12-10** (no longer an auditor assumption;
the Zenodo DOI is still to be added to CITATION.cff after minting); fix
the historical-output overwrite; document the auxiliary solver's DAT-zero
limitation prominently; exclude uncleared third-party materials from the
release archive; confirm the second clean-clone reproduction; preserve
every finding, failure, correction and log; commit and push to
`release/phase-0.3-verification` only; no release, no tag.

### 7.1 Historical-output overwrite — FIXED and verified
`experiments/phase03/reconstruction_check.py` previously wrote
`results/phase-0.3/reconstruction_check.csv` unconditionally. It now:
defaults to the fresh destination `results/phase-0.3/reproduction-rerun.csv`;
accepts `--output <path>`; and refuses (exit code 2, message on stderr) to
write the historical archived CSV unless `--force` is also given.
`experiments/phase03/README.md` documents the new behaviour. A guard test
was added (`tests/test_phase03_output_guard.py`, 4 tests), bringing the
suite from 38 to **42 tests, all passing** in the finalization run
(`verification-logs/finalization-tests.log`, exit 0).
Verification: archived CSV sha256 before the finalization run
`9af3052ac01bc6c8b206ecd5efedd5f4643f22ea0fd1118ffa1109038c6b94b5` and
**identical after** both the default run and the refused historical-path
run (`verification-logs/finalization-historical-csv-sha256.txt`,
`finalization-reconstruction-default.log`,
`finalization-reconstruction-refusal.log` / `.exit` = 2). The default run's
fresh output (`reproduction-rerun.csv`, sha256
`1013338f23f33279cec14c7efe8250db59b7544ada6a96ca09f7465e8531699f`)
reproduced all four values with maximum relative deviation
**0.489365%** (DAT+/−), matching the verified result in section 1, and the
output still carries the NG-011 retraction / NG-013 notice.

### 7.2 Auxiliary algebraic solver limitation — documented prominently
Section 3.2 above stands unsoftened. In this round the limitation was
additionally documented: (a) in this report (section 3.2 and this
addendum); (b) as a dedicated "Known limitation — auxiliary algebraic
solver" section in `docs/release/RELEASE_NOTES.md`; (c) as a highlighted
note in `docs/REPRODUCTION_SUMMARY.md`; and (d) as documentation-only
docstrings in `neurogenesis/checks.py` (module docstring and the
`reduced_equilibrium()` docstring). No logic, equations or parameters in
`checks.py` were changed. Summary of the limitation: auxiliary
nominal-point cross-check only; **fails at DAT 0.0** with
`ValueError: f(a) and f(b) must have different signs` (redox brentq
bracket); hard-coded pterin total 360; nominal-only cytosolic-DA bracket;
unguarded singularity at q = aadc_v.

### 7.3 Uncleared third-party materials — archive exclusion
Mechanism: `.gitattributes` `export-ignore` (respected by `git archive`
and by GitHub source tarballs/zips), which excludes files from release
archives **without deleting them from the repository or its history**.
Precise finding, verified by file inventory on 2026-12-10: **no separate
Figure 7A panel image file exists in this repository.**
`evidence/figure_readings.csv` contains only the 7B / 7C / 7D series, and
`experiments/phase02a/figure7.py` extracts only the Best et al. model
panels (B/C/D) from the archived PDF. The uncleared Fig 7A underlying
third-party panels exist **only embedded in `evidence/Best2009.pdf`**,
which is distributed intact under that article's CC BY 2.0 licence and
therefore remains in the archive — the archive exclusion covers what is
separable, and no separable panel file was fabricated for the sake of an
exclusion listing. `.gitattributes` therefore export-ignores every
separable path by which Fig 7A panel material could be distributed
(`evidence/fig7a-panels/**`, `evidence/figure7a-panels/**`,
`evidence/fig-7a/**`, `**/*fig7a*`, `**/*figure7a*`, `**/*fig-7a*`,
`**/*figure-7a*`); `git check-attr` confirms `export-ignore: set` for a
representative panel path and `unspecified` (i.e. included) for the
cleared materials. Archive verification (after the finalization commit)
is recorded in `verification-logs/finalization-git-archive-listing.txt`:
the archive contains `evidence/Best2009.pdf` (CC BY 2.0),
`evidence/MODEL1502230000_url.xml` (CC0) and
`evidence/validation/West2024-Mouse_Data.xlsx` (CC0), and contains no
file matching the Fig 7A panel patterns. The exclusion list is also
stated in `docs/release/RELEASE_NOTES.md`.

### 7.4 Second clean-clone reproduction — confirmed in this round
A fresh clone of the finalized local branch, with a fresh venv and
documented commands only, was run after the finalization commit; its
outcome (install, 42/42 tests, reproduction with the historical CSV
untouched, retraction notice, archive exclusion) is appended to
`docs/release/SECOND_CLONE.md` in a follow-up commit, preserving the
earlier round's record unedited. That earlier record's conclusion also
stands confirmed: the original second-clone pass reproduced 38/38 tests
and the 0.489365% maximum deviation from commit `01b2642`.

### 7.5 Preservation
No audit finding, failure record, correction or execution log from any
round was deleted or softened in finalization. The premature
incomplete-venv test failure, the solver cross-check failed attempts and
the DAT-0 crash log, and the previous round's push-failure record (in the
audit handoff) all remain. New finalization logs are under
`docs/release/verification-logs/finalization-*`.
