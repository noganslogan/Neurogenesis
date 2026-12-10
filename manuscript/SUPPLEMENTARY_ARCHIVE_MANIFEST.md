# Supplementary archive manifest — DRAFT, NOT DEPOSITED

> **Explicit status: this archive does not exist.** Nothing described here
> has been deposited, reserved, or assigned a DOI. This document is a
> proposal for a *separate future* Zenodo deposit that would archive the
> Phase 1.2/1.3 (and any Phase 1.5) manuscript analyses. It must not be
> cited as an archive, and no DOI may be quoted for it until a deposit is
> actually made and verified.
>
> The only existing archive is the frozen software release **v0.3.0**,
> commit `1c408d1ef1946eabc504dac14c61b57fe4ff955b`,
> DOI [10.5281/zenodo.25034987](https://doi.org/10.5281/zenodo.25034987).
> **Phase 1.2, 1.3 and 1.5 analyses are not in v0.3.0** and must never be
> described as contained in that DOI. Creating this supplementary archive
> is an owner decision, ideally after editorial guidance on archive/DOI
> handling (see the editor-inquiry draft); the manuscript itself says a
> separate archived supplementary analysis release "should be considered
> only after owner and editorial review."

Basis: actual repository tree at manuscript branch `publication/phase-1.3`
(remote commit beginning `56b08ab`), inventoried read-only for Phase 1.5
drafting. Paths below are repo-relative. Inclusion/exclusion is a
*proposal* for Noah Logan's decision, not a packaging instruction that has
been executed.

---

## 1. Why a separate archive at all

- v0.3.0 archives the reference reconstruction and the initial four-value
  equilibrium check (max deviation 0.489365% across those four values
  only). It does not contain the 52-target inventory (45/52 pass; 25/27
  non-calibrated/non-structural; 21/23 deduplicated; 18/20 stricter),
  the Figure 7 cross-validation, the specification audit, the Yao & Kim
  cross-implementation, the ablations/identifiability analysis, the
  NG-013-C1 correction, or the manuscript.
- A reader of the manuscript therefore cannot retrieve the exact analysed
  state from the cited DOI alone. A supplementary archive would fix that
  without touching the frozen v0.3.0 record (which must not be altered,
  re-versioned silently, or redescribed).

## 2. Proposed inclusion list

### 2.1 Manuscript package — `manuscript/`

Include, as the article source of record:

- `manuscript/paper.md`, `manuscript/metadata.yaml`,
  `manuscript/paper.bib`, `manuscript/references.bib`
- `manuscript/figures/` — fig0–fig6 PNG+PDF and
  `make_phase13_figures.py` (note repo numbering: fig5 = Yao & Kim,
  fig4 = ablation matrix; `fig1_model_schematic.py`, `fig2_equilibrium.py`,
  `fig4_coverage.py` and `figures/logs/` included for provenance)
- `manuscript/data/` — `coverage.csv`, `equilibrium_values.csv`,
  `model_states.csv`
- `manuscript/render_pdf.py` and `manuscript/paper.pdf` (the 17-page
  local review PDF; labelled as a review rendering — journal source is
  Markdown/YAML/BibTeX)
- Supporting record: `AI_DISCLOSURE.md`, `CLAIM_EVIDENCE_MATRIX.md`,
  `CLAIM_EVIDENCE_MATRIX_PHASE_1_2.md`, `LIMITATIONS.md`,
  `PARAMETER_PROVENANCE.md`, `REPLICATION_COVERAGE.md`,
  `JOURNAL_REQUIREMENTS.md`, `REVISIONS_PHASE_1_2.md`,
  `REVISION_RESPONSE_PHASE_1_3.md`, `PHASE_1_3_MANIFEST.md`,
  `SUBMISSION_READINESS.md`, `ADVERSARIAL_REVIEW.md`,
  `OWNER_VERIFICATION_CHECKLIST.md`
- Logs: `manuscript/logs/`, `manuscript/phase13-logs/` (including
  `rerun/` exit codes and logs, `pip-freeze.txt`, `test-suite.log`
  showing 42/42), `manuscript/review-evidence/` (scripts, logs,
  `SHA256SUMS.txt`)
- Draft correspondence (`AUTHOR_CORRESPONDENCE.md`, `EDITOR_INQUIRY.md`):
  **owner decision.** If included, they must retain their
  "DO NOT SEND / draft only" headers and be described in the archive
  README as unsent drafts. Excluding them from a public archive is also
  defensible; either way the decision and rationale should be recorded
  at packaging time. (Updated Phase 1.5 drafts, if adopted, supersede
  these — see `CORRESPONDENCE_UPDATES.md` in the Phase 1.5 staging
  drafts; do not archive both versions without labelling which is which.)

### 2.2 Phase 1.2 analysis code — `experiments/phase12/`

Include in full:

- `PROTOCOL.md` (frozen protocol, commit `2cc0219`, with amendments),
  `README.md`, `targets.tsv` (52-target inventory)
- `common.py`, `digitize_fig7.py`, `ea_targets.py`, `ea_summary.py`,
  `ea_inconsistencies.py`, `ea_a49_secondary.py`, `fig7.py`,
  `x1_fig7d_exploratory.py` (labelled exploratory/post hoc wherever
  listed), `ed_yaokim.py`, `ee_ablation.py`, `ee_rank_conservative.py`,
  `ng013_correction.py`, `make_figures.py`, `__init__.py`
- `experiments/phase12/yaokim/` — `yaokim_rate_functions_extract.m`
  (unmodified extract of Yao & Kim's code; **BSD-3-Clause,
  © 2025 Tianyong Yao, Ruby Kim** — licence file
  `LICENSE_YaoKim_BSD3.txt` and `EXTRACTION_SHA256.txt` must travel with
  it; attribution must not be stripped)

### 2.3 Phase 1.2 results — `results/phase-1.2/`

Include in full, **including negative/failed outputs** (they are part of
the record; removing them would misrepresent the analysis):

- `ea/` — `targets_scored.csv`, `ea_summary.json`,
  `inconsistencies.csv`, `a49_secondary.json`, manifests
- `fig7/` — `fig7_summary.json`, `fig7_peaks_by_hypothesis.csv`,
  `fig7_timing.csv`, `leave_one_in.csv`, manifest
- `digitize/` — `fig7_digitized.csv`, `digitizer_validation.csv`,
  **and** the preserved failures `fig7_digitized_FAILED_rule_v1.csv`,
  `fig7_digitized_FAILED_rule_v2.csv`,
  `digitizer_validation_FAILED_rule_v1.csv`,
  `digitizer_validation_FAILED_rule_v2.csv`, manifest
- `ed/` — `d1_reduced_cross_implementation.csv`,
  `d2_reduced_vs_full.csv`, `ed_summary.json`, `octave_stdout.txt`,
  `run_yaokim_reduced.m`, manifest
- `ee/` — `ablation_matrix.csv`, `diagnostic_power.csv`,
  `ee_summary.json`, `jacobian_loglog.csv`, `rank_conservative.json`,
  `singular_values.csv`, manifests
- `exploratory/` — `x1_fig7d.csv`, manifest (labelled post hoc)
- `ng013/` — `per_terminal_normalisation.csv`, manifest
- `figures/` — fig1–fig7 PNG+PDF as generated by `make_figures.py`,
  manifest
- `logs/` — all module logs, including
  `digitize_fig7_FAILED_rule_v1.log` / `..._v2.log`

### 2.4 Model code and tests (context the analyses ran against)

The analyses assert `neurogenesis/` is unchanged from v0.3.0
(`git diff v0.3.0 -- neurogenesis` empty at package assembly). Two
packaging options — owner decision:

- **(a) Include** `neurogenesis/`, `tests/` (42 tests), `LICENSE`,
  `CITATION.cff`, `README.md`, and the requirements files
  (`requirements.txt`, `requirements-validation.txt`,
  `requirements-phase01-lock.txt`, `requirements-audit.txt`), so the
  archive is self-contained and runnable. The archive README must then
  state clearly that this code is identical to the v0.3.0 archive and
  that v0.3.0 remains the citable software release.
- **(b) Exclude** the code and rely on the related-identifier link to the
  v0.3.0 DOI (§4). Smaller archive, but not runnable standalone.

Recommendation (for owner decision, not a decision made here): option (a),
because the manuscript's reproduction commands span both the archived
tests/equilibrium check and the Phase 1.2 pipeline.

Also include for provenance either way: `docs/PHASE_1_2.md` (the Phase 1.2
report, including §12 reproduction order), `docs/REDISTRIBUTION.md`,
`docs/MODEL.md`, and `.gitattributes` (see §3.2).

### 2.5 Evidence — `evidence/`, with licensing notes

Include only with the stated attribution/licence handling, per
`docs/REDISTRIBUTION.md`:

| Path | Licence / treatment |
|---|---|
| `evidence/Best2009.pdf` | © 2009 Best, Nijhout & Reed, licensee BioMed Central Ltd.; the PDF states **CC BY 2.0**. Keep the original PDF **intact** (no page extraction, no panel cropping), credit full citation and DOI 10.1186/1742-4682-6-21. Note §3.2: Figure 7A's underlying third-party panels are embedded in this intact PDF, which is distributed under the article's licence; that does **not** clear separate distribution of those panels. |
| `evidence/MODEL1502230000_url.xml` | BioModels SBML, embedded rights statement **CC0 1.0**. Preserve embedded authorship, revision and rights metadata verbatim. |
| `evidence/validation/West2024-Mouse_Data.xlsx` | **CC0 1.0** (Zenodo mirror statement). Cite West, Kuiper, Jones, DiMarco & Dawes, data DOI 10.5061/dryad.sf7m0cgcn, mirror record 10630239. |
| `evidence/figure_readings.csv` | Project-generated digitization of Best et al. **model panels 7B/7C/7D only**; retain attribution to Best et al. and adaptation notice. Contains no Figure 7A panel data. |
| `evidence/*.tsv`, `evidence/bibliography.csv`, `evidence/discoveries.json` | Project-generated evidence/provenance records (assay scenarios, protocols, studies, unresolved items, validation datasets, bibliography, discoveries registry incl. NG-013-C1). Include as project material under the archive licence (§4), with third-party citations intact. |

No papers, code, or experimental figure images from Jones 1998, Salahpour
2008, Salinas 2023, or Yao & Kim 2025 (beyond the BSD-3 extract in §2.2)
are in the repo, so none can or should be added at packaging time.

## 3. Proposed exclusion list

### 3.1 Always exclude

- `.git/` (history stays in the repository; the archive is a snapshot —
  record the exact commit in the metadata/README instead, §4)
- `.venv/`, any `.venv-*/`, `__pycache__/`, `*.pyc` (build artefacts;
  `.gitignore` already covers these)
- Any file matching the Figure 7A export-ignore patterns (§3.2)
- Local-only or personal files not in the repo tree (nothing outside the
  repository should be swept in at packaging time)
- Credentials, tokens, or environment files of any kind (none are in the
  inventoried tree; verify again at packaging)

### 3.2 Figure 7A export-ignore material — hard exclusion

Per `.gitattributes` (release-archive exclusions, 2026-12-10) and
`docs/REDISTRIBUTION.md`: Figure 7A of Best et al. (2009) combines other
publications' data, and **individual permissions for those underlying
panels have not been established**. Therefore:

- No separate Figure 7A panel image/data file may be included, under any
  name. The `.gitattributes` patterns that must be honoured at packaging
  (git archive / GitHub tarballs respect `export-ignore`; a manually
  built Zenodo zip does **not** automatically, so packaging must check
  explicitly):
  - `evidence/fig7a-panels/**`, `evidence/figure7a-panels/**`,
    `evidence/fig-7a/**`
  - `**/*fig7a*`, `**/*figure7a*`, `**/*fig-7a*`, `**/*figure-7a*`
- Verified state at inventory: **no separate Fig 7A panel image file
  exists in the repository**; `evidence/figure_readings.csv` contains
  only 7B/7C/7D model-panel series, and the digitization code extracts
  only those panels. `evidence/Best2009.pdf` remains includable intact
  under CC BY 2.0 (it is explicitly *not* export-ignored).
- Packaging check (mandatory): list archive contents and grep for the
  patterns above before deposit; record the check and its result.

### 3.3 Owner-decision exclusions

- Earlier-phase results (`results/phase-0.1/` … `results/phase-0.4/`,
  top-level `results/*.csv/png`, `experiments/phase02a/` …
  `experiments/phase04/`, `tools/`, `manifests/`): largely already
  covered by the v0.3.0 archive or by repository history. Including them
  makes the supplement a full-repo snapshot; excluding them keeps it
  scoped to the manuscript analyses. Either is defensible; the archive
  README must state the scope actually chosen so nobody mistakes the
  supplement for the complete project record.
- `docs/release/` verification logs: include if option §2.4(a) is chosen
  (they document the v0.3.0 audit), otherwise link rather than copy.
- Draft correspondence: see §2.1.

## 4. Metadata draft (for the future deposit — not deposited)

Nothing below is registered anywhere. Fields marked **[owner to confirm]**
must not be filled by inference.

- **Upload type:** [owner to confirm — e.g. Dataset / Software /
  Publication-supplement; follow editorial guidance if the journal
  prescribes a route]
- **Title (draft):** "Neurogenesis supplementary analyses: computational
  reconstruction and partial replication of the Best, Nijhout & Reed
  (2009) dopamine homeostasis model — Phase 1.2/1.3 manuscript package"
  [owner to confirm final wording; must not reuse the v0.3.0 title
  verbatim in a way that implies it is the same record]
- **Creators:**
  - Logan, Noah — ORCID **0009-0000-4737-2555** — Independent Researcher,
    Ohio, United States
  - No other creators. AI tools are not authors/creators; AI assistance
    is disclosed in the description and in `manuscript/AI_DISCLOSURE.md`,
    consistent with the v0.3.0 record's disclosure.
- **Description (draft):** "Supplementary analysis archive for the
  manuscript '[Re] Computational Reconstruction and Partial Replication of
  the Best, Nijhout and Reed (2009) Model of Dopamine Homeostasis'.
  Human-directed, AI-assisted. Contains the manuscript source, the
  Phase 1.2 analysis code and results (52 printed targets scored under
  prespecified tolerances: 45/52 pass; 25/27 targets classified as
  neither calibration targets nor structural consequences pass,
  conditional on NADPH/NADP values from Yao & Kim (2025) and an inferred
  pterin total; secondary deduplicated counts 21/23 and, stricter,
  18/20), Figure 7 cross-validation (not reproduced as printed; panel D
  fails under the panel B/C factor), specification audit, Yao & Kim
  cross-implementation, ablations/identifiability, and the NG-013-C1
  correction, with logs and preserved negative results. This archive
  supplements, and does not replace, the frozen v0.3.0 software archive
  (DOI 10.5281/zenodo.25034987), which does not contain these analyses.
  Numerical verification and computational replication do not establish
  independent biological or clinical validity. No biological validation,
  disease mechanism, or clinical claim is made."
  [Owner to confirm; funding/conflicts wording only as Noah declares —
  none is asserted here.]
- **Keywords (draft):** computational neuroscience; dopamine homeostasis;
  scientific software; reproducibility; replication
- **Licence:** BSD-3-Clause for original project code/material, to the
  extent the owner holds licensing rights (consistent with `LICENSE`
  and the v0.3.0 record). **Third-party materials retain their own
  terms** and the archive licence does not supersede them:
  `evidence/Best2009.pdf` CC BY 2.0 (intact, attributed);
  `evidence/MODEL1502230000_url.xml` CC0 1.0;
  `evidence/validation/West2024-Mouse_Data.xlsx` CC0 1.0;
  `experiments/phase12/yaokim/yaokim_rate_functions_extract.m`
  BSD-3-Clause © 2025 Tianyong Yao, Ruby Kim. If the deposit platform
  allows only one licence field, the description/README must carry this
  per-file breakdown explicitly. [Owner to confirm, incl. whether the
  manuscript text itself is under a different licence, e.g. if a journal
  requires CC BY 4.0 for the article — that question is already in the
  editor-inquiry draft and is unresolved.]
- **Related identifiers (draft):**
  - `10.5281/zenodo.25034987` — relation: **isSupplementTo** (this
    archive supplements the frozen v0.3.0 software release; equivalently
    v0.3.0 is the prior version / supplemented software). Do **not** use
    a relation implying this archive is a new version of the v0.3.0
    software record unless the owner deliberately chooses Zenodo
    versioning under the same concept DOI — that choice changes citation
    semantics and needs explicit owner + editorial consideration.
  - `https://github.com/noganslogan/Neurogenesis` — relation:
    isSupplementTo / isDerivedFrom [owner to confirm], with the exact
    source commit recorded in the description/README:
    branch `publication/phase-1.3`, commit beginning `56b08ab`
    [full SHA to be recorded at packaging from the actual packaged
    state; if Phase 1.5 material is included, record that commit
    instead and say so].
  - `10.1186/1742-4682-6-21` (Best, Nijhout & Reed 2009) — relation:
    references / isDerivedFrom [owner to confirm exact relation term].
  - Yao & Kim (2025) and other cited works: as references, using only
    identifiers already verified in `manuscript/paper.bib` — do not
    invent DOIs at packaging time.
- **Version (draft):** [owner to confirm — e.g. `phase-1.3-supplement-1`;
  must not be `0.3.0` or anything implying continuity with the software
  version line unless deliberately chosen]
- **Access:** open [owner to confirm].

## 5. File inventory table — to be completed at packaging

Hashes and sizes **will be filled at packaging time** from the actual
archive contents. They are intentionally blank here: inventing or
pre-computing them from a different tree state would create a false
record. At packaging: generate SHA-256 for every file, record byte
sizes, and include the completed table (or a `SHA256SUMS.txt`) inside
the archive.

| # | Path in archive | Source path in repo | Licence | Size (bytes) | SHA-256 |
|---|---|---|---|---|---|
| 1 | _to be filled at packaging_ | | | | |
| 2 | | | | | |
| 3 | | | | | |
| … | _one row per file; expand as needed_ | | | | |

Packaging checklist (all items pending; none done):

- [ ] Owner decision recorded: create this archive at all; scope
  (§2.4 option a/b; §3.3 inclusions); correspondence drafts in/out.
- [ ] Editorial guidance received/considered on archive route and DOI
  handling (editor inquiry not yet sent).
- [ ] Exact source commit recorded; working tree clean at packaging.
- [ ] Archive built from that commit only; contents listed.
- [ ] Figure 7A pattern check (§3.2) run on the contents list; result
  recorded.
- [ ] Third-party licence files/attributions verified present
  (Best2009 CC BY 2.0 intact; BioModels CC0 metadata verbatim; West
  CC0 citation; Yao & Kim BSD-3 licence + extraction hash).
- [ ] SHA-256 + sizes table completed from the built archive.
- [ ] Archive README written: scope, relation to v0.3.0 DOI, what is
  not in v0.3.0, reproduction commands (manuscript Reproducibility
  section / `docs/PHASE_1_2.md` §12), AI-assistance disclosure,
  not-biological-validation statement.
- [ ] Deposit made; DOI verified by resolving it; only then quoted
  anywhere. Until that moment, this document's status remains:
  **draft manifest for a future archive — not deposited.**

---

## Phase 1.5 local packaging addendum (10 December 2026)

A local candidate archive was built for inspection only — **not deposited,
no DOI**:

- Built from local commit `cecaa60` on `publication/phase-1.5` with
  `git archive` (honours `.gitattributes` export-ignore).
- File: `Neurogenesis-supplementary-phase1.5.tar.gz` (local only, outside
  the repository; binary, not pushed via text connector).
- Size: 29,635,317 bytes; 662 archive entries.
- SHA-256: `990b611b00b979fdf90d2c27b0bc4179c6fb6793cbc60c8303fd30cb6bb74da4`
- Figure 7A check: no `fig7a`/`figure7a`/`fig-7a` paths in the archive
  listing (grep exit 1).
- Note: this addendum commit itself is not inside that archive; rebuild
  and re-hash at actual deposit time after owner/editorial decisions,
  including the correspondence-inclusion decision above.
