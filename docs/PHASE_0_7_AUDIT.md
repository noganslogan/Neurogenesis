# Before any Phase 0.7 run: no store-proportional release can meet both the preserved tonic flux and the halved evoked release of DAT heterozygous mice, and the reference's autoreceptor lowers synthesis when the transporter falls

15 December 2026. This audit precedes the frozen protocol ([PROTOCOL.md](../experiments/phase07/PROTOCOL.md)) and the evidence record ([PHASE_0_7_EVIDENCE.md](PHASE_0_7_EVIDENCE.md)). No Phase 0.7 simulation had been run when it was written. Every model number below is either algebra on printed parameters or a row of the committed Phase 0.6 audit ([resting_states.csv](../results/phase-0.6/audit/resting_states.csv), commit 0e64513), which was produced for another purpose before any of the benchmarks used here was chosen. The expectations in section 6 are interpolations of those committed rows, so they are not predictions made with sight of a Phase 0.7 result and are not tuned to any benchmark value. This is verification of structure and of measurement mappings; it is not a validation of any biological claim.

## 1. What is being audited

Phase 0.6 found that the printed fraction of release in iron-deficient PC12 cells cannot come from a dopamine-transporter (DAT) lesion, and that those cells reportedly have no DAT. The benchmark that tests the DAT route where the transporter exists is a transporter-expressing striatum. Two kinds of data exist ([evidence record](PHASE_0_7_EVIDENCE.md)):

* **DAT heterozygous mice (Jones et al. 1998; Kramer et al. 2021).** A measured, graded DAT reduction with measured consequences: clearance halved, basal extracellular dopamine, 3-methoxytyramine (3-MT), tissue DOPAC/dopamine and HVA/dopamine ratios, evoked release per pulse, single-pulse voltammetry peak and decay.
* **Iron-deficient rat striatum (Erikson 2000; Nelson 1997; Beard 1994; Unger 2008, 2014).** A measured DAT density loss of 20 to 30 percent and D2 receptor loss of 50 to 70 percent, with extracellular dopamine raised by 30 to 53 percent, tissue dopamine unchanged or lower, potassium-evoked release unaffected and an attenuated response to reuptake blockade. Repeated stimulation has not been measured.

The reference model has no iron. In this phase iron deficiency enters only through the lesion sizes that were measured in the rat studies.

## 2. The resting extracellular balance of the reference

States are concentrations in µM of one normalized compartment with equal weights, so an amount moved between compartments is the same number of µM-equivalent in both (the model's convention; `neurogenesis/model.py`). Time is in hours. The three equations that matter, as printed in the model:

```
dV/dt = MAT - release,   MAT = mat_v C/(mat_k + C) - leak V,   release = fire V
dE/dt = release - DAT - CATAB - removal
dC/dt = AADC - MAT + DAT - cda_loss,        cda_loss = loss_c C
dHVA/dt = cda_loss + CATAB - loss_h HVA
DAT = dat_v E/(dat_k + E),  CATAB = cat_v E/(cat_k + E),  removal = remove E
```

At rest, with E far below both Michaelis constants (E = 0.0020 µM against dat_k = 0.2 and cat_k = 3):

```
E* = fire V* / k_tot,      k_tot = dat_v/(dat_k + E) + remove + cat_v/(cat_k + E)      [per hour]
```

so k_tot is 40,009 per hour, **11.1 per second**, of which DAT is 99.0 percent (dat_v/dat_k = 40,000), removal 1.0 percent and catabolism 0.025 percent. The measured wild-type clearance constant of the slices is 16 per second (Jones et al.): the reference clearance is within a factor 1.44 of it, an independent plausibility check on the transporter capacity that was not used to set it.

A DAT lesion of scale s multiplies dat_v and leaves dat_k unchanged (the measured quantity k is Vmax/Km and the transporter ligand affinity is unchanged, S03 in the evidence record). Then

```
k_tot(s) / k_tot(1) = s + (1 - s) x 0.0100                    (0.565 at s = 0.5625 with the small E dependence of the DAT term)
E*(s)/E*(1)         = [V*(s)/V*(1)] / [k_tot(s)/k_tot(1)]       tonic extracellular dopamine
CATAB(s)/CATAB(1)   = E*(s)/E*(1)                               the 3-MT counterpart, exactly, since E << cat_k
G(s)/G(1)           = V*(s)/V*(1)                               evoked release per pulse (first order in the store)
```

where G = (m - 1) fire ∫V dt is the evoked gross release of a pulse of drive m (the engine integrates it; for a pulse of 0.1 s V changes by under 1 percent, so G = (m - 1) fire V w to that accuracy). Two further resting relations:

```
V = mat_v C/(mat_k + C)/(leak + fire)        store pinned by cytosolic dopamine
DOPAC counterpart = loss_c C,    HVA* = (loss_c C + CATAB)/loss_h        so HVA/DA ~ DOPAC/DA ~ C/(tissue DA)
```

**The structure ties the tonic flux fire V and the evoked release (m - 1) fire V w to the same store V.** Everything the lesion does to extracellular dopamine passes through one number, V*(s)/V*(1), and through k_tot.

## 3. The two release bands are disjoint in the store ratio

The printed heterozygote values give two bands ([derived.tsv](../evidence/phase07/derived.tsv)): basal extracellular dopamine 1.755 ± 0.172 (zero-net-flux microdialysis, four animals per group) and evoked release per pulse "lowered to a similar extent" as the halved uptake. With the first relation of section 2 each band becomes a band for V*(s)/V*(1) at s = 0.5625, where k_tot falls to 0.565:

| Claim | Band on the observable | Equivalent band on V*/V* of control | Source |
|---|---|---|---|
| J1 basal extracellular dopamine ratio | 1.412 to 2.099 (±2 SE) | **0.798 to 1.186** | Jones 1998, Fig. 2 and text |
| J2 evoked release per pulse ratio | 0.394 to 0.731 (0.5625 ± 30 percent) | **0.394 to 0.731** | Jones 1998, Discussion (text-level) |

**The bands do not overlap** (the gap is 0.067 on the store ratio). No store ratio, hence no arm of the reference structure that changes only DAT capacity, TH, the autoreceptor or loading, can meet J1 and J2 together. This holds for any s near 0.5625 and for any lesion that leaves release first order in the store. The printed data carry the same message without the model: the tonic flux, concentration times clearance, is 12.2 × 9 against 6.95 × 16, that is 0.99 of control within about 10 percent, while the evoked release per pulse is about 0.56 of control. The two release measures move by a factor of about 0.57 against each other. It is a statement about the data and the structure and needs no simulation; the simulation will say how far the unchanged reference lies from each band.

The J2 band rests on an adjective ("similar extent") and on a figure that was not read. If the evoked ratio were as high as 0.80 the bands would overlap at V near 0.80. The audit therefore records the joint-unsatisfiability as conditional on the J2 reading, and the protocol scores J2 separately from J1 so that the dependence stays visible.

## 4. The autoreceptor lowers synthesis when the transporter falls, the opposite of what is reported

The committed Phase 0.6 audit rows show that in the reference a DAT lesion raises extracellular dopamine and, through the autoreceptor feedback on TH, **lowers** synthesis:

| DAT scale | Store V | Cytosolic C | E (extracellular) | TH flux | Autoreceptor factor |
|---|---|---|---|---|---|
| 0.75 | 0.870 | 0.780 | 1.157 | 0.791 | 0.793 |
| 0.6 | 0.787 | 0.663 | 1.307 | 0.682 | 0.685 |
| 0.5 | 0.732 | 0.592 | 1.456 | 0.619 | 0.622 |
| 0.4 | 0.680 | 0.530 | 1.685 | 0.565 | 0.569 |
| 0.25 | 0.610 | 0.454 | 2.401 | 0.513 | 0.517 |

(Ratios to the control; the factor is the multiplier of TH activity from the autoreceptor term.) Total dopamine satisfies AADC = cda_loss + CATAB + removal at rest. The autoreceptor, seeing more extracellular dopamine, cuts synthesis by 21 to 49 percent, and the store and the cytosolic pool settle lower. Phase 0.4 had shown (NG-012) that switching the feedback off removes 97.54 percent of the store's dependence on transporter capacity; the rows above are the same effect read in the lesion direction. In the measured preparations the opposite is reported: in the DAT knockout dopamine synthesis is doubled and presynaptic D2 receptors are down-regulated (Jones et al. 1998, discussion citing earlier work); in iron-deficient rat caudate total D2 protein is about 50 percent lower and the membrane fraction more than 70 percent lower (Unger et al. 2008, with the caveat that the presynaptic share was not investigated). In the model the autoreceptor is an explicit, printed term (`auto_ref`, `auto_power`, `auto_floor`), so its weakening is an arm that needs no new equation: the half-point is raised by the reciprocal of the remaining receptor fraction (2 for half, 3.33 for 30 percent), the convention of the Phase 0.5 and 0.6 `auto` arms. The protocol freezes that arm (D2a, D2b) as a competing reading of the same lesion, with the remaining fraction an input in the rat (measured) and a hypothesis in the mouse (not measured).

## 5. Measurement mappings (frozen in the protocol)

| Observable | Measured by | Model counterpart | Auxiliary assumption | Class |
|---|---|---|---|---|
| Basal extracellular dopamine | zero-net-flux microdialysis in vivo (Jones, Unger 2014); conventional microdialysis (Nelson, Beard) | E at rest | the well-mixed compartment stands for the probe's extracellular space; for conventional dialysis the recovery is equal in the two groups (52 against 54 percent in the mouse) | direct |
| 3-MT dialysate | microdialysis | CATAB flux at rest, E-proportional | COMT product tracks extracellular dopamine; COMT activity 0.55 against 0.61 (not applied) | derived from E |
| Tissue DOPAC/dopamine, HVA/dopamine | striatal homogenate | loss_c C divided by tissue dopamine (C + V); HVA state divided by tissue dopamine | DOPAC proportional to the MAO flux, HVA from MAO and COMT products | indirect |
| Tissue dopamine | homogenate | C + V (extracellular E is 0.002 percent) | terminal number unchanged (no neuron loss reported in the heterozygote; unknown in the rat; see the terminal-density caveat NG-013-C1 of the publication branch) | direct |
| Evoked release per pulse | slice voltammetry model fit | gross release G of one pulse | stimulus drive is the same in both genotypes | text-level |
| Single-pulse peak | slice voltammetry | maximum of E over a 0.1 s release pulse at a drive m set so that the wild-type peak is 0.5 µM | pulse 0.1 s, no diffusion, no 100 ms sampling; variants 0.05 and 0.3 s, 0.25 and 1 µM | indirect |
| Potassium-evoked fractional release | synaptosomes, single stimulation | pool fraction G/V of a 5 s window at drive m = 320 | fractional release of preloaded label equals the pool fraction | indirect |
| Reuptake-block response | microdialysis after cocaine | fold rise of E 10 minutes after a 50 percent DAT capacity reduction from rest | cocaine acts as a capacity reduction; fold change rather than absolute increase (the abstract does not say) | indirect |
| Extraction fraction | no-net-flux dialysis | k_tot ratio at rest (structural) | extraction fraction reflects mainly DAT uptake (authors' statement) | structural |

## 6. Pre-run expectations, from the committed Phase 0.6 audit rows

Log-log interpolation in the DAT scale between the committed rows of section 4 (the control row for s = 1). Priors for each claim being met are the analyst's, set here before any run:

| Quantity (arm) | Interpolated expectation | Band | Expected status | Prior that it is met |
|---|---|---|---|---|
| J1 E ratio (s = 0.5625) | 1.358 | 1.412 to 2.099 | not met by 0.054 (2.3 SE below the printed 1.755) | 0.03 |
| J2 evoked release ratio | 0.767 | 0.394 to 0.731 | not met by 0.036 | 0.05 |
| J3 3-MT ratio | 1.358 | 1.089 to 2.661 | met | 0.85 |
| J4 DOPAC/dopamine ratio | 0.834 | 1.154 to 1.545 | not met (the reference lowers the cytosolic pool) | 0.10 |
| J5 HVA/dopamine ratio | 0.834 | 2.632 to 4.118 | not met (COMT pathway negligible at E = 2 nM) | 0.02 |
| J6 tissue dopamine ratio | 0.763 | 0.597 to 0.917 | met | 0.80 |
| K1 peak ratio, s = 0.6312 | not interpolable | 1.16 to 1.48 | likely not met: store 0.805 times an uptake-limited gain | 0.12 |
| R1 E ratio, rat, s = 0.70 | 1.202 | 1.15 to 1.68 | met, 0.05 above the lower edge | 0.55 |
| R2 tissue dopamine ratio, s = 0.70 | 0.840 | 0.70 to 1.10 | met | 0.85 |
| R3 fractional release ratio | about 1 (NG-019: the pool fraction is nearly independent of the store) | 0.85 to 1.15 | met | 0.92 |
| R4 reuptake-block fold ratio | below 1 (a smaller transporter share is blocked) | 0 to 0.99 | met | 0.92 |
| R5 clearance constant ratio | 0.702 | 0 to 0.99 | met (structural) | 0.99 |

Two things follow from the table. The unchanged reference is a near miss on both J1 and J2, on opposite sides, which is what section 3 predicts. And the measured iron-deficient rat data, taken at face value, sit within the reference's reach (R1 at the edge) while the heterozygote data, which constrain the same transporter more tightly, do not. The log-slope of extracellular dopamine against the reciprocal clearance, ln E ratio over ln(1/k ratio), is 0.98 in the heterozygote data (ln 1.755 over ln 1.778), between 0.73 and 1.19 in the rat range (ln 1.30 and ln 1.53 over ln 1.43), and 0.52 to 0.54 in the reference at both lesion sizes. A slope of 1 means the tonic flux is preserved; a slope of 0.5 means it falls with the store.

## 7. Evidence that contradicts, and is kept

| Contradiction | Sources | How it enters |
|---|---|---|
| TH protein 59 percent lower in the heterozygote while maximal TH activity is "unaltered (data not shown)" | S01 M19 and M20 | arm datJ_TH41 uses the protein figure; the activity statement is the reason it is one reading and not the reading |
| Rat tissue dopamine: no difference (Nelson 1997) against decreased (Unger 2014); mouse adult mild deficiency: not altered | S04, S07, S09 | claim R2 spans 0.70 to 1.10; direction only for S07 |
| Extracellular dopamine higher in the rat striatum but **lower** in the prefrontal cortex | S07, S08 | the model describes a striatal terminal; prefrontal values are context |
| Evoked peak raised by 32 percent in one heterozygote (Kramer) against evoked release "lowered to a similar extent" in another (Jones) | S02, S01 | different lines and quantities (raw peak against release per pulse); both are claims, each with its own band |
| DAT protein unchanged in mouse striatum with mild iron restriction, reduced 20 to 30 percent in post-weaning iron-deficient rats | S09, S03 | the rat lesion size is an input only for the rat claims |
| The reference model's DAT-gain side (store rises with transporter capacity) against measured per-terminal DAT-overexpression data | NG-013-C1 on the publication branch (not merged) | no DAT-gain arm is scored here |

## 8. What this audit does not settle

* **Species, preparation and age.** The model's parameters are mixed (printed rat, human and recombinant values); the benchmarks are mouse slices and in vivo, and rat in vivo. Nothing here tests the model on a mouse as such.
* **Km unchanged.** The lesion is a capacity change with the Michaelis constant fixed. The ligand affinity is unchanged in the rat; for the mouse k = Vmax/Km was itself the reported quantity.
* **Presynaptic D2.** The rat D2 loss is total or membrane protein. The share that is presynaptic is unknown (Unger et al. state they did not investigate it), so the D2 arms are upper-bound readings.
* **No repeated stimulation.** None of the benchmarks measures release over repeated stimulation in a transporter-expressing, iron-deficient terminal. The model's prediction for it is a labelled post hoc output of the protocol, not a scored claim.
* **No iron, no clinical content.** Iron deficiency appears only as measured lesion sizes. Clinical applicability is outside project scope.
