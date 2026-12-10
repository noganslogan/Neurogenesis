# ReScience C — journal requirements review

**Source reviewed:** "ReScience C Author guidelines",
https://resciencec.readthedocs.io/en/latest/submitting.html
**Access date:** 2026-12-10 (fetched and read in full in this session,
879 lines). Quotations below are short paraphrases/extracts from that page.
Where the guidelines are silent, this document says so — silence is not
treated as permission.

## 1. Submission category

The guidelines list three article types: **Replication**,
**Reproduction report**, and **Letter** (plus Editorial, board only).

- *Replication*: "start from an already published paper by someone else,
  re-implement the computational methods from that paper, and use the newly
  written code to obtain ideally the same results… describes the challenges
  and obstacles encountered, and comments on the agreement of the final
  results with those from the original publication."
- *Reproduction report*: re-running **published code** under different
  conditions; trivial attempts are rejected.

**Determination:** Neurogenesis is a **Replication** submission. The
original MATLAB code was never recovered, so there was no published code
to re-run; the work re-implements the printed methods. It does not fit
Reproduction report.

## 2. Format

Current guidelines (this supersedes older descriptions of a LaTeX
template): a submission is (a) a publicly accessible git repository
containing the code, and (b) an article that **"must use Markdown"** with
a **YAML metadata** section at the beginning, built through the Open
Journals / inara (Pandoc) infrastructure. Bibliography goes in
`paper.bib` (BibLaTeX preferred, BibTeX acceptable), cited in Pandoc
Markdown syntax (`[@key]`). Papers can be compiled via the Open Journals
GitHub Action, the `openjournals/inara` Docker image
(`JOURNAL=resciencec`), or a local inara build.

Consequences for this package:

- `manuscript/paper.md` already carries the required YAML front matter
  (title, tags, authors with ORCID, affiliations, date, bibliography).
  NOTE: the deliverable list names the bibliography `references.bib`;
  the journal convention is `paper.bib`. The YAML in paper.md currently
  points at `references.bib`. Before submission, either rename to
  `paper.bib` or confirm the build accepts the configured name — flagged
  in SUBMISSION_READINESS.md.
- No LaTeX manuscript is required by the current guidelines, so no
  `paper.tex` was produced; if the editors request LaTeX, Pandoc can
  generate it from paper.md. Conversion status: **not attempted** (see
  SUBMISSION_READINESS.md for the PDF status, which is environment-blocked
  in this session).
- The example metadata in the guidelines explicitly includes
  "Independent Researcher, Country" as an affiliation form (index 3 in
  their example), so the author's stated affiliation format is consistent
  with the journal's own example. This is evidence of acceptability of the
  *format*, not a guarantee of eligibility.

## 3. Licensing

- From the guidelines' example text: "Articles are published under a
  Creative Commons license" and "Software should use an OSI-approved
  license."
- Hard rule: "code… may not use or otherwise depend on proprietary
  software. Reviewers and readers must be able to run the code without
  buying any licenses or signing any legal agreements."

**Status:** Neurogenesis software is BSD-3-Clause (OSI-approved);
dependencies are NumPy/SciPy/matplotlib (open). The original article is
CC BY 2.0. No proprietary dependency exists in the replication path.
Which specific Creative Commons licence ReScience C applies to articles
(CC BY is customary for Open Journals) is **not stated in the fetched
guidelines text** — confirm with editors (Q4 below).

## 4. Reproducibility standard

The review model is execution-based: reviewers "evaluate the code… in
continuous interaction with the authors in a GitHub issue. If the
reviewers manage to run the code and obtain the same results as the ones
advertised… the submission is accepted. If any of the reviewers cannot
reproduce the results, the submission is rejected."

**Implication:** the advertised results must be exactly what a reviewer
running the archived code obtains. The four equilibrium values meet this
bar (verified in a second clean clone at release finalisation, 42/42
tests). Figure 7 must be advertised as *not reproduced* — which the
manuscript does — because a reviewer running it will obtain the same
discrepancy.

## 5. Preprints

Authors "are welcome" to post preprints before/during/after review; a
preprint is not prior publication. (No preprint is authorised by the
present task and none was made.)

## 6. AI assistance — ELIGIBILITY FLAG (unresolved)

**The fetched author guidelines contain no policy on generative AI
assistance** — no mention of AI authorship, disclosure, or eligibility was
found in the full text of the page (searched for "license", and the page
was read end to end; no AI section exists). A general web search for a
ReScience C / Open Journals AI policy in this session returned only other
journals' policies (irrelevant venues), i.e. **no ReScience C AI policy
was located**.

Therefore, on the published evidence:

- It is **not determinable** whether AI assistance of the scope disclosed
  here (most coding, detailed experimental design, numerical analysis,
  literature work, debugging, documentation, plus an AI-assisted audit and
  AI assistance in drafting this manuscript) is (a) disqualifying,
  (b) disclosure-only, or (c) acceptable without conditions.
- The manuscript discloses the assistance fully regardless
  (paper.md, "AI assistance disclosure"; AI_DISCLOSURE.md).
- **This must be clarified with the editors before submission** (Q1–Q3).
  Do not submit on the assumption that disclosure alone settles it.

## 7. Partial replication — ELIGIBILITY FLAG (probably acceptable, confirm)

The Replication definition says code should obtain "**ideally** the same
results" and the article "comments on the agreement" — language that
contemplates imperfect agreement, and the Reproduction-report section
explicitly contemplates partial success (for that category). Nothing in
the guidelines states a completeness threshold for a Replication article.
However, only 4 printed equilibrium values are quantitatively replicated
while a headline figure (Figure 7) is unresolved, so whether the editors
consider this scope sufficient for a Replication article — versus
premature — is an editorial judgement. **Confirm before submitting**
(Q5). The manuscript's title and abstract already say "Partial
Replication" so there is no misrepresentation either way.

## 8. Questions to ask the editors BEFORE submitting

1. Does ReScience C / Open Journals have a policy on generative-AI
   assistance in the *research software itself* (not only manuscript
   drafting), where AI tools contributed most of the code and much of the
   experimental design and analysis under a human director? Is disclosure
   sufficient, or is any scope of assistance disqualifying?
2. Is an AI-assisted computational audit (by a named AI system, disclosed)
   acceptable as supporting verification evidence, given it is explicitly
   not presented as human peer review?
3. Are there authorship criteria (e.g. ICMJE-like) the sole human author
   must attest to, and how should AI contributions be recorded in the
   article metadata?
4. Which Creative Commons licence is applied to published articles?
5. Is a Replication article whose quantitative success is limited to four
   printed equilibrium values — with the original's Figure 7 transients
   explicitly unresolved — within scope, or should further outputs be
   resolved first?
6. Should the bibliography file be named `paper.bib` in the repository
   layout you expect for submissions (manuscript currently in a
   `manuscript/` subdirectory of the software repository)?
7. Is a separate manuscript-development branch of the same repository
   acceptable as the submission repository, with the archived software
   release (Zenodo doi:10.5281/zenodo.25034987, v0.3.0) as the version of
   record?

## 9. Requirements checklist

| Requirement | Status |
|---|---|
| Public git repository, no proprietary dependency | Met (GitHub, BSD-3, open deps) |
| Markdown article + YAML metadata | Met in draft (paper.md) |
| Bibliography file | Present (references.bib); naming vs paper.bib to confirm (Q6) |
| Category fit | Replication — strong textual fit |
| Reviewer-runnable results | Met for advertised claims; Figure 7 advertised as not reproduced |
| Article licence | Journal-side CC; exact variant unconfirmed (Q4) |
| AI policy compliance | **Unknown — no policy located; editorial clarification required** |
| Partial-scope acceptability | **Probably in scope; editorial confirmation required (Q5)** |
