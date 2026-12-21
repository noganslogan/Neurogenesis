# Norepinephrine parameter provenance

Phase 0.8 / NE-R0, updated 16 December 2026. Provenance of the quantities of the selected reference (Goldstein et al. 2019, stage A) and of its 2022 extension, and the central parameters that have no source yet. Each row carries its evidence class from the [scientific charter](../SCIENTIFIC_CHARTER.md). For the 2019 model the sources are the article text (verified by script against the publisher's page), Appendix 2 of the supplement (text extracted by script) and the images of Tables 1 to 7 (read visually; transcribed values in [neurogenesis_ne/data/goldstein2019_tables.tsv](../neurogenesis_ne/data/goldstein2019_tables.tsv) with a [source note](../neurogenesis_ne/data/SOURCE.md); image hashes in the [retrieval log](../results/phase-0.8/retrieval_log.tsv)). The other papers were read in part through a web-fetch tool (*verbatim (tool)* = page text; *summary (tool)* = model-written summary, unverified). **No parameter of these models is established for central noradrenergic neurons; none is transferred here.**

How the classes map to the words of the task: measured = *Direct measurement or assay estimate*; derived = *Inferred or derived value*; fitted = *Calibrated or phenomenological input*; assumed = *Structural assumption or fixed input* or *Selected or transferred value*; unknown = *Unresolved*.

## 1. Goldstein 2019: the 17 rate constants (Table 7, per minute; tyrosine uptake in nmol per minute)

All are unidirectional first-order constants computed as the equilibrium rate divided by the substrate amount, except TYR_Uptake (a constant rate). Species and tissue: human left-ventricular myocardium, sympathetic nerves. Applicability to central neurons: none shown. The two groups are controls and Lewy body disease (patients with neurogenic orthostatic hypotension).

| Constant | Process | Control | Lewy body | Class and source of the underlying rate |
|---|---|---|---|---|
| kTYR_Uptake | into TYRc | 56 | 14 | Selected or transferred value: 95 mL/min coronary sinus flow x 65 nmol/mL plasma tyrosine x 1 percent nerves x 90 percent cytoplasm = 55.6 nmol/min; Lewy body x 0.256 from a 74.4 percent decrease of immunoreactive TH across 6 studies |
| kTYR_Loss | TYRc out | 0.0062 | 0.0063 | Inferred or derived value: TYR_Uptake minus TH |
| kTH | TYRc to DOPAc | 0.00020 | 0.000062 | Inferred or derived value: LAAAD plus DOPA_Loss |
| kLAAAD | DOPAc to DAc | 0.011 | 0.00091 | Inferred or derived value: MAO_DA plus MAO_NE plus NE_Release |
| kDOPA_Loss | DOPAc out | 0.0016 | 0.00031 | Direct measurement: DOPA spillover (219 and 35 pmol/min) with an extraction term |
| kMAO_DA | DAc to DOPACc | 0.30 | **1.10 as printed** | Direct measurement: DOPAC spillover (180 and 4 pmol/min); **the Lewy body value contradicts Tables 5 and 6 (0.08) and the text (27 percent of control)** |
| kVMAT_DA | DAc to DAv | 3.75 | 2.79 | Inferred or derived value: LAAAD minus MAO_DA plus Leak_DA |
| kDBH | DAv to NEv | 0.018 | 0.058 | Inferred or derived value: NE_Leak plus NE_Release minus VMAT_NE |
| kLeak_DA | DAv to DAc | 0.011 | 0.024 | Selected or transferred value: 1.14 percent per minute of DAv from earlier published data; Lewy body 2.33 percent (2.04 x) from unpublished updated 18F-dopamine data |
| kNE_Release | NEv to NEe | 0.0023 | 0.0032 | Inferred or derived value: U1 plus NE_Loss |
| kLeak_NE | NEv to NEc | 0.011 | 0.023 | Selected or transferred value: same percentage as for dopamine |
| kVMAT_NE | NEc to NEv | 6.72 | 1.85 | Inferred or derived value: U1 plus NE_Leak minus MAO_NE |
| kMAO_NE | NEc to DHPGc | 0.56 | 0.20 | Direct measurement: DHPG spillover (733 and 38 pmol/min) x 1.5789 (57.89 percent extraneuronal loss) |
| kU1 | NEe to NEc | 17.1 | 0.29 | Direct measurement: (1 - E) x arterial NE, from a tracer extraction study; amount of NEe assumed |
| kDOPAC_Loss | DOPACc out | 0.0072 | 0.00073 | Structural assumption: equal to MAO_DA |
| kDHPG_Loss | DHPGc out | 0.020 | 0.0043 | Structural assumption: equal to MAO_NE |
| kNE_Loss | NEe out | 1.49 | 0.28 | Direct measurement: NE spillover (99 and 19 pmol/min) x 2.135 (extraneuronal loss included) |

## 2. Goldstein 2019: amounts and other inputs

| Quantity | Control | Lewy body | Class | Source and note |
|---|---|---|---|---|
| NEv, DAv, DOPAc, DOPACc, DHPGc (Table 3 and 5) | 1150, 76, 142, 25, 60 nmol | 25, 1.7, 114, 5.5, 14 nmol | Direct measurement (tissue concentration, pmol/mg) x a mass of 545 g | all NE and DA assumed to be in vesicles and all DOPA, DOPAC and DHPG in the cytoplasm of nerves; density 1.0 g/mL; the tissue concentrations are from earlier postmortem studies (21 to 28 subjects per cell) |
| DAc, NEc (Table 3 and 5) | 0.6, 2.1 nmol | 0.05, 0.3 nmol | Inferred or derived value | from the ratios DOPACc/DAc = 41.6 and DHPGc/NEc = 33.8 (metabolite ratios and a vesicular transport constant 3.08 per minute = 2.50 per minute for 18F-dopamine x 1.23, the latter a rat brain vesicle result used for human heart); the printed values do not follow the printed relations (see below) |
| NEe | 0.14 nmol | 0.14 nmol | Selected or transferred value | derived indirectly from a rat myocardial microdialysate value (0.001 nmol/mL); the authors note that microdialysate NE may underestimate NE at uptake sites, in which case kU1 is overestimated |
| TYRc | 8747 nmol | 2239 nmol | Inferred or derived value | equilibrium of tyrosine uptake and loss |
| rates of the nine reactions of Table 4 and 6 | see report | see report | Inferred or derived value | the empirical rate estimates are adjusted by a scaled least-squares projection onto A r = 0 (Appendix 1); ranges printed are the 25 to 75 percent quartiles of the empirical medians |
| source of the control rates | - | - | Selected or transferred value | an earlier human catheterization study (Eisenhofer et al. 1996) with one adjustment of the NE production rate for conservation of mass |

**Printed inconsistencies of the source kept** (not corrected; Erratum 1 of the protocol lists them before the run): Lewy body kMAO_DA 1.10 (Table 7) against 0.08 (Tables 5 and 6) and 27 percent of control (Results); the Results ratios "about 7 times" (kVMAT_DA over kMAO_DA) and "about 11 times" (kVMAT_NE over kMAO_NE) against 12.5 and 12.0 from Table 7; Appendix 2 sets Lewy body DAc from a DOPACc of 2 nmol while Table 5 prints 5.5 (0.05 against 0.13 nmol); NEc = DHPGc/33.8 gives 1.8, 0.41 against the printed 2.1 and 0.3; a 25.4 percent drop in vesicular uptake (Discussion) against 26 percent from Table 7 (74 percent of control); a 53.2 percent figure for 25.4 x 208 percent (52.8).

## 3. Goldstein 2022 extension: values stated in the verbatim part

The extension adds tyrosine, DOPAL and DOPEGAL reactants and reactions (11 ODEs, 25 reactions) and uses the 2019 model as its base. Its supplementary tables (S1 to S3: reactions, parameters, code) were not retrieved.

| Quantity | Value | Class | Species, tissue | Read level and note |
|---|---|---|---|---|
| kTH (control) | 0.00020 per minute | derived | human myocardium | verbatim (tool); agrees with the 2019 Discussion |
| kDBH (control) | 0.018 per minute | derived | human myocardium | verbatim (tool) |
| DOPAL in putamen | 0.316 nmol/g wet weight | Direct measurement or assay estimate | human putamen | verbatim (tool); used for a cardiac model: a brain-to-heart transfer |
| DOPAC in putamen | 2.687 nmol/g wet weight (DOPAC/DOPAL 8.498) | Direct measurement or assay estimate | human putamen | verbatim (tool); same transfer |
| cytoplasmic DOPAC | 25 nmol assumed, giving DOPALc 2.9 nmol | Structural assumption or fixed input | not stated | verbatim (tool) |
| DOPAC production rate | equals DOPAL production rate, 0.18 nmol/min, assuming ALDH is the only route | Structural assumption or fixed input | not stated | verbatim (tool) |
| myocardial DHPG loss | 1.2 nmol/min, equated to the DOPEGAL-to-DHPG rate | Inferred or derived value | human myocardium | verbatim (tool) |
| tissue DOPEGAL | about 7 percent of tissue DHPG | Direct measurement or assay estimate | three control subjects, unpublished | verbatim (tool); unpublished data |
| denervation | about 65 percent at 16 years from symptom onset (preliminary) and 41 percent at 4.8 years in pure autonomic failure (published); implemented as lower tyrosine uptake | Selected or transferred value | human heart | verbatim (tool) |
| software | Cl_MatContL (MATLAB continuation); code stated to be in Table S3 | not a parameter | - | verbatim (tool); CC BY-NC 4.0 article |

## 4. Parameters of central models that are context only

None is used. They are listed so that a later central model knows which numbers exist and where they come from.

| Quantity | Value | Class | Source | Note |
|---|---|---|---|---|
| NE diffusion constant (locus coeruleus model) | 3.4e-6 cm2/s | Selected or transferred value | Baral et al. 2022, cited to an earlier reference (verbatim (tool)) | origin not retrieved |
| first-order extracellular NE uptake (same model) | 20 per s | Selected or transferred value | as above | lumped constant, not a transporter Km or Vmax |
| steady-state NE targets (circuit model) | 0.4 pg in medial prefrontal cortex and in nucleus accumbens | Calibrated or phenomenological input | Carli et al. 2025, Table 2 (verbatim (tool)) | cited to a microdialysis paper; units per sample not stated |
| 17 free parameters of the circuit model | values in a code repository, not printed | Calibrated or phenomenological input | Carli et al. 2025 | fitted by a genetic algorithm to the data it reproduces |
| alpha-2 binding constants of the locus coeruleus model | KD 1.25 nM in the extracted equation | unverified | Baral et al. 2022 | no citation in the extracted text |

## 5. Unknown and unresolved

Norepinephrine uptake kinetics (Km, Vmax) of NET in prefrontal cortical tissue; regional DBH kinetics; cortical NE synthesis, storage and turnover constants; alpha-2 autoreceptor parameters in cortex; basal extracellular NE with its calibration; and the front-end values of the Goldstein 2019 pipeline that are not in the retrieved text (arterial concentrations, the extraction fraction). The first-pass search found no cortical NE turnover constant or recovery time course ([central_ne_evidence.tsv](../evidence/phase08/central_ne_evidence.tsv), CE04 and CE14).
