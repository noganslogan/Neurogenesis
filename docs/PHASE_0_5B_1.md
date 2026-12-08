# What insufficient L-DOPA production does in a dopamine terminal

**Acute loss of synthesis can be almost invisible on the first release. After equilibration, the stronger hidden-recovery phenotype failed its prospective test.** At half TH capacity, the first pulse after an acute switch released 5.85115 µM-equivalent, the same as control to five decimals. After equilibration at that same capacity, the first pulse released 4.84600, and the recovering vesicular store 15 minutes after a 1,000-pulse train was 22.5180 µM against 37.1882 in control. Mild deficiencies could hide at rest, but none that also passed the initial-release screen had a 20% recovery-store deficit.

The question concerns a single, well-mixed terminal reconstructed from Best, Nijhout and Reed. All effect sizes below are deterministic model outputs. The phase supplies no independent tissue validation, diagnostic classification or mapping to attention, motivation or behavior. The [preregistered design](../experiments/phase05b1/PROTOCOL.md) was published at [a9d168a](https://github.com/noganslogan/Neurogenesis/commit/a9d168a584a8339b908a64b44c7cfba49920c81f) before new experiments. [Commands and data dictionary](../experiments/phase05b1/README.md) · [Raw data and scored outputs](../results/phase-0.5B-1/)

## Baseline and the observable being tested

Seven Figure 1 concentrations matched their printed precision. All nine matched the independent algebraic reduction to 3.77×10⁻⁸ µM. The largest reference resting derivative was 7.50×10⁻⁹ µM/h. WT single-pulse peak E was 5.177506 µM. Both archived 1,000-pulse compensated-turnover release profiles reproduced, with maximum absolute errors of 1.16×10⁻⁸ and 2.46×10⁻⁸ µM-equivalent. Figure 5 TH-block E half-decays were 159.565 and 36.946 minutes against the published model's 160 and 37. Figure 9A feedback-on/off TH sweeps reproduced all 62 previous trace points within 6.0×10⁻¹³ µM/h. RMSE against the digitized curves was 0.159 and 0.179 µM/h. A supplementary replay of Figures 3, 5, 9 and 11 also agreed with all 14,603 archived series samples to the stored precision. [Replay statistics](../results/phase-0.5B-1/publication.log) · [Raster errors](../results/phase-0.5B-1/publication_raster.csv)

These are publication and software reproduction checks. The 300 ms WT peak above is an archived numerical target; the original Figure 7 amplitude/time-axis and observation-mapping limitations persist. [Baseline measurements](../results/phase-0.5B-1/baseline.csv) · [Published model](https://pmc.ncbi.nlm.nih.gov/articles/PMC2755466/) · [Earlier corrections](PHASE_0_4.md)

The printed TH equation multiplies catalytic capacity by the tyrosine and BH4 kinetic term, tyrosine substrate inhibition and the extracellular-DA-dependent autoreceptor multiplier. Cytosolic dopamine also contributes product inhibition. AADC follows Vmax·L/(Km+L). In the rescue extension alone, dL/dt=TH+U−AADC. Summing the cytosolic, vesicular and extracellular DA equations gives d(C+V+E)/dt=AADC−cytosolic disposal−extracellular catabolism−extracellular removal. Gross release, uptake, VMAT loading and vesicle leakage cancel pairwise. BH2+BH4 is conserved. The implicit equal-effective-volume convention permits concentration-equivalent balances; physical amounts would require compartment volumes. Basal fire remains 1/h, each exploratory pulse replaces this with 900/h for 300 ms. All train amounts include the stated timing convention in the [dictionary](../experiments/phase05b1/README.md).

## A and B. The first change and the extent of compensation

At the instant TH capacity is halved, TH flux changes from 27.29919 to 13.64960 µM/h. All nine concentrations are continuous. The derivatives of BH2 and L-DOPA each fall by 13.64960 µM/h and those of BH4 and free tyrosine each rise by that amount. AADC, vesicular release and DAT flux have zero instantaneous change. L-DOPA is the first concentration to cross the 1% detector in the acute 1-s train, at 1.87913 s for half TH. Gross release first exceeds its 5% difference threshold at pulse 801. In unstimulated rest the first sampled 1% L-DOPA change was already present at 1 s. The detectable state, the exact simultaneous slope changes and the first abnormal release answer different timing questions. [Derivative audit](../results/phase-0.5B-1/acute_onset.csv) · [Onset times](../results/phase-0.5B-1/acute_first_divergence.csv)

| Equilibrium measurement | WT | 50% TH |
|---|---:|---:|
| BH2 / BH4, µM | 40.8552 / 319.1448 | 32.2144 / 327.7856 |
| Free tyrosine / tyrosine pool, µM | 125.7027 / 942.7703 | 130.1599 / 976.1993 |
| L-DOPA, µM | 0.355861 | 0.256892 |
| Cytosolic / vesicular DA, µM | 2.64695 / 80.96621 | 1.90360 / 67.05520 |
| Extracellular DA, nM | 2.023684 | 1.673111 |
| HVA, µM | 7.67818 | 5.52252 |
| TH = AADC, µM/h | 27.29919 | 19.72195 |
| Gross loading / leakage, µM/h | 3319.615 / 3238.649 | 2749.263 / 2682.208 |
| DAT recapture, µM/h | 80.13652 | 66.36924 |
| Cytosolic disposal / extracellular catabolism / removal, µM/h | 26.46950 / 0.02022 / 0.80947 | 19.03598 / 0.01672 / 0.66925 |
| Autoreceptor synthesis multiplier | 1.00028 | 1.45027 |

Lower extracellular DA relieves synthesis inhibition. At half capacity the remaining enzyme delivers **72.24% of WT synthesis**, compared with 49.66% when the autoreceptor factor is fixed at its WT value. Fixing the factor leaves E at 1.302 nM instead of 1.673 nM. Thus feedback accounts for 56.08% of the measured deviation from a straight line between zero and full capacity in the E response. Substrate and cofactor shifts, a saturating loading law and lower disposal also matter. The higher feedback multiplier is a response of the existing equations. DAT and VMAT capacities are unchanged in this experiment, even as their fluxes fall. At complete equilibrated blockade the multiplier reaches its ceiling of five, yet the dopamine-free stationary solution has zero synthesis and zero release. [All 13 settings and feedback controls](../results/phase-0.5B-1/parameter_sensitivity.csv)

## C and D. Sustained activity, recovery and operational thresholds

The table uses the 1-s schedule. Initial and late release are gross active amounts, in µM-equivalent. The 15-minute store is measured from the offset of pulse 1,000. Recovery half-time refers to closing half the initial vesicular deficit relative to that configuration's own equilibrium.

| TH and initial condition | First release | Pulse 1,000 | 15-min store, µM | Own recovery half-time, min |
|---|---:|---:|---:|---:|
| 100%, equilibrated | 5.85115 | 0.54487 | 37.18824 | 19.74 |
| 50%, acute | 5.85115 | 0.49931 | 22.79811 | 31.02 |
| 50%, equilibrated | 4.84600 | 0.48278 | 22.51803 | 31.20 |
| 25%, equilibrated | 3.99069 | 0.43641 | 14.18344 | 51.37 |
| 90%, equilibrated | 5.68434 | 0.53401 | 34.52815 | 21.08 |

At equilibrated 50% TH, first release was 17.18% lower, late release 11.40% lower and the 15-minute store 39.45% lower. The own-equilibrium half-time also increased by 58.09%, showing that the absolute deficit includes a genuine slowing of fractional return. The own-target 90/95/99% times were 108.27/145.98/234.89 minutes, against 84.87/118.82/199.12 in WT. At half TH the 90% gap closure toward the WT store was never reached during six hours. Recovery can be the more sensitive readout, but an equilibrated terminal can already reveal deficiency on its first pulse. [Recovery estimates and censoring](../results/phase-0.5B-1/recovery_analysis.csv)

Only 90% and 95% TH passed the equilibrated 5% joint resting-E/initial-release screen, giving six arm/schedule combinations. Their lowest 15-minute store was **92.85% of matched WT**. Even reducing the impairment cutoff to 10% yielded zero hits within the 5% near-reference band. Relaxing both definitions to 10% admitted three recovery hits among nine arm/schedules. Using a 10% near band with the original 20% impairment cutoff still yielded zero. Rest E and first release correlated with late output within the one-parameter equilibrated sweep (1-s Pearson r=0.9789 and 0.9796 across all 13 levels, including the zero endpoint). Both predictors were operationally constant in the acute sweep. A correlation over a designed sweep is not an out-of-sample predictor. [Threshold sensitivity](../results/phase-0.5B-1/hidden_threshold_sensitivity.csv) · [Correlations](../results/phase-0.5B-1/prediction_correlations.csv)

At half TH after an acute switch, pulse 1,000 retained 96.73%, 91.64% and 72.52% of schedule-matched WT at 0.5, 1 and 3 s onset spacing. The longer schedule gives an altered synthesis rate more time to matter. At matched 498.3 s elapsed, the corresponding equilibrated half-TH amounts were 0.43083, 0.92416 and 2.06752 after 997, 499 and 167 pulses. Equal counts and equal elapsed times probe different demands. The equilibrated 80%-of-WT late-release boundary fell in 10.00–10.94%, 24.06–25.00% and 61.72–62.50% TH at the three intervals. The lower 95%-of-WT resting-E boundary fell in 82.50–83.44% TH. These are continuous, schedule-dependent responses crossing investigator-defined cutoffs. Vesicular depletion and limited replacement account for changing sensitivity. We have no mathematical evidence for a bifurcation. [Bisection records](../results/phase-0.5B-1/threshold_brackets.csv) · [Elapsed-time controls](../results/phase-0.5B-1/schedule_controls.csv)

At equilibrated 10% TH and 15-minute rests, pulse 100 of successive trains delivered 89.33%, 82.99% and 75.26% of matched WT. When the first two train slots were replaced by tonic rest, the last train retained 89.33%. Repeated demand therefore added impairment beyond elapsed time in an already equilibrated arm. The largest frozen-score increase in deficit was 35.15 percentage points, from the acute zero-capacity arm with 60-minute rests. Its time-only control also declined, making the equilibrated example the cleaner evidence for incomplete recovery. [Cycle and sham outcomes](../results/phase-0.5B-1/cycle_analysis.csv)

![Rest, repeated release and the factorial interaction](../results/phase-0.5B-1/atlas.png)

## E. Synthesis and recycling can hide each other at rest

Over the 1-s, 1,000-pulse WT train, gross release including tonic gaps was 1084.203 µM-equivalent, DAT recaptured 1026.968 and AADC supplied 4.361. At equilibrated half TH they were 1015.360, 970.308 and 2.385. Existing stores and reuse sustain early output. Irreversible disposal drains the store across cycles, while slower synthesis limits replacement. DAT/AADC increases from 235.5 to 406.8 even though absolute recapture falls. These ratios count repeated throughput and cannot establish the molecular origin of each released molecule. [Directional budgets](../results/phase-0.5B-1/compensation_analysis.csv)

At 25% TH, raising DAT from 25% to 100% to 150% increased late release from 0.033166 to 0.436413 to 0.729429. The last value exceeded unmodified WT (0.544867) but remained below its own DAT-only control (0.916842). The two reference choices answer different questions. In the 25% TH / 25% DAT cell, joint release was 0.033166 against single values 0.436413 and 0.080413. An additive prediction would be negative (−0.02804), impossible for gross release. The difference-in-differences was **positive** (+0.061207, +11.23% WT) even though the multiplicative interaction was 0.51495. None of the 12 reduced/reduced cells met both frozen amplification criteria. The strongest absolute additive interaction across the full grid was at 25% TH / 150% DAT (−14.49% WT, multiplicative 0.9933). Its midpoint toward WT, 62.5% TH / 125% DAT, gave −2.57% and 1.0029. A large absolute contrast alone is insufficient evidence for selective recycling rescue. [Factorial interactions and controls](../results/phase-0.5B-1/interaction_analysis.csv)

Two **reduced/reduced** configurations demonstrate a separate ambiguity. At TH/DAT=25%/25% and 90%/75%, resting E was 2.2652 vs 2.262 nM, within 0.2%. Yet stores were 23.3266 vs 68.0266 µM, first release 1.68580 vs 4.91609, and late release **0.033166 vs 0.336234**. DAT recaptured 136.70 vs 738.01 and AADC supplied 0.966 vs 3.555 µM-equivalent. At rest release is balanced by DAT plus extracellular disposal; two lower opposing flows can yield the same E as two higher flows. The pair was selected after screening, and its first releases were already distinguishable. Full adaptive replays, ±1% TH probes and six drive/spacing combinations preserved the late ordering. The high/low late ratio across the six schedules ranged from about 5.9 to 11.9. This extends earlier in-model ambiguity; biological novelty is unestablished. [Matched pairs](../results/phase-0.5B-1/matched_phenotypes.csv) · [Independent probes](../results/phase-0.5B-1/matched_pair_sensitivity.csv)

## F. Similar dopamine outputs can have different precursor fingerprints

| One change, equilibrated | Rest L-DOPA, µM | Rest E, nM | Pulse 1,000, µM-equivalent |
|---|---:|---:|---:|
| WT | 0.355861 | 2.02368 | 0.544867 |
| Half blood tyrosine | 0.359133 | 2.03374 | 0.546956 |
| Half conserved pterin total | 0.345167 | 1.990 | 0.538724 |
| Double inhibitory autoreceptor weight | 0.306253 | 1.860 | 0.533291 |
| Half AADC capacity | 0.713676 | 2.02368 | 0.541966 |
| Double AADC Km | 0.711722 | 2.02368 | 0.541980 |

Half blood tyrosine slightly raised resting L-DOPA. The reference has both substrate limitation and tyrosine substrate inhibition. The net local response depends on where free tyrosine sits on that curve. Halving conserved BH2+BH4 changes the available pool and allows free BH4 to re-equilibrate. Doubling the inhibitory weight changes a different feedback term. None is equivalent to halving TH.

For AADC throughput q at finite equilibrium, L=Km·q/(Vmax−q). The model has no other L-DOPA loss. Lowering Vmax or raising Km can therefore raise L until the same q is delivered. Both AADC perturbations almost doubled resting L while leaving steady DA and steady AADC throughput unchanged. Immediately after changing kinetics at WT concentrations, AADC was 13.64960 or 13.66825 rather than 27.29919 µM/h, and L initially accumulated. Thus high L can accompany reduced **acute** DA production, but a persistent reduction at equilibrium failed in these two arms. During a train their L and DA fingerprints were close enough that one extracellular measurement could not identify which kinetic parameter changed. [Acute kinetic controls](../results/phase-0.5B-1/acute_aadc_controls.csv) · [Upstream comparisons](../results/phase-0.5B-1/upstream_pairs.csv)

## G. Restoring precursor, stores and release have different time courses

All rows below start from equilibrated 25% TH. Treatment begins one hour before the 1-s train. The finite source is applied for the first 15 minutes and washed out for 45 minutes. Constant and transient input are 20.4744 µM/h during delivery. The target arm starts with a 0.16499 µM precursor bolus and a one-sided controlled source. Endogenous restoration changes TH back to its reference capacity without adding external precursor.

| Intervention | L at challenge, µM | V at challenge, µM | First release | Pulse 1,000 | 15-min V, µM |
|---|---:|---:|---:|---:|---:|
| Untreated | 0.190869 | 55.2182 | 3.99069 | 0.436413 | 14.1834 |
| Constant source | 0.389952 | 68.5013 | 4.95051 | 0.572678 | 21.0964 |
| Transient source | 0.175332 | 57.5902 | 4.16208 | 0.440497 | 14.2445 |
| Target reference resting L | 0.355861 | 65.1686 | 4.70970 | 0.583636 | 16.7414 |
| Restore endogenous TH | 0.418596 | 74.3033 | 5.36974 | 0.538458 | 37.0318 |
| Unmodified WT comparison | 0.355861 | 80.9662 | 5.85115 | 0.544867 | 37.1882 |

The target arm's starting C and E were 1.82636 µM and 1.626 nM, below WT. First release was 80.49% of WT, late release was 107.12%, DAT/gross was 95.70% versus 94.72%, and the 15-minute store was only 45.02% of WT. Sampled L during the train stayed between 0.355861 and 0.355886 µM. A one-sided source cannot remove an excess. At 50% TH its maximum was 0.356432 µM. Constant supplementation suppressed train-integrated endogenous TH from 1.22682 untreated to 1.04420 µM-equivalent at 25% TH. The transient arm briefly reached 0.45072 µM L, then began the train below the untreated resting L. Endogenous restoration also overshot, reaching 0.70881 µM L during the sampled pretreatment period. [Treatment time courses](../results/phase-0.5B-1/rescue_treatment.csv.gz) · [Rescue analysis](../results/phase-0.5B-1/rescue_analysis.csv)

A control separates incomplete store recovery from the effect of forcing a resting target during activity. After the targeted 25% arm equilibrated, its resting store and first release returned to WT (80.9662 and 5.85115). Late release was 0.602141. Applying the same controller to **healthy WT** gave 0.602336, compared with 0.544867 in freely responding WT. Most late overshoot thus follows from preventing the normal activity-associated decrease in L. A tracer or an intervention targeting the free WT L trajectory would distinguish a reserve effect from forced precursor availability. Varying controller gain from 360 to 36,000/h preserved the conclusion. This source omits absorption, transport, competition and peripheral metabolism. [Settled and WT target controls](../results/phase-0.5B-1/settled_rescue_controls.csv) · [Gain sensitivity](../results/phase-0.5B-1/controller_sensitivity.csv)

![Recovery time course and rescue comparison](../results/phase-0.5B-1/recovery_rescue.png)

## Prospective verdicts

| Prediction | Outcome | Decisive observation |
|---|---|---|
| P1 nonlinear feedback compensation | Supported | Half-TH E departed from the endpoint chord by 0.326765 WT. Fixing feedback removed 56.08% of that departure. |
| P2 acute first release is spared relative to sustained release | Supported | Maximum additional late deficit was 75.58 percentage points, at zero TH and 3-s spacing. Half TH also met the rule. |
| P3 near-normal rest and first release hide ≥20% recovery-store impairment | Unsupported | Lowest eligible store was 92.85% of WT. |
| P4 reduced DAT selectively amplifies TH loss on both interaction scales | Unsupported | 0 of 12 reduced/reduced cells passed. Floor effects mattered. |
| P5 distinct precursor defects yield distinguishable fingerprints | Supported | Largest pairwise fractional difference was 64.00%; the two AADC perturbations also show incomplete identifiability. |
| P6 restoring L can leave a downstream discrepancy | Supported | Both primary targeted rescues held measured L within 5%. Largest downstream deviation was 54.98%. |
| P7 successive cycles reveal additional impairment | Supported | Largest increase was 35.15 percentage points. At 10% equilibrated TH it was 14.07 points with a time-matched sham. |
| P8 increased reliance on recycling conceals deficiency by the frozen joint test | Unsupported | At eligible 90% TH, cutting DAT in half added only 0.80 percentage points of normalized late deficit beyond its WT effect. The supplemental 95% arm likewise failed. |

[Scored hypotheses](../results/phase-0.5B-1/hypothesis_verdicts.csv)

## Evidence, limits and next experiment

**Established biochemical mechanisms.** TH uses tyrosine and BH4 to generate L-DOPA, AADC decarboxylates it, D2 autoreceptor signaling can regulate synthesis, and dopamine transport supports reuse. Direct human TH assays show that BH4 binding and its phosphorylation dependence are more complex than one fixed term. Recombinant human AADC catalyzes L-DOPA decarboxylation. Mouse autoreceptor deletion altered synthesis even with similar striatal tissue dopamine. DAT-null mouse measurements show dependence on synthesis when uptake is unavailable, alongside longer-term changes that this single-parameter model cannot represent. The studies establish directions and mechanisms in particular preparations, not the numerical gains of this model. [TH and BH4 binding](https://doi.org/10.1046/j.1432-1327.1999.00445.x) · [Dopamine inhibition of TH](https://pubmed.ncbi.nlm.nih.gov/6141765/) · [AADC assay](https://pubmed.ncbi.nlm.nih.gov/2117047/) · [D2 autoreceptor experiment](https://doi.org/10.1038/nn.2862) · [DAT and synthesis](https://pmc.ncbi.nlm.nih.gov/articles/PMC19957/)

**Model-specific evidence.** The pulse numbers, operating boundaries, tenfold matched-E split, AADC equilibrium identity and rescue histories follow the reconstructed equations. The nine-state model has one continuous store, instant E-to-TH feedback, lumped degradation, inferred cofactor initialization and no sensor model. A 1,000-pulse 3-s train also lasts three times as long as a 1-s train. Candidate comparisons were selected from a finite exploratory grid. Independent solver replay verifies arithmetic, not physiology or biological uniqueness. Physiological firing, illness, development, terminal number and cognitive outcomes were not modeled. A structurally different dopamine model might eliminate these signatures entirely.

**Next experiment.** The clearest falsifiable prediction is that joint changes in synthesis and uptake can preserve basal extracellular dopamine while markedly changing the store and recovery. In an independently characterized preparation, compare conditions selected solely for matched resting extracellular dopamine. Measure precursor and newly synthesized dopamine, vesicular content, uptake, and repeated evoked release with independent readouts and normalization for terminal density. Record recovery in the same preparations. Prespecify matched first-release strata as a separate test of P3. If matched preparations retain comparable stores, evoked release and recovery despite verified differences in TH/DAT flux, the proposed mechanism loses support. Measuring both the onset and recovered state would also test whether the rescue discrepancy disappears once stores refill. These are proposed tests. The five Track A validation objectives remain open.

**Completion and verification.** The atlas contains 1,285 fingerprints, including 858 planned/refined prefix records for 130 parameter, initial-condition and schedule combinations. The other 427 rows cover repeated cycles, timing controls, cutoff refinement, feedback, and sensitivity checks. Each prefix of a given train shares that trajectory. A–G were executed with the isolated and factorial controls, staged refinement and two selected rescue severities. Six hours is a censoring horizon, and only representative configurations have independent solver replays. The actual suite passed 45 tests, including the pre-existing 38. The worst primary DOP853 comparison differed by 1.24×10⁻⁷ µM-equivalent in per-pulse release and 1.80×10⁻⁶ µM in pulse-offset states. Independent LSODA/Radau six-hour recovery differed by at most 2.25×10⁻⁷ µM in the four selected comparisons. The largest absolute primary train-wide residual among the DA, vesicle and precursor balances was 9.30×10⁻⁹ µM-equivalent (from archived rounded tables). The lowest state was exactly zero on the complete-block equilibrium. A first uniform-step attempt failed the archived train gate. A rescue equilibrium failed the rate-residual criterion with LSODA and passed on reintegration with Radau. A cached shared library invalidated the first controller-gain diagnostic and was replaced with gain-specific compilation. The exclusions and failed logs remain archived. [Solver checks](../results/phase-0.5B-1/verification.csv) · [Independent candidate checks](../results/phase-0.5B-1/independent_checks.csv) · [Test log](../results/phase-0.5B-1/tests.log)
