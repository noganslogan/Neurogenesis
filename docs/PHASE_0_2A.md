# Phase 0.2A findings • 5 December 2026

**Decision.** Retain Best's reference and original parameters. The two intact-WT Figure 7 amplitude fits reproduce, with an unidentified physical cause. Recovery sensitivity is strongly conditional on resting storage. The proposed instantaneous NG-H1 law fails the joint preregistered tests throughout the tested grid. Its biochemical interpretation remains unvalidated.

[Reproduction commands](../experiments/phase02a/README.md) · [Frozen predictions](../experiments/phase02a/PREREGISTRATION.md) · [Literature, independent measurements and competing evidence](PHASE_0_2A_LITERATURE.md) · [All numerical results](../results/phase-0.2A/)

## Figure 7

WT B alone gives a drive factor of 0.558939 and predicts C at 0.139780 µM (raster 0.138525). C alone gives 0.555080 and predicts B at 2.714631 µM (raster 2.736111). One-pixel apex intervals overlap at 0.55644–0.55760. These are resolution checks, not statistical confidence intervals. The shared log-residual fit is 0.556747. Baseline, fitted and held-out scores for every genotype and duration are in figure7_peaks.csv.

| Panel | Published TG / WT / HET / KO (µM) | Shared-drive peaks (µM) |
|---|---|---|
| B | 3.153 / 2.736 / 2.139 / 0.500 | 3.159 / 2.724 / 2.131 / 0.487 |
| C | 0.1205 / 0.1385 / 0.1508 / 0.0475 | 0.1214 / 0.1391 / 0.1507 / 0.0738 |
| D, equilibrated | 3.049 / 3.163 / 3.016 / 0.848 | 1.589 / 1.570 / 1.417 / 0.487 |

B/C WT peak ratio improves from 16.97 to 19.59 (digitized 19.75). At half drive, the three intact B/C ratios are 26.49, 19.90 and 14.26 versus 26.17, 19.75 and 14.18. Halving duration changes the low-drive ordering. In C KO the absolute shared-fit error is +0.02626 µM, but the excess error is −0.00041 µM after subtracting the measured raster baseline from the raster apex and modeled baseline from the simulation. That is smaller than one vertical pixel. Intact B prestimulus blue pixels are often absent; assumed zero is limited by pixel resolution. Two coordinates contribute uncertainty to each interval time, roughly two pixels before line thickness and threshold effects. KO half-decay is about ten times longer on the printed time scale. Intact C decay intervals are short, with ratios from about 15 to 38 for the shared fit. A universal conversion is unsupported.

The donor-volume alternative matched B WT with Ve/Vc=2.715 and predicted C WT at 0.14237, but reversed B's TG/WT order. A B-trained observation gain of 0.5285 retains the incorrect C ordering. Jointly fitting drive and volume to both WT peaks gave 0.318 and 0.401; moving the C apex by one pixel raised those values to 0.480 and 0.751. The local Jacobian condition number was 518 at the central solution. Thus the genotype comparisons discriminate these specific implementations while the physical origin remains unidentified. Acute and equilibrated D at Km=1.6 µM both fail WT>TG and WT>HET as a joint condition with shared drive. Panel D is a separate adverse test.

![Figure 7 peak comparisons](../results/phase-0.2A/figure7.png)

## Vesicular recovery

After 1 h at triple tonic drive, the reference loses 12.269 µM from a baseline of 80.966. First crossings occur at 0.231, 0.553, 1.127 and 1.907 h for 25%, 50%, 75% and 90%. Central log steps of 0.005 give half-time elasticities +1.909 (loading) and −1.846 (leak). At 0.5 they give +1.825 and −1.771. Imposing the same 5 µM deficit gives +1.964 and −1.931 locally. Thus differing depletion depth alone does not explain the result.

Holding both baseline storage and the 5 µM deficit fixed changes the conclusion. Scaling loading by 0.5, 1 and 2 while compensating leak gives half-times 0.548, 0.540 and 0.536 h. Peak refill rates increase from 102.5 to 410 µM/h. A large early refill rate can coexist with slow late restoration. Holding the loading/leak ratio fixed instead gives half-times 0.523, 0.540 and 0.550 h. Absolute rates still matter. Matching baseline requires a compensating second intervention, so this experiment cannot isolate a pure effect of loading alone. The 12 duration/drive combinations and checkpoint concentrations, synthesis and extracellular recovery are in recovery.csv. No physiological rate distribution is inferred.

![Recovery controls](../results/phase-0.2A/recovery.png)

## NG-H1 falsification

There is no defensible quantitative mapping from Masoud's tissue FSCV reduction to single-terminal storage. No k was fitted. We executed the eight preregistered k values, 279 equilibrium-based scenarios, 460 scalar roots including unstable states and 87 alternative-start/solver records. Non-equilibrating or unscorable cases are recorded separately. The 501-point scalar sign-change search can miss tangent or very narrow branches. Negative values near 10⁻⁸⁵ nM on extinct branches represent numerical roundoff.

| Prediction | Result |
|---|---|
| P1, lower TG and KO stores | At k=0.5 it holds numerically, but the TG hits zero effective capacity and near-zero extracellular DA. This also conflicts with the observed nonzero basal signal. |
| P2, interior storage maximum | Only k=0.5 meets the grid test with finite neighbors and endpoints. Its high-DAT side collapses onto the zero floor. Apparent peaks at k=0.1 and 0.25 border missing equilibria and cannot qualify. |
| P3, reference WT equilibrium and dynamic targets | Fixed-point residual is below 1e-8 µM/h for every k. At 0.05 the TH-block half-time shifts from 159.565 to 164.420 min, at 0.5 to 223.415 min. At k≥1 the nominal WT fixed point is linearly unstable on the conserved plane. Bolus clearance and short WT peaks alone would miss the failure. |
| P4, disproportionate high-DAT recovery delay | At k=0.05 and 0.1 the high/low half-time ratio is 0.897 and 0.783 times its k=0 counterpart, opposite the predicted change. Higher k cases lack a defined nominal contrast. The full factorial results include separate MAT/leak effects. |

The coupling instantaneously modifies forward transport, even during a 300 ms pulse, and boosts capacity when cytosolic loss falls. Flux has units µM/h and the normalized ratio is dimensionless. Below the floor, forward transport vanishes. Before clipping, at WT the slope of forward transport against cytosolic concentration changes sign when k exceeds mat_k/(mat_k+cWT), approximately 0.531. This algebra explains why a nominally regulatory cost can create positive feedback and unstable equilibria. The finite scans do not prove absence of other behaviors for all real k.

The slow-adaptation comparator freezes each equilibrium's effective capacity during stimulation. It shares the equilibrium by construction while giving a different transient mechanism. A constant 50% TG MAT reduction yields 64.05 µM storage versus WT 80.97, without flux feedback. A terminal-density observation multiplier can reduce a tissue signal without reducing storage in survivors. Those alternatives and the tissue measurements leave k unidentified. Direct paired functional vesicular uptake, terminal counts, catabolic flux, and per-terminal recovery trajectories are needed to separate them. No validation of instantaneous VMAT2 expression changes or biological discovery follows from this scan.

![NG-H1 branches and WT benchmark](../results/phase-0.2A/h1.png)

## Audit

Starting revision fd62311, external protocol freeze 070d72d and unchanged-model score 8827cd2 precede the H1 implementation. Baseline 16/16 and expanded 21/21 tests passed locally. Initial failures, the interrupted integration and the original console summary are retained. The original maximum screen allowed a missing endpoint or neighbor through a floating-point maximum. The corrected score recomputed from the saved scenarios explicitly requires finite comparisons; h1_predictions.csv supersedes h1.log for P2. Independent dynamic biological validation, original MATLAB and plotting conventions, matched catabolic-flux bounds and the owner’s license decision remain open.
