# Replication and verification coverage — Phase 1.5 (updated from Phase 1.3)

| Original output / analysis | Status | Evidence |
|---|---|---|
| 52 printed targets | 45 pass, 7 fail; 25/27 non-calibrated/non-structural pass (conditional, non-blind: 20/21 previously exposed, 4/4 archived-unseen, 1/2 genuinely unexposed; stricter dedup 18/20) | `results/phase-1.2/ea/targets_scored.csv` |
| Figure 1 states/fluxes | Mixed calibrated, structural and held-out outcomes; see target appendix | A01–A18 |
| Meal TH ranges | 4/4 archived-unseen targets pass | A31–A34 |
| Alpha-MT and bolus half-lives | Pass under frozen rules | A39–A43 |
| Genotype vesicular stores | All round to printed values; WT calibrated | A44–A47 |
| Figure 11 step | A48 pass; A49 frozen-rule fail | A48–A49, secondary JSON |
| Figure 7 B/C peaks | 6/7 unfitted pass under one fitted amplitude; C-KO fails | `results/phase-1.2/fig7/` |
| Figure 7 D peaks | 0/4 under B/C factor; ordering wrong; unexposed | Same |
| Figure 7 timing | Unresolved under frozen rule | `fig7_timing.csv` |
| Yao & Kim shared rate laws | Agreement ≤1.1e-12 at clamped equilibria | `results/phase-1.2/ed/` |
| Yao & Kim reduced/full ratio | Frozen criterion fails; unrounded 99.99055412159016% vs 99.85–99.95% band | `results/phase-1.2/ed/d2_reduced_vs_full.csv` |
| Structural ablations | Scores reported; no-pool compute failure preserved | `results/phase-1.2/ee/` |
| Whole-tissue DAT-tg comparison | Directionally untested for store; blockade release direction disagrees | NG-013-C1 |
| Held-out biological validation | Not achieved / not claimed | No qualifying dataset scored |
| Archived software tests | 42/42 fresh Phase 1.5 run | `manuscript/phase15-logs/test-suite.log` |
| Human peer review | None yet | AI review is not human peer review |

| Human verification by Noah | NOT yet occurred | `manuscript/HUMAN_VERIFICATION_GUIDE.md` |
| Supplementary archive (separate DOI) | Prepared, NOT deposited | `manuscript/SUPPLEMENTARY_ARCHIVE_MANIFEST.md` |
