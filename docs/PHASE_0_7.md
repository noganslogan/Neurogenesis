# In DAT-expressing striatum the unchanged reference ties tonic and evoked release to one store, so it cannot reproduce a heterozygote that keeps its tonic flux and halves its evoked release, and at the measured lesion sizes the transporter route predicts only a small sustained-release deficit

15 December 2026. Phase 0.7 sets the transporter (DAT) component of the nine-state dopamine-terminal model (Best, Nijhout and Reed 2009 equations, unchanged, as published in release v0.3.0) against measurements in preparations that have the transporter: DAT heterozygous mice (Jones et al. 1998; Kramer et al. 2021) and post-weaning iron-deficient rat striatum (Erikson et al. 2000; Nelson et al. 1997; Beard et al.; Unger et al. 2008, 2014). The lesion sizes are the ones measured in the same or sister studies, not fitted. The [evidence record](PHASE_0_7_EVIDENCE.md), the [structural audit](PHASE_0_7_AUDIT.md) and the [protocol](../experiments/phase07/PROTOCOL.md) were committed before any model run (c0f4a9c); the hypotheses NG-H6 and NG-H7 were registered with their priors before the run (63b69dc); the engine, scorer and 48 tests were committed before it (13a2f3f). The frozen grid ran once at 13a2f3f (15 arms, 3 bath variants, 4950 observable rows, 17.6 s, 0 numerical failures, all nine gates passing at their frozen tolerances); its raw outputs were committed before scoring (d87a704), the scorer ran once and its outputs were committed before they were inspected (692380c), and the labelled post hoc analyses and figures follow (d8c7d0a and later).

Everything here is a property of the reference equations compared with printed summary statistics. Agreement is benchmark agreement for a measured lesion size and mechanistic compatibility where a parameter was hypothesized; it is not independent biological validation. The model has no iron: iron deficiency enters only through lesion sizes measured in rats. Most rat values were read at abstract level or as directions only, and the heterozygote's evoked-release deficit is a verbal statement about a figure that was not read. No clinical, human or ADHD comparison was made, because AGENTS.md puts clinical applicability outside project scope. The hypothesis DDRI (Developmental Dopamine Recycling Insufficiency, proposed by Noah Logan; NG-H5) is a hypothesis about sustained neurotransmission; no benchmark here measures repeated stimulation in an iron-deficient, transporter-expressing terminal.

Sections 5 and 6 report frozen verdicts. Section 7 is post hoc, written after the verdicts were read, and changes none of them. The pre-run expectations (section 5.3) came from committed Phase 0.6 audit rows, not from a Phase 0.7 run.

## Executive summary (plain English)

**What was tested.** The model's transporter was set to the strength measured in real tissue and the model was asked to predict other things measured in the same tissue. In mice with half their dopamine transporter (heterozygotes) the measured quantities were clearance, the resting extracellular dopamine level, a metabolite of extracellular dopamine (3-MT), tissue metabolite ratios and the dopamine released by one electrical pulse. In rats made iron deficient after weaning the measured transporter loss was 20 to 30 percent; the held-out quantities were raised extracellular dopamine, tissue dopamine, potassium-evoked release and the response to a transporter blocker. Variants added a weaker autoreceptor feedback (measured in iron-deficient rats), a lower TH protein (measured in the mouse) and a store held at its control value.

1. **Does the unchanged model reproduce a measured transporter reduction?** In part. With clearance set to the measured 9 against 16 per second it gets the tissue dopamine (0.76 of control against 0.75 derived from the printed ratios) and the extracellular metabolite 3-MT (1.36 against 1.88 ± 0.39); in the second mouse line it slows the decay after a pulse 1.49-fold against the measured 1.58-fold, a diagnostic that was not scored. It falls short on the resting extracellular dopamine (1.36 against 1.76 ± 0.17, 2.3 standard errors low) and overshoots on the dopamine released per pulse (0.77 against about 0.56), on opposite sides. It also gets the direction of the tissue DOPAC/dopamine and HVA/dopamine ratios wrong (0.83 against 1.33 and 3.3) and misses the single-pulse peak of the second mouse line (0.85 against 1.32).
2. **Why, and was that predicted?** In the model the resting release flux and the stimulated release are both proportional to the same vesicular store, so a lesion moves them together. In the printed data they move apart: resting flux (concentration times clearance) is 0.99 of control while evoked release is about 0.56. Before the run I registered that no arm of the reference structure could meet both bands, because on the store ratio they are 0.798 to 1.186 and 0.394 to 0.731 and do not overlap (NG-H6). The run confirmed it: no arm meets both (frozen row Q2). The values the unchanged model gave agreed with expectations interpolated from committed Phase 0.6 rows to better than 0.3 percent.
3. **What would fix it?** In the model a transporter reduction lowers synthesis by about a third, because the autoreceptor feedback sees more extracellular dopamine and cuts TH activity. In the dopamine-transporter knockout, synthesis is doubled and autoreceptor function is lost, and in iron-deficient rat caudate D2 receptors are 50 to 70 percent lower. A mild autoreceptor desensitization (half-point multiplied by about 1.1 to 1.5) makes the heterozygote's extracellular dopamine, 3-MT and tissue dopamine consistent; the evoked release then needs a further, stimulus-only factor of about 0.4 to 0.9 (centre 0.6 to 0.7). That is an exploratory existence result with two fitted parameters, not a validation. A second mouse line with a measured raw peak increase (+32 percent) is met by the autoreceptor arm (1.22) and missed by the transporter-only arm (0.85).
4. **The iron-deficient rat.** The transporter-only lesion of the measured size (-30 percent) met three of the four held-out features: extracellular dopamine +20 percent (the band is +15 to +68 percent, so this sits at its lower edge), tissue dopamine 0.84 (band 0.70 to 1.10) and unchanged potassium-evoked fractional release (1.001). It missed the attenuated response to a 50 percent block (fold ratio 1.005). The frozen row is P-ii, "premise partly compatible", and NG-H7 is falsified for the tested variant. Adding the measured D2 loss as an autoreceptor loss overshoots the tissue band (1.18 at half), so the tissue data bound the presynaptic loss to at most about 42 percent in the model's convention.
5. **What does this imply for DDRI?** The transporter-insufficiency premise is real in iron-deficient rats and the reference reproduces part of its steady-state consequences. But at the measured lesion sizes the reference predicts only a small deficit in sustained release. Over a 1 Hz train of 300 pulses, release at the last pulse relative to the first is 2 to 8 percent below control's for the arms that hold the store at its control value or weaken the autoreceptor, and not below it for the transporter-only arms (whose deficit stays constant at 0.77 to 0.80 of control for the heterozygote size and 0.84 to 0.87 for the rat size). Over four 5-second potassium windows the fourth, relative to the first, is 5 to 15 percent below control's in every arm. So a large failure of sustained transmission in iron deficiency would need a mechanism beyond transporter capacity at these lesion sizes, which is what Phase 0.6 found in PC12 cells (the exocytotic component). DDRI stays an unvalidated mechanistic hypothesis and is not falsified.
6. **What was unexpected?** (a) The frozen surprise cell was R4: the model's fold response to a half block is the same in a lesioned and a control terminal (1.005), because the transporter carries 99.0 of 100 of clearance in the control and 98.5 of 100 after a 30 percent loss. At 90 percent block the ratio is 0.976, at 95 percent 0.937, and the absolute increase is larger (1.2-fold) in the lesioned terminal. An attenuation of more than about 6 percent in fold terms at near-saturating block would need another mechanism. (b) In both datasets extracellular dopamine rises about in proportion to the clearance deficit (log-slope 0.98 in the heterozygote, 0.74 to 1.19 in the rat range), while the reference gives 0.51 to 0.55 at every lesion size. (c) In the heterozygote, the arms that meet the extracellular claim all have a store at or above control.
7. **Which experiment next?** Fast-scan voltammetry in iron-deficient and control rats (or in heterozygotes), measuring in the same animals the resting concentration by no-net-flux, the evoked release per pulse, the clearance, and release over a train, with and without a D2 antagonist; the within-animal ratio of late to first release is the endpoint the model predicts will differ by 5 to 15 percent. Section 10 gives the design.

**What this does not say.** It does not say iron deficiency acts through the transporter or that it does not, that the autoreceptor explanation of the heterozygote is right, that a mouse is a rat, or anything about any person. The rat values are abstract-level, the heterozygote's evoked-release figure was not read, and the compatibility window uses two fitted parameters.

## 1. What kind of result each finding is

| Class | Items | Basis |
|---|---|---|
| Established literature, not produced here | Heterozygote clearance, extracellular dopamine, 3-MT and tissue ratios (Jones 1998); the +32 percent peak (Kramer 2021); iron-deficient rat DAT density, extracellular dopamine and D2 receptors (Erikson 2000; Nelson 1997; Beard; Unger 2008, 2014); loss of autoreceptor functions in the DAT knockout (Jones 1999, abstract-level) | [Evidence record](PHASE_0_7_EVIDENCE.md) |
| Reproduced computational findings | The tonic and evoked release bands are disjoint on the store ratio (NG-H6, predicted before the run); the reference's extracellular-dopamine slope against the clearance deficit is 0.51 to 0.55 at every lesion size; the fold response to partial block is nearly independent of a 30 percent transporter lesion; the gates | Sections 4 to 6 and 7; verification, not biology |
| Experimental contradiction (tested variant) | The reference's store-proportional release against the heterozygote's preserved tonic flux and the rat's extracellular rise (NG-027) | Sections 5 and 7.1 |
| Candidate novel predictions, untested | A bounded sustained-release deficit at the measured lesion sizes (NG-028); a mild autoreceptor desensitization with a stimulus-only release factor as a compatibility region (NG-029) | Section 7; reference structure; novelty not searched beyond generic queries |
| Independently supported mechanisms | None | No claim was predicted with a fitted parameter and then met in independent data |

## 2. Evidence and inputs

Ten sources, 54 transcribed rows ([measurements.tsv](../evidence/phase07/measurements.tsv)), derived ratios and bands recomputed by script, and 26 printed phrases of the Jones et al. page checked against a downloaded copy ([log](../results/phase-0.7/verify_phase07_stdout.log)). The other sources were read by a tool or as abstract text quoted by a search tool and are marked not script-verified. The lesion sizes:

| Input | Value | Source |
|---|---|---|
| DAT scale, Jones heterozygote | 0.5625 (clearance 9 over 16 per second) | printed |
| DAT scale, Kramer heterozygote | 0.6312 (decay time 0.409 over 0.648) | printed |
| DAT scale, rat caudate putamen; accumbens | 0.70; 0.80 (density -30 and -20 percent) | abstract-level |
| D2 remaining fraction | 0.5 and 0.3 (autoreceptor half-point x2 and x3.33) | measured in rat caudate; a hypothesis in the mouse |
| TH protein scale | 0.41 (Western; maximal activity reported unaltered) | printed, contradictory |

## 3. Design as frozen

Fifteen arms, all parameter-only multipliers of printed values; twelve claims with bands from printed values by the rules in [derived.tsv](../evidence/phase07/derived.tsv); a primary cell (bath x1, pulse 0.1 s with a control peak of 0.5 µM, K+ drive 320, 50 percent block read at 600 s) and variants of the bath, the pulse, the K+ drive and the block. Arms and claims are in [PROTOCOL.md](../experiments/phase07/PROTOCOL.md) sections 3 and 5 and in tables T01 to T03 below. A store-compensation arm solves the TH capacity multiplier so that the resting store equals the control's (1.84 for the heterozygote size, see `systems.csv`).

## 4. Numerical verification

Verification supports numerical claims only. Nine gates ran before any claim was scored.

| Gate | Check | Measured | Tolerance | Passed |
|---|---|---|---|---|
| 8 | scorer tests on synthetic arrays (exit status of the unittest run, 0 = all passed) | 0 | 0 | yes |
| 1 | every resting equilibrium has an absolute rate residual below the limit (max, uM/h) | 8.87e-09 | 1e-08 | yes |
| 2 | ref equals the committed Phase 0.6 control (max relative difference of V and E) | 0 | 1e-09 | yes |
| 3 | k_tot of ref equals its algebra from the printed parameters (relative) | 2.22e-16 | 0.001 | yes |
| 4 | ref K+ pool fraction at m = 320 equals the committed Phase 0.6 value (relative) | 0 | 1e-09 | yes |
| 5 | largest total-dopamine balance error (uM-equivalent) and lowest state over all integrations | {"balance": 4.234390615920347e-13, "minimum": 0.0016341142789566652} | {"balance": 1e-06, "minimum": -1e-09} | yes |
| 6 | G of a pulse equals (m - 1) fire V w (largest relative deviation) | 0.01025 | 0.015 | yes |
| 7 | Radau replay of the primary-cell pulses agrees with LSODA on G and peak (max relative) | 2.721e-09 | 1e-06 | yes |
| 9 | store-compensation solves return the control store (max absolute difference, uM) | 5.173e-12 | 1e-08 | yes |

* **Numerical failures: 0.** Largest total-dopamine balance error 4.2e-13 µM-equivalent; lowest state 1.6e-3 µM; equilibrium residual 8.9e-9 µM/h; Radau replay agrees with LSODA to 2.7e-9; solver LSODA, rtol 2e-9, atol 1e-12, no random numbers ([run_manifest.json](../results/phase-0.7/run/run_manifest.json); Python 3.13.18, numpy 2.3.5, scipy 1.17.0).
* **Gate 6** (evoked release against the constant-store estimate) reached 1.02 percent against a 1.5 percent tolerance in the widest pulse variants; the identity is exact only for a store that does not change during the pulse.
* **A three-arm smoke run** exercised the file writing in a scratch directory before the frozen run; its output is not part of any record.
* **Erratum 1** of the protocol (appended after the run) records a tolerance difference in the compensation solve that no verdict depends on, and that the primary block fraction of R4 (0.5) was an arbitrary choice. The protocol hash recorded at run time therefore differs from its hash now.
* **Tests.** 48 Phase 0.7 tests (evidence consistency, protocol against constants, engine identities, scorer on synthetic arrays) were committed before the run and 12 more (5 for the report tables, 7 for the figures) after it. They check internal consistency and numerical identities only, and that the committed tables and plotted numbers equal the committed scorer and post hoc outputs; no benchmark value computed from the model is asserted in any of them. A first full run after the report was assembled had one failure in 352 ([log kept](../results/phase-0.7/suite_attempt1_one_test_failed.log)): a report-table test written after the run asserted that table identifiers appear in the report, which holds the table bodies without identifiers. The assertion was wrong, not the report or the data; the test now checks that the committed table bodies appear verbatim in the report (two single-row tables are stated in words), and the suite was run again. Suite logs: [before the run](../results/phase-0.7/suite_pre_run.log) (340 of 340), [the failed attempt](../results/phase-0.7/suite_attempt1_one_test_failed.log) and [final](../results/phase-0.7/suite_final.log) (352 of 352).

## 5. Frozen verdicts

### 5.1 The DAT heterozygous mouse (Jones et al. 1998)

| Claim | Quantity (arm over control) | Frozen band | Class | Prior (primary arm) | `datJ` | `datJ_D2a` | `datJ_D2b` | `datJ_TH41` | `datJ_comp` |
|---|---|---|---|---|---|---|---|---|---|
| J1 | basal extracellular dopamine | 1.41181 to 2.09899 | HELD | 0.03 | 1.356 not met | 1.874 MET | 2.4 not met | 0.9837 not met | 1.777 MET |
| J2 | evoked release per pulse | 0.39375 to 0.73125 | HELD | 0.05 | 0.7664 not met | 1.054 not met | 1.342 not met | 0.5578 MET | 1 not met |
| J3 | extracellular 3-MT | 1.08923 to 2.66077 | HELD | 0.85 | 1.356 MET | 1.873 MET | 2.398 MET | 0.9837 not met | 1.776 MET |
| J4 | tissue DOPAC/dopamine | 1.15385 to 1.54546 | HELD | 0.1 | 0.8336 not met | 1.048 not met | 1.413 MET | 0.7258 not met | 1 not met |
| J5 | tissue HVA/dopamine | 2.63158 to 4.11765 | HELD | 0.02 | 0.8343 not met | 1.049 not met | 1.414 not met | 0.7266 not met | 1.001 not met |
| J6 | tissue dopamine (derived) | 0.597059 to 0.916667 | HELD | 0.8 | 0.7622 MET | 1.055 not met | 1.361 not met | 0.5529 not met | 1 not met |

![Evoked release against basal extracellular dopamine: measured band and every arm](../results/phase-0.7/figures/fig1_heterozygote_plane.png)

Figure 1 (table view: [fig1_heterozygote_plane.csv](../results/phase-0.7/figures/fig1_heterozygote_plane.csv)). The dashed line is extracellular dopamine = evoked release / 0.565; every arm that keeps release proportional to the store lies on it, and the measured band lies above it. The hollow circles are post hoc and exploratory.

* **Q1, `datJ` (frozen wording): "Not reproduced: neither J1 nor J2 met".** J1 is 1.356 against 1.412 to 2.099 (0.055 short); J2 is 0.766 against 0.394 to 0.731 (0.035 over). J3 (1.356) and J6 (0.762) are met; J4 (0.834) and J5 (0.834) are not, because the lesion lowers the cytosolic pool and the model's HVA pathway through extracellular dopamine is negligible at 2 nM.
* **Q2 (NG-H6, frozen wording): "Structural gap confirmed: no arm meets J1 and J2 together".** `datJ_D2a` and `datJ_comp` meet J1 (1.874 and 1.777) with a store at or above control (1.055 and 1.000), which breaks J2 and J6; `datJ_TH41` meets J2 (0.558) with a store at 0.55, which breaks J1 (0.984); `datJ_D2b` overshoots J1 (2.40).
* **Q3.** `datJ`, `datJ_D2a`, `datJ_D2b` and `datJ_comp` each meet two of J1 to J6 (J3 and J6; J1 and J3; J3 and J4; J1 and J3) and `datJ_TH41` one (J2): no arm leads and none meets J1 together with J2 or J6 together with J1.
* **Q6 and the second heterozygote.** The peak of a 0.1 s pulse (K1) is 0.854 of control for the transporter-only arm and 1.218 for `datK_D2a`, against 1.16 to 1.48. The model's decay-time ratio is 1.49 (transporter only) and 1.71 (D2a) against the measured 1.58.

### 5.2 The iron-deficient rat

| Claim | Quantity (arm over control) | Frozen band | Class | Prior (primary arm) | `datID70` | `datID70_D2a` | `datID70_D2b` | `datID70_comp` | `datID80` | `datID80_D2a` | `datID50` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | extracellular dopamine (rat) | 1.15 to 1.68 | HELD | 0.55 | 1.2 MET | 1.684 not met | 2.107 not met | 1.428 MET | 1.119 not met | 1.573 MET | 1.456 MET |
| R2 | tissue dopamine (rat) | 0.7 to 1.1 | HELD | 0.85 | 0.839 MET | 1.183 not met | 1.497 not met | 1 MET | 0.8941 MET | 1.266 not met | 0.7278 MET |
| R3 | K+-evoked fractional release | 0.85 to 1.15 | HELD | 0.92 | 1.001 MET | 0.9949 MET | 0.9921 MET | 0.9977 MET | 1.001 MET | 0.9945 MET | 1.001 MET |
| R4 | fold response to a 50% block (600 s) | 0 to 0.99 | HELD | 0.92 | 1.005 not met | 0.991 not met | 0.979 MET | 1.012 not met | 1.003 not met | 0.9882 MET | 1.007 not met |
| R5 | clearance constant (structural) | 0 to 0.99 | STRUCT | 0.99 | 0.7017 MET | 0.6984 MET | 0.6955 MET | 0.7001 MET | 0.8011 MET | 0.7975 MET | 0.5029 MET |

![Tissue and extracellular dopamine of each rat arm against the measured band](../results/phase-0.7/figures/fig2_rat_plane.png)

Figure 2 (table view: [fig2_rat_plane.csv](../results/phase-0.7/figures/fig2_rat_plane.csv)).

* **Q4, `datID70` (frozen wording): "DAT-only lesion reproduces 3 of the four held-out rat claims (R1 to R4): R1, R2, R3".** Q5 row **P-ii, "premise partly compatible"**. The frozen status text of NG-H5 becomes "Unvalidated mechanistic hypothesis; Phase 0.7: premise partly compatible (DAT-only lesion at the measured size meets 3 of R1 to R4); sustained release untested". NG-H7 is **falsified for the tested variant** (R4 not met).
* The store-held arm `datID70_comp` meets R1 (1.428), R2 (1.000) and R3 and misses R4 (1.012); the autoreceptor arms overshoot R2 (1.18 and 1.50) and `datID70_D2a` misses R1 by 0.004 (1.684 against 1.68). `datID80` (nucleus accumbens size) misses R1 (1.119). The 50 percent stress arm meets R1 to R3.
* The rat bands for R1 and R2 come from two point estimates and directions, and the tissue-dopamine studies disagree (no difference against decreased).

### 5.3 Pre-run expectations against the run

| Quantity | Audit expectation (interpolated from committed Phase 0.6 rows) | Frozen run |
|---|---|---|
| J1 E ratio (datJ) | 1.358 | 1.3564 |
| J2 evoked ratio (datJ) | 0.767 | 0.7664 |
| J3 3-MT ratio (datJ) | 1.358 | 1.3561 |
| J4 DOPAC index ratio (datJ) | 0.834 | 0.8336 |
| J5 HVA index ratio (datJ) | 0.834 | 0.8343 |
| J6 tissue ratio (datJ) | 0.763 | 0.7622 |
| R1 E ratio (datID70) | 1.202 | 1.2003 |
| R2 tissue ratio (datID70) | 0.840 | 0.8390 |
| R5 clearance ratio (datID70) | 0.702 | 0.7017 |

The unchanged model reproduced the numbers interpolated from committed Phase 0.6 audit rows (written before any Phase 0.7 run) to 0.3 percent or better. That is a consistency check of the engine, and it means the verdicts of the transporter-only arms were foregone before the run; the information is in which arms and claims were not foregone (the autoreceptor, TH and compensation arms, the second mouse line, the block, the post hoc analyses).

### 5.4 Applicability

| Arm and claim | Status at the primary cell | Differs in |
|---|---|---|
| datJ:J2 | NOT MET | bath 10 w=0.05;P=0.25; bath 10 w=0.05;P=0.5; bath 10 w=0.05;P=1; bath 10 w=0.1;P=0.25 ... |
| datID70:R1 | MET | bath 10 |
| datID70:R4 | NOT MET | bath 1 b=0.9;t=600; bath 10 b=0.5;t=1800; bath 10 b=0.5;t=60; bath 10 b=0.5;t=600 ... |

Three verdicts depend on the applicability variants. J2 of `datJ` is met at bath x10 (a larger non-DAT removal lets the store fall further), where J1 is further from its band (1.20); R1 of `datID70` is not met at bath x10 (1.126); R4 is not met at the frozen 50 percent block and met at 90 percent block at bath x1 and in every block variant at bath x10 (at bath x0.1 it is not met in any block variant, 1.002 to 1.026 at b = 0.5 and 1.024 at b = 0.9). Q1, Q2 and the rat row P-ii are the same at the primary cell and at bath x0.1.

## 6. The surprise cell, inspected

The frozen surprise rule fired once: **R4 of `datID70`, not met with a prior of 0.92.** Each check of the protocol:

* **Numerical artefact.** The gates pass, Radau agrees, and the fold ratio varies smoothly with the block fraction and the observation time (0.998 at 60 s, 1.005 at 600 s, 1.020 at 1800 s for a 50 percent block).
* **Equation structure.** After a block of fraction b the extracellular concentration settles where release equals the remaining clearance, so the fold is (R + D)/(R + D(1 - b)) with D the transporter's clearance and R the rest. The transporter carries 98.97 percent of the clearance in the control and 98.5 percent after a 30 percent loss, so the fold ratio differs from 1 by under 1 percent at b = 0.5; the slow state changes over 600 s push it slightly above 1.
* **Bounds.** The block fraction of 0.5 was an arbitrary choice of the analyst. The printed cocaine effect in slices (clearance reduced 21 to 22-fold, Jones 1998 Table 1) corresponds to about 0.95. The frozen variant b = 0.9 gives 0.976 (met); the post hoc values are below.
* **Measurement definition.** "Attenuated" in the rat abstract does not say fold or absolute. The model's absolute increase in the lesioned terminal is 1.17 to 1.22 times larger than control's for b up to 0.9, so the claim is met only in fold terms and only at strong block.
* **Prior literature.** The abstract (search-quoted) reports a significant attenuation against control, repleted and hemolytic-anemic rats; the magnitude and the dose were not read.
* **Prospective falsifier.** A measured attenuation of more than about 6 percent in fold terms at a near-saturating dose would show that transporter density alone does not account for it.

| Arm | Block fraction b | Fold ratio (arm over control) | Absolute increase ratio |
|---|---|---|---|
| `datJ` | 0.25 | 1.006 | 1.393 |
| `datJ` | 0.5 | 1.006 | 1.374 |
| `datJ` | 0.75 | 0.9949 | 1.347 |
| `datJ` | 0.9 | 0.9545 | 1.287 |
| `datJ` | 0.95 | 0.888 | 1.196 |
| `datJ` | 0.99 | 0.671 | 0.9016 |
| `datID70` | 0.25 | 1.004 | 1.223 |
| `datID70` | 0.5 | 1.005 | 1.213 |
| `datID70` | 0.75 | 0.9989 | 1.198 |
| `datID70` | 0.9 | 0.9764 | 1.169 |
| `datID70` | 0.95 | 0.9372 | 1.121 |
| `datID70` | 0.99 | 0.7865 | 0.9391 |
| `datID70_comp` | 0.25 | 1.008 | 1.478 |
| `datID70_comp` | 0.5 | 1.012 | 1.462 |
| `datID70_comp` | 0.75 | 1.01 | 1.448 |
| `datID70_comp` | 0.9 | 0.9973 | 1.424 |
| `datID70_comp` | 0.95 | 0.9661 | 1.377 |
| `datID70_comp` | 0.99 | 0.8062 | 1.146 |

## 7. Post hoc analyses (written after the frozen verdicts were read; none changes a verdict)

Items 1 to 4 were on the protocol's post hoc list; items 5 to 7 were added after the scored results, and their file names say so ([posthoc.py](../experiments/phase07/posthoc.py); outputs in [results/phase-0.7/posthoc/](../results/phase-0.7/posthoc/)).

### 7.1 Extracellular dopamine against clearance: a scaling mismatch in two datasets

| Source | Extracellular ratio | Clearance ratio | Log-slope |
|---|---|---|---|
| data: Jones 1998 heterozygote | 1.755 | 0.5625 | 0.978 |
| data: rat, +30 percent, DAT -30 percent | 1.3 | 0.7 | 0.7356 |
| data: rat, +53 percent, DAT -30 percent | 1.53 | 0.7 | 1.192 |
| arm datJ | 1.356 | 0.565 | 0.5339 |
| arm datJ_D2a | 1.874 | 0.5622 | 1.091 |
| arm datJ_D2b | 2.4 | 0.5593 | 1.507 |
| arm datJ_TH41 | 0.9837 | 0.5671 | -0.02901 |
| arm datJ_comp | 1.777 | 0.5627 | 1 |
| arm datK | 1.27 | 0.6333 | 0.5233 |
| arm datK_D2a | 1.772 | 0.6302 | 1.239 |
| arm datID70 | 1.2 | 0.7017 | 0.5153 |
| arm datID70_D2a | 1.684 | 0.6984 | 1.452 |
| arm datID70_D2b | 2.107 | 0.6955 | 2.052 |
| arm datID70_comp | 1.428 | 0.7001 | 1 |
| arm datID80 | 1.119 | 0.8011 | 0.5072 |
| arm datID80_D2a | 1.573 | 0.7975 | 2.002 |
| arm datID50 | 1.456 | 0.5029 | 0.5467 |

The slope ln(E ratio)/ln(1/clearance ratio) is 1 when the tonic flux is preserved and about 0.5 when it falls with the store. The reference gives 0.507 to 0.547 for every transporter-only lesion from 0.5 to 0.8 of capacity. The heterozygote data give 0.98 (±0.17 from the standard error of the ratio) and the rat range 0.74 to 1.19. Every arm with a store held at control has slope exactly 1 by construction; the autoreceptor arms give 1.09 to 1.45 for the sizes that were measured.

### 7.2 Sustained release at the measured lesions

| Arm | Pulse 1 | Pulse 10 | Pulse 100 | Pulse 300 | G300/G1 (arm) | G300/G1 (control) |
|---|---|---|---|---|---|---|
| `datJ` | 0.7664 | 0.7741 | 0.7966 | 0.7782 | 0.8175 | 0.8051 |
| `datJ_comp` | 1 | 0.9977 | 0.9849 | 0.9565 | 0.7701 | 0.8051 |
| `datJ_D2a` | 1.054 | 1.048 | 1.019 | 0.9826 | 0.7509 | 0.8051 |
| `datID70` | 0.8422 | 0.8482 | 0.8701 | 0.86 | 0.8221 | 0.8051 |
| `datID70_comp` | 1 | 0.9989 | 0.9933 | 0.9805 | 0.7894 | 0.8051 |
| `datID70_D2a` | 1.176 | 1.165 | 1.097 | 1.079 | 0.7386 | 0.8051 |

| Arm | Window 1 | Window 2 | Window 3 | Window 4 | G4/G1 (arm) | G4/G1 (control) |
|---|---|---|---|---|---|---|
| `datJ` | 0.7674 | 0.7415 | 0.7189 | 0.6996 | 0.6972 | 0.7648 |
| `datJ_comp` | 0.9964 | 0.9389 | 0.8898 | 0.8487 | 0.6514 | 0.7648 |
| `datJ_D2a` | 1.049 | 0.9857 | 0.9363 | 0.9 | 0.6562 | 0.7648 |
| `datID70` | 0.8432 | 0.8263 | 0.8114 | 0.7986 | 0.7243 | 0.7648 |
| `datID70_comp` | 0.9977 | 0.962 | 0.9313 | 0.9057 | 0.6942 | 0.7648 |
| `datID70_D2a` | 1.17 | 1.114 | 1.071 | 1.038 | 0.6786 | 0.7648 |

![Release over repeated stimulation relative to control at the same pulse, at the measured lesions](../results/phase-0.7/figures/fig3_sustained_release_posthoc.png)

Figure 3 (table view: [fig3_sustained_release_posthoc.csv](../results/phase-0.7/figures/fig3_sustained_release_posthoc.csv)).

* **A transporter-only lesion keeps a constant deficit over a 1 Hz train**: 0.77 to 0.80 of control for the heterozygote size and 0.84 to 0.87 for the rat size. Over the K+ windows it also loses 5 to 9 percent relative to control (the within-arm fourth over first window is 0.70 and 0.72 against the control's 0.76).
* **A store held at control hides the lesion at the first pulse and exposes it later.** The deficit is 4 percent (heterozygote size) and 2 percent (rat size) at pulse 300 of the 1 Hz train, and 15 and 9 percent at the fourth 5 s window (fourth over first window). The autoreceptor arms start above control (1.05 and 1.18) and decline by 7 and 8 percent over the train and by 14 and 11 percent over the windows.
* **A voltammetric peak would not show the deficit.** The extracellular peak of a lesion with the store held is about 1.2 times control's throughout the train (1.21 to 1.28 at the heterozygote size, 1.16 to 1.19 at the rat size, over all 300 pulses), because clearance is slower; the within-animal decline across the train is the readout that carries it.

### 7.3 Michaelis-constant assumption

| Arm | Km factor | E ratio | Tissue ratio | G ratio | Peak ratio | Tau ratio | Fold ratio |
|---|---|---|---|---|---|---|---|
| `datJ` | 1 | 1.356 | 0.7622 | 0.7664 | 0.8242 | 1.65 | 1.006 |
| `datJ` | 1.6 | 1.352 | 0.7638 | 0.7679 | 0.7976 | 1.424 | 1.002 |
| `datJ` | 2 | 1.351 | 0.7643 | 0.7685 | 0.7853 | 1.351 | 1 |
| `datK` | 1 | 1.27 | 0.8005 | 0.8043 | 0.8541 | 1.49 | 1.006 |
| `datK` | 1.6 | 1.267 | 0.8022 | 0.8059 | 0.8232 | 1.281 | 1.001 |
| `datK` | 2 | 1.266 | 0.8028 | 0.8065 | 0.8089 | 1.213 | 0.9999 |
| `datID70` | 1 | 1.2 | 0.839 | 0.8422 | 0.8837 | 1.361 | 1.005 |
| `datID70` | 1.6 | 1.197 | 0.8407 | 0.8439 | 0.8481 | 1.165 | 1.001 |
| `datID70` | 2 | 1.196 | 0.8413 | 0.8445 | 0.8317 | 1.101 | 0.9994 |

Raising Km by 1.6 or 2 with Vmax/Km held at the measured ratio changes the resting claims by under 0.5 percent, the pulse peak by up to 6 percent and the decay-time ratio by up to 18 percent; the model's decay-time ratio for the second heterozygote is closest to the measured 1.58 with Km unchanged (1.49). The verdicts do not depend on the assumption.

### 7.4 Autoreceptor bounds and an exploratory compatibility window (added)

| Bound | Autoreceptor half-point multiplier |
|---|---|
| rat: largest autoreceptor half-point multiplier with tissue ratio <= R2 upper edge | 1.734 |
| rat: largest multiplier with extracellular ratio <= R1 upper edge | 1.99 |
| heterozygote: smallest multiplier with extracellular ratio >= J1 lower edge | 1.105 |
| heterozygote: largest multiplier with tissue ratio <= J6 upper edge | 1.513 |

| Autoreceptor multiplier | E ratio | Tissue ratio | J1, J3, J6 met | g for J2 (low to high) | Feasible |
|---|---|---|---|---|---|
| 1 | 1.356 | 0.7622 | False | 0.5138 to 0.9542 | False |
| 1.1 | 1.409 | 0.792 | False | 0.4947 to 0.9188 | False |
| 1.15 | 1.436 | 0.8071 | True | 0.4856 to 0.9019 | True |
| 1.3 | 1.517 | 0.8527 | True | 0.4601 to 0.8545 | True |
| 1.5 | 1.623 | 0.9128 | True | 0.4304 to 0.7993 | True |
| 1.55 | 1.65 | 0.9277 | False | 0.4237 to 0.7868 | False |
| 2 | 1.874 | 1.055 | False | 0.3737 to 0.6941 | False |

J1, J3 and J6 are met together for autoreceptor multipliers from 1.15 to 1.5; a feasible evoked factor g (at most 1) exists in the same range.

For the rat, the tissue band bounds the autoreceptor half-point multiplier at 1.73 (a sensitivity loss of at most 42 percent) and the extracellular band at 1.99. For the heterozygote the extracellular band needs at least 1.105 and the tissue band allows at most 1.513. In that window, and only there, an evoked-only factor g of 0.43 to 0.90 meets J2 as well. The window fits two parameters to the same printed values; it shows that a consistent combination exists. It is not evidence for the mechanism.

## 8. Evidence for and against DDRI

DDRI is the hypothesis NG-H5: developmental iron restriction causes a persistent transporter insufficiency that impairs dopamine recycling and produces a disproportionate failure of sustained neurotransmission despite compensatory synthesis. This phase tests the transporter premise and quantifies the consequence for sustained release in the reference structure. Entries count with equal weight.

**For, or not against**

| # | Evidence | Where | Class |
|---|---|---|---|
| 1 | A transporter loss of 20 to 30 percent is measured in iron-deficient rat striatum, with slower uptake and raised extracellular dopamine | S03 to S07 | established literature, abstract-level |
| 2 | The reference with that lesion alone reproduces raised extracellular dopamine (edge), tissue dopamine not raised and unchanged fractional K+ release | 5.2 | frozen verdict, held out |
| 3 | In transporter-reduced striatum evoked release falls (about 0.56) more than tissue dopamine (0.75 derived), the qualitative shape of "failure of stimulated transmission despite a maintained store" | Jones 1998; evidence section 2 | established literature, derived |
| 4 | Compensation of the store hides the lesion at the first pulse and exposes a deficit under repetition | 7.2 | post hoc, in model |

**Against, or limiting**

| # | Evidence | Where | Class |
|---|---|---|---|
| 1 | The reference cannot reproduce the heterozygote's preserved tonic flux with halved evoked release, nor its metabolite ratios; no arm meets J1 and J2 | 5.1 | frozen verdict, predicted before the run |
| 2 | At the measured lesion sizes the reference predicts only a small sustained-release deficit: at most 8 percent over a 1 Hz train of 300 pulses and 5 to 15 percent over four strong K+ windows | 7.2 | post hoc, in model |
| 3 | The attenuated block response of the rat is not reproduced at the frozen 50 percent block (and only weakly at 90 percent) | 6 | frozen verdict, applicability-dependent |
| 4 | Tissue dopamine and metabolites disagree across rat and mouse studies; prefrontal extracellular dopamine is lower, not higher | evidence section 6 | contradictory evidence kept |
| 5 | Iron deficiency in the PC12 benchmark of Phase 0.6 acts on exocytosis, which the transporter arms cannot represent | Phase 0.6 | frozen verdict |

DDRI stays an unvalidated mechanistic hypothesis. The new quantitative statement is a bound: **if the transporter loss measured in iron-deficient rats is the only change, the reference predicts at most about 8 percent loss of release over a 1 Hz train and about 15 percent over four strong K+ windows, so a large sustained failure would have to come from elsewhere.** The bound holds for the reference structure and the measured lesion size; a different release structure would change it.

## 9. Registry and index changes

`evidence/discoveries.json` updates NG-H5, NG-H6 and NG-H7 and adds NG-027 to NG-030; [DISCOVERIES.md](../DISCOVERIES.md) has the matching index rows.

| ID | Claim in one line | Status | Commit |
|---|---|---|---|
| NG-H5 | DDRI: transporter premise partly compatible in iron-deficient rat striatum (row P-ii); sustained release untested; predicted sustained deficit small; not falsified | Unvalidated mechanistic hypothesis (qualified) | 03d8008 |
| NG-H6 | No store-proportional arm meets both the basal extracellular rise and the evoked-release deficit of the DAT heterozygote (predicted before the run) | Reproduced computational finding (prediction confirmed) | c0f4a9c |
| NG-H7 | The measured DAT lesion alone reproduces the iron-deficient rat's extracellular dopamine, tissue dopamine, K+ release and block response | Falsified hypothesis (tested variant: transporter-only lesion at the measured size; R4 not met, applicability-dependent) | c0f4a9c |
| NG-027 | The reference's extracellular dopamine rises with exponent 0.51 to 0.55 of the clearance deficit at every lesion size; the heterozygote data give 0.98 and the rat range 0.74 to 1.19 | Experimental contradiction (tested variant: store-proportional tonic release; rat values abstract-level) | 692380c |
| NG-028 | At the measured lesion sizes the reference predicts at most 8 percent (last over first pulse of a 1 Hz train of 300) and 15 percent (fourth over first of four K+ windows) extra release deficit relative to control, and none over the train for transporter-only arms | Candidate novel prediction | d8c7d0a |
| NG-029 | The reference's autoreceptor lowers synthesis by about a third when the transporter falls; a mild autoreceptor desensitization with an evoked-only factor is a compatibility region for the heterozygote; the rat tissue band bounds the presynaptic loss at 42 percent | Candidate novel prediction | d8c7d0a |
| NG-030 | The fold response to partial reuptake block is nearly independent of a 30 percent transporter lesion (1.005 at 50 percent block, 0.976 at 90, 0.937 at 95); the absolute increase is larger | Reproduced computational finding | d8c7d0a |

No literature search for novelty was made beyond generic queries; "novel" means untested here.

## 10. The experiment that would best test the predictions

**Design.** Iron-deficient (post-weaning, 4 against 80 µg Fe/g for 5 weeks) and control rats, or DAT heterozygotes and wild types, in the same animals: (1) the resting extracellular concentration by no-net-flux microdialysis, (2) fast-scan voltammetry in slices or in vivo for single-pulse peak, evoked release and decay, (3) a train, as the ratio of release at pulse 300 to pulse 1 of a 1 Hz train and of the fourth to the first of four 5 s K+ windows 120 s apart, (4) the same after a D2 antagonist, (5) tissue dopamine per terminal with counted terminals.

| Measurement | Transporter-only reference | Store held by compensation | Autoreceptor desensitization |
|---|---|---|---|
| Resting extracellular dopamine (lesion at 0.70 of capacity) | 1.20 | 1.43 | 1.68 (a = 2) |
| Release per pulse, first pulse | 0.84 | 1.00 | 1.18 |
| Release at pulse 300 over pulse 1 against control's 0.805 | 0.82 | 0.79 | 0.74 |
| Fourth over first K+ window against control's 0.765 | 0.72 | 0.69 | 0.68 |
| Effect of a D2 antagonist on evoked release | none | none | restores toward control |

If the sustained deficit measured in iron-deficient rats is far larger than the 2 to 15 percent the transporter route supplies at the measured size, something else acts. If the heterozygote's evoked deficit is restored by a D2 antagonist, the autoreceptor reading gains support.

## 11. Limits and what was not done

* **Data.** The rat claims are read at abstract level or as directions; the heterozygote tissue dopamine is derived from two rounded ratios; J2 is a verbal reading of an unread figure; K1 has no error term. Bands are the analyst's, from printed values by recorded rules.
* **Preparation.** Mouse values test a model with mixed printed parameters; slice and in vivo measurements are mixed; the model's extracellular space is one well-mixed compartment; whole-tissue values are not per terminal (see NG-013-C1 on the unmerged publication branch, which also withdraws "not a sign error" for transporter overexpression; no gain arm is scored here).
* **Hypothesized parameters.** The D2 arms in the mouse and the store-held arms (P = 1) are hypotheses; the rat D2 arms assume all measured D2 loss is presynaptic.
* **Fitted claims.** None of the frozen claims was fitted. The compatibility window of 7.4 fits two parameters.
* **Process.** The smoke run, the arbitrary primary block fraction (Erratum 1) and the surprise are disclosed; the verdicts of the transporter-only arms were foregone from committed rows.
* **Access.** PubMed, DOI and Europe PMC were not reachable and a second PMC download met a reCAPTCHA interstitial that was not bypassed; most of the rat sources are therefore not script-verified.
* **Not done.** Repeated stimulation was not measured; no iron variable; no DAT-gain arm; the extension of Phase 0.6 was not applied here; no clinical, diagnostic or human comparison.

## 12. Reproduction and records

```
python -I tools/verify_phase07_sources.py --jones PAGE                                  # evidence checks
python -m unittest discover -s tests                                                    # whole suite, log results/phase-0.7/suite_final.log
python -m experiments.phase07.run --out results/phase-0.7/run                           # gates and grid (17.6 s)
python -m experiments.phase07.score --run results/phase-0.7/run
python -m experiments.phase07.posthoc --run results/phase-0.7/run --out results/phase-0.7/posthoc
python -m experiments.phase07.figures --run results/phase-0.7/run --posthoc results/phase-0.7/posthoc --out results/phase-0.7/figures
python -m experiments.phase07.report_tables --run results/phase-0.7/run --posthoc results/phase-0.7/posthoc --out results/phase-0.7/report_tables.md
sha256sum -c manifests/phase07-sha256.txt
```

* **Commits.** Freeze c0f4a9c; hypotheses 63b69dc; engine and tests 13a2f3f; raw outputs d87a704; scorer outputs 692380c; post hoc d8c7d0a; figures, tables and this report in the commits that follow.
* **Records.** [run_manifest.json](../results/phase-0.7/run/run_manifest.json), [score_manifest.json](../results/phase-0.7/run/score_manifest.json), [posthoc_manifest.json](../results/phase-0.7/posthoc/posthoc_manifest.json), [figures_manifest.json](../results/phase-0.7/figures/figures_manifest.json), actual stdout in `results/phase-0.7/*.log` and the SHA-256 manifest [manifests/phase07-sha256.txt](../manifests/phase07-sha256.txt).
* **Re-execution.** After the report was assembled, the run, the scorer and the post hoc job were executed a second time into a scratch directory in the same container (same package versions; about 40 s in all; code of the run path unchanged since 13a2f3f). All 9 raw and scored data files and all 8 post hoc CSV files are byte-identical to the committed ones; only logs (timings, start and end lines, paths) and manifests (git HEAD, the protocol hash after Erratum 1, the uncommitted-path list, the hash of the run manifest) differ ([rerun_comparison.log](../results/phase-0.7/rerun_comparison.log), with the stdout of the three commands). This shows the computation is deterministic here; it does not test another platform or package versions.
