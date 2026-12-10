# ReScience C requirements — verified 2026-12-10

Primary sources: author guidelines
<https://resciencec.readthedocs.io/en/latest/submitting.html> and journal FAQ
<https://rescience.github.io/faq/>, both accessed 2026-12-10.

## Determination

- **Category:** Replication is the best fit: re-implement another group's
  published computational methods and comment on agreement/obstacles. It is
  not a Reproduction report because original code was not re-run. Whether a
  partial result with Figure 7 failure should carry `[Re]`, `[¬Re]`, or be a
  Letter requires editorial confirmation.
- **Current source format:** the author guidelines state the article must use
  Markdown with YAML metadata, bibliography in `paper.bib`, built through
  Open Journals/inara. This package therefore provides `paper.md`,
  `metadata.yaml`, `paper.bib`, and an identical `references.bib` for the
  handoff deliverable name.
- **Format inconsistency:** the older FAQ/template material still refers to
  a preferred LaTeX template and GitHub-issue submission, while current
  guidelines describe a submission form and Markdown. This conflict is not
  resolved by assumption; `EDITOR_INQUIRY.md` asks which route/format governs.
- **Repository/code:** public git repository; no proprietary dependency for
  the submitted implementation. Python/BSD-3-Clause fits. Yao & Kim MATLAB
  code is comparison evidence only; the submitted implementation is Python,
  and Octave is the free comparison runtime.
- **Review:** reviewers must be able to run code and obtain advertised
  results. Advertised failures must therefore reproduce as failures.
- **Licensing:** open code licence mandatory; article/code/data archived
  openly at Zenodo. Published PDFs appear to carry CC BY 4.0, but the exact
  current article licence should be confirmed.
- **Original authors:** FAQ says the journal contacts original authors before
  declaring non-replication and encourages author contact. Current
  guidelines do not clearly impose pre-submission contact. Draft is prepared;
  not sent.
- **Prior replication:** FAQ says another replication is unlikely if already
  replicated elsewhere. Whether BioModels (non-curated) or Yao & Kim reduced
  model/code triggers that bar is an editorial question.
- **AI policy:** no AI/generative-AI policy was located in the guidelines or
  FAQ. Eligibility of substantial AI assistance is therefore unresolved and
  blocks submission until clarified. Silence is not permission.
- **Affiliation/domain:** independent researcher format is plausible, but
  domain/editor availability should be confirmed. Computational Neuroscience
  is the proposed domain.

## Submission blockers

Editorial clarification of AI eligibility, category/prefix, prior-art bar,
current format/submission route, archive DOI handling, original-author
contact timing, licence and domain/editor. No submission is authorized by
this package.
