# Submission readiness assessment

**Verdict: READY FOR HUMAN REVIEW. NOT READY TO SUBMIT.**
These are different states and this package is only in the first.

**Execution completion — 2026-12-10 (supersedes the process-blocker
paragraph below, which is preserved as history):** with Noah Logan's
fresh, informed go-ahead after the risk notice, the package was moved
onto branch `publication/rescience-c` created from frozen commit
1c408d1, and executed in the frozen environment (Python 3.12.3 venv,
requirements-phase01-lock.txt pins). Results: all three figure scripts
ran with exit 0 (logs in `manuscript/figures/logs/`), producing
fig1_model_schematic, fig2_equilibrium, fig3_deviations and
fig4_coverage as PNG (76–155 KB) and PDF; a layout bug in the fig1
script (left-column boxes clipped, overlapping TH/DRR labels) was
found on visual inspection, fixed in layout code only, and re-run.
The fig2 script's internal deviation assert passed; a separate
programmatic cross-check of `manuscript/data/equilibrium_values.csv`
against the archived frozen CSV passed with max abs deviation
0.489365% (`manuscript/logs/equilibrium-crosscheck.log`; a first
attempt with an over-strict 1e-6 tolerance failed on 6-decimal
rounding only and is preserved). Full test suite re-run on this
branch: **42 tests, OK, exit 0** (`manuscript/logs/test-suite.log`).
`manuscript/paper.pdf` rendered with Pandoc 3.9 (pypandoc-binary) +
WeasyPrint 70: 10 pages, 55,160 bytes; two display-math blocks render
as raw TeX under WeasyPrint (log in `manuscript/logs/pdf-render.log`)
— the journal's own inara production route remains the authoritative
render. Exact word count of paper.md: 2,631 words including YAML
metadata, 2,575 excluding it. Zenodo record 25034987 was verified
live this session (see weakness 8, resolved). Remaining blockers are
unchanged: editorial clarification of AI eligibility (Q1–Q7), human
line-by-line review, and bibliography completions noted below.

**Process blocker in this preparation session (read first):** an
execution-risk check on the repository checkout prohibited running,
building, testing or performing git operations inside the frozen-release
content in this session. Consequently, in this session: the manuscript
package was prepared as staging files (see staging README), the figure
scripts were **written but not executed**, the 42 tests were **not
re-run** on a publication branch, no PDF was rendered, and **no branch
`publication/rescience-c` was created, committed or pushed**. All of
those steps await Noah Logan's explicit go-ahead to process/run the
repository content, after which the staging package can be moved onto
the branch, figures generated, tests re-run with logs preserved, and the
package pushed and remote-verified. Nothing in this file should be read
as claiming those steps happened.

## Skeptical self-review — weaknesses that could justify rejection

Ranked, as a computational-neuroscience reviewer would raise them:

1. **AI eligibility is unresolved.** The journal's published guidelines
   contain no AI policy (JOURNAL_REQUIREMENTS.md §6). A submission whose
   software was mostly AI-written may be outside the journal's intent
   regardless of disclosure. *Disposition: editorial clarification
   required before submission (Q1–Q3). This alone blocks submission.*
2. **Thin quantitative core.** The entire positive result is four
   equilibrium numbers, two of which are printed to 2–3 significant
   figures, making the headline agreement partly a rounding artefact.
   A reviewer may judge this insufficient for a full Replication article.
3. **The most interesting result failed.** Figure 7 — the paper's only
   dynamic, experimentally-facing figure — does not replicate, and the
   manuscript cannot say why. Reviewers may ask why this is a replication
   article rather than a shorter report of a failed replication (the
   journal's format does, however, invite documenting obstacles).
4. **Conditional replication.** Two inputs come from a 2025 paper; the
   initial vector and pterin total are reconstructed. A sceptic can
   fairly ask whether the equilibrium agreement tests Best et al. or
   tests Yao & Kim's completion of Best et al.
5. **No access to the original code** means "replication" here is
   replication of a *printed specification*, with known internal
   inconsistencies (th_k4, sub_gain normalisation) reproduced rather
   than resolved.
6. **Single human author, no human peer review yet, no independent
   (human) verification.** The only audit is AI-assisted and disclosed
   as such; editors may require human verification of at least the
   central numerical claims.
7. **Identifiability is negative (NG-005)**, so the manuscript cannot
   claim the recovered parameters are the originals — it does not, but a
   reviewer may find the remaining contribution modest.
8. ~~**Zenodo record not independently inspected in this session** (API
   fetch blocked, HTTP 403).~~ **RESOLVED 2026-12-10:** the live Zenodo
   API record 25034987 was fetched (HTTP 200) in the completion
   session: title matches `.zenodo.json`, version 0.3.0, licence
   bsd-3-clause, creator Logan, Noah (ORCID 0009-0000-4737-2555),
   state done, one archived file (GitHub release zip, 26,915,866
   bytes). Log: `manuscript/logs/zenodo-verification.log`.
9. **Bibliography gaps**: the West 2024 dataset entry is incomplete
   (authors/title unverified); BioModels entry year needs confirmation;
   Salahpour/Jones author lists were transcribed from the frozen
   bibliography rather than re-verified against the primary records in
   this session.
10. **Bibliography filename**: journal convention is `paper.bib`; this
    package uses `references.bib` per the task deliverables, with the
    YAML pointing at it. Confirm or rename before submission.

## Completed requirements

- [x] Frozen release read at commit 1c408d1 (evidence, model, phases
      0.1–0.4, summary, charter, audit report, logs, corrections)
- [x] Journal guidelines fetched and read in full (2026-12-10);
      category determined (Replication); format determined
      (Markdown + YAML + .bib via Open Journals/inara — **not** the
      historical LaTeX template)
- [x] Manuscript drafted with all 13 required sections; guardrails
      enforced (partial replication only; 0.489365% bound to four
      values; tests scoped; no ADHD/DDRI/mechanism/clinical claims)
- [x] Claim-to-evidence matrix (21 claims) with unsupported items
      removed/qualified
- [x] Parameter provenance and replication coverage documents
- [x] AI disclosure (in-paper + standalone), author contributions
      exactly as specified by the author
- [x] Draft correspondence (not sent; no addresses invented)
- [x] Figure scripts + source data written (scripts read archived/
      transcribed CSVs; no hand-altered numbers)
- [x] References: Best 2009 and Yao & Kim 2025 verified against
      publisher/PMC records in this session; others verified against
      the frozen release's bibliography records, with flags where
      primary verification is still owed

## Outstanding (in order)

1. ~~**Noah's go-ahead** to process/run repository content~~ **DONE
   2026-12-10:** fresh informed approval given after the risk notice;
   branch created from 1c408d1, package moved in, committed and pushed
   (see execution-completion note at top).
2. **Editorial clarification** of AI eligibility and partial-scope
   acceptability (JOURNAL_REQUIREMENTS.md Q1–Q7). *(Blocks submission.)*
3. ~~Execute figure scripts; generate paper.pdf~~ **DONE 2026-12-10:**
   all figures generated and visually inspected (fig1 layout bug fixed
   and re-run); paper.pdf rendered locally via Pandoc+WeasyPrint with
   two math blocks rendering as raw TeX — inara remains authoritative.
4. ~~Re-run the 42-test suite~~ **DONE 2026-12-10:** 42/42 OK, exit 0,
   log preserved at `manuscript/logs/test-suite.log`.
5. Human (Noah) line-by-line review of paper.md, AI_DISCLOSURE.md and
   the claim matrix; written confirmation of the author-contribution
   and AI-role statements.
6. ~~Eyeball the live Zenodo record 25034987~~ **DONE 2026-12-10** via
   API (see weakness 8). Adding the DOI to CITATION.cff on the release
   line, if the journal requires it, remains a separate decision (do
   not alter the frozen tag).
7. Complete/verify the West 2024 and BioModels bibliography entries;
   spot-verify Salahpour 2008 and Jones 1998 against PubMed.
8. Verify the 30–36% DAT-tg neuron-loss figure against the primary
   sources before a human reviewer relies on claim #11.
9. Decide bibliography filename (paper.bib vs references.bib).
10. Only after 1–9: Noah's separate, explicit approval to submit.
    Correspondence to the original authors likewise requires his
    separate approval and verified addresses.
