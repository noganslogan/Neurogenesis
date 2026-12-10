# Revision response — Phase 1.3

Source commit: `07ae25c7c9176b056087532b2ccc1eef5b931b67`.
Disposition means implemented in the revised manuscript/package unless marked
owner/editor pending. Evidence paths are repository-relative.

## Corrections to adversarial review

| Item | Disposition | Evidence |
|---|---|---|
| A1 global Figure 7 factor wording falsified | Removed; B/C consistency and D failure reported separately | `docs/PHASE_1_2.md` §§3–4; fig7 CSV/JSON |
| A2 timing not established | Replaced with quantitative unresolved timing result | `fig7_timing.csv` |

## Major revisions B1–B15

| Item | Disposition | Evidence |
|---|---|---|
| B1 expanded target headline | Implemented: 52 targets, classifications, 25/27, exposure/correlation, appendix inventory | targets CSV; paper Results/Appendix |
| B2 Figure 7 rewrite | Implemented: fitted s, B/C, D failure, hypotheses, exploratory Vmax×8 quarantined | fig7/exploratory outputs |
| B3 timing | Implemented: rise/KO compatibility, frozen HT10 failure, HT1 rejection | timing CSV |
| B4 13.78 ratio | Moved to basal specification inconsistency I2 | inconsistencies CSV |
| B5 inconsistency table | Implemented I1–I11 with distinctions | inconsistencies CSV |
| B6 Yao & Kim comparison | Implemented D1 pass, D2 fail, reduced/full stores, novelty caveat | ed outputs |
| B7 seed/cofactors | Implemented with scope limits and quantified sensitivity | review E2/E3; ablation/diagnostic |
| B8 diagnostic/identifiability | Implemented ablations, five insensitive parameters, ranks/caveats | ee outputs |
| B9 NG-013-C1 | Implemented Masoud correction; biological agreement removed | PHASE_0_4 §7; ng013 CSV |
| B10 A48/A49 | Implemented pass/fail and secondary descriptors | ea outputs |
| B11 reproduction commands | Implemented module commands and Phase 1.2 list; fresh destinations warned | paper Reproducibility; logs |
| B12 self-contained article | Implemented schematic, feedback/rate laws, nine ODEs, units, 39-parameter table, figures | model.py; parameters.tsv; figure script |
| B13 original-author contact | Draft updated; **owner decision pending; not sent** | AUTHOR_CORRESPONDENCE.md |
| B14 AI eligibility/disclosure | Disclosure completed; editor inquiry drafted; **owner/editor pending** | AI_DISCLOSURE.md; EDITOR_INQUIRY.md |
| B15 Yao & Kim related work | Implemented with distinctness caveat | paper Introduction/Discussion |

## Minor revisions C1–C8

| Item | Disposition |
|---|---|
| C1 [Re] prefix | Added provisionally; editor confirmation pending |
| C2 author block/math PDF | YAML retained; PDF rendered and page-inspected in Phase 1.3 |
| C3 SBML wording | Corrected to non-curated with missing inputs/VMAT difference |
| C4 significant figures | Exact 81/59 = 2 s.f.; 98.9/11.4 = 3 s.f. |
| C5 references | BioModels cited; Masoud added; Salahpour names corrected; unverified West entry dropped from manuscript bibliography |
| C6 internal jargon | Plain-English definitions in article; internal IDs retained only where traceability requires |
| C7 cross-version outputs | Fresh rerun differences recorded; not overstated as byte-identical where floating last digits differ |
| C8 seed division by zero | Disclosed; no-pool outcome not inferred |

## Adversarial-review majors M1–M9

| Item | Disposition |
|---|---|
| M1 Figure 7 misreported | Corrected, superseding global-factor recommendation with panel-D evidence |
| M2 13.78 mislabelled | Corrected to basal inconsistency |
| M3 thin headline/unreported targets | Corrected with scored inventory and diagnostic analysis |
| M4 wrong DAT-tg sources/interpretation | Corrected to Masoud/NG-013-C1 |
| M5 failing command | Corrected to module invocation from repository root |
| M6 not self-contained | Corrected with equations, parameters and figures |
| M7 authors not contacted | Still open; draft only, owner decision required |
| M8 AI eligibility | Still open; editor inquiry draft only |
| M9 Yao & Kim positioning | Corrected with cross-implementation and distinctness caveat |
