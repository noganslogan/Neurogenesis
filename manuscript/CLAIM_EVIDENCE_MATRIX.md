# Claim-to-evidence matrix — Phase 1.3

Status key: **V** verified by fresh execution or direct recomputation in Phase 1.3;
**R** reported in committed Phase 1.2 evidence and arithmetically checked;
**U** unresolved or requiring human/editorial confirmation. Paths are repository-relative.
The Phase 1.0 and Phase 1.2 matrices are preserved separately.

| # | Manuscript claim | Primary evidence | Values / tolerance | Assumptions and limitations | Status |
|---:|---|---|---|---|---|
| 1 | 25/27 non-calibrated, non-structural targets pass | `results/phase-1.2/ea/targets_scored.csv`; `ea_summary.json` | 45/52 overall; failures A19, A49 in this set | Heterogeneous tolerances; prior exposure; correlated targets; two unknown-overlap pterin passes | V |
| 2 | Secondary deduplicated counts 21/23 and 18/20 | Same CSV; criteria stated in paper | Removes qualitative, duplicate, derived and conserved-pair targets; stricter count also partitions/meals | Post hoc sensitivity count, never replaces frozen score | V |
| 3 | Dynamic half-lives and meal ranges | Targets A31–A34, A39–A43 | Values in paper; T1/T2/T3 as labelled | Protocol mappings assumed; shared protocols | V |
| 4 | Four genotype stores; max deviation 0.489365% across four only | A44–A47; archived reconstruction CSV | 98.907, 80.966, 59.289, 11.434 µM | WT calibrated; printed precision limits evidence | V |
| 5 | A19 and A49 fail frozen criteria | A19, A49; `a49_secondary.json` | 11.3278%; t90 4.7612 h | A19 printed approximation; A49 prose operationalization ambiguous | V |
| 6 | Figure 7 B/C consistency except C-KO; D fails under fitted s | `fig7_peaks_by_hypothesis.csv`; digitized readings | s=0.558939; 6/7 B/C, 6/11 overall, D 0/4 | Digitization not ground truth; B/C exposed, D unexposed | V |
| 7 | Five one-parameter hypotheses disfavoured | `fig7_summary.json` | Passes/RMS/orderings in paper | Combinations and panel-specific conventions not excluded | V |
| 8 | Timing unresolved; 0.1 s compatibility secondary | `fig7_timing.csv` | Rise 9.2–13.5; KO decay 9.90–10.01; k=8.88, 4/12 within ±30% of k | Coarse pixels; amended digitizer | V |
| 9 | Vmax×8 panel-D improvement | `exploratory/x1_fig7d.csv` | Errors 0.52/0.37/0.04/0.78% | Post hoc; incompatible jointly with B/C factor; timing not fixed | V |
| 10 | Specification inconsistencies I1–I11 | `ea/inconsistencies.csv`; original article | Derivations in Table 3 | Distinguish contradictions, approximations, typos, choices; I11 needs confirmation | V/R |
| 11 | Yao & Kim shared rate laws agree ≤1.1e-12 | `ed/d1_reduced_cross_implementation.csv` | Four DAT levels, autoreceptors on/off | Tyr/BH4 clamped; four shared states; Octave not rerun in Phase 1.3 environment | R |
| 12 | Yao & Kim reduced/full criterion fails | `ed/d2_reduced_vs_full.csv` | 99.99055412159016% (unrounded, Phase 1.5 verified) vs 99.9% ±0.05 pp | Their unpublished full value may differ | R |
| 13 | Reduced stores miss two printed rounding intervals; full rounds to four | D2 CSV plus A44–A47 printed precision | Reduced 98.79/80.96/59.42/11.51 µM | Evidence about retained states, not proof of original code | V |
| 14 | Ablation scores and no-pool compute failure | `ee/ablation_matrix.csv`; `ee_summary.json` | Denominator 51 quantitative targets; B/C denominator 8 incl. fitted peak | Gross vs net losses; pixel-tolerance script inconsistency immaterial; fresh rerun recorded separately | V/R |
| 15 | Five parameters locally unconstrained at ±10% | `ee/diagnostic_power.csv` | K_i,C, K_DRR,BH4, V_cat, K_cat, k_hva | Only loss of previously passing targets counted | V |
| 16 | Jacobian ranks 25/39 and conservative 22/39 | `ee/jacobian_loglog.csv`; `rank_conservative.json` | Threshold 1e-3; 17 conservative null directions | Threshold/row-selection sensitive; not global identifiability | V |
| 17 | Seed sensitivity limited; pterin/cofactor dependence | Review E2/E3 logs; ablation f; diagnostic rows | 20 seeds; discrete pterin totals; cofactor ranges in text | Vda-focused, Phase 1.1 experiments; full headline cofactor sensitivity not computed | R |
| 18 | Masoud normalizations and corrected interpretation | `ng013/per_terminal_normalisation.csv`; Masoud et al. 2015 PMC4505366 | Tissue 1.05/0.93/0.99/0.96×; blockade release 0.75–0.84×; model 1.222× | Terminal density unmeasured; owner must verify source numbers | V/U |
| 19 | 42 archived tests pass | Fresh Phase 1.3 log `manuscript/phase13-logs/test-suite.log` | 42/42, exit 0 | Internal consistency only; later analyses have separate evidence | V |
| 20 | Model directory unchanged from v0.3.0 | `git diff v0.3.0 -- neurogenesis` | Empty diff | Does not prove original authors used same code | V |
| 21 | Clean-clone Phase 1.2 rerun | Phase 1.2 report §12; fresh Phase 1.3 rerun logs | Earlier assertion byte-identical for listed CSVs; fresh rerun differences only floating last digits/manifests/figure bytes for completed modules | Earlier logs not committed; ablation and Octave status recorded separately | V/U |
| 22 | No biological validation or clinical claim | Scope of all experiments | No held-out biological scoring | Tissue data confounded; no disease inference | V |
| 23 | Journal eligibility, AI policy, category/prefix | Current guidelines and FAQ, accessed 2026-12-10 | No AI policy located; format sources conflict in places | Editorial clarification required | U |
| 24 | Funding/conflicts and owner attestations | Owner checklist | Not declared | Noah must confirm | U |
