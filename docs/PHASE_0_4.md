# What makes the store rise with transporter capacity, and why that was the wrong question

7 December 2026. The [protocol](../experiments/phase04/PROTOCOL.md) was frozen at af8caa6 before any run. Five predictions, scored below. Three findings came out of it. The attribution worked, no configuration produced the measured direction, and the reason is that the comparison set up in [Phase 0.3](PHASE_0_3.md) was ill-posed. Section 5 retracts NG-011.

Nothing is fitted. The extension defaults reproduce the printed reference exactly; all 38 existing tests pass unchanged.

## 1. Why the store is pinned to cytosolic dopamine

At equilibrium the vesicular balance gives `vda = mat_v·cda/(mat_k+cda)/(leak+fire)`, strictly increasing in cytosolic dopamine, so the store cannot fall unless cytosolic dopamine falls. Total dopamine balance is `AADC = cda_loss + CATAB + removal`, and at wild type those terms are 27.299 = 26.470 + 0.020 + 0.810 µM/h. Cytosolic disposal is 96.96% of the total.

Raising transporter capacity lowers extracellular dopamine, so extracellular disposal falls rather than rises. Cytosolic dopamine can therefore fall only if synthesis falls. That was the frozen prediction, and it held.

## 2. Scored predictions

| Prediction | Criterion | Result | Verdict |
|---|---|---|---|
| P1 loss term insufficient | No exponent ≤ 4 brings the 1.5× store below wild type | n = 1 → 1.2216; n = 2 → 1.1473; n = 4 → 1.0885 | **Met** |
| P2 autoreceptor carries most | Switching it off removes ≥50% of the excess | 1.2216 → 1.0055, **97.54%** of the excess removed | **Met** |
| P3 some configuration flips | Any cell gives a store below wild type at 1.5× | None of 30 configurations | **Not met** |
| P4 knockout direction survives | Flipping configurations keep the zero-capacity store below 0.3× | No flips to evaluate | Not evaluable |
| P5 recycling survives | Recapture exceeds synthesis more than tenfold | 70× to 176× across the grid | **Met** |

Wild-type drift across the loss family was 6.5 × 10⁻⁸ µM, confirming the construction preserves it rather than assuming so.

## 3. The autoreceptor feedback is the whole mechanism

At reference settings, raising capacity from 1.0× to 3.0× lowers extracellular dopamine from 2.024 to 1.069 nM, which releases autoreceptor inhibition of synthesis. Synthesis rises from 27.299 to 86.323 µM/h, a factor of 3.2, and cytosolic dopamine follows from 2.647 to 8.589 µM.

With the autoreceptor feedback off, synthesis is pinned near 27.29 µM/h at every capacity, and the store moves only from 80.954 to 81.838, a rise of 1.1%, driven by the small extracellular disposal that is no longer available. The loss exponent can only ever absorb the surplus, approaching flatness from above: at n = 4 with feedback off the ratio is 1.0027. It cannot invert, because every molecule not disposed of extracellularly must be either stored or disposed of cytosolically.

So the reference structure cannot produce a falling store with rising transporter capacity under any of these one-factor changes. That would require either a loss channel scaling with transport flux rather than with concentration, or fewer terminals. A single-terminal model cannot express the second.

Also worth recording: n = 4 with feedback off raises the zero-capacity store from 0.141× to 0.337× wild type, so it would have broken the knockout agreement to buy a flip that never arrived. P4 was worth freezing.

## 4. The measurement, read properly

The DAT-overexpressing literature states the mechanism directly. The 33% reduction in striatal tissue dopamine is attributed to a 30–36% loss of midbrain dopamine neurons, and the same source describes a buildup of dopamine within each remaining dopaminergic cell. Reported alongside: under 50% increase in uptake rate, raised metabolite-to-dopamine ratios, elevated 5-S-cysteinyl-dopamine as an oxidative marker, and diminished striatal VMAT2 protein.

Tissue content is the product of per-terminal content and terminal number. The model speaks only to the first. Dividing the observed ratios by the surviving fraction:

| Observable | Observed, whole tissue | Per terminal at 30–36% cell loss | Model |
|---|---:|---:|---:|
| Tissue dopamine | 0.67× | 0.96 to 1.05× | 1.222× |
| Release under DAT blockade | 0.54× | 0.77 to 0.84× | 1.222× |
| Extracellular dopamine | 0.60× | not terminal-normalizable | 0.816× |

Per terminal, dopamine content is flat to slightly raised. The model's direction is not contradicted. Its magnitude overshoots by roughly 20%, and the reported VMAT2 reduction is an obvious candidate for the difference, being exactly the loading term the model holds fixed.

A residual disagreement does survive: per-terminal release under transporter blockade is about 0.8× wild type against the model's 1.22×, a factor near 1.5. That is a magnitude disagreement on a partially calibrated observable, not a sign error, and diminished VMAT2 would move the model toward it.

## 5. Retraction of NG-011

NG-011 recorded that the model's store direction disagrees with measurement above wild type. That is withdrawn. The comparison used whole-tissue dopamine, which in this line is dominated by a 30–36% loss of neurons, while the model describes one terminal at fixed number. The source itself attributes the tissue fall to cell loss and infers per-cell accumulation, which is the model's direction. Corrected per terminal, the sign agrees and only a magnitude gap of about 20% remains.

Phase 0.3 section 4 read the spontaneously hypertensive rat the same way, inferring smaller stores from reduced evoked release. That inference carries the same confound, since evoked release depends on terminal number and release probability as well as store, and it should not be treated as a per-terminal store measurement either. Both readings are withdrawn.

What stands from Phase 0.3 is section 1: the reconstruction reproduces all four of Best's stated store values to printed precision. What stands from Phase 0.2C-2 is the recycling budget, now shown robust across the loss curvature and the autoreceptor switch.

This is the second comparison in two phases to fail on the observable rather than on the model. Both failures ran the same way: a published ratio was scored against a model quantity that does not measure the same thing. The project's Phase 0.2A preregistration had already written the rule that catches this, requiring calibrated terminal density before any tissue-normalized comparison. The rule was right and was not applied.

## 6. Where this leaves the model

The reference is faithful, and no scored comparison currently contradicts it on the direction of any per-terminal quantity. It remains untested above wild type in any properly normalized way, and three things remain genuinely open: the Figure 7B amplitude and peak-timing discrepancies, the 20% per-terminal magnitude gap with the VMAT2 reduction unmodelled, and the 1.4× loading arm of the turnover pair, which has no independent validation.

The useful next measurement is explicit: per-terminal or per-neuron-normalized dopamine content and evoked release across a range of transporter expression, in the same animals, with terminal density counted rather than assumed. Without that normalization, no tissue-level ratio can test this model at all, in either direction.

## 7. Appended scientific correction (Phase 1.2, 2026-12-10): NG-013-C1

*This section is appended. Sections 1–6 above are preserved unchanged as the historical record.*

Sections 4–6 above contain three errors.

1. **Source attribution.** The neuron-loss, tissue-dopamine, evoked-release and VMAT2 figures come from **Masoud et al. 2015** (Neurobiol Dis 74:66–75, PMC4505366). They do not come from Salahpour 2008 or Jones 1998. Masoud et al. report four separate cell-loss measures: TH⁺ SNc −36%, TH⁺ VTA −28%, NeuN SNc −32% and NeuN VTA −30%. "30–36%" does not correspond to any single one of them. Masoud et al. *infer* per-cell dopamine accumulation but do not measure it. They did not measure striatal terminal density in untreated animals, so dividing by somatic survival is an unverified assumption.
2. **"The model's direction is not contradicted."** Normalised by each measure separately, striatal tissue dopamine per terminal is 1.05× (TH⁺ SNc), 0.93× (TH⁺ VTA), 0.99× (NeuN SNc) and 0.96× (NeuN VTA). Three of the four are below WT, and the model gives 1.222×. The per-terminal store direction is therefore **untested**, not "not contradicted".
3. **"A magnitude disagreement … not a sign error."** Per-terminal evoked release under DAT blockade is 0.75–0.84× WT under every measure, against the model's 1.222× store. Relative to WT these are **opposite directions**. Evoked release is not a pure store measurement (release probability and available pool also enter), so this is not a clean falsification. It is a directional disagreement, not a magnitude gap.

The corrected statement for the record:

> Whole-tissue DAT-tg measurements cannot test the single-terminal model without measured terminal density. Under the assumption that terminal number tracks somatic survival, tissue dopamine gives no directional test, and release under DAT blockade disagrees in direction with the model's per-terminal store.

Computation: `python -m experiments.phase12.ng013_correction` (`results/phase-1.2/ng013/`). Registry: NG-013-C1 in `evidence/discoveries.json`. The literature values require human verification against Masoud et al. 2015.
