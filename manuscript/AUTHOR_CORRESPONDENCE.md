# Draft correspondence to the original authors

**STATUS: DRAFT — NOT SENT. Sending requires Noah Logan's explicit
approval. No email addresses are given here because current contact
details were not verified in this session; do not invent them. Suggested
routes (to verify at sending time): the corresponding-author address
printed in Best, Nijhout & Reed (2009) itself, or the authors'
institutional pages (Reed — Duke University mathematics; Nijhout — Duke
University biology; Best — at publication, associated with the same
project). Verify each address immediately before any approved send.**

---

Subject: Independent reconstruction of your 2009 dopamine homeostasis
model — request for clarification on four points

Dear Professors Best, Nijhout and Reed,

I am an independent researcher in Ohio. Over the past year I directed a
project (Neurogenesis) that re-implemented, from the printed article
alone, the nine-state dopamine homeostasis model from your 2009 paper
"Homeostatic mechanisms in dopamine synthesis and release: a mathematical
model" (Theoretical Biology and Medical Modelling 6:21). The
reconstruction and a forthcoming replication manuscript are fully
crediting your work; the software is openly archived
(doi:10.5281/zenodo.25034987).

Writing in Python, we were able to reproduce the four vesicular dopamine
equilibrium values printed on page 11 (DAT-tg, wild type, DAT+/− and
DAT−/−) to within 0.49% of the printed values. We were not able to
reproduce the Figure 7 stimulation transients, and several specification
details could not be recovered from the article. I am writing to ask
whether any of the following survive and could be shared, in any form:

1. **Original computational code** (we understand it was MATLAB) or any
   surviving simulation scripts, even partial or unpolished.
2. **Stimulation protocols for Figure 7**: pulse widths, amplitudes, and
   how electrical stimulation was mapped onto the model's release term —
   in particular whether the 300 ms or 150 ms interpretation is correct,
   and what observation volume/geometry the extracellular trace assumes.
3. **Parameter definitions**: the estimation procedure for the starred
   capacity parameters in Table 2, and the intended value of the TH
   BH4 constant (the table's model value is 60 µM while the literature
   column suggests 13 µM).
4. **Initial conditions**: the initial state vector used for the
   equilibrium calculations, and the fixed NADPH/NADP concentrations
   assumed (the article does not specify them; we provisionally adopted
   values from Yao & Kim, 2025).

Any clarification would be gratefully acknowledged in the manuscript,
and I am happy to share our reconstruction, our discrepancy analyses and
draft text. I also want to be transparent that the project was
human-directed but substantially AI-assisted in implementation; that is
disclosed in the software archive and will be disclosed in the
manuscript.

Thank you for the original work, and for any time you can give this.

With appreciation,
Noah Logan
Independent Researcher, Ohio, United States
ORCID: 0009-0000-4737-2555
