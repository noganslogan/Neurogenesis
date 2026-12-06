# Activity-dependent divergence and hidden dopamine turnover

6 December 2026. The Best nine-state reference at f8f90a7 supplies all biological equations. This study compares two parameterizations of that model. The [prospective protocol](../experiments/phase02c1/PROTOCOL.md) was committed at c967a7f before extension. No parameter was fitted. The independently executed first and tenth pulse control passed before scoring. No independent biological recordings were scored.

## 1. How large is the divergence?

At identical rest, the low and high turnover configurations released 5.850924 and 5.851378 µM-equivalent during the first pulse. The difference was 0.0078%. At pulse ten they released 3.238728 and 3.524677, a difference of 8.83%. Across all nine states, each independently computed resting equilibrium agreed with the common starting state within 1 µM × 10⁻⁶. The prescribed onset flux was identical.

Each hypothetical pulse lasted 300 ms. Onset interval includes active time. Changes below are high minus low as a percentage of low. The denominator falls during depletion, so the largest percentage and largest absolute amount occur at different times.

| Drive (per hour) | Onset interval (s) | Largest relative excess (pulse) | Largest absolute gap, µM-equivalent (pulse) | Pulse 1,000, low / high | Final difference |
|---:|---:|---:|---:|---:|---:|
| 900 | 1 | 90.84% (72) | 0.934 (62) | 0.508 / 0.532 | +4.86% |
| 450 | 1 | 77.45% (115) | 0.735 (99) | 0.571 / 0.736 | +28.92% |
| 900 | 0.5 | 96.47% (89) | 0.508 (80) | 0.404 / 0.387 | −4.05% |
| 900 | 3 | 52.24% (36) | 1.399 (31) | 1.339 / 1.487 | +11.08% |

In the control, the excess reached a minimum after the peak of 3.26% at pulse 816 and then rose slightly. With the 0.5 s interval it crossed zero at pulse 904. Only the 3 s interval met the prespecified practical stability rule over the final 100 pulses (span 0.053 percentage points). The other spans were 1.19, 1.18 and 4.17 points for control, weak and short interval respectively. None showed a repeating oscillation of the pulse contrast. The simulated window cannot establish a limiting cycle or a universal crossover. All 8,000 individual pulse records are archived. The duration extension uses prefixes of the same deterministic train, which ensures identical histories up to each stopping point.

![Gross pulse contrast and rechallenge after rest](../results/phase-0.2C-1/divergence.png)

## 2. When does divergence begin?

At rest the two forward loading rates are already 0.55327 and 1.29096 µM/s. Leakage is 0.53078 and 1.26847 µM/s. Their differences cancel, giving the same net storage flux, 0.02249 µM/s. At pulse onset gross flux is proportional to the common store. A difference in curvature begins immediately after onset. Analytical threshold crossings should be interpreted separately from experimental detectability.

| Control measurement | Earliest contrast |
|---|---|
| Integrated gross release, 0.1%, 1%, 5%, 10%, 20% of low | Pulses 2, 4, 8, 11, 16 |
| Extracellular DA, cytosolic DA, vesicular DA, each 0.1% of its own WT resting scale | 53, 116, 685.5 ms, on the refined 0.5 ms grid |
| Instantaneous gross flux while stimulation is on, 0.1% of low | 1.000 s, the start of pulse two |
| Cytosolic loss, extracellular removal, extracellular catabolism, TH, DAT and feedback multiplier, 0.1% of respective low flux or multiplier | 0.120, 1.121, 2.1235, 5.4315, 8.8245 and 41.994 s |
| First scheduled observation with ≥0.1% contrast and ≥95% pointwise power, 100 / 60 / 10 Hz scenarios | Pulses 9 / 18 / 20 |

Resting extracellular DA is only 0.002024 µM. A small absolute contrast crosses its normalized threshold early. DAT saturation and the feedback floor can obscure early concentration changes in their respective fluxes. These crossing times depend on normalization and sampling. The refined analysis includes gaps and spans the first minute. The frozen coarse scores cover all 1,000 active phases. Detector simulations compare one scheduled sample per pulse, with fixed filtering, saturation, lag, and independent Gaussian errors scaled to each trace's maximum. The three scenarios vary several assumptions together. Real sensor latency and covariance remain uncalibrated. With equal underlying signals, the 1,000 pointwise sham tests yielded 49, 67 and 65 false positives, respectively. Scanning an entire train requires a multiple-comparison or replication design. No biological impairment threshold was assigned.

## 3. Which processes cause it?

Write forward loading as L(C), leakage as lV, and prescribed release as fV. Then V′ = L(C) − lV − fV and C′ = AADC − L(C) + lV + DAT − cytosolic loss. Here derivatives use model hours. At rest, L(C₀) = (l + f₀)V₀. Scaling loading capacity and (l + f₀) together preserves every resting state. Immediately after the drive step both systems have C′ = 0 and V′ = (f₀ − f)V₀ < 0. Subtracting the two derivative equations gives ΔV″ = −Δl V′ > 0 and ΔC″ = Δl V′ < 0 at onset. Release flux separates quadratically in time, and integrated release and extracellular concentration separate at cubic order. This establishes the initial mechanism from the equations despite the earlier normalized extracellular crossing.

Subsequently, uptake and partition between stores matter. At short-interval pulse 89 offset the higher-turnover system holds 6.65 µM more vesicular DA, 20.41 µM less cytosolic DA and 1.31 µM more extracellular DA. At pulse 904 its vesicular advantage has vanished (−0.00221 µM) and cytosolic DA is 7.13 µM lower. From the common start through that offset, it has released a cumulative 192.59 µM-equivalent more, reabsorbed 167.40 more, lost 24.91 more through extracellular removal and 18.06 less through cytosolic degradation. These are directional cumulative transfers and can exceed resting stocks through recycling. The remaining total DA difference, −7.13 µM, agrees with the external balance including AADC and extracellular catabolism.

As a post hoc causal check, imposing the low trajectory's extracellular removal flux on the high system changed the high system's final gross amount from 0.3873 to 0.8700 against the low system's 0.4036. Imposing the low TH flux left the crossover endpoint effectively intact (0.3871). Thus differential extracellular loss contributes materially to the sign of this endpoint within this protocol. These forcing experiments alter the subsequent state trajectory and cannot assign additive percentage contributions. Forced DAT and forced cytosolic loss reached the nonnegative-domain boundary at pulses 188 and 727. Their late effects remain censored. The forcing series and boundary flags are preserved. No unique biological rate-limiting step follows from this analysis.

## 4. Does rest erase the difference?

Yes, to the accuracy of the fresh challenge after sufficiently long tonic recovery. Five seconds after 500 control pulses the systems met the prespecified between-system criterion exactly once among 72 prefix/wait combinations. Extracellular concentrations were 0.00035425 and 0.00035389 µM (−0.1015%) while the challenge amounts were 1.04425 and 1.03355 (−1.0254%). Cytosolic concentrations were 5.484 and 0.365 µM. Both extracellular concentrations were far below their original rest. On the scored grid there was no case in which extracellular DA was within 1% of its own original rest while release remained ≥1% away from its own fresh response.

After 1,000 pulses, two hours of rest left the low/high challenges approximately 4.49% / 4.45% below fresh. At six hours each challenge was within 0.005% of fresh although at least one state still differed by over 2%. At twelve hours both challenges slightly exceeded fresh (about 0.017%); individual state variables can relax at different rates. At 144 hours all nine states were within 5 × 10⁻⁹% of their respective common initial values for that prefix. Full-state reset reproduces each system's fresh response. From the low history at pulse 11, low/high parameters give 3.05757/3.06833. From the high history the same parameters give 3.36968/3.37922. The equations contain no additional memory beyond current states and parameters; residual fresh first-pulse differences arise from turnover during the pulse itself.

## 5. Which interventions rescue release?

After ten control pulses, switching both vesicular parameters in the low system closed 3.35% of the high-control gap on pulse 11, 93.81% on pulse 25 and 96.09% on pulse 100. It preserved resting concentrations. The switch cannot retroactively restore the prior state. Loading alone closed 89.02% on pulse 100, increased equilibrium vesicular DA by 61.33%, and raised fresh first release from 5.851 to 9.440. Leakage alone widened the pulse-100 gap by 11.16% and reduced fresh release to 3.701.

At pulse 100, a 10% increase in loading closed 10.97% of the gap. A 10% reduction in leak closed 0.90%, a 10% DAT capacity increase closed 0.34%, a 10% reduction in cytosolic degradation closed 0.16%, and a 10% TH increase closed 0.003%. These acute switches share the same starting history. Their chronic equilibria differ. After the final gap and 300 s rest, challenge amounts were 3.673 (unchanged low), 3.184 (unchanged high), 3.298 (both switched), 3.136 (loading only) and 3.286 (leak only). Rest can invert the ranking seen during a train. Restoring train output and restoring all observables are distinct criteria.

## 6. Which independent experiment could distinguish mechanisms?

Prospectively select preparations with comparable pretrain vesicular content, resting extracellular DA and single-pulse release using explicit assay-specific equivalence margins. Independently estimate forward vesicular uptake and leakage/retention in matched preparations. Measure repeated evoked release with a calibrated time-resolved assay and characterize clearance independently. Where feasible, pair a release-sensitive quantal readout with extracellular recordings; measure vesicular content and cytosolic DA in matched cohorts after selected train lengths and recovery intervals. Vary interval at fixed experimentally defined stimulus and reserve preparations and protocols for held-out testing. Check viability and terminal density during long trains. Differences in exocytosis, vesicle recruitment, terminal populations, diffusion or measurement bandwidth can mimic a train effect. An exact translation from 900/h to a spike protocol is unknown. Reversal at a particular experimental pulse count cannot be predicted without this mapping.

## 7. Is there evidence of novelty?

Vesicular transport influencing evoked release has direct experimental precedent. Lohr et al. found enhanced dopamine release in mice with increased vesicular transporter expression. An SV2C study independently examined uptake and retention, including time-resolved leakage after blocking uptake. The mouse and engineered-cell assays give different constraints. Electrochemical cytometry also provides a way to measure striatal vesicle content independently of stimulated release. These studies motivate separate measurements of loading, retention, content and release. They do not establish the paired parameter compensation, late reversal or recovery thresholds simulated here. [Lohr et al.](https://pubmed.ncbi.nlm.nih.gov/24979780/) · [SV2C study](https://doi.org/10.1111/ejn.16311) · [Vesicle cytometry](https://pmc.ncbi.nlm.nih.gov/articles/PMC3596796/)

The protocol-dependent late reversal is a candidate computational prediction for this model. The sign and timing depend on drive, spacing, removal and the imposed compensation. No priority or biological validation claim is warranted. The targeted literature check and [previous evidence review](PHASE_0_2B_EVIDENCE.md) do not constitute a systematic novelty review.

## Verification and limitations

Radau independently reproduced the first ten pulse controls. DOP853 recomputed both complete control and short-interval trains with directional flux integrals. Its largest active-pulse discrepancy with LSODA was 1.10 × 10⁻⁸ µM-equivalent. Across all eight LSODA trains the largest segment DA balance residual was 3.64 × 10⁻¹³ µM and the minimum solver-node concentration was 0.000447 µM. The equal-volume unit convention permits summing C + V + E. This quantity changes by AADC input less cytosolic degradation, extracellular catabolism and extracellular removal. The pterin surface, vesicle law, deterministic single mixed pool and historical reference parameters are inherited. Finite positive sampled trajectories do not prove global stability. No biological turnover distributions, formal assay precision, population variation or independent validation data were estimated.

See the [execution instructions and data dictionary](../experiments/phase02c1/README.md), [archived outputs](../results/phase-0.2C-1), [baseline suite](../results/phase-0.2C-1/baseline.txt), and [final 28-test execution](../results/phase-0.2C-1/tests.txt).
