# Acute reuptake reduction on the hidden-turnover pair

6 December 2026. The Best nine-state reference at e2072bd supplies all biological equations. This study applies an acute reduction of dopamine reuptake to the two turnover parameterizations of [Phase 0.2C-1](PHASE_0_2C_1.md). The [prospective protocol](../experiments/phase02c2/PROTOCOL.md) was committed at 2700d7d before any run. No parameter was fitted. No independent biological recording was scored. No drug, dose, occupancy level, administration route or clinical endpoint is represented; `b` is a dimensionless reduction of a model transport parameter and nothing here licenses a therapeutic reading.

## 1. What was done

Reuptake reduction `b` ∈ {0, 0.25, 0.5, 0.75} was applied at train onset to each system's own unblocked resting equilibrium, then 1,000 pulses of 300 ms at 900/h on a 1 s onset interval were run. The primary implementation scales DAT capacity. A competitive form raising the DAT Km instead, a re-equilibrated start and a 0.5 s interval were run as separate one-factor probes. The `b` = 0 runs recover the archived 0.2C-1 control train to 8.0 × 10⁻¹¹ µM-equivalent, so the perturbation is the only difference.

## 2. Scored predictions

| Prediction | Criterion | Result | Verdict |
|---|---|---|---|
| P1 gap compression | Largest turnover gap falls ≥10%, monotone in `b` | 90.84% → 6.67%, a 92.66% reduction, monotone | **Met** |
| P2 depletion cost | Pulse 1,000 release ≥10% below `b` = 0 in both systems | low −84.45%, high −84.57% | **Met** |
| P3 divergent observables | Some `b` raises peak excess ≥10% while gross release falls ≥10% | `b` = 0.5: peak +53.70%, gross −11.30% at pulse 100 | **Met** |
| P4 asymmetry | Systems' pulse-1,000 changes differ ≥10% of the low system's change | spread 0.12 of 84.45 percentage points | **Not met** |

P4's failure is the informative one. The two systems are damaged almost identically, so P1's compression is a floor effect and not a differential correction of the turnover phenotype. Reporting P1 alone would misdescribe the result.

## 3. The terminal is a recycling loop

Independent DOP853 integration of directional fluxes over each full train gives the amount budget below. Cumulative transfers exceed resting stocks because dopamine circulates.

| Run (low turnover) | Released | Recaptured by DAT | Synthesised via AADC | Lost to removal |
|---|---:|---:|---:|---:|
| `b` = 0 | 855.9 | 814.7 (95.18%) | 4.63 (0.54%) | 40.67 |
| `b` = 0.5 capacity | 549.6 | 476.2 (86.64%) | 3.96 (0.72%) | 72.65 |
| `b` = 0.75 capacity | 266.1 | 182.0 (68.41%) | 3.97 (1.49%) | 83.38 |
| `b` = 0.5 competitive | 786.4 | 737.3 (93.75%) | 3.95 (0.50%) | 48.44 |

Over this train the terminal reclaims about 95% of everything it releases and synthesises under 1% of it. Sustained output is therefore set almost entirely by recycling efficiency, not by synthesis. This is a timescale statement as much as a mechanistic one: the train lasts about 17 minutes while the reference TH-block half-time is 159.6 minutes, so synthesis cannot replace a spent store within the run. An 8.5-point fall in recapture at `b` = 0.5 compounds across 1,000 pulses into a 36% loss of cumulative output.

![Sustained output, extracellular peak and the turnover gap](../results/phase-0.2C-2/blockade.png)

## 4. A crossover in time

At `b` = 0.5 in the low-turnover system, peak excess over the original resting level is higher than unblocked early and lower late. Pulse 10 gives 19.40 versus 13.34 µM, pulse 100 gives 0.932 versus 0.606 µM, and from pulse 259 onward the blocked system is below the unblocked one, reaching exactly half of it at pulse 1,000 (0.118 versus 0.236 µM). Integrated release is below the unblocked system throughout. Reduced reuptake raises what is available per pulse at first and lowers what the terminal can still deliver later, because the same reduction withholds the dominant refill route.

The peak excess measure is referenced to each run's original resting level and therefore includes dopamine accumulated across pulses, which is why the pulse-10 value exceeds the pulse-1 value. Peak excess, integrated gross release and store are separate observables here and move in different directions; no single extracellular readout summarises them.

## 5. Sign reversal of the turnover contrast

The protocol required flagging sign changes in the between-system contrast. There are several, and they were not predicted.

| Run | Largest positive contrast | Most negative | Sign changes | Final |
|---|---|---|---|---|
| `b` = 0 | +90.84% (pulse 72) | +0.01% | none | +4.86% |
| `b` = 0.25 | +63.04% (pulse 54) | −16.12% (pulse 603) | pulse 289 | −8.54% |
| `b` = 0.5 | +27.08% (pulse 36) | −21.65% (pulse 352) | pulse 107 | −6.02% |
| `b` = 0.75 | +6.67% (pulse 20) | −7.85% (pulse 217) | pulses 44, 720 | +4.06% |
| `b` = 0.5, competitive | — | −14.77% | pulse 401 | −11.46% |
| `b` = 0.5, 0.5 s interval | — | −30.58% | — | −25.16% |

Under reduced reuptake the high-turnover system, which outperforms through most of the unblocked train, becomes the weaker one over a long mid-train stretch. Higher turnover means a larger gross leak out of vesicles that reuptake normally funds; remove part of that funding and the configuration that was an advantage becomes a cost. The crossing pulse is not stable across `b`, implementation or interval, so no particular pulse count should be read as meaningful.

## 6. The two implementations are not interchangeable

At the same nominal `b` = 0.5, capacity scaling leaves 549.6 µM-equivalent of cumulative release and competitive Km raising leaves 786.4. Recapture falls to 86.64% versus 93.75%. The forms would coincide if extracellular dopamine stayed far below the 0.2 µM Km, and 97.5% of pulses do peak below 2 µM, but the early high-amplitude pulses carry most of the recaptured amount and it is there, with DAT near saturation, that a Km shift does little while a capacity cut bites. Any comparison of this kind must state which form it used. A real competitive inhibitor corresponds to the Km form, which is the milder of the two; the capacity form should be read as a limiting case.

Re-equilibrating under blockade before the train gives yet another outcome: pulse-1,000 release of 0.197 µM-equivalent and a largest gap of 26.30%. An acute switch, a re-equilibrated parameter set and a chronic genotype remain three distinct experiments.

## 7. Limits

Everything above is a property of these equations under these hypothetical schedules. The drive coefficient has no established mapping to firing frequency, stimulation current or any physiological activity level, so the pulse counts are not time-on-task and 900/h is not a measured demand. The reference model's own independent comparisons remain unresolved: Figure 7B WT peak is 89.2% above the digitized value, modelled peak timing is 300 ms against 190 ± 40 ms measured, and the model's store rises with transporter capacity where measurement shows it falls above wild type ([Phase 0.3](PHASE_0_3.md), NG-011). An earlier version of this paragraph scored the DAT-overexpression peak-excess ratio, 1.188 against 0.28 observed, as the relevant failure; that comparison is drive-dependent and uncalibrated and has been retracted. The store-sign limitation lies above wild-type capacity, while every perturbation here lowered it, so these results sit inside the direction where the model's store response agrees with measurement. They still describe the model's reuptake handling and cannot yet be transferred to tissue. The model carries one mixed vesicle pool with no recruitment, docking, calcium or release probability, a well-mixed extracellular compartment of unknown volume, and no autoreceptor action on release. Nothing here addresses attention, behaviour or any disorder, and no claim about any of those follows from it.

## Verification

Thirty-eight tests passed locally, including a recomputation of ten blocked pulses under Radau. DOP853 recomputed eight full trains with directional flux integrals; the largest active-phase release discrepancy against LSODA was 1.08 × 10⁻⁸ µM-equivalent and the worst segment balance residual was 3.21 × 10⁻¹⁴ µM. Minimum solver-node states stayed above −1 × 10⁻⁹ µM in every archived run.

An execution note, kept per the charter: the first version of the regression suite asserted that integrated first-pulse release is invariant under acute reuptake change. It failed at 4.8 × 10⁻⁵ µM. Only the instantaneous onset flux is invariant, since cytosolic dopamine and vesicular loading already respond within the 300 ms active phase. The corrected test asserts both facts.

See the [reproduction commands](../experiments/phase02c2/README.md), [archived outputs](../results/phase-0.2C-2), [scores](../results/phase-0.2C-2/scores.csv), [verdicts](../results/phase-0.2C-2/verdicts.csv) and [test log](../results/phase-0.2C-2/tests.txt).
