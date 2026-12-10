# Manuscript revisions required after Phase 1.2

This list combines the Phase 1.1 adversarial review (`ADVERSARIAL_REVIEW.md`) with the Phase 1.2 results (`docs/PHASE_1_2.md`). It lists revisions only. The manuscript itself has **not** been edited. Items marked **[owner]** need Noah Logan's decision or personal verification.

## A. Corrections to the Phase 1.1 review itself

1. **Review M1's proposed Figure 7 wording is falsified.** The review suggested "amplitudes reproduced up to one global release-scale factor". Phase 1.2 E-B shows the factor fails on the unexposed panel D (0/4 peaks; ordering violated). Do not use that wording. Use claim #11–#13 of `CLAIM_EVIDENCE_MATRIX_PHASE_1_2.md` instead.
2. **Review M1 called the timing claim "not established".** Phase 1.2 E-F quantifies it. Rise and KO decay are consistent with a 0.1 s axis unit; non-KO decays are panel-dependent; the frozen criterion is not met. Report it as UNRESOLVED with these numbers.

## B. Major revisions

| # | Revision | Source |
|---|---|---|
| B1 | Replace the four-value headline with the E-A target table: 52 targets, frozen tolerances, status per target. Headline: 25/27 non-calibrated, non-structural targets pass. Say explicitly that this is **not blind** and that the targets are correlated | E-A; matrix #2 |
| B2 | Rewrite the Figure 7 section. Cover: B/C consistent with s = 0.559 (calibrated on 1 point, 6/7 held-out); D fails under s (unexposed); five single-parameter hypotheses all disfavoured; physical cause unresolved. Put the exploratory Vmax × 8 result in a clearly labelled exploratory paragraph or omit it | E-B, E-C, x1 |
| B3 | Remove "peak timing disagrees" as a finding, or replace it with the E-F numbers and the frozen-rule outcome | E-F |
| B4 | Move the 13.78 ratio out of Figure 7. Report it as an inconsistency in the original, forced by the printed vda = 11.4 | I2 |
| B5 | Add an "Inconsistencies in the original specification" table (I1–I7) and the Yao & Kim tyrpool inconsistency (I11) | E-A audit |
| B6 | Add the Yao & Kim cross-implementation result: D1 pass (≤ 1.1 × 10⁻¹²), D2 fail, and that the reduced model misses 2 of 4 p.11 values, which favours the full model. Use this in the novelty paragraph | E-D |
| B7 | Replace "conditional on initial conditions" with the seed-independence result. Quantify cofactor dependence: weak for the p.11 values, strong for bh2/bh4 | review E2/E3; E-E f |
| B8 | Report diagnostic power and identifiability: 5 parameters unconstrained (including product inhibition); rank 22/39 | E-E |
| B9 | Correct the DAT-tg Discussion to match NG-013-C1. Cite Masoud et al. 2015; remove Jones 1998 from that sentence; withdraw "direction not contradicted" | NG-013-C1 |
| B10 | Report A49 (Figure 11 "nine hour") as a frozen-rule failure with its secondary description, and A48 as a pass | E-A |
| B11 | Fix the reproduction command (`PYTHONPATH=.` or `python -m …`) and the empty numbered list. Add the Phase 1.2 commands | review M5 |
| B12 | Make the article self-contained: g_T, g_E, all rate laws (DRR form flagged as inferred), a 39-parameter table, figures. Candidate figures from `results/phase-1.2/figures/`: fig1 (targets), fig2 (Fig 7 cross-validation), fig3 (hypotheses), fig6 (cross-implementation). These are AI-generated drafts; verify before use | review M6 |
| B13 | **[owner]** Decide whether to contact the original authors (ReScience C requires an attempt for any failed component). Updated, specific questions: the Figure 7 B/C release amplitude, the panel D DAT Vmax under Km = 1.6, the time-axis units, and the "factor of 10" | review M7; E-B, x1, E-F |
| B14 | **[owner]** AI-eligibility inquiry to the editors before submission; complete the disclosure (tools and versions, "Muse (Merlin)" identity, which text was AI-drafted, what the owner personally verified) | review M8 |
| B15 | Add a related-work paragraph positioning the paper against Yao & Kim (2025) (a reduction, no full-model code public), citing E-D | review M9; E-D |

## C. Minor revisions

| # | Revision |
|---|---|
| C1 | Add the "[Re]" title prefix (confirm with the editor for a partial replication) |
| C2 | Restore the author / ORCID / affiliation block in the rendered PDF; render math properly |
| C3 | Fix "a curated SBML encoding … non-curated" |
| C4 | Correct significant-figure wording (81 and 59 have 2 s.f.; 98.9 and 11.4 have 3) |
| C5 | Cite BioModels and complete or drop the West dataset citation; add Masoud et al. 2015 |
| C6 | Define or remove internal jargon (Phase numbers, NG IDs) |
| C7 | Report byte-identical outputs across Python 3.12 and 3.13 |
| C8 | Note the archived `seed()` division by zero when the pool rates are zero (variant i), as a known limitation of v0.3.0 (not fixed in the archive) |

## D. Owner verification checklist (additions to review §9)

1. The Masoud et al. 2015 numbers used in NG-013-C1 (36/28/32/30%, 0.67×, 0.54×, 0.28×; n = 3–7), checked against the article.
2. The Yao & Kim §4.1 values (tyrpool 910.61, hva 7.69), checked against the article.
3. The panel D digitized apexes (3.04, 3.15, 3.00, 0.83 µM), checked by eye against the figure.
4. That the frozen protocol commit (`2cc0219`) predates every result file (`git log --diff-filter=A -- results/phase-1.2`).
