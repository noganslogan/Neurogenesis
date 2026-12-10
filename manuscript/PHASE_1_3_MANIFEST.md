# Phase 1.3 package manifest

Approval recorded: Noah, 2026-12-10 10:11 ET, after plain-language execution-risk
notice: “Execute the attached Phase 1.3 instructions. Continue from the existing
repository.”

- Source branch/commit: `publication/phase-1.2` at
  `07ae25c7c9176b056087532b2ccc1eef5b931b67`
- Output branch: `publication/phase-1.3` (output commit is the commit containing
  this file; record its SHA from `git log -1` / final report to avoid a
  self-referential hash)
- Archived software: v0.3.0, commit
  `1c408d1ef1946eabc504dac14c61b57fe4ff955b`, DOI
  `10.5281/zenodo.25034987` (does not archive Phase 1.2/1.3 analyses)
- Model diff: `git diff v0.3.0 -- neurogenesis` empty at assembly

## Environment (Phase 1.3 VM)

Python 3.12.3; numpy 2.3.5; scipy 1.17.0; matplotlib 3.10.8; PyMuPDF 1.26.6;
sympy 1.14.0; pypandoc-binary 1.17 (Pandoc 3.9); typst 0.13.3 for local PDF;
weasyprint 70.0 was tried and rejected for math rendering. Full freeze:
`manuscript/phase13-logs/pip-freeze.txt`; install log alongside it.
Phase 1.2 manifests record Python 3.13.18 with same numpy/scipy/sympy pins and
Octave 8.4.0; interpreter difference disclosed.

## Fresh execution

Logs/exit codes: `manuscript/phase13-logs/` and `.../rerun/`.
Rerun clone at source commit completed digitize_fig7, ea_targets (45/52),
ea_summary, ea_inconsistencies, ea_a49_secondary, fig7,
x1_fig7d_exploratory, ng013_correction, ee_rank_conservative and
make_figures with exit 0. Differences from committed outputs were
floating-point last digits, manifest timestamp/environment/head fields and
figure binary bytes; no pass/fail changes observed in completed modules.
`ed_yaokim` failed exit 1: `octave-cli` not installed in VM (preserved).
Ablation rerun completed exit 0; PASS/FAIL counts unchanged (335/196 in matrix),
differences floating-point last digits and manifest fields.
Archived tests: 42/42, exit 0 (`test-suite.log`).

## Figures

Script: `manuscript/figures/make_phase13_figures.py`, reads committed
`results/phase-1.2/...` outputs only. Outputs fig0–fig6 PNG+PDF.
Local review PDF: `manuscript/paper.pdf` via `manuscript/render_pdf.py`
(Pandoc citeproc → Typst). Journal source remains Markdown/YAML/BibTeX.

## Not done

No merge to main, tag, release, preprint, journal submission or correspondence.
Funding/conflicts and owner verification pending. Editorial eligibility pending.
