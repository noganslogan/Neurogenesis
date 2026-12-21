# Norepinephrine reference audit: candidate models, selection and specification status

Phase 0.8 / NE-R0, 15 December 2026. This document audits published mathematical and computational models of norepinephrine (NE; noradrenaline) neurotransmission, applies the selection rubric of the [frozen protocol](../experiments/phase08/PROTOCOL.md), and reports whether the selected reference can be reconstructed from what could be retrieved. Records: [sources](../evidence/phase08/sources.tsv), [candidate table](../evidence/phase08/model_candidates.tsv), [text extract of the Goldstein 2019 model](../evidence/phase08/goldstein2019_text_extract.tsv), [retrieval log](../results/phase-0.8/retrieval_log.tsv). Nothing here assumes that DDRI (NG-H5) is correct, and nothing here is a clinical statement.

## 1. Findings

1. **One model covers the biochemistry of NE terminals from synthesis to metabolism: the Goldstein family.** Goldstein, Pekker, Eisenhofer and Sharabi 2019 (17 first-order reactions, 9 reactants) and its 2022 extension (11 ODEs, 25 reactions) include TH, AADC, DBH, VMAT, vesicular storage, exocytotic release, neuronal reuptake (uptake-1, the NET step), MAO and aldehyde metabolism. They describe human cardiac sympathetic nerves, not central noradrenergic neurons.
2. **No published central noradrenergic terminal model with this biochemistry was found.** The central models found are circuit-level (Carli et al. 2025: NE as a phenomenological state, 17 fitted parameters), cell-level (Baral et al. 2022: locus coeruleus soma and dendrites, with release, diffusion with first-order uptake and alpha-2 autoinhibition but no synthesis, storage or metabolism) or generic (volume-transmission mathematics). This rests on a search tool that returns summaries; it is not proof of absence.
3. **Selected target: Goldstein 2019 (stage A).** It is the only family that reaches 7 of 11 mechanism points (H4) with published results to reproduce (H3). Its parameters must not be transferred to brain; the roadmap rule "no peripheral-to-central parameter transfer without evidence" stands.
4. **The specification was insufficient in the first pass and is sufficient for stage A after the retrieval** (section 6). In the first pass the rate-constant, amount and rate tables were images on the open-access page and the supplement sat on the publisher host. After the owner permitted one run of the download command and approved the publisher's content host, the article text, Appendix 1 and 2 of the supplement and the images of Tables 1 to 7 were retrieved. The stage A network was then reconstructed in a separate package under the criteria frozen before any equation existed ([report](PHASE_0_8.md), section 4): the numerical gates pass; the control group is reproduced within the rounding of the printed constants (26 of 26 rounding-aware targets); the frozen decisions are "Not reproduced" (25 of 71 targets as frozen, 49 of 71 rounding-aware, against an 80 percent bar). The Lewy body group is not reproduced from the printed constants because one printed constant (kMAO_DA, 1.10) contradicts the paper's own Tables 5 and 6 and text; read as 0.08 it reproduces all 26 Lewy body targets (post hoc).
5. **Decisions requested** (section 8): the licence position of the transcribed values, whether the 2022 extension (stage B) is wanted, and whether Phase 0.9 may start.

## 2. Method and limits

* Search: eight searches with a general web-search tool on 2026-12-15, using generic scientific terms only (mathematical model of norepinephrine synthesis, storage, release and reuptake; locus coeruleus release and extracellular concentration; DBH and VMAT2 terminal models; volume-transmission models; autoreceptor feedback; the Goldstein title; the Carli title; the 2022 extension title). The tool returns summaries written by a model, which can be wrong; every candidate fact is therefore flagged by how it was obtained.
* Reading: four papers were read through a web-fetch tool, about the first 40,000 characters verbatim and the rest model-summarized (Goldstein 2019, Goldstein 2022, Carli 2025, Baral 2022; sources S01 to S04). Goldstein 2019 was later read in full from the publisher's page by script (S19), with its supplement (S20) and the images of its tables (S21). Eight candidates are known from search summaries only (S18). Page equations were flattened by the extraction.
* The search was a sample. Models in the BioModels repository, in supplements, in theses or in papers that the search tool did not return could have been missed.
* The rubric was written after the candidate facts were collected and the scores computed with it were committed together with it; it is a declared rubric, not a pre-registration of the scores. The decision does not depend on the weights (section 4).

## 3. Candidates

| Id | Candidate | Level | Species and tissue | Points (of 11) | H0 | H3 | H4 | H5 | Total (of 14) |
|---|---|---|---|---|---|---|---|---|---|
| C01 | Goldstein 2019 (JCI Insight) | terminal-level biochemical kinetic model | human; left-ventricular myocardium, sympathetic noradrenergic nerve | 9.0 | Y | yes | yes | unresolved | 8 |
| C02 | Goldstein 2022 (JAHA) | terminal-level ODE model | human; myocardium sympathetic nerves (cardiac); putamen DOPAL and D | 9.0 | Y | yes | yes | conditional | 10 |
| C03 | Carli 2025 (Biol Cybern) | circuit-level mean-field ODE (LC, mPFC, NTS, NAcc shell) with NE as a phenomenol | mouse (data from microdialysis papers); medial prefrontal cortex and nucleus accumbens shell NE; LC  | 1.5 | Y | yes | no | yes | 3 |
| C04 | Baral 2022 (Brain Sci) | cellular network model of locus coeruleus neurons | mouse (slice recordings and cleared tissue); locus coeruleus (soma and dendrites) | 3.5 | Y | no or unknown | no | yes | 6 |
| C05 | Lawley and Shankar (arXiv) | mathematical analysis of diffusion from releasing varicosities | generic; generic | 2 | Y | no or unknown | no | unknown | 0 |
| C06 | brain-slice autoinhibition model, 1993 | concentration-response model of alpha-2 autoinhibition | rabbit and rat brain slices (search summary); hippocampus and cortex slices | 1.5 | Y | no or unknown | no | unknown | 1 |
| C07 | vas deferens release-pool model | pool model | mouse; vas deferens (peripheral) | 2.5 | Y | no or unknown | no | unknown | 0 |
| C08 | sympathetic neuron and release model | neuron and release model coupled to smooth-muscle contraction | rat (search summary); sympathetic neuron, vascular smooth muscle (peripheral) | 0.5 | Y | no or unknown | no | unknown | 0 |
| C09 | whole-body NE kinetics (JCI) | whole-body compartment kinetics of plasma norepinephrine | human; systemic | 0.5 | Y | no or unknown | no | unknown | 1 |
| C10 | Best, Nijhout and Reed 2009 | terminal-level ODE (9 states), Michaelis-Menten kinetics, concentration form | rodent striatum data; striatal dopamine terminal | 9 | N | yes | no | CC BY (proje | not scored |
| C11 | BST dopamine model | power-law (BST) ODE model of dopamine metabolism | mammalian (summary); dopamine terminal | 7 | N | n/a | no | unknown | not scored |
| C12 | LC-cortex network models | network models of cortical or olfactory processing with NE modulation | generic; cortex, olfactory bulb | 0.5 | Y | no or unknown | no | unknown | 0 |

Mechanism codes (Y explicit, P partial or phenomenological, N not represented, U unknown from what was read):

| Id | TH | L-DOPA | AADC | DBH | VMAT2 | Storage | Release | NET | Alpha-2 | MAO/COMT | Diffusion or clearance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | Y | Y | Y | Y | Y | Y | Y | Y | U | P | P |
| C02 | Y | Y | Y | Y | Y | Y | Y | Y | U | P | P |
| C03 | N | N | N | N | N | N | P | P | N | N | P |
| C04 | N | N | N | N | N | N | Y | P | Y | N | Y |
| C05 | N | N | N | N | N | N | Y | N | N | N | Y |
| C06 | N | N | N | N | N | N | P | N | Y | N | N |
| C07 | N | N | N | N | N | P | Y | Y | N | N | N |
| C08 | N | N | N | N | N | N | P | N | N | N | N |
| C09 | N | N | N | N | N | N | N | N | N | P | N |
| C10 | Y | Y | Y | N | Y | Y | Y | N | Y | Y | Y |
| C11 | Y | Y | Y | N | Y | Y | Y | N | N | Y | N |
| C12 | N | N | N | N | N | N | P | N | N | N | N |

Strengths, weaknesses and applicability of the four candidates that were read in part (full text of all rows is in the table):

| Id | Strengths | Weaknesses | Applicability to a central NE terminal |
|---|---|---|---|
| C01 | Only fully mechanistic NE terminal model found: TH, AADC, DBH, VMAT, release, NET (uptake-1), MAO; amount-based mass balance like the dopamine reference; control rates from human catheterization data and tested on an independent postmortem cohort (abstract-level) | Peripheral human heart, not brain; equilibrium analysis with first-order kinetics, no saturation, no alpha-2 feedback or spatial transport in the retrieved text; parameter tables not retrievable here; control rates come from an earlier study; licence unresolved | none shown; peripheral-to-central parameter transfer is not allowed without evidence |
| C02 | Time-dependent ODE system with code stated in a supplement; longitudinal comparison; same lineage as C01 | Builds on C01 and adds DOPAL autotoxicity and tyrosine reactants beyond a normal-function reference; peripheral; supplements not retrieved; NC licence | none shown |
| C03 | Central, code stated, open licence, NE depletion scenario | No biochemistry: NE release, storage, reuptake and metabolism are not separate processes; parameters fitted to the data it reproduces | circuit-level context only |
| C04 | Central; explicit alpha-2 autoinhibition and extracellular diffusion; code stated | Soma-dendritic release, not terminal biochemistry; no synthesis, storage or metabolism; summary-only parts unverified | LC nucleus self-inhibition context; not a terminal reference |

Notes on the candidates known from search summaries only (not opened): the brain-slice autoinhibition model of 1993 (C06) quantifies alpha-2 feedback on noradrenaline release in central slices and is a possible source of alpha-2 parameters once opened; the vas deferens model (C07) describes a small release pool refilled mainly by uptake of the preceding impulse, which bears on repeated stimulation but is peripheral; the Lawley and Shankar analysis (C05) is a spatial framework with no NE biochemistry; the sympathetic neuron model (C08), the whole-body kinetic model (C09) and the LC-cortex network models (C12) do not model terminal biochemistry. The dopamine models (C10, C11) are structural analogues and are not scored because they have no NE state.

## 4. Selection

Hard requirements (H0 NE modeled, H3 results to reproduce, H4 at least 7 mechanism points, H5 reuse terms not prohibitive) and the scores of the rubric:

| Id | S1 mechanisms | S2 central | S3 provenance | S4 dynamics | S5 independence | S6 code | S7 DA compatibility | Total |
|---|---|---|---|---|---|---|---|---|
| C01 | 2 | 0 | 1 | 1 | 2 | 0 | 2 | 8 |
| C02 | 2 | 0 | 1 | 2 | 2 | 1 | 2 | 10 |
| C03 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 3 |
| C04 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 6 |
| C05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C06 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| C07 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C08 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C09 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| C12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

* **Only the Goldstein family passes H4.** C01 and C02 count 9 points; the best central candidate (C04) counts 3.5 and C03 counts 1.5.
* **Family rule.** C02 extends C01 and scores higher (10 against 8) because its supplement is said to carry code and its outputs are time-dependent; the rule of the protocol makes the earliest member with a complete enough specification the target and the extension a later stage. The extension adds DOPAL autotoxicity and tyrosine reactants, which a normal-function reference does not need, and its licence is CC BY-NC 4.0, which constrains any copied text, tables or code. Both lines of reasoning point to C01 as stage A and C02 as stage B.
* **H5 is unresolved for C01.** Only "(c) 2019 American Society for Clinical Investigation" was seen on the open-access page; no licence name was seen. Transcribing equations and parameter values with attribution is the practice of this project (the dopamine reference did the same), but the publisher terms have to be read before any table is copied verbatim.
* **Sensitivity.** Doubling or tripling the weight of the central-applicability score S2 does not change the decision: the families that reach or exceed the Goldstein family under heavier weighting still fail H4 (checked by `tests/test_phase08_protocol.py`).
* **What the selection is not.** It is not a claim that the Goldstein model is a good model of brain. It is the best fully mechanistic NE terminal description that was found, and its applicability to central neurons is none until evidence says otherwise.

## 5. The selected model (specification as retrieved)

Nine reactants (amounts in nmol): TYRc, DOPAc, DAc, DOPACc, DAv, NEv, NEc, DHPGc, NEe (cytoplasm, vesicles, extracellular fluid). Seventeen reactions, all unidirectional first-order in the amount of their substrate except the uptake of tyrosine, which is a constant rate: TYR_Uptake, TYR_Loss, TH, LAAAD, DOPA_Loss, MAO_DA, VMAT_DA, DBH, Leak_DA, NE_Release, Leak_NE, VMAT_NE, MAO_NE, U1, DOPAC_Loss, DHPG_Loss, NE_Loss (Appendix 2 gives the nine differential equations; Appendix 1 the equilibrium problem A r = 0 with A of size 9 x 17 and rank 9). All published values are for equilibrium; rate constants are the equilibrium rate divided by the substrate amount. Inputs: myocardial tissue concentrations (Table 2) times a myocardial mass of 545 g give the vesicular and metabolite amounts; spillover rates (Table 1) give the rates of the loss and metabolism steps through stated factors; tyrosine uptake is built from coronary sinus flow, plasma tyrosine and the nerve fraction; vesicular leakage is set at 1.14 percent per minute in controls (2.33 percent in Lewy body disease) from earlier published data; cytoplasmic dopamine and norepinephrine amounts are estimated from metabolite ratios; extracellular NE (0.14 nmol) is derived from a rat myocardial microdialysate value. The 17 reactions contain no alpha-2 step, no COMT step and no spatial transport; spontaneous oxidation (Cys-DOPA, Cys-dopamine) is used for indices but is not among them.

Arithmetic and consistency of the printed numbers are in [goldstein2019_text_extract.tsv](../evidence/phase08/goldstein2019_text_extract.tsv) (46 statements of the article text verified by script) and in the [report](PHASE_0_8.md): the printed inconsistencies kept are Lewy body kMAO_DA (1.10 in Table 7 against 0.08 implied by Tables 5 and 6 and 27 percent of control in the text), two text ratios ("about 7 times" and "about 11 times" against 12.5 and 12.0 from Table 7), the amounts DAc and NEc against their printed relations, a 25.4 against 26 percent drop in vesicular uptake, and a 53.2 percent figure printed for 25.4 percent x 208 percent (52.8).

## 6. Specification-sufficiency test applied to Goldstein 2019

| Item | First pass | After the retrieval |
|---|---|---|
| R1 reaction network with stoichiometry | partial | met: 17 reactions and 9 reactants defined in Appendix 2; stoichiometry follows from the nine equations |
| R2 rate law of every reaction | partial | met: unidirectional first order, constant tyrosine uptake |
| R3 rate constants, with units | no | met: Table 7 (per minute) read from the image; checked against Tables 3 to 6 |
| R4 steady-state amounts | no | met: Tables 3 and 5 (nmol) read from the images; derivations checked against Table 2 |
| R5 numerical outputs at printed precision | partial | met: Tables 3 to 7 and the ratios printed in the text |
| R6 species, tissue and conditions of every input | partial | met: human apical left ventricle; Appendix 2 and the Methods |

**The specification is sufficient for stage A** (the equilibrium network with its printed constants, amounts and rates). It is not sufficient to rebuild the step that turns empirical medians into the 17 estimated rates (arterial concentrations and the extraction fraction are not in the retrieved text, and the least-squares formulas are images in the PDF), and that step was not reconstructed. The criteria of section D of the protocol, with Erratum 1 (rounding-aware criteria added before the run), were applied; results in the [report](PHASE_0_8.md).

## 7. Biological applicability

The model describes sympathetic noradrenergic nerves of the human left ventricle. Central noradrenergic terminals differ in the transporter (NET in cortex also clears dopamine, Moron et al. 2002), in autoreceptor control (no alpha-2 step is named in the retrieved text), in extracellular geometry and in firing patterns (tonic and phasic locus coeruleus activity). A rate constant that is a property of a human cardiac steady state has no stated meaning in prefrontal cortex. Central parameters need their own provenance, listed as gaps and leads in [central_ne_evidence.tsv](../evidence/phase08/central_ne_evidence.tsv). Phase 0.8 implements no central adaptation.

## 8. Decisions requested from the owner

1. **Licence position of the transcribed values.** The article page shows "Copyright 2019 American Society for Clinical Investigation" and "Free access" and names no licence. The repository stores 119 transcribed numbers with their locators in `neurogenesis_ne/data/goldstein2019_tables.tsv` (facts, not the table layout or text; neither the images nor the PDF are stored). The 2022 article is CC BY-NC 4.0, so its supplementary tables and code (Table S3) may be consulted but must not be copied into BSD-licensed files without the licence attached.
2. **Stage B (2022 extension) and Phase 0.9.** Whether the extension is wanted at all, and whether Phase 0.9 (a central terminal model built from region-specific evidence, not from Goldstein parameters) may start. Phase 0.9 does not start without owner approval.
3. **The three added network hosts** (publisher pages and content host; the dataset hosts) remain allowed in the owner's environment until the owner removes them.

## 9. What would change the selection

A central noradrenergic terminal model with tabulated parameters and a numerical result to reproduce; a repository model (SBML or code) with a licence; or a supplement of the Goldstein papers showing that the 2019 network includes alpha-2 or COMT steps. Each would be added as a candidate and scored by the same rubric, with the table and the tests updated.
