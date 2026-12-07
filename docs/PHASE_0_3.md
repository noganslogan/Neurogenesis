# Is the reconstruction trustworthy, and where does it break?

> **Correction, 7 December 2026.** Sections 3 and 4 are withdrawn. They scored whole-tissue
> dopamine against a single-terminal model quantity; in the DAT-tg line that tissue fall is
> attributed to a 30-36% loss of midbrain dopamine neurons, and the same source infers buildup
> within each remaining cell, which is the model's direction. See [Phase 0.4](PHASE_0_4.md)
> sections 4 and 5. Section 1, the reproduction check, stands unchanged.


7 December 2026. Two questions, answered separately. First, does this reconstruction reproduce Best et al. 2009, independently of any digitized figure? Yes, to within the precision the paper prints. Second, does the reference model agree with independent measurements of altered transporter expression? Not in one direction, and that direction is the one most relevant to ADHD.

This phase also retracts an overstated claim from [Phase 0.2C-2](PHASE_0_2C_2.md). See section 5.

## 1. The strongest available reproduction test

Best 2009 page 11 states the vesicular store for all four Figure 7 genotypes as explicit numbers rather than as a plotted curve, under a DAT capacity raised 50%, lowered 50%, and set to zero. That makes it the only quantitative check of this reconstruction that needs no raster reading, no drive calibration and no assumption about compartment volume.

| Genotype | DAT capacity | Best's stated store | Reconstructed | Relative difference |
|---|---:|---:|---:|---:|
| DAT-tg | 1.5× | 98.9 µM | 98.9069 µM | +0.007% |
| WT | 1.0× | 81 µM | 80.9662 µM | −0.042% |
| DAT+/− | 0.5× | 59 µM | 59.2887 µM | +0.489% |
| DAT−/− | 0.0× | 11.4 µM | 11.4339 µM | +0.298% |

All four agree to the printed precision. The largest deviation, DAT+/−, is bounded by the paper reporting two significant figures. The reconstruction is the same model, and its equilibrium solver, parameters and transport terms behave as published.

[Reproduction command](../experiments/phase03/README.md) · [Archived output](../results/phase-0.3/reconstruction_check.csv)

## 2. The extracellular peak is the wrong thing to score

Best's own text explains the behaviour that earlier phases treated as a discrepancy. The paper describes two competing effects: store size rises with transporter capacity, while clearance also rises with it. The paper states that the peaks can decrease or increase from DAT-tg to WT to DAT+/− depending only on the amount of stimulation, and its Panels B and C show both orderings at 900/h and 90/h. This reconstruction reproduces that drive dependence: the modelled DAT-tg to WT peak-excess ratio is 1.188 at 900/h and 0.939 at 90/h.

Two further points make the peak unsuitable as a scored observable. The paper notes that the DAT-tg experimental trace in Panel A was rescaled to preserve its relationship to wild type, so Panel A is not an independent calibrated measurement. And obtaining the published non-monotone ordering required raising the DAT Km to 1.6 µM, eight times the 0.2 µM used elsewhere in the model, which the paper presents as a separate panel rather than as the reference parameterization.

The project's own Phase 0.2A preregistration already recorded the correct position: a tissue-normalized peak requires calibrated active terminal density, stimulus, sampling geometry, uptake and electrode response, and neither tissue dopamine nor a reported peak ratio identifies vesicular concentration. That judgement stands and is reaffirmed here.

## 3. The store comparison is valid, and the model fails it in one direction

The store is the better observable. It is drive-independent in this model, it is measurable as striatal tissue dopamine without any electrode calibration, and a direction can be compared even when a magnitude cannot.

| | Model store relative to WT | Independent measurement | Verdict |
|---|---:|---|---|
| Transporter removed (DAT−/−) | 0.141 | Tissue dopamine reduced about 95%; evoked release reduced about 75% | Direction and rough scale agree |
| Transporter raised (DAT-tg) | 1.222 | Tissue dopamine reduced; release still reduced 46% under DAT blockade; extracellular dopamine reduced about 40% | **Sign disagreement** |

The reference model makes the store rise monotonically with transporter capacity. Above wild type, the measured direction is the opposite: raising transporter expression lowers tissue dopamine rather than raising it. The model is missing whatever imposes that ceiling. Candidates include oxidative loss of surplus cytosolic dopamine, which the DAT-tg literature reports alongside elevated cysteinyl-dopamine and midbrain cell loss, and vesicular transporter changes, which are measured in the same line. None of these is in the nine-state reference.

This is not a reconstruction error, and it is not a digitization artefact. It is a property of the published model, visible in the published store values themselves, which rise from 11.4 to 98.9 µM as capacity rises.

## 4. The same failure appears in the ADHD model organism

The spontaneously hypertensive rat is the most widely used animal model of ADHD and shows a sustained attention deficit. Reported findings in that strain include faster striatal dopamine uptake, reduced stimulus-evoked dopamine release, and greater amphetamine-evoked transporter-mediated release, which has been read as indicating reduced vesicular stores. Faster uptake together with smaller stores is the same pairing that the DAT-tg line shows, and the same pairing the reference model cannot produce.

So the sign disagreement is not a remote corner of parameter space. It sits on the phenotype this project exists to explain. Any future claim here about faster-than-wild-type turnover or transport has to address it first.

## 5. Scope of the perturbations used so far, and a retraction

An audit of every perturbation run in this project:

| Phase | Parameter changed | Direction | Within the agreeing direction? |
|---|---|---|---|
| 0.2C-1, 0.2C-2 turnover pair | Vesicular loading capacity | 0.6× and 1.4× WT | Not covered by this test |
| 0.2C-2 blockade | DAT capacity | 0.25× to 1.0× WT | Yes, at or below WT |

Every transport perturbation in this project lowered DAT capacity, which is the direction where the model's store response agrees with measurement. The Phase 0.2C-2 recycling results therefore sit inside the validated direction rather than outside it. The 1.4× vesicular loading arm is a separate question this test does not settle.

Phase 0.2C-2 stated that the model's DAT-overexpression peak-excess ratio of 1.188 against 0.28 observed was a failure bearing directly on the perturbed transport term. That framing was wrong on two counts: the peak ratio is drive-dependent and uncalibrated, so it is not a valid scored comparison, and the project's own preregistration had already said so. The real failure is the store sign above wild type, which that sentence did not identify. The claim is retracted and replaced by sections 3 and 4.

## 6. What this settles and what it does not

Settled: the reconstruction is faithful, and the Phase 0.2C-2 results were obtained in the direction where the model's store response matches measurement.

Not settled: the model cannot be used above wild-type transporter capacity until a cytosolic loss or vesicular adjustment term is added and tested, and the 1.4× loading arm of the turnover pair has no equivalent validation. Nothing here revisits the open Figure 7B amplitude and peak-timing discrepancies, which remain unresolved.
