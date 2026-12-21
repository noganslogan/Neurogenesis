# A DAT-gain arm rejected NG-H4 through a store-size effect that DAT and TH share, while the late DAT-route fade held in all 22 parameter variants

10 December 2026. Stage A3 of the owner's draft hypothesis, on the DAT lead that Stage A produced as a by-product ([audit](PHASE_0_5_A3_AUDIT.md)). The [protocol](../experiments/phase05a3/PROTOCOL.md) was frozen at 1c0ceea before any lesion, arm, block, variant or schedule was integrated. Its 22 claims were scored once, as frozen, and the scorer outputs were committed at 445f5df: 16 met and 6 not met. The decision table gave **rejected**, registry status "Falsified hypothesis (tested variant: chronic DAT-capacity lesion)", because C2 was not met.

Everything here is a property of the Best (2009) equations in one adult terminal under hypothetical drive schedules, with DAT capacity as a dimensionless parameter. It is verification of the model's own equations. It is not publication reproduction and not independent biological validation. There is no iron in the model, no development, no noradrenergic half and no biological data scored. No clinical or human comparison was made, because AGENTS.md puts clinical applicability outside project scope, and nothing here is evidence about iron status, ADHD or any person.

Sections 1 to 3 report the frozen scoring. Section 4 is post hoc and is labelled as such: it was written after the verdicts were read, its hypotheses and numeric rejection rules were committed before any new integration ([POSTHOC.md](../experiments/phase05a3/POSTHOC.md), 72f8df6), and it changes no verdict.

## 1. Frozen verdicts

Priors are the analyst's subjective probabilities set before the run. They are shown so that failed priors stay visible. Cells are in `results/phase-0.5A3/run/cells.csv`.

| Claim | Frozen criterion (short) | Prior | Observed | Verdict |
|---|---|---:|---|---|
| C1 | R_n falls at every step along d = 1 > 0.9 > 0.75 > 0.6 > 0.5 > 0.25 at n = 300, 1000, 3600 | 0.75 | all 15 steps, smallest 0.0362 | MET |
| C2 | No fade for gain: R_n ≥ 0.98 at d = 1.25, 1.5 and n = 300, 3600 | 0.85 | R₃₀₀(1.5) = 0.9497; the other three cells 0.9933, 1.206, 1.349 | **NOT MET** |
| C3 | Onset ordering n₀.₉(0.5) < (0.6) < (0.75) < (0.9), n₀.₉(0.25) ≤ n₀.₉(0.5), n₀.₉(0.5) ≤ 165 | 0.60 | 71 < 113 < 220 < 909; 21 ≤ 71 | MET |
| C4 | n₀.₉(d) ≤ 1200 and n₀.₉(TH\*(d)) ≥ 3 n₀.₉(d), d = 0.75, 0.6, 0.5 | 0.85 | n₀.₉(d) = 220, 113, 71 against 3267, 1784, 1692 for the matched TH system | MET |
| C5 | Steady-floor criterion holds and supply share s ≥ 0.5 at d = 0.6, 0.5 | 0.65 | s = 0.797, 0.747 | MET |
| C6 | Autoreceptor ablation removes the floor deficit: F(0.75; F1), F(0.75; F3) ≥ 0.85 | 0.60 | 0.8266, 0.8266 | **NOT MET** |
| C6n | Negative control: abs(F(F2) − F(V0)) ≤ 0.02 | 0.90 | 5.7e-5 | MET |
| C7 | R₃₀₀(0.75) ≤ 0.90 under F1 and F3 | 0.70 | 0.7544, 0.7544 | MET |
| C8a | R₃₀₀, R₁₀₀₀ ≤ 0.90 at the resting-flux-restoring compensation c\* | 0.75 | c\* = 1.4817; 0.7532, 0.7130 | MET |
| C8b | F rises ≥ 0.005 per step along c = 1, 1.25, 1.5, 2; F(c\*) bracketed; F(2) ≥ 0.80 | 0.55 | steps +0.0575, +0.0499, +0.0893; F(c\*) = 0.7222 between 0.6758 and 0.7257; F(2) = 0.8150 | MET |
| C9a | Acute block b = 0.5: pulse-10 peak-excess change ΔP ≥ 0.10 for WT, both block forms | 0.90 | capacity +0.4264; competitive +0.0162 | **NOT MET** |
| C9b | Release loss at pulse 1000, L₁₀₀₀ ≥ 0.20 for WT, both forms | 0.85 | 0.6503, 0.3714 | MET |
| C9c | abs(L₁₀₀₀(d = 0.75) − L₁₀₀₀(WT)) ≤ 0.15, both forms | 0.65 | −0.0272, +0.0543 | MET |
| C10 | Amplitude-matched clearance ratio in [1.15, 1.45], [1.5, 2.3], [0.93, 1.07] | 0.85 | 1.263 (d = 0.75), 1.715 (d = 0.5), 0.998 (TH φ = 0.5) | MET |
| C11 | Recovery integral A_rec(TH\*(d)) < A_rec(d), d = 0.75, 0.5 | 0.55 | differences −0.0427, −0.0965 | MET |
| C12a | R₃₀₀(0.75) ≤ 0.90 in at least 20 of 22 variants | 0.55 | 18 of 22 | **NOT MET** |
| C12b | R₁₀₀₀(0.75) ≤ 0.90 in at least 20 of 22 variants | 0.55 | 22 of 22 | MET |
| C12c | F(0.75) rises ≥ 0.005 along auto_amp 4.5, 3.0, 1.5, then arm F1 | 0.65 | +0.0320, +0.0531, +0.1232 | MET |
| C12d | DAT secant exponent ≥ 3 × the TH exponent in at least 17 of 22 variants | 0.60 | 20 of 22 | MET |
| C13a | R₃₀₀(0.75) ≤ 0.90 at 0.5 s and 3 s intervals | 0.55 | 0.8858, 0.8837 | MET |
| C13b | R₁₀₀₀(0.75) ≤ 0.90 at both intervals | 0.55 | 0.6480 (0.5 s), 0.9094 (3 s) | **NOT MET** |
| C13c | n₀.₉(0.75) at 0.5 s ≤ 220 ≤ n₀.₉(0.75) at 3 s | 0.65 | 282 and 178, both cells reversed | **NOT MET** |

**Decision path.** The table is read top to bottom. The first row, *rejected*, fires because C2 is NOT MET. C1 and C3 are met. The second rejection condition, R₃₀₀(0.75; c\*) ≥ 0.95, does not fire (0.7532). Had C2 been met, the fourth row would have fired instead, because C12a is NOT MET, giving *conditional*. The hypothesis would not have been *survived* either way.

**Calibration.** The priors sum to 15.1 and 16 claims were met, so the total is not far off. The misses are not evenly spread: two of the eight claims with a prior of 0.75 or more failed, C9a (0.90) and C2 (0.85), and both triggered the surprise rule. The priors are one analyst's judgement and are not probabilities from a model.

## 2. What held, as scored

* **Graded depth and onset ordering (C1, C3).** R_n falls at every step of the d ladder at n = 300, 1000 and 3600. The first crossing below 0.9 comes earlier as d falls: 909, 220, 113 and 71 pulses at d = 0.9, 0.75, 0.6 and 0.5, and 21 at d = 0.25.
* **Timing separation from a TH lesion (C4).** A TH-capacity system matched to each DAT lesion on first release (φ\* = 0.598, 0.415, 0.320 for d = 0.75, 0.6, 0.5) crosses 0.9 after 3267, 1784 and 1692 pulses, which is 15, 16 and 24 times later. The roots were found by Brent's method on the first-release ratio, and each matched pair agrees to within 2.2e-13 relative (gate 1d).
* **Late fade across parameters (C12b).** R₁₀₀₀(0.75) ≤ 0.90 in all 22 single-parameter variants, in the range 0.644 to 0.895 (the base is 0.729 and the largest is `dat_v` ×2). No parameter this protocol varied removed the fade at pulse 1000.
* **The early fade survives autoreceptor ablation and restored resting synthesis (C7, C8a).** With autoreceptors off (F1) or off with product inhibition off (F3), R₃₀₀(0.75) = 0.7544. With synthesis raised by c\* = 1.4817 to restore the resting TH flux, R₃₀₀ = 0.7532 and R₁₀₀₀ = 0.7130.
* **The late floor responds to synthesis and to the autoreceptor curve (C5, C6n, C8b, C12c).** The supply share at the floor is 0.80 and 0.75 at d = 0.6 and 0.5 (0.82 at d = 0.75 in the budget table). Raising compensation raises the floor release ratio F in every step (0.618 at c = 1 to 0.815 at c = 2), and weakening the autoreceptor curve in steps does too. Product inhibition is inert as the algebra predicted (−5.7e-5; elasticity −0.00115).
* **Clearance and recovery contrasts (C10, C11).** Amplitude-matched clearance is slower for a DAT lesion (ratio 1.263 and 1.715) and unchanged for a TH cap (0.998). C10 checks the matching implementation against capacity scaling of a saturating transporter and is verification-level. The recovery integral is lower for the matched TH system than for the DAT lesion (A_rec 1.0943 against 1.1370 at d = 0.75, 0.9657 against 1.0622 at d = 0.5).
* **Acute block bounds (C9b, C9c).** Release at pulse 1000 falls by 0.650 (capacity form) and 0.371 (competitive form) under an acute b = 0.5 block, and the chronic lesion changes that loss by no more than 0.055.
* **Two robustness counts (C12d, C13a).** The DAT secant exponent is at least three times the TH exponent in 20 of 22 variants (the two `dat_k` variants fail), and R₃₀₀(0.75) ≤ 0.90 at both train intervals.

## 3. What failed, as scored

| Claim | Cell | Observed | Frozen rule | Miss |
|---|---|---|---|---|
| C2 | R₃₀₀(d = 1.5) | 0.9497 | ≥ 0.98 | 0.0303 below |
| C6 | F(0.75; F1) and F(0.75; F3) | 0.8266 and 0.8266 | ≥ 0.85 | 0.0234 below |
| C9a | ΔP(WT, competitive, b = 0.5) | +0.0162 | ≥ 0.10 | 0.0838 below |
| C12a | variants with R₃₀₀(0.75) ≤ 0.90 | 18 of 22 | ≥ 20 | 2 variants short |
| C13b | R₁₀₀₀(0.75) at 3 s | 0.9094 | ≤ 0.90 | 0.0094 above |
| C13c | n₀.₉(0.75) at 0.5 s and at 3 s | 282 and 178 | ≤ 220 and ≥ 220 | both reversed |

C2 decided the outcome. C6 carries a frozen note ("the supply shortfall has another source; the traces must be inspected"), and C2 and C9a triggered the surprise rule. C12a, C13b and C13c are described only (section 4.4).

## 4. Post hoc: what the traces show about the failures

**Status: post hoc.** This section reports ten items registered before any new integration: seven predictions (PA1, PA2, PA3, PB1, PB2, PC1, PD1) and three numerical replays (RA, RB, RC), each with a numeric rejection rule. All ten were met. They were written after the failures had been seen and with an account in hand, so they test whether the account is internally consistent, and they could have failed. They are not independent confirmation. The scripts are `posthoc_tables.py` (read-only on the stored arrays), `posthoc_runs.py` (new integrations), `posthoc_pb2_check.py` (a diagnostic added after PB2 was seen) and `posthoc_plot.py` (the figure), with 13 tests; logs are in `results/phase-0.5A3/posthoc/`.

### 4.1 C2: the gain-system dip is a store-size effect, not a numerical artefact and not specific to DAT

**What the trace shows.** The retention R_n of the d = 1.5 system is below 0.98 for pulses 11 to 340 (330 contiguous pulses), reaches its minimum 0.8552 at n = 70, is at or above 1 again from n = 366, and ends at 1.349 at n = 3600. The scored cell n = 300 lies inside that window. For d = 1.25 the window is n = 15 to 272, the minimum 0.9208 at n = 68, and R₃₀₀ = 0.9933 sits just outside it. In absolute terms the gain systems never release less than the wild type: the ratio g_n(d = 1.5)/g_n(WT) has its minimum 1.0447 at n = 70. The dip is in the retention measure, which divides each system's pulse n by its own pulse 1, and the gain system's first pulse is 1.222 times the wild type's.

**Not a numerical artefact.** Radau at the production tolerances, and LSODA at rtol 1e-11, reproduce the archived gross release and R_n to 4.2e-8 relative at eight pulse numbers (RA), with R₃₀₀(1.5) = 0.949734 in every replay. An independent pulse loop on the model's own derivative function with BDF agrees with the archive to 7.0e-10 over 150 pulses (RB).

**The same shape appears with no DAT change.** A TH-capacity gain φ\* = 2.039 chosen to match the d = 1.5 first-release ratio (1.2216) also dips, deeper (PA1):

| R_n | n = 11 | 30 | 50 | 100 | 200 | 300 | minimum |
|---|---:|---:|---:|---:|---:|---:|---|
| DAT gain d = 1.25 | 0.987 | 0.946 | 0.924 | 0.924 | 0.950 | 0.993 | 0.9208 at n = 68 |
| DAT gain d = 1.5 | 0.976 | 0.900 | 0.861 | 0.860 | 0.893 | 0.950 | 0.8552 at n = 70 |
| TH gain φ\* = 2.039 | 0.965 | 0.874 | 0.838 | 0.832 | 0.843 | 0.859 | 0.8313 at n = 79 |
| DAT loss d = 0.75 | 1.012 | 1.049 | 1.065 | 1.033 | 0.921 | 0.830 | maximum 1.0656 at n = 53 |
| TH loss φ = 0.75 | 1.016 | 1.057 | 1.072 | 1.074 | 1.068 | 1.061 | maximum 1.0745 at n = 75 |

![Retention of gross release per pulse against the wild type: gain systems (A) and loss systems with first-release-matched TH systems (B)](../results/phase-0.5A3/posthoc/retention_vs_pulse.png)

*Post hoc figure (`posthoc_plot.py`). Panel A re-integrates the TH gain curve for 400 pulses and the script checks that it reproduces the minimum recorded for PA1; everything else is drawn from the stored arrays. Panel B shows the C4 comparison: the first crossing below 0.9 comes at pulse 71 and 220 for the DAT lesions and at 1692 and 3267 for the TH systems matched to them on first release.*

The shared dip is followed by a difference between the routes: by n = 400 the DAT gain has recovered to 1.029 while the matched TH gain is still at 0.877 (PA1 run). The analysis attributes that part to DAT recycling, through the larger cytosolic reservoir described below; no intervention tested it. The minimum deepens with the size of the DAT gain (PD1: 0.9672 at d = 1.1 and 0.7639 at d = 2.0, at n = 65 and 73). Systems with a smaller store (loss lesions) go the other way, with R_n above 1 for the first tens to hundreds of pulses (PA2: R₅₀ = 1.072 and 1.181 for TH φ = 0.75 and 0.5). The extremum falls at n = 65 to 79 for the gain systems tried (DAT d = 1.1 to 2.0 and the TH gain) and at n = 71 to 76 for the TH-only loss systems. The DAT-loss maxima come earlier (n = 23 to 60 for d = 0.9 to 0.5, none for d = 0.25) because the DAT-route fade overtakes them.

**Equation structure.** Release is `fire·vda`, so it is proportional to the store. Vesicular refilling is `MAT = mat_v·cda/(mat_k + cda) − leak·vda`, with `mat_k` = 3 µM, `mat_v` = 7082 µM/h and `leak` = 40 per hour (reference model, model rates per hour, converted to µM-equivalent per cycle by dividing by 3600; concentration and amount are the same in the normalised common volume with equal weights). During the train the cytosol sits far above `mat_k`, so the refill is near its capacity and does not follow the store or the reuptake flux. From the per-cycle accounting, over pulses 5 to 15 the DAT flux of the d = 1.5 system is 1.497 times the wild type's, and the net vesicular inflow only 1.022 times (PA3; the cycle quantities were partly seen before the register, which says so). A larger store loses proportionally more per pulse against a refill that is about the same. The surplus reuptake accumulates in the cytosol:

Each cell is cytosolic dopamine at pulse offset in µM, then VMAT saturation cda/(3 + cda), then gross release per pulse in µM-equivalent:

| System | n = 30 | n = 70 | n = 300 | n = 1000 |
|---|---|---|---|---|
| d = 1.5 | 52.2 / 0.946 / 2.04 | 50.5 / 0.944 / 1.63 | 22.5 / 0.882 / 1.52 | 3.5 / 0.536 / 0.92 |
| d = 1 (WT) | 29.2 / 0.907 / 1.86 | 28.1 / 0.903 / 1.56 | 9.2 / 0.753 / 1.31 | 1.4 / 0.319 / 0.55 |
| d = 0.75 | 16.0 / 0.842 / 1.69 | 14.2 / 0.826 / 1.44 | 3.5 / 0.537 / 0.94 | 0.76 / 0.202 / 0.35 |

From pulse 70 on, for d = 1.5, 1 and 0.75 the net vesicular inflow equals the next pulse's release to within 3% (the ratio `MAT_in/gross(n+1)` is 0.974 to 0.997 at n = 70, 150, 300 and 1000), so the plateau is refill-limited. At d = 0.25 the ratio is 0.90 at n = 70 and reaches 0.96 only by n = 300. The later rise of R_n for the gain systems is consistent with their larger cytosolic reservoir keeping VMAT saturated for longer. That last reading comes from the accounting table and was not tested by an intervention.

**What this means for C2.** The early swing in R_n has the sign of the first-pulse size and appears with a TH-capacity change and no DAT change, so it does not need a DAT effect. The per-cycle accounting fits a store-size effect under a capped refill, and no intervention on the refill itself was made. C2 as frozen treated the gain arm as a DAT-specific control, and its n = 300 cell falls inside the window of the shared swing. The frozen verdict is unchanged: C2 is NOT MET and the outcome is rejected. The post hoc reading is that the claim failed because retention divides by a first pulse that is larger for gain systems, and that a larger gain deepens the miss.

**Literature (search-summary level, primary pages not opened).** No stimulation-train or release-depression data for DAT gain were found, so C2 has no literature comparison. Reports of DAT-overexpressing mice show higher uptake and lower extracellular dopamine, the same direction as the model's resting extracellular dopamine at d = 1.5 (0.00165 against 0.00202 µM), and say nothing about trains. See `results/phase-0.5A3/literature_searches.md`, Q9.

### 4.2 C9a: a competitive block barely moves a saturated peak, and the repository had already recorded it

**Process error.** Phase 0.2C-2 section 6 ([report](PHASE_0_2C_2.md)) already states that where DAT is near saturation "a Km shift does little while a capacity cut bites", and that a real competitive inhibitor corresponds to the milder Km form. The prior of 0.90 for C9a did not use that record. It should have been low for the competitive form at b = 0.5 and T1 drive. The failure is a failure of the analyst's prior, and the model behaved as the earlier phase said.

**Algebra.** The DAT flux is `dat_v·eda/(dat_k + eda)`. A capacity block multiplies it by (1 − b) at every eda. A competitive block replaces `dat_k` by `dat_k/(1 − b)`, so the flux factor is (dat_k + eda)/(dat_k/(1 − b) + eda). At the wild type's pulse-10 peak excess of 13.859 µM (eda 13.861 µM against Km 0.2 µM) the factors are 0.5000 for capacity and 0.9860 for competitive at b = 0.5.

**Predictions.** PB1 was met: the competitive ΔP rises with b (+0.0056, +0.0162, +0.0450 at b = 0.25, 0.5, 0.75) and the capacity ΔP is larger at each b (+0.2146, +0.4264, +0.6320). PB2 was met: at lower drive the competitive block matters, with ΔP = +0.5493, +0.2850, +0.2783 and +0.0162 at drive multipliers m = 0.03, 0.1, 0.3 and 1 (unblocked pulse-10 peaks 0.0616, 0.2885, 1.163 and 13.859 µM). The near-flat step from m = 0.1 to 0.3, while the peak rises four-fold, shows that peak height divided by Km does not alone set ΔP, because the pulse-10 peak includes the extracellular dopamine left by earlier pulses.

**A capacity-form value that was not predicted.** The capacity ΔP is not monotone in drive: +0.6968, +0.5728, +2.7483 and +0.4264 at m = 0.03, 0.1, 0.3 and 1. A diagnostic added after PB2 was seen (`posthoc_pb2_check.py`, no pass or fail rule, noted in the register's addendum) checked it. LSODA and Radau agree on ΔP to 4.4e-9 relative at m = 0.1, 0.2, 0.3, 0.5 and 1, so it is not a numerical artefact, and the m = 1 value reproduces the scored +0.4264. In the trace the blocked system's peaks climb from pulse to pulse whenever its gross release per cycle exceeds the blocked DAT capacity per cycle (1.111 µM-equivalent at b = 0.5, against 2.222 unblocked): at m = 0.3 the gross release is 1.80 falling to 1.55 and the blocked peak goes from 1.53 to 4.36 µM, still rising at pulse 10, while the unblocked peak, after 1.37 µM at pulse 2, falls to 1.16 µM; at m = 0.1 the gross release is about 0.6, below the blocked capacity, and the blocked peak stays between 0.45 and 0.47 µM from pulse 2 on. The unblocked system accumulates too at higher drive (its peak rises over the first 7 pulses at m = 0.5 and the first 8 at m = 1), which narrows the ratio. The capacity-form ΔP is therefore largest in a window of drive where release per cycle lies between the blocked and unblocked capacities. That is a reading of five sampled drives and of the trace, not a tested threshold.

**Literature (search-summary level).** Competitive inhibitors are conventionally described as raising apparent Km, fitted Vmax and Km depend on the fitting constraints, and peak height is influenced by clearance. None of this contradicts or confirms a small effect of a Km shift at saturating dopamine. See `literature_searches.md`, Q8.

### 4.3 C6: what remains under autoreceptor ablation is loss, not supply

Floor budgets at d = 0.75, each against its own wild type (pulses 3301 to 3600; F = A_r / ε_r, so ln F = ln A_r − ln ε_r to within 0.01):

| Arm | F | supply ratio A_r | loss-fraction ratio ε_r | supply share s |
|---|---:|---:|---:|---|
| V0 (reference equations) | 0.6183 | 0.6735 | 1.0892 | 0.822 |
| F1 (autoreceptors off) | 0.8266 | 1.0001 | 1.1999 | undefined: the ablated wild type's floor is not steady (external flux 0.0115 of synthesis against the 0.005 criterion) |
| F2 (product inhibition off) | 0.6182 | 0.6734 | 1.0891 | 0.822 |
| F3 (both off) | 0.8266 | 1.0000 | 1.1999 | undefined, same reason |

PC1 was met: abs(ln A_r) = 0.0001 and 0.0000 for F1 and F3. Ablating the autoreceptors removes 55% of the floor deficit (from 0.382 to 0.173) and removes the supply term entirely. The frozen note for C6, "the supply shortfall has another source", does not match the traces: under ablation there is no supply shortfall left (A_r = 1.000), and the remaining 17% deficit is the loss-fraction ratio. With the autoreceptors off the d = 0.75 resting store is 0.994 of its wild type's, so the remaining deficit is not a store-size effect either. C6 was mis-calibrated as a claim that ablation removes the whole deficit. What the data say is that the late floor has a supply part that runs through the autoreceptor curve (82% at d = 0.75, with that curve a phenomenological fit that the source table flags as a possible overstatement of disinhibition) and a loss part that is present with the autoreceptors on or off (ε_r 1.089 and 1.200).

### 4.4 C12a, C13b and C13c: described, not explained

No mechanism was proposed or tested for these, and no prediction was registered.

* **C12a.** The four variants that miss R₃₀₀(0.75) ≤ 0.90 are `dat_v` ×2 (1.0933), `mat_v` ×0.5 (1.0667), `remove` ×0.5 (0.9377) and `leak` ×2 (0.9046). They differ from the base (0.8301) in when the fade begins: n₀.₉ = 966, 781, 373 and 307 against 220. By pulse 1000 every variant is at or below 0.8954 (C12b).
* **C13b and C13c.** At a 3 s interval R_n(0.75) is 0.884 at n = 300 and 0.909 at n = 1000, so it turns upward after n ≈ 300. In pulses, n₀.₉ = 282, 220 and 178 at 0.5, 1 and 3 s, the reverse of the frozen order. In elapsed time the same crossings are at 141, 220 and 534 s, in the order the claim assumed. R₁₀₀₀ is 0.648, 0.729 and 0.909. Whether the interval dependence is a store-size or a refill effect was not tested. It would need its own protocol.

## 5. What this leaves for the hypothesis

These are proposals. None is frozen, none has been run, and none proceeds without the owner's go-ahead.

1. **NG-H4 stands rejected as frozen.** The claim that failed concerns the gain arm. The lesion-arm results (graded depth, earlier onset with larger lesions, timing separation from a matched TH lesion, survival under ablation and compensation, 22 of 22 at pulse 1000) hold in the model.
2. **The frozen "early phase" is two things superposed.** The first is a store-size swing shared with TH and with gain (section 4.1). The second is a DAT-route fade that overtakes the swing at pulse 131, 73, 42 and 12 for d = 0.75, 0.6, 0.5 and 0.25 (the first pulse at which R_n is below 1), long before a TH lesion's R_n falls below 1 (n = 1283 to 1405). In the late phase the DAT-lesion cytosolic reservoir is smaller at every sampled pulse (section 4.1 table), which is consistent with NG-008 (sustained output set by reuptake recycling) and NG-009 and is not a new mechanism.
3. **A successor claim (call it Stage A4) would be built on what survived**: the timing separation from a matched TH lesion (C4), the amplitude-matched clearance contrast (C10) and the recovery contrast (C11). Its readout would have to be one in which first-pulse size cancels, for example the comparison with a first-release-matched TH system that C4 already uses, applied to the gain arms as well (PA1 is the example: at equal first release the TH gain dips to 0.831 and the DAT gain to 0.855 over the same window). It would need a new frozen protocol and a new falsifier chosen before any run. One candidate falsifier for the store-size account that was not run: a system whose store is enlarged by a parameter other than DAT or TH, at matched first release, should show the same dip at n ≈ 65 to 80.
4. **Train interval** (C13) needs its own protocol if the owner wants it pursued.
5. **External evidence.** Any test of the lead needs per-pulse evoked release over a long train in a preparation with a measured DAT manipulation, a within-preparation normalisation (NG-013), a frozen mapping from stimulus to release drive, and data outside the model's construction set. The knockout reports of raised synthesis conflict in sign with the model's lower synthesis at lower DAT (audit note section 5); the conflict is preserved and not reconciled, and it bears directly on any such comparison.
6. **Not motivated now.** The noradrenergic stage has no trigger: no TH-limited regime appeared under a sourced extension. A clinical comparison, which the owner's plan raised ("does it match ADHD at all"), needs an explicit scope amendment to AGENTS.md and the charter by the owner, and was not made.

## 6. Verification record and deviations

* **Tests (verification only).** 67 of 67 Stage A3 tests before the grid (`a3_tests_pre_run2.log`), the whole suite 133 of 133 before the grid (`suite_pre_run2.log`), 11 of 11 post hoc tests when the register's scripts were written (`posthoc/posthoc_tests.log`) and 13 of 13 once the figure helpers were added, and the whole suite 144 of 144 at f207b92 (`suite_post_run.log`) and 146 of 146 at 2b4a8dd, the commit that holds the report, the registry and the figure (`suite_final.log`), both with exit status 0. These support numerical claims only.
* **The grid.** 120 jobs, 0 numerical failures, 1062.8 s on 4 workers (`run/run_manifest.json`, `run_stdout.log`). Gates 8, 1a, 1b, 1c, 1d, 2, 3, 4, 5, 6 and 7 all passed (`run/gates.json`). The manifest's git head is 47d89ca; the commits between 7b788f3 and 47d89ca changed logs only, and the source hashes in the manifest are those of the committed code. Python 3.13.18, numpy 2.3.5, scipy 1.17.0, LSODA rtol 2e-9 and atol 1e-12, replay solver Radau, no random numbers. The pinned environment is the 3.12 line, as noted in the Stage A report.
* **Aborted first launch.** Launch 1 was stopped by the analyst about five minutes in, after its stdout showed φ = 1.0 and a first-release target of exactly 1.0 for the three matched TH systems. The cause was a missing argument in my root finder (the matched partner was the wild type, so it matched wild type to wild type). No array, claim or score of that launch was written or read. The directory and stdout are kept as `run_attempt1_aborted/` and `run_attempt1_aborted_stdout.log`. The fix, gate 1d and further checks were committed at 7b788f3 and recorded as erratum 2 in the protocol; no claim, threshold, system or schedule changed. The pre-flight gates had not caught it, and neither had the tests that passed before launch 1 (60 of 60 Stage A3 tests in `a3_tests_pre_run.log`, 126 of 126 for the whole suite in `suite_pre_run.log`), which is why the new gate checks the constructed systems against the atlas equilibrium table and seven tests were added.
* **Erratum 1.** The frozen gate-5 reference ratios are the atlas values rounded to four decimals, which differ from the unrounded values by up to 1.19e-4, so a perfect cross-code match would fail the frozen 1e-4 tolerance. The gate compares with the unrounded ratios (5.9e-8) and also reports the four-decimal comparison (1.19e-4). Gate 5 is a discrepancy report by its own frozen rule.
* **Post hoc deviations.** The register describes RB as built on `neurogenesis.model.integrate`. The script uses `solve_ivp` (BDF) on the model's `derivative` instead, because `integrate` cannot carry the release integral; the docstring says so. My first version of that loop integrated per-hour rates over seconds and failed its own test by a factor of about 280; I fixed the loop and not the test. Tables T8 and T9 were added to the read-only table script after its first run; the regenerated log differs from the earlier one only by added lines. The capacity-block diagnostic was written after PB2 was seen.
* **Seen before the run.** The audit read the Stage A archive and the atlas tables at every pulse for d = 0.75 and a few other cells; blind and seen cells are listed per claim in the protocol. The selection of d = 0.75 after the 11-system Stage A grid inflates its apparent size, and the protocol says so.
* **Literature** was checked at search-summary level, with primary pages not opened and the mapping of each statement to a page not verified (`literature_searches.md`, Q1 to Q10). Nothing in this report depends on it for a verdict.
* **Commits.** Freeze 1c0ceea; engine, gates, runner and scorer 8ff4cee; fix and gates 7b788f3; raw run outputs 0f585cf, committed before scoring; scorer outputs 445f5df, committed before inspection; post hoc register 72f8df6, committed before any new integration; scripts and tests a031c16; logs 5648fd9, a0de5a5, f207b92; capacity-block diagnostic 1280a25 and ce78491; report, registry, index, checkpoint, figure and its tests 2b4a8dd.

Reproduction commands are in [experiments/phase05a3/README.md](../experiments/phase05a3/README.md). The registry entries are NG-H4 (updated) and the post hoc entries listed in [DISCOVERIES.md](../DISCOVERIES.md).
