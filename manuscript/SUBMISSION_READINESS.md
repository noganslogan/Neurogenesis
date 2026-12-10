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
