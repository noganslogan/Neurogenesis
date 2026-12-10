# Correspondence updates — Phase 1.5 drafts

> **DRAFT — NOT SENT.** Neither letter below has been sent, in this or any
> earlier version. Sending either requires Noah Logan's explicit approval,
> per the standing instruction in the Phase 1.3 drafts
> (`manuscript/AUTHOR_CORRESPONDENCE.md`, `manuscript/EDITOR_INQUIRY.md`),
> on which these updates are based. No editor has accepted, assessed, or
> approved this project; no original author has been contacted; no
> endorsement by anyone is claimed or implied. Funding/conflicts are not
> stated because Noah has not yet declared them — do not add a declaration
> to either letter by inference.
>
> Contact details are taken **only** from the existing repo draft, which
> records them as verified from primary/institutional sources on
> 2026-12-10 where available: Janet A. Best, Ohio State Mathematics,
> best.82@osu.edu; H. Frederik Nijhout, Duke Biology, hfn@duke.edu.
> Michael C. Reed's historical Duke address in that draft is
> reed@math.duke.edu, but his current status/address **must be
> re-verified through Duke before any send**. Do not use any address
> without checking it immediately beforehand. No editor address is given
> in the existing drafts, so none is invented here — the editor letter is
> addressed generically until Noah chooses a route/address from the
> journal's own pages.
>
> What changed from the Phase 1.3 drafts: the qualified counts now include
> the secondary deduplicated counts (21/23; stricter 18/20) alongside
> 45/52 and 25/27; the Figure 7 panel-D Vmax question is stated with its
> exploratory numbers and explicitly labelled post hoc; the AI-eligibility
> question to the editors is sharpened (disclosure content, metadata, and
> whether substantial AI assistance is disqualifying regardless of
> disclosure); and both letters state plainly that human/owner
> verification is still pending, so nobody is misled about the state of
> the work. The science itself is unchanged from Phase 1.2/1.3.

---

## Letter 1 — Original researchers (Best, Nijhout, Reed)

**DRAFT — NOT SENT.** Sending requires Noah Logan's explicit approval and
re-verification of all addresses immediately beforehand (Reed's in
particular; see header).

Subject: Independent reconstruction of your 2009 dopamine homeostasis
model — clarification questions

Dear Professors Best, Nijhout and Reed,

I am an independent researcher in Ohio. I directed Neurogenesis, an open
Python reconstruction of your 2009 nine-state dopamine homeostasis model
(Best, Nijhout & Reed, *Theoretical Biology and Medical Modelling* 6, 21,
2009). Your original code was not recovered, so the model was
re-implemented independently from the printed specification. The archived
v0.3.0 software is at doi:10.5281/zenodo.25034987; that archive contains
the reference reconstruction and an initial equilibrium check only — the
analyses summarised below are later work and are not in that DOI.

In brief, and with the qualifications stated because they matter: we
scored 52 printed numerical or qualitative targets under tolerances fixed
before scoring, and 45 passed. Of the 27 targets classified as neither
calibration targets nor algebraic consequences of other printed numbers,
25 passed — conditional on two inputs absent from the 2009 paper (fixed
NADPH/NADP concentrations taken from Yao & Kim 2025) and on a conserved
pterin total inferred from your Figure 1. That 25/27 is not an accuracy
percentage and not a count of independent validations: most targets had
been examined before the scoring protocol was frozen, some targets are
duplicates or share protocols, and two passing pterin values may overlap
unknown cofactor calibration. Secondary deduplicated counts, reported as
sensitivity analyses rather than replacements for the frozen score, are
21 of 23, and 18 of 20 under a stricter deduplication. The four genotype
vesicular stores (p. 11) are reproduced with a maximum absolute relative
deviation of 0.489365% across those four values only. Figure 7 was not
reproduced as printed: a single release-amplitude factor (s = 0.559)
fitted to the wild-type panel-B peak is consistent with six of seven
unfitted panel-B/C peaks, but fails all four panel-D peaks, whose
readings were frozen before simulation, and five one-parameter
explanations were all disfavoured under the frozen rules.

I am writing to ask, without any implication of error beyond the specific
printed inconsistencies documented in the draft manuscript (several of
which read as approximations or unit misprints rather than substantive
errors, and none of which suggests anything about how the work was
conducted), whether you can clarify:

1. Does any original computational code, solver configuration, initial
   state vector or raw simulation output survive, and could it be shared?
2. What fixed NADPH/NADP concentrations and pterin total/initial
   conditions were used?
3. For Figure 7 panels B/C, what release amplitude/protocol convention
   maps the printed stimulation to the model's fractional release term?
   (Our fitted factor is s = 0.559 relative to the printed protocol.)
4. **For panel D specifically:** when DAT Km was increased to 1.6 µM, was
   DAT Vmax also rescaled — for example multiplied by eight, so as to
   preserve the linear uptake slope Vmax/Km? I ask because of a
   post hoc exploratory check on our side, which I want to label
   honestly as hypothesis-generating rather than evidence: with the
   printed release amplitude and Vmax × 8, our panel-D peaks agree with
   the digitized printed peaks to +0.5%, +0.4%, 0.0% and +0.8%, and the
   genotype ordering you state holds; with the panel-B/C factor they fail
   by −41% to −57%. This variant was chosen after seeing the panel-D
   failure, so it proves nothing on its own — but it is a specific
   question only the original simulation settings can settle, and your
   answer either way would resolve it.
5. What are the Figure 7 time-axis units and pulse timing conventions?
   (Our timing analysis was unresolved under its frozen rule; rise times
   and knockout decays are compatible with 0.1 s units, but we do not
   claim that as established.)
6. How should the printed statement that basal extracellular dopamine
   rises tenfold at DAT zero be reconciled with the printed vesicular
   store, which implies about 13.7-fold under the printed balances?
7. What estimation procedure produced the starred capacity parameters,
   and was K_TH,BH4 = 60 µM intentional despite the literature value
   13 µM? (In our reconstruction K = 60 passes the Figure 1 targets and
   K = 13 largely does not, so the printed model value appears to be the
   one that was computed with.)

Two disclosures, so you can judge the work for what it is. First, the
project was human-directed and substantially AI-assisted in
implementation, analysis and drafting; this is disclosed in the software
and the manuscript, AI tools are not authors, and AI-assisted review is
not presented as independent human peer review. Second, my own complete
owner verification of the results is still in progress, and the
manuscript has not been submitted anywhere; if any number above changes
under that verification, I would correct it before relying on your reply.

I would gratefully acknowledge any clarification, and I can share the
draft manuscript and the discrepancy analyses if that would be useful.
There is no deadline on my side, and I understand completely if the
original materials no longer exist.

With appreciation,

Noah Logan
Independent Researcher, Ohio, United States
ORCID 0009-0000-4737-2555

---

## Letter 2 — ReScience C editors

**DRAFT — NOT SENT.** Sending requires Noah Logan's explicit approval. No
editor has accepted or assessed this project, and nothing in this letter
should be read as claiming editorial approval, encouragement, or prior
contact. Addressee/route to be taken from the journal's own pages at send
time; none is recorded in the existing drafts and none is invented here.

Subject: Pre-submission eligibility questions — partial replication with
substantial AI assistance

Dear ReScience C editors,

I am preparing a possible Replication article, "[Re] Computational
Reconstruction and Partial Replication of the Best, Nijhout and Reed
(2009) Model of Dopamine Homeostasis." I independently re-implemented the
full nine-state model in Python; the original code was not recovered.
Under tolerances fixed before scoring, 45 of 52 printed targets passed,
including 25 of 27 targets classified as neither calibration targets nor
structural/algebraic consequences — conditional on NADPH/NADP values from
Yao & Kim (2025) and an inferred pterin total, with most targets examined
before the protocol froze (so not blind, and not an accuracy percentage;
secondary deduplicated counts are 21/23 and, stricter, 18/20). Figure 7
was not reproduced as printed: panels B/C are largely consistent with one
fitted release-amplitude factor, but the previously unsimulated panel D
fails under that factor, and a post hoc exploratory variant (DAT Vmax
rescaled ×8 alongside the panel-D Km change) is reported only as a
question for the original authors, not as evidence. The archived v0.3.0
software has DOI 10.5281/zenodo.25034987; the target inventory and later
analyses are not in that archive, and a separate supplementary archive is
proposed but not deposited. My own complete owner verification is still
pending, and qualified human review has not yet occurred; I am asking
these questions before formal submission so that eligibility and format
are clear first.

Please advise:

1. Is this appropriately a `[Re]` Replication (partial), `[Rp]`, `[¬Re]`,
   or a Letter?
2. Do the non-curated BioModels encoding (2015) or Yao & Kim's reduced
   model/code count as prior replication barring consideration?
3. **AI assistance.** What is the journal's policy on substantial
   human-directed AI assistance in code, experimental design, analysis,
   review and drafting? The sole human author originated and directed the
   work and made the research and publication decisions; AI tools
   contributed most of the coding and much of the analysis, review and
   writing, and this is disclosed in the manuscript, including which
   roles were AI-performed and the fact that AI-assisted review is not
   independent human peer review. I could not locate an AI policy in the
   guidelines/FAQ I accessed (10 December 2026). Specifically: (a) is
   work with this degree of AI assistance eligible at all, or is it
   disqualifying regardless of disclosure? (b) If eligible, is disclosure
   of the kind described sufficient, and what exact wording, placement
   and metadata are required? (c) Are there requirements about the human
   author's personal verification of results that I should complete and
   document before submitting?
4. Is Markdown/YAML with `paper.bib` the current required source format,
   notwithstanding older FAQ/template references to LaTeX? Must the
   article live at repository root or may it remain under `manuscript/`?
5. Should the existing v0.3.0 Zenodo DOI be reused, or should a new
   archive/version be created for the article and later analyses at
   acceptance? (Our current intention, subject to your guidance, is a
   separate supplementary archive linked to v0.3.0 as the prior
   software release, explicitly not redescribing v0.3.0 as containing
   the later analyses.)
6. Must the original authors be contacted before submission because one
   component (Figure 7, panel D in particular) failed, or does the
   journal contact them during review/failure assessment? We have a
   draft clarification letter, not sent, including a specific question
   about whether DAT Vmax was rescaled in the panel-D simulations.
7. Please confirm the article licence (CC BY 4.0?) and that
   BSD-3-Clause code is acceptable, noting that third-party materials in
   the repository retain their own terms (Best et al. 2009 PDF, CC BY 2.0,
   kept intact; BioModels SBML and West et al. data, CC0; an extracted
   Yao & Kim rate-function file under their BSD-3-Clause licence), and
   that Figure 7A underlying panel material whose permissions were not
   established is not used or distributed separately.
8. Is Computational Neuroscience the appropriate domain, and is an editor
   available or should a guest editor be proposed?

Thank you for guidance. I will not submit until eligibility and format
are clear.

Noah Logan
Independent Researcher, Ohio, United States
ORCID 0009-0000-4737-2555

---

## Handling notes (not part of either letter)

- Both letters remain **drafts — not sent** until Noah explicitly
  approves sending, chooses timing/order (authors first vs editors
  first is an open decision in the owner checklist), and addresses are
  re-verified immediately beforehand.
- If owner verification (§9 template in `HUMAN_VERIFICATION_GUIDE.md`)
  changes any number, both letters must be updated before sending; the
  author letter already flags this possibility honestly.
- Funding/conflicts language must come from Noah's own declaration when
  he makes it; neither letter asserts one, and neither should be sent
  with an invented declaration added.
- Do not add co-authors, affiliations, endorsements, or editorial
  encouragement that do not exist. AI tools are not authors in either
  letter's framing, consistent with `manuscript/AI_DISCLOSURE.md`.
