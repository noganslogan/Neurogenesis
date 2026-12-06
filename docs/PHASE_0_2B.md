# Phase 0.2B • What determines early dopamine availability?

**Yes, equivalent resting concentrations can conceal different responses in the Best terminal.** Two different experiments establish different versions of that claim. Matching extracellular dopamine alone conceals different vesicular stores and hence different release at stimulus onset. Matching **all nine resting states** also conceals different rates of internal exchange. Those rates become visible on repeated stimulation, even when the first pulse releases almost exactly the same amount. These are computational results from controlled parameter changes.

## Scored comparisons

| Frozen experiment | Executed result | Interpretation |
|---|---|---|
| A • Equal gross release | For 30 ms, 300 ms and 3 s pulses, integrated release was 5.85115 µM on the vesicular basis in each case. Excess extracellular peaks were 5.782, 5.175 and 0.795 µM. | Spreading the same release over time lets clearance keep pace. |
| B • Equal duration | At 90, 450 and 900/h for 300 ms, excess peaks were 0.303, 2.406 and 5.175 µM. | Gross onset flux scales linearly with the coefficient at fixed storage. Extracellular peak does not. |
| C • Equal peak | Acute DAT fractions 0 and 1.5 gave the same excess peak of 5.17548 µM after solving for drive. They required 5.264 and 6.146 µM gross release. | The higher-clearance case released 16.7% more. A peak alone misses this difference. |
| D • Equal basal extracellular concentration | At 0.002023684 µM, stores ranged from 48.912 to 113.021 µM. Identical 900/h pulses gave initial fluxes of 12.228 and 28.255 µM/s. | DAT and synthesis capacities varied together; loading was solved for the basal constraint. This construction identifies possible configurations, not their frequencies in tissue. |
| E • Equal stores, identical train | Co-scaling loading and (leak + tonic fire) by 0.6 or 1.4 matched every resting state within 3.3×10⁻⁸ µM. First pulse amounts were 5.85092 and 5.85138 µM. Tenth pulse amounts were 3.23873 and 3.52468 µM, an 8.8% difference. | The resting **net** vesicular balance is identical, but different forward and reverse fluxes restore the pool differently between pulses. No separate vesicle recruitment mechanism was added. |
| F • Equal stimulus integral | Uniform, front-loaded and intermittent drives each integrated to 1/6 over 60 s. They released 13.290, 12.733 and 13.240 µM; excess peaks were 0.0202, 0.8440 and 0.5940 µM. | A matched fractional drive integral is not a matched gross release integral when the pool evolves. |

[All cases](../results/phase-0.2B/cases.csv) · [Actual segment coefficients and integrals](../results/phase-0.2B/segment_audit.csv) · [Time series](../results/phase-0.2B/traces.csv.gz)

## Which process acts first?

For equal effective volumes the reference gives gross release R = fire × VDA, and extracellular slope = R − DAT − extracellular catabolism − removal (µM/h). Divide by 3600 for µM/s. Immediately following a pure drive switch from equilibrium, the slope is (fire_on − fire_rest) × VDA_rest. At matched initial state and imposed coefficient, no DAT, TH, BH4, AADC, VMAT or feedback parameter appears directly in R. Their effects on resting storage can already be present at t=0 when preparations have equilibrated separately. Once VDA starts to change, loading, leak, synthesis and returned dopamine feed back into release.

In the source-clamp experiment the *entire gross release waveform* was held identical. Increasing acute DAT from zero to 1.5× delayed arrival at 3 µM excess from 152.4 to 177.7 ms. This is delayed extracellular accumulation with identical release latency. In the coupled terminal DAT also changes later recycling. A lifelong knockout and an instantaneous switch to zero transport are distinct interventions. Effective volume also matters: at Vv=Vc and Ve/Vc=0.5 versus 2, own-volume equilibria produced excess peaks of 7.933 and 3.443 µM. The donor-based equations convert gross source to extracellular concentration rate by Vv/Ve. Internal transfer cancels in amount units. No absolute compartment volume is known. Maximum integrated extracellular balance error across the scored cases was 1.39×10⁻¹² µM.

![Matched peaks with differing underlying release and clearance](../results/phase-0.2B/fluxes.png)

## What dominates later?

For each of the 39 inputs, local log perturbations of ±0.02 were applied at fixed WT state and at own equilibrium. Resting tonic fire and the absolute 900/h pulse coefficient are distinct. At own equilibrium, initial release had exactly the storage sensitivities. Tonic fire, DAT capacity and MAT capacity had elasticities −0.515, +0.498 and +0.497. For peak excess, the corresponding top three were tonic fire −0.566, MAT capacity +0.547 and feedback setpoint +0.538. The latter is normalized to the reference equilibrium. DAT capacity led half-clearance sensitivity (−0.493). MAT led gross release during 60 s at triple tonic drive (+0.502); cytosolic loss led fractional recovery at 600 s (−1.34). These rankings support **H2C for the specified metrics and protocols**. They do not establish a unique rate-limiting enzyme. The sustained protocol scales its drive with tonic fire, unlike the 900/h pulse.

At +25% acute DAT the difference in extracellular excess first exceeded 1% of the nominal peak at the sampled time 0.124 s. Gross flux stayed inside the 1% band throughout that pulse. At separately equilibrated +25% DAT, the onset flux already exceeded that threshold. Sampling grids and the threshold define detectability; earlier smaller deviations are possible. A 3×3 DAT–MAT factorial sweep shows the context dependence: doubling DAT at half MAT changes peak excess from 3.452 to 3.597 µM, whereas at double MAT it changes from 7.796 to 10.260 µM. The finite ranges are exploratory interventions.

[Local responses](../results/phase-0.2B/local.csv) · [First detectable differences](../results/phase-0.2B/first_effect.csv) · [Factorial sweep](../results/phase-0.2B/interaction.csv)

## Which quantities are identifiable?

| Quantity | Meaning and support |
|---|---|
| Release onset latency, onset rate, maximum gross flux | Latency relative to the prescribed drive switch is imposed at zero. Right-hand onset and sampled maximum flux are computable. The model cannot predict the delay from an electrical stimulus to secretion. |
| Fraction released and duration | Integrate gross flux until it equals a fraction of the initial store. Recycling and synthesis mean this is a store-equivalent amount; tracking original molecules would need a tracer. Duration of imposed drive is specified by design. |
| Vesicle fusion kinetics and release probability | No action potentials, calcium, individual vesicles, docking, priming or stochastic fusion in Best. None of these kinetic quantities can be inferred from its fractional release coefficient alone. |
| Extracellular rise, peak time and exposure | Compute concentration slope, first 10/50/90% crossings, peak and time integral of excess over the specified stimulus or full window. Report first sampled peak, interpolate threshold crossings, and count half-decay from stimulus offset to halfway between offset and initial baseline. A return to the old baseline need not occur after acute transport change. |
| Receptor activation | The algebraic feedback term senses extracellular dopamine instantly. It supplies no receptor occupancy, binding latency or postsynaptic response trajectory. |

One peak yields one constraint on two positive parameters. For the complete simulated trace the log-drive/log-DAT Jacobian has two nonzero singular values. Conditioning worsened from 4.46 (idealized 100 Hz) to 10.28 (10 Hz, 100 ms response time, 50 ms delay and saturating transduction). This compares combined sensor configurations; it cannot assign the change to sampling rate alone. The illustrative seeded noise is 1% of peak SD. The calculation assumes known observation parameters and concentration scale. Tissue geometry, diffusion and unknown sensor gain introduce further ambiguity. Sampling timestamps are not biological event timestamps. [Detector outputs](../results/phase-0.2B/detectors.csv) · [Jacobian results](../results/phase-0.2B/identifiability.csv)

## Biological comparison and what would discriminate the mechanisms

The frozen reference pulse predicted a 300 ms extracellular peak and a 1.327 s descending half-height from stimulus onset. The independent Chen & Rice striatal slice measurements were 190±40 ms and 540±80 ms. Errors were +110 and +787 ms. The known 1 ms electrical stimulus has no calibrated release-duration mapping to the Best drive. This is a negative, retrospective timing comparison. Calibrated held-out dynamic validation remains open. [External protocol](../experiments/phase02b/EXTERNAL.md) · [Results](../results/phase-0.2B/external_timing.csv)

A discriminating experiment would pair a presynaptic calcium or fusion measurement with a calibrated extracellular recording at known distance, with the same single-pulse and repeated-train inputs. An independent uptake estimate and an acute uptake manipulation would test whether decay and early accumulation change while the fusion signal is stable. Measuring vesicular content and replenishment before and after trains would distinguish a smaller initial store from slower reuse of an initially matched store. Varying interstimulus intervals and controlling nicotinic and D2 signaling would help separate release probability, pool replenishment and feedback. Test those predictions on unused preparations, keeping electrode calibration, actual sample timing, species, projection and anatomical site fixed. The current model supports mass-balance and time-course hypotheses at an effective terminal. Biological causal attribution requires those independent observables.

### Does the matched-baseline result imply faster release kinetics?

**It primarily changes amplitude.** In the low- and high-store D cases, the time to deliver half of each pulse's own gross amount was 147.204 and 147.202 ms. The end-of-pulse flux was 92.814% and 92.808% of the respective initial fluxes. Thus an observer can see a 2.31-fold difference in µM/s while the normalized release waveform is almost indistinguishable.

There is an exact local reason. At an equilibrium, net MAT equals tonic fire times VDA. Immediately after switching only the drive to a constant f, dVDA/dt = (fire_rest − f) VDA. Since R=f VDA during that segment, its initial fractional slope is (1/R)dR/dt = fire_rest − f, irrespective of how large VDA was. This identity applies at the right-hand limit of the switch. Later changes in net loading allow the curves to diverge. Post-score analysis used archived trajectories; no parameters or preregistered criteria were revised.

![Gross flux, normalized waveform and train divergence](../results/phase-0.2B/matched_dynamics.png)
