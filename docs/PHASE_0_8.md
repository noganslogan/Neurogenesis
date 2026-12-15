# Phase 0.8: no central noradrenergic terminal model exists to reconstruct, the best biochemical norepinephrine model is cardiac and its specification could not be retrieved, so this phase delivers an audit, frozen reconstruction criteria, a gap analysis and a human dataset inventory instead of a reproduction

15 December 2026. Phase 0.8 (NE-R0) opens the separately scoped norepinephrine (NE; noradrenaline) track that the owner approved on 2026-12-15 ([roadmap](CATECHOLAMINE_RESEARCH_ROADMAP.md)). It asked for a literature search for existing NE models, a reference reconstruction under frozen criteria, an evidence inventory for central NE transmission and an inventory of human ADHD datasets. The dopamine reference, Phase 0.7 and the publication branches are untouched. DDRI (NG-H5) is not assumed and no choice here depends on it. No clinical, diagnostic or treatment claim is made, and no human participant-level data were used. A plain-English version is in the [executive summary](PHASE_0_8_EXECUTIVE_SUMMARY.md).

Documents: [reference audit](NOREPINEPHRINE_REFERENCE_AUDIT.md) · [parameter provenance](NOREPINEPHRINE_PARAMETER_PROVENANCE.md) · [human data access](HUMAN_ADHD_DATA_ACCESS.md) · [draft requests, not submitted](HUMAN_ADHD_DATA_REQUEST_DRAFTS.md) · [frozen protocol](../experiments/phase08/PROTOCOL.md) · records in [evidence/phase08](../evidence/phase08/) · [retrieval log](../results/phase-0.8/retrieval_log.tsv).

## 1. Answers to the seven completion questions

1. **Model selected.** Goldstein, Pekker, Eisenhofer and Sharabi 2019 (17 first-order reactions, 9 reactants, human cardiac sympathetic nerves), as the base of the Goldstein family, conditional on retrieving its specification. It is the only candidate with at least 7 of 11 mechanism points (9) and published results to reproduce; the best central candidates reach 3.5 (a locus coeruleus cell model) and 1.5 (a circuit model). Why: section 3 and the [audit](NOREPINEPHRINE_REFERENCE_AUDIT.md). It is peripheral, and none of its parameters is transferred to brain.
2. **Reproduced?** No, and no reproduction was attempted. The specification-sufficiency test failed: the rate-constant, amount and rate tables are images on the open-access page and the supplement is on the publisher host (section 4). No equation, parameter or initial condition was invented.
3. **Mechanisms incorporated** (as published, by the retrieved text): TH, L-DOPA and AADC (LAAAD), DBH, VMAT for dopamine and NE, vesicular leakage and storage, exocytotic NE release, neuronal reuptake (uptake-1), loss of extracellular NE, MAO and aldehyde metabolism. Not found in the retrieved text: alpha-2 autoreceptor feedback, COMT, spatial diffusion, tonic and phasic firing.
4. **Still missing:** the 2019 tables and supplement; any central parameter set (NET Km and Vmax, regional DBH kinetics, cortical NE turnover, alpha-2 constants, calibrated basal NE); a published central terminal model to compare with.
5. **Human datasets realistically accessible:** open now: OpenNeuro ds002424 (CC0) and, per search summaries, ADHD-200 and the PGC summary statistics (terms to be read); published PET summary statistics from three papers; by request: regional PET summaries from authors; controlled with institutional eligibility: the NIH postmortem transcriptome, the Healthy Brain Network phenotypes and ABCD. None measures transporter capacity or synthesis directly ([data access](HUMAN_ADHD_DATA_ACCESS.md)).
6. **Novel research opportunities:** a gap, not a discovery: no central NE terminal biochemical model with tabulated parameters was found, and the three human NET PET studies disagree. Novelty has not been established by a targeted review and none is claimed (section 8).
7. **Phase 0.9 should** (after owner approval) first resolve the Goldstein retrieval and reconstruct stage A under the frozen criteria, and in parallel extract central NE parameters from the primary papers (voltammetry in prefrontal cortex and bed nucleus, NET knockouts, microdialysis with alpha-2 drugs, sensor kinetics) into a provenance table before any central structure is written (section 9).

## 2. Kinds of results

| Class | Items here |
|---|---|
| Established biological knowledge (from the literature, partly read) | regional roles of NET and DAT in dopamine clearance in mouse cortex and striatum (CE01, CE02, CE17); alpha-2 control of cortical NA release (CE07); locus coeruleus tonic and phasic rates (CE10); human PET findings (CE18, CE19) |
| Computational verification | record and protocol tests only: vocabularies, consistency of the candidate table with the rubric, decision rule, no participant-level data or contact details, failed retrievals visible. No model exists to verify |
| Published-result reproduction | none run; the frozen criteria for it are in the protocol |
| Independent biological validation | none |
| Exploratory findings | none |
| Candidate novel predictions | none |
| Unvalidated hypotheses | DDRI (NG-H5) is neither assumed nor tested here |
| Audit finding | NG-031, status Inconclusive (search-limited) |

## 3. Reference selection

Twelve candidates ([table](../evidence/phase08/model_candidates.tsv)); four read in part through a web-fetch tool (35 to 49 percent verbatim, the rest model-summarized), eight known from search summaries. Mechanism points of eleven (Y 1, P 0.5): Goldstein 2019 and 2022, 9; Baral 2022 (locus coeruleus cells with release, diffusion with first-order uptake and alpha-2 autoinhibition), 3.5; Carli 2025 (circuit-level mean-field ODE with NE as a phenomenological state and 17 fitted parameters), 1.5; others at most 2.5. The rubric was declared after the facts were collected and its scores were committed with it; the decision is unchanged when the central-applicability weight is doubled or tripled (checked by a test). The Goldstein 2022 extension scores higher than the 2019 base (10 against 8: supplement code, time-dependent outputs) but adds DOPAL autotoxicity and has a CC BY-NC 4.0 licence; the family rule makes 2019 stage A and 2022 stage B.

Applicability: the model describes human cardiac sympathetic nerves. Central noradrenergic terminals differ in transporter roles (cortical NET also clears dopamine), autoreceptor control, extracellular geometry and firing. No parameter is transferred.

## 4. Specification-sufficiency and the gap

| Item | Status |
|---|---|
| R1 reaction network with stoichiometry | partial (counts; names for the 2022 model) |
| R2 rate law of every reaction | partial (first-order constants from equilibrium amounts and rates) |
| R3 rate constants or amounts and rates, with units | no (Tables 3, 4, 7 are images; Appendix 1 not retrieved) |
| R4 steady-state amounts | no (Tables 3 and 5) |
| R5 numerical output at printed precision | partial (percentages and ratios in the text) |
| R6 species, tissue and conditions of every input | partial |

Insufficient. The roadmap's rule applies: deliver a documented gap analysis and request a decision before inventing parameters. The criteria that would govern the reconstruction (verification gates G1 to G8, reproduction targets P1 to P4, decision categories) were frozen before any equation existed ([protocol](../experiments/phase08/PROTOCOL.md), section D) and have no results.

**Text-level checks only** (arithmetic on printed numbers, not a model reproduction): 0.30 x 0.08 x 0.74 = 0.0178 against a printed 1.9 percent (rounding); 1 - 0.0031/0.140 = 0.978 against a printed 98 percent. One printed inconsistency is kept (NG-031): the Discussion gives a 25.4 percent drop in the vesicular uptake rate constant, the rate-constant text 74 percent of control (26 percent).

## 5. Process record: what was retrieved and what was refused

The [retrieval log](../results/phase-0.8/retrieval_log.tsv) has 16 entries with hashes. In short: the scripted download of the Goldstein 2019 page returned a reCAPTCHA page (not bypassed); the reading tool returned the first 39,942 of 81,537 characters verbatim and tables as images; the publisher host was outside the session network, and after the owner approved it a scripted nine-request download of the article, its seven table pages and the supplemental-data page was **denied by the session's permission classifier** and was not repeated in smaller steps, with another tool or with a script; PubMed served browser-verification pages for six records and was not worked around; the second environment update added eight dataset hosts to the proxy but the reading tool did not pick them up; the ADHD-200 host has a certificate that does not match its name (verification not disabled); two publisher pages redirected to hosts the session does not allow; the archive collection page is a sign-in shell. Reports of the reading tool are model output and are labelled by how much was verbatim.

## 6. Parameter provenance

[NOREPINEPHRINE_PARAMETER_PROVENANCE.md](NOREPINEPHRINE_PARAMETER_PROVENANCE.md) classifies every quantity that could be read. Goldstein 2019: twelve rate constants named (control values retrievable for kTH about 0.00020 per minute and kU1 almost 20 per minute; the rest as percent of control), vesicular leakage 1.14 percent per minute from earlier published data, an extracellular NE input derived from a rat microdialysate value, control rates from an earlier human catheterization study. Goldstein 2022: values stated for DOPAL, DOPAC, DOPEGAL and denervation, including putamen (brain) DOPAL and DOPAC used in a cardiac model. The flagged transfers: rat to human heart, putamen to heart. Unknown: NET Km and Vmax in cortical tissue, regional DBH kinetics, cortical NE turnover, alpha-2 constants in cortex, calibrated basal NE.

## 7. Central NE evidence inventory

| Id | Topic | Class | Read level | Status |
|---|---|---|---|---|
| CE01 | NET transport and dopamine uptake in cortex | Direct measurement or assay estimate | verbatim (tool) | candidate benchmark for dopamine-uptake partitioning |
| CE02 | dopamine uptake through NET | Direct measurement or assay estimate | verbatim (tool) | candidate benchmark |
| CE03 | transporter pharmacology | Direct measurement or assay estimate | verbatim (tool) | context |
| CE04 | NE transporter kinetics (Km, Vmax) in central tissue | Unresolved | not found | gap |
| CE05 | catecholamine release and uptake in prefrontal cortex | Direct measurement or assay estimate | search summary | lead (not read) |
| CE06 | norepinephrine release and uptake kinetics in vivo | Direct measurement or assay estimate | search summary | lead (not read) |
| CE07 | alpha-2 autoreceptor feedback in cortex | Direct measurement or assay estimate | search summary | lead (not read) |
| CE08 | dopamine from noradrenergic terminals in cortex | Direct measurement or assay estimate | search summary | lead (not read) |
| CE09 | dopamine beta-hydroxylase | Direct measurement or assay estimate | search summary | gap for kinetics; context for limits |
| CE10 | tonic versus phasic locus coeruleus activity and release | Direct measurement or assay estimate | search summary | lead (not read) |
| CE11 | genetically encoded NE sensors (GRABNE and others) | Direct measurement or assay estimate | search summary | lead (not read) |
| CE12 | basal extracellular NE | Calibrated or phenomenological input | verbatim (tool) for S03; summary (tool) for S01 | context |
| CE13 | repeated stimulation | Direct measurement or assay estimate | search summary | lead (not read) |
| CE14 | depletion, turnover and recovery | Unresolved | not found | gap |
| CE15 | locus coeruleus cell number | Direct measurement or assay estimate | verbatim (tool) | context |
| CE16 | extracellular diffusion and clearance constants | Calibrated or phenomenological input | verbatim (tool) | context |
| CE17 | regional NET and DAT density | Direct measurement or assay estimate | verbatim (tool) | context |
| CE18 | human NET PET in ADHD | Direct measurement or assay estimate | verbatim (tool) for S06; search summary for S11 and S12 | contradictory evidence kept |
| CE19 | human DAT and NET occupancy by methylphenidate | Direct measurement or assay estimate | verbatim (tool) | context for a later phase |
| CE20 | atomoxetine in prefrontal cortex | Direct measurement or assay estimate | not read | lead (not read) |

Gaps: CE04 (NET kinetics) and CE14 (depletion, turnover, recovery). Leads for the next phase: voltammetry in mouse prefrontal cortex and rat bed nucleus (CE05, CE06), alpha-2 pharmacology (CE07, CE08), DBH knockouts (CE09), tonic and phasic drive (CE10), sensors and their observation models (CE11, CE13), atomoxetine in prefrontal cortex (CE20). Only the Moron et al. paper was read in part; its single-substrate-concentration uptake rates give the NET and DAT partition by region, not kinetic constants.

## 8. Human dataset inventory

| Id | Dataset | Record evidence level | Sample (as recorded) | Access |
|---|---|---|---|---|
| HD01 | NIH postmortem cortico-striatal transcriptome of ADHD | search summary only | 60 postmortem donors with and without ADHD (abstract-level; the split, age, sex and ancestry were not retriev... | owner roadmap points to NIMH Data Archive collection 3151; the page is a sign-in shell without collection content; dono... |
| HD02 | Human NET PET in adult ADHD, Vanicek et al. 2014 | search summary only | 22 adults with ADHD (mean age 30.7 years; 15 men) and 22 age- and sex-matched healthy controls (abstract-leve... | published article; participant-level or regional summary data would have to be requested from the authors (not verified) |
| HD03 | Human NET PET in adult ADHD, Ulke et al. 2019 | search summary only | unmedicated adults: 20 patients and 20 controls in the abstract (a conference abstract of the same group repo... | open-access article (licence not verified); participant-level data from the authors on request (not verified) |
| HD04 | Longitudinal dual-tracer DAT and NET PET with methylphenidate in adult ADHD, Oya et al. 2025 | paper read in part | 21 adults with ADHD at baseline (14 men, 7 women; age 24.6 +/- 5.5), 12 rescanned on methylphenidate (27.0 +/... | data on reasonable request to the corresponding author (tool summary of the data statement; not verified) |
| HD05 | Psychiatric Genomics Consortium ADHD genome-wide association summary statistics (Demontis et al. 2023) | search summary only | 38,691 cases and 186,843 controls (abstract and Table 1; a Figure 1 legend gives 38,899 cases) from iPSYCH (2... | summary statistics are described as downloadable from the consortium site (page not read); iPSYCH individual-level data... |
| HD06 | ADHD-200 consortium | search summary only | the owner roadmap states 947 datasets (362 ADHD, 585 controls); search-result sources state 973 participants... | search summaries say no data use agreement and open download; the official page could not be read (certificate name mis... |
| HD07 | Child Mind Institute Healthy Brain Network | search summary only | designed for about 10,000 New York area participants aged 5 to 21; first release n=664 (search summary) | owner roadmap: imaging subset open, complete phenotypes need a data use agreement and institutional sign-off; the porta... |
| HD08 | Adolescent Brain Cognitive Development (ABCD) Study | official page read | baseline n = 11,878 (48 percent female); release 7.0 spans baseline to the 7th follow-up visit (ages 9 to 17... | Data Use Certification, required Responsible Data and Biospecimen Use training and attestation of compliance with NIH s... |
| HD09 | OpenNeuro ds002424: working memory and reward in children with and without ADHD | official page read | 79 participants: 35 with a parent-reported previous ADHD diagnosis and 44 without; ages 8.6 to 12.0 years at... | open download |


Contradictions kept: ADHD-200 947 datasets (roadmap) against 973 participants (search sources); NET PET null in 2014, lower in right attention networks in 2019, higher in the pons in 2025 with different tracers and reference regions. The Healthy Brain Network and ABCD record NE-relevant information only indirectly; the postmortem transcriptome and the PET summary statistics are the nearest observables, and neither is an enzyme activity or a transporter capacity.

**Opportunities.** (a) No central noradrenergic terminal model with tabulated parameters was found. (b) The contradiction among human NET PET results needs the tracer and reference-region differences to be modeled before any NET deficit is assumed. (c) NET clears dopamine in prefrontal cortex, which a coupled model would have to represent. These are gaps and questions, not predictions or discoveries, and none has had a targeted novelty review.

## 9. Recommendation for Phase 0.9 (not started; owner approval needed)

1. Resolve the Goldstein 2019 retrieval (allow the refused call or supply the files), then reconstruct stage A under the frozen criteria with the dopamine reference untouched. The result is verification and publication reproduction only.
2. In parallel, read the primary central papers in full and fill a parameter-by-parameter provenance table for a central terminal: voltammetric NE release and uptake in prefrontal cortex and bed nucleus, NET and DAT knockouts, microdialysis with reuptake and alpha-2 drugs, and sensor kinetics, with the observation model of each method.
3. Write the central structure only after step 2, with explicit compartment volumes and amount-based fluxes, NET with dopamine as a co-substrate, and alpha-2 feedback; keep unresolved parameters unknown or bounded.
4. Keep coupled dopamine-NE and human-level work under the scope and governance review the roadmap requires.

## 10. Verification record

* Tests (verification only): `tests/test_phase08_records.py` and `tests/test_phase08_protocol.py`, 28 tests, check the records, the frozen protocol text (hash), the rubric against the table, the decision rule and its insensitivity to the weights, the absence of participant-level data and contact details, the visibility of failed retrievals, and the labelling of the draft requests. Whole suite 380 of 380 (`results/phase-0.8/suite_final.log`). They support numerical and record-consistency claims only.
* Manifest: `manifests/phase08-sha256.txt`.
* Commands: `python -m unittest tests.test_phase08_records tests.test_phase08_protocol -v`; `python -m unittest discover -s tests`; `sha256sum -c manifests/phase08-sha256.txt`.

## 11. Limits and what was not done

* No NE equation was implemented, no reproduction was run, no sensitivity, equilibrium or stability test of an NE model exists, and no central adaptation was written; each depends on the unretrieved specification or on central evidence not yet read.
* Four papers were read in part; eight candidates and most of the central and human rows come from search summaries or abstract-level facts. Verification against the operator pages and the full texts is listed per record.
* The search was a sample of the literature; a systematic search of model repositories and supplements was not made.
* No application, agreement, payment or contact was made. No participant-level data from a controlled source were used or stored.
* Registry: NG-031 only, status Inconclusive. Nothing in NG-H5 to NG-H7 or NG-027 to NG-030 changes.
