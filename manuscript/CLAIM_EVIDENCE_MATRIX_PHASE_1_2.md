# Claim-to-evidence matrix — updated after Phase 1.2

This matrix supersedes `CLAIM_EVIDENCE_MATRIX.md` (Phase 1.0) for any manuscript revision. The Phase 1.0 file is preserved unchanged. All evidence paths are on branch `publication/phase-1.2`. Status labels follow `experiments/phase12/PROTOCOL.md` §1. Results are AI-generated and require owner verification (`manuscript/ADVERSARIAL_REVIEW.md` §9).

| # | Claim (proposed manuscript wording) | Evidence | Status | Phase 1.0 wording it replaces |
|---|---|---|---|---|
| 1 | The reconstruction reproduces the four p.11 vesicular stores within printed rounding (98.907, 80.966, 59.289, 11.434 µM) | `results/phase-0.3/reconstruction_check.csv`; Phase 1.2 E-A A44–A47 | 3 HELD-OUT (exposed) + 1 CALIBRATED (WT) | "Replicated, max dev 0.489%" (keep the number, add the calibration status) |
| 2 | 25 of 27 non-calibrated, non-structural printed targets pass prespecified tolerances | `results/phase-1.2/ea/targets_scored.csv`, `ea_summary.json` | HELD-OUT (mostly exposed; not blind; correlated) | *new* (replaces "only four values replicated") |
| 3 | α-MT eda half-lives 159.6 / 36.9 min against printed 2 h 40 min / 37 min | E-A A39, A40 | HELD-OUT (exposed) | *new* |
| 4 | Bolus half-lives 0.0670 / 6.10 s against .067 / ≈ 6 s (ratio 90.9 against ≈ 90) | E-A A41–A43 | HELD-OUT (exposed) | *new* |
| 5 | Meal-driven TH ranges 23.46–28.02 (no SI) and 26.72–28.03 (SI) against 23.5–28 / 27–28 | E-A A31–A34 | HELD-OUT (archived; meal windows assumed) | *new* |
| 6 | Figure 1 concentrations and fluxes reproduced within printed rounding | E-A A01–A18 | Mixed: held-out, calibrated, structural (per row) | partly *new* |
| 7 | The equilibrium is independent of the initial vector on the pterin-conservation surface; the DAT-tg value constrains the pterin total to between 340 and 380 µM (both bounds fail) | Review E3 (`manuscript/review-evidence/logs/e3.log`) | STRUCTURAL / exploratory (Phase 1.1) | "conditional on initial conditions" (overstated) |
| 8 | Dependence on the Yao & Kim cofactors is weak for the p.11 values (≤ 0.6% over 100/10–1000/1) but strong for the bh2/bh4 split | Review E2; Phase 1.2 E-E variant f | Exploratory / structural | "conditional on a 2025 source" (unquantified) |
| 9 | The rate laws shared with Yao & Kim's independent MATLAB code agree to ≤ 1.1 × 10⁻¹² (4 DAT levels × autoreceptors on/off) | `results/phase-1.2/ed/d1_reduced_cross_implementation.csv` | Cross-implementation (code-level) | *new* |
| 10 | Yao & Kim's "reduced vda = 99.9% of full" is not matched (99.991% against Neurogenesis full) | `ed/d2_reduced_vs_full.csv` | UNRESOLVED | *new* |
| 11 | Panels B and C peak amplitudes are jointly consistent with one release-amplitude factor s = 0.559 fitted on WT-B (6 of 7 held-out peaks; C-KO +56%) | `results/phase-1.2/fig7/fig7_peaks_by_hypothesis.csv` | CALIBRATED (1 point) + HELD-OUT (exposed) | "Fig 7 unresolved; causes not discriminated" |
| 12 | That factor **fails** on panel D (0/4; −41% to −53%), which was not simulated before its readings were frozen | same; `digitize/fig7_digitized.csv` | HELD-OUT (unexposed): **negative** | *new*. Do **not** use the review's proposed "up to one global factor" wording |
| 13 | None of five single-parameter explanations (amplitude, width, read-out gain, extracellular volume, Km) explains Figure 7; pulse width and read-out gain cannot reproduce Best's stated panel C ordering | `fig7/fig7_summary.json` | UNRESOLVED / negative | "pulse-width … mapping could not be discriminated" |
| 14 | (Exploratory only) Panel D matches within 1% at the printed amplitude if Vmax scales with Km | `exploratory/x1_fig7d.csv` | EXPLORATORY: post hoc; not citable as support | *new*; may be listed as a question to the original authors |
| 15 | The Figure 7 time axis is consistent with units of 0.1 s for rise and KO decay, but the frozen timing criterion is not met | `fig7/fig7_timing.csv` | UNRESOLVED (frozen rule); secondary observation | "disagree in … peak timing" (unsupported) |
| 16 | The 13.78 DAT-null/WT ratio is the basal steady-state ratio, forced to ≈ 13.7 by Best's own printed vda = 11.4 | `ea/inconsistencies.csv` I2; E-A A35 | STRUCTURAL (inconsistency in the original) | "DAT-null/WT peak ratio 13.78 vs ≈ 10" (mislabelled) |
| 17 | Original-paper inconsistencies: substrate-normalisation prose (I1), V_TYRin 244 (I3), tyrpool "10×" (I4), HVA "15 hr" (I5), unit misprints (I6) | `ea/inconsistencies.csv` | STRUCTURAL | *new* ("obstacles encountered") |
| 18 | The printed 0.56/(1+tyr/K_i) form, not the prose normalisation, is what reproduces Best's outputs, and Yao & Kim's code implements the same form | I1; E-E variant d; `yaokim/yaokim_rate_functions_extract.m` | STRUCTURAL + cross-implementation | in parameter notes only |
| 19 | K_TH,bh4 = 60 (not the literature 13) reproduces Best's Figure 1 (6/6 against 2/6) | I7 | STRUCTURAL / variant | "unexplained model choice" |
| 20 | Figure 11: eda ×3.05 on the 5 → 15 Hz step (passes "triples"); vda t90 = 4.76 h fails the frozen "nine hour" reading (t99 = 9.8 h) | E-A A48, A49; `ea/a49_secondary.json` | HELD-OUT (unexposed): 1 pass, 1 fail | *new* |
| 21 | Product inhibition (K_i,C), K_DRR,bh4, extracellular catabolism and k_hva are not constrained by any printed number | `ee/diagnostic_power.csv` | STRUCTURAL limitation | partially in NG-005 |
| 22 | Local identifiability: rank 22/39 (conservative), 17 null directions with the expanded targets | `ee/rank_conservative.json` | Computational finding | NG-005 ("≥ 31 null directions, 8 summaries") — update |
| 23 | Whole-tissue DAT-tg data cannot test the per-terminal store; per-terminal release under blockade disagrees in direction | NG-013-C1; `ng013/per_terminal_normalisation.csv` | Correction | "direction not contradicted; ≈ 20% gap" (withdrawn) |
| 24 | 42/42 tests pass; outputs byte-identical across Python 3.12/3.13 | Review §5.2 | Verification | keep |
| 25 | No biological validation; no disease or clinical claim | — | Scope | keep |
