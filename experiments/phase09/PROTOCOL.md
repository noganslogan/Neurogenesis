# Prospective register • 19 December 2026 • CA-R0

After software tests, before comparison, fitting, sensitivity runs or atlas. Results concern only the fixed scenarios in evidence/phase09. No thresholds below are estimates of biological importance. A failed numerical gate blocks interpretation for its cell. Archive exceptions. No imputing or fitting to benchmarks. Log all failures.

## E • compatibility
All targets, directions, regions, interventions and criteria in targets.tsv are joint within row. All ratios are relative to own WT. Start acute changes at WT equilibrium and take time mean (trapezoid, 24 uniform intervals over 1200 s at tonic input unless specified). For B4/5/8, first flux is at drive 25 before adaptation, normalized to WT at same drive. Set free inhibitor/Ki=1 (dimensionless competition probe only). B7 recovery uses endpoint. B8 marker is the D terminal. B1/4/5/8 overlap prior knowledge, direction choices or structural inputs, M01 sets scale. B2/3/6/7/9 are external outcomes excluded from parameter selection but known during design. No blinded tests. No justified drug exposure, electrical drive, microdialysis kernel or matched animal cohorts. Score qualitative compatibility only, **all quantitative independent validation blocked**. The agonism proxy increases feedback gain, without ligand dynamics. Nonsignificance isn't equivalence. B8 is an intentionally harsh transfer test. No changes after failures.

## F • conditioning
PFC central differences in log parameters ±0.01, both resting e, both stores, peak e, late gross output and end-recovery stores. SVD numerical rank at relative 1e−5. Joint stress on the same positive inputs independently log-uniform half to double, seed 190926, 48 draws in each region. Report percentiles and rank correlations as design sensitivity only. Calibration noise and likelihood unknown, hence no likelihood confidence intervals.

## G • atlas

Default chronic means newly equilibrated. Acute starts at unchanged WT. Use 900 s drive (25,25) with first 30 s every 1 s, next 870 every 30 s, then 1800 s tonic every 30 s. Initial means first flux, sustained means integral over final 300 drive seconds / duration. D release is gross D terminal alone, N is gross NE. Extracellular DA includes both sources. Recovery is first sampled post-drive time remaining within 5% of own starting stores through end, otherwise censored. Coordination observable C is mean over seconds 1–30 of log((eD/eN)/(initial eD/eN)). Primary H1–9 and H11–12 are PFC, repeat striatum as secondary, H10 both. Straight ratios to corresponding WT. Meet iff conditions below hold, otherwise unsupported in this test. Missing solutions are indeterminate. No significance tests or model selection. H numbers local, unrelated to historical NG-H numbers.

1. H1 activation off maintains both resting e within 5% but changes either late release by ≥20%.
2. H2 DBH ×0.1 raises basal eD ≥10% and lowers basal eN ≥10%.
3. H3 shared TH ×0.85 plus shared VMAT ×0.85 yields ≥5 percentage points more late deficit than sum of single deficits on either same transmitter, singles each within 15%.
4. H4 DBH ×0.1 changes eD ≥10% at rest and disabling co-release halves absolute fractional effect vs its own control.
5. H5 NET capacity ×0.5 alters eD drive peak ≥20% with D parameters intact.
6. H6 shared TH ×0.5 changes late D versus N by ≥10 percentage points apart.
7. H7 both receptor lags ×10 change C by ≥0.2 log units with unchanged capacities.
8. H8 double DA loading and raise leak by the extra resting loading divided by V_D, keeping all states within 1e−6 absolute, change late D by ≥10%.
9. H9 under DBH ×0.1 restore eD via DAT multiplier [0.01,100], within 1%, eN remains ≥20% away.
10. H10 effect of half NET on peak eD differs ≥20 percentage points between regions.
11. H11 under half DAT tune D fire [0.001,20] to eD within 1%, eN within 5%, late D ≥20% lower.
12. H12 half DAT fractional effect on late D differs by ≥10 percentage points with coupling versus all routes disabled, each against own control.

For H9/11 solve only the eD equation by bracketing. Failure to bracket means restoration unsupported in range. Isolated screen at half capacities or twofold loss, K or lag unless arm label specifies otherwise, before combinations. Additional protocols, arms and attribution are descriptive. Constant arbitrary multipliers and seconds are designed stresses, no mapping to firing Hz except B9 sensitivity convention. Mechanistic attribution after scoring must retain original verdicts.
