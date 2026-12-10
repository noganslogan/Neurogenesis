# Submission readiness — Phase 1.3

## Verdict

**Ready for another adversarial review and qualified human review.
Not ready to submit.**

## What is complete

- Revised self-contained manuscript (`paper.md`), metadata, bibliography and
  17-page local review PDF with every page inspected.
- 52-target inventory with classifications, failures and caveats; Figure 7
  negative result; specification audit; Yao & Kim comparison; ablations and
  identifiability; Masoud correction.
- Seven regenerated figures with fitted/unfitted/structural/exploratory
  status in captions; figure script reads committed Phase 1.2 outputs.
- Claim matrix, parameter provenance, coverage, limitations, AI disclosure,
  journal requirements, revision response and owner checklist.
- Draft original-author correspondence and editor inquiry. Neither sent.
- Fresh test suite and rerun logs preserved under `manuscript/phase13-logs/`.
- Model directory unchanged from archived v0.3.0 (`git diff v0.3.0 --
  neurogenesis` empty at package assembly).

## Blockers before submission

1. ReScience C editorial clarification: substantial AI assistance eligibility,
   category/`[Re]` prefix, prior-art effect of BioModels/Yao & Kim, current
   Markdown vs older LaTeX/template route, archive DOI handling, licence,
   domain/editor and original-author contact timing.
2. Noah's owner verification checklist, including funding/conflicts and exact
   AI-role attestation. No declaration is made in this draft.
3. Qualified human scientific review; AI adversarial review is not peer review.
4. Decision on contacting Best, Nijhout and Reed; Reed address re-verification.
5. Author contact email/metadata if required by journal route (not invented).
6. Binary files (PDF/PNG) may be local-only if pushed via text-only connector;
   authenticated git push or journal upload route needed for binaries.
7. Octave comparison was not freshly rerun in the Phase 1.3 VM because
   `octave-cli` is unavailable; committed Phase 1.2 Octave outputs were
   arithmetically checked. Ablation fresh rerun completed exit 0 with unchanged pass/fail counts.

No journal submission, preprint, correspondence, merge, tag or release was made.
Archived v0.3.0/DOI untouched and does not contain Phase 1.2/1.3 analyses.


## Phase 1.5 addendum (10 December 2026)

Corrections in `CORRECTION_LOG_PHASE_1_5.md` applied: qualified 25/27 and
18/20 counts, exposure taxonomy, pterin conditioning, complete Figure 7 /
meal protocol table, HVA sensitivity interpretation, DRR structural
assumption, Figure 7 exploratory presentation, Yao & Kim ratio verified
from unrounded outputs (99.99055412159016%, criterion still fails),
supplementary-archive manifest prepared (not deposited),
`HUMAN_VERIFICATION_GUIDE.md` created, correspondence drafts updated
(not sent). Revised PDF: 20 pages, rendered and inspected. Fresh tests
42/42 (`manuscript/phase15-logs/`).

**Caveat:** the referenced Final Adversarial Review (Phase 1.4) document
was not located in uploads, repo branches, or tree; minor corrections are
Phase 1.5 spot-check items, not a reconstructed reviewer list. Diff the
Phase 1.4 review against the correction log if it surfaces.

Verdict unchanged: **ready for human review; not ready to submit.**
Human verification has not occurred. Funding/conflicts, editorial
AI-eligibility, and author-contact decisions remain pending Noah/editor.
