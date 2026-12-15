# Norepinephrine parameter provenance

Phase 0.8 / NE-R0, 15 December 2026. Provenance of the quantities of the selected reference family (Goldstein et al. 2019, 2022; [audit](NOREPINEPHRINE_REFERENCE_AUDIT.md)) as far as they could be retrieved, and the central parameters that have no source yet. Each row carries its evidence class from the [scientific charter](../SCIENTIFIC_CHARTER.md) and its read level: *verbatim (tool)* means the text came through the web-fetch tool as page text; *summary (tool)* means the tool replaced the text by a model-written summary and the row is unverified. Nothing here was checked against a downloaded copy of the article, because the scripted page download returned a reCAPTCHA page and the publisher download was refused ([retrieval log](../results/phase-0.8/retrieval_log.tsv)). **No parameter of these models is established for central noradrenergic neurons; none is transferred here.**

How the classes map to the words of the task: measured = *Direct measurement or assay estimate*; derived = *Inferred or derived value*; fitted = *Calibrated or phenomenological input*; assumed = *Structural assumption or fixed input* or *Selected or transferred value*; unknown = *Unresolved*.

## 1. Goldstein 2019: rate constants named in the retrieved text

The 17 rate constants are computed from equilibrium amounts and reaction rates (Tables 3, 4 and 7 of the paper, not retrieved). Twelve are named in the retrieved text; five of the 17 reactions are not named in it.

| Quantity | Control value | Lewy body disease, percent of control | Class | Species and tissue | Source and read level | Applicability to central neurons |
|---|---|---|---|---|---|---|
| kTH | about 0.00020 per minute | 30 | derived (from equilibrium amount and rate) | human left-ventricular myocardium | Discussion, verbatim (tool) | none shown |
| kLAAAD (AADC) | not retrieved (kTH is 1.9 percent of it) | 8 | derived | as above | Results, verbatim (tool) | none shown |
| kDBH | not retrieved | 320 | derived | as above | Results, verbatim (tool) | none shown |
| kVMAT_DA | not retrieved (about 7 x kMAO_DA) | 74 | derived | as above | Results, verbatim (tool) | none shown |
| kVMAT_NE | not retrieved (about 11 x kMAO_NE) | 28 | derived | as above | Results, verbatim (tool) | none shown |
| kMAO_DA | not retrieved | 27 | derived | as above | Results, verbatim (tool) | none shown |
| kMAO_NE | not retrieved | 35 | derived | as above | Results, verbatim (tool) | none shown |
| kLeak_DA | not retrieved | 208 | derived or set (see leakage below) | as above | Results, verbatim (tool) | none shown |
| kLeak_NE | not retrieved (about 5 x kNE_Release) | 205 | derived or set | as above | Results and Discussion, verbatim (tool) | none shown |
| kNE_Release | not retrieved | 141 | derived | as above | Results, verbatim (tool) | none shown |
| kU1 (neuronal reuptake, uptake-1) | almost 20 per minute (about 11.5 x kNE_Loss) | 2 | derived | as above | Discussion, verbatim (tool) | none shown; NET in cortex also clears dopamine (Moron et al. 2002) |
| kNE_Loss (loss of extracellular NE) | not retrieved | 19 | derived | as above | Results, verbatim (tool) | none shown |

## 2. Goldstein 2019: inputs and assumptions

| Input | Value | Class | Source and read level | Note |
|---|---|---|---|---|
| vesicular leakage in controls | 1.14 percent per minute | Selected or transferred value | Discussion, verbatim (tool): "based on previously published data" | the source was not retrieved; the paper states the model cannot separate lower vesicular uptake from higher leakage |
| control rates | from Eisenhofer et al. 1996, with one minor adjustment of the NE production rate for conservation of mass | Selected or transferred value; Inferred or derived value | Methods, summary (tool) | unverified; the adjustment is a model-internal fix |
| patient rates | coronary sinus spillover and arterial-coronary sinus concentration differences | Direct measurement or assay estimate | Methods, summary (tool) | unverified; cohorts of 45 controls and 13 patients are reported by the tool summary only |
| extracellular NE amount | 0.14 nmol, "calculated indirectly" from 0.001 nmol/mL in rat microdialysate | Selected or transferred value (cross-species, cross-tissue) | Discussion, summary (tool) | a rat measurement sets a human heart input |
| postmortem catechols used to test predictions | apical left ventricle, NE n = 11 and 11, dopamine n = 11 and 7, DHPG n = 11 and 7, DOPA n = 11 and 7 | Direct measurement or assay estimate | Figures 4 and 5 legends, verbatim (tool) | independent of the kinetic inputs according to the abstract; not verified |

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

Norepinephrine uptake kinetics (Km, Vmax) of NET in prefrontal cortical tissue; regional DBH kinetics; cortical NE synthesis, storage and turnover constants; alpha-2 autoreceptor parameters in cortex; basal extracellular NE with its calibration; and every rate constant of the Goldstein 2019 tables (not retrieved). The first-pass search found no cortical NE turnover constant or recovery time course ([central_ne_evidence.tsv](../evidence/phase08/central_ne_evidence.tsv), CE04 and CE14).
