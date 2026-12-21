# Phase 0.8: the Goldstein 2019 cardiac norepinephrine network was reconstructed and reproduces its control values within the rounding of its printed constants, one printed Lewy body constant is inconsistent, and no central noradrenergic terminal model exists to build from

15 and 16 December 2026. Phase 0.8 (NE-R0) opens the separately scoped norepinephrine (NE; noradrenaline) track that the owner approved on 2026-12-15 ([roadmap](CATECHOLAMINE_RESEARCH_ROADMAP.md)). It asked for a literature search for existing NE models, a reference reconstruction under frozen criteria, an evidence inventory for central NE transmission and an inventory of human ADHD datasets. The dopamine reference, Phase 0.7 and the publication branches are untouched. DDRI (NG-H5) is not assumed and no choice here depends on it. No clinical, diagnostic or treatment claim is made, and no human participant-level data were used. A plain-English version is in the [executive summary](PHASE_0_8_EXECUTIVE_SUMMARY.md).

Order of events, all in git: audit, source records and the frozen protocol (abc0bc2, 6820cb1) → retrieval of the publisher page, supplement and table images after the owner permitted one download run and approved the publisher's content host (326502a and the records that follow) → Erratum 1 and the pre-run milestone with the engine, transcribed tables, scorer and tests (9a398fc) → one frozen run, raw outputs committed before they were read (983b3da) → labelled post hoc analyses (0abd132). The reconstruction is a separate package, `neurogenesis_ne`, that does not import or modify `neurogenesis/`.

Documents: [reference audit](NOREPINEPHRINE_REFERENCE_AUDIT.md) · [parameter provenance](NOREPINEPHRINE_PARAMETER_PROVENANCE.md) · [human data access](HUMAN_ADHD_DATA_ACCESS.md) · [draft requests, not submitted](HUMAN_ADHD_DATA_REQUEST_DRAFTS.md) · [frozen protocol with Erratum 1](../experiments/phase08/PROTOCOL.md) · records in [evidence/phase08](../evidence/phase08/) · [retrieval log](../results/phase-0.8/retrieval_log.tsv) · [reconstruction outputs](../results/phase-0.8/reconstruction/) · [post hoc outputs](../results/phase-0.8/posthoc/).

## 1. Answers to the seven completion questions

1. **Model selected.** Goldstein, Pekker, Eisenhofer and Sharabi 2019 (17 first-order reactions, 9 reactants, human cardiac sympathetic nerves), stage A of the Goldstein family. It is the only candidate with at least 7 of 11 mechanism points (it has 9) and published results to reproduce; the best central candidates reach 3.5 (a locus coeruleus cell model) and 1.5 (a circuit model). It is peripheral, and none of its parameters is transferred to brain.
2. **Reproduced?** Partly, and the verdicts are kept as frozen. The numerical gates pass. From the printed rate constants the network reproduces the printed control amounts and rates within the rounding of those constants (26 of 26 rounding-aware targets) but only 13 of 26 under the strict frozen tolerance. The frozen decision is **Not reproduced** (25 of 71 targets) and the rounding-aware decision is also **Not reproduced** (49 of 71, 69 percent against an 80 percent bar), because the Lewy body group fails (7 of 26 rounding-aware): one printed constant (Lewy body kMAO_DA, 1.10 in Table 7) contradicts the paper's own Tables 5 and 6 and its text. Read as 0.08 or 0.081 (post hoc, a reading of the source and not a reproduction), the Lewy body group meets 26 of 26. The paper's Figure 3 conclusion, recomputed, holds.
3. **Mechanisms incorporated** (as published): TH, L-DOPA and AADC (LAAAD), DBH, VMAT for dopamine and NE, vesicular leakage and storage, exocytotic NE release, neuronal reuptake (uptake-1), loss of extracellular NE (spillover and extraneuronal uptake lumped), MAO, and loss of the metabolites DOPAC and DHPG. All steps are first order except the constant uptake of tyrosine, so there is no saturation. Not in the 17 reactions: alpha-2 feedback, COMT, spatial diffusion, tonic and phasic firing.
4. **Still missing:** the step from empirical medians to the 17 estimated rates (arterial concentrations, extraction fraction, the least-squares formulas, which are images), Figures 3 to 5 as published numbers, the 2022 extension (stage B), and any central parameter set (NET kinetics, regional DBH kinetics, cortical NE turnover, alpha-2 constants, a calibrated basal level).
5. **Human datasets realistically accessible:** open now: OpenNeuro ds002424 (CC0) and, per search summaries, ADHD-200 and the PGC summary statistics (terms to be read); published PET summary statistics from three papers; by request: regional PET summaries; controlled access with institutional eligibility: the NIH postmortem transcriptome, the Healthy Brain Network phenotypes and ABCD. None measures transporter capacity or synthesis directly ([data access](HUMAN_ADHD_DATA_ACCESS.md)).
6. **Novel research opportunities:** gaps and questions, not discoveries. No central NE terminal biochemical model with tabulated parameters was found; the human NET PET results conflict; the published model has several printed inconsistencies that a careful central model should not inherit. Novelty has not been established by a targeted review and none is claimed (section 9).
7. **Phase 0.9 should** (after owner approval) extract central NE parameters from the primary papers into a parameter-by-parameter provenance table before any central structure is written, and decide whether stage B is wanted (section 10).

## 2. Kinds of results

| Class | Items here |
|---|---|
| Established biological knowledge (from the literature, partly read) | regional roles of NET and DAT in dopamine clearance in mouse cortex and striatum (CE01, CE02, CE17); alpha-2 control of cortical NA release (CE07); locus coeruleus tonic and phasic rates (CE10); human PET findings (CE18, CE19) |
| Computational verification | gates G1 to G4 and G6 to G8 on the reconstructed network; record and protocol tests |
| Published-result reproduction | stage A of Goldstein 2019: control group reproduced within rounding, frozen decision Not reproduced, Lewy body group not reproduced from the printed constants; one source inconsistency identified |
| Independent biological validation | none |
| Exploratory findings | the kMAO_DA reading and the sensitivities (post hoc) |
| Candidate novel predictions | none |
| Unvalidated hypotheses | DDRI (NG-H5) is neither assumed nor tested here |
| Registry | NG-031 (audit, Inconclusive) and NG-032 (reconstruction outcome and printed inconsistencies of the source) |

## 3. Reference selection

Twelve candidates ([table](../evidence/phase08/model_candidates.tsv)); four read in part through a web-fetch tool, eight known from search summaries; Goldstein 2019 later read in full. Mechanism points of eleven (Y 1, P 0.5): Goldstein 2019 and 2022, 9; Baral 2022, 3.5; Carli 2025, 1.5; others at most 2.5. The rubric was declared after the facts were collected and its scores were committed with it; the decision is unchanged when the central-applicability weight is doubled or tripled (checked by a test). The 2022 extension scores higher than the 2019 base (10 against 8) but adds DOPAL autotoxicity and has a CC BY-NC 4.0 licence; the family rule makes 2019 stage A and 2022 stage B. Details: [audit](NOREPINEPHRINE_REFERENCE_AUDIT.md).

## 4. Reconstruction of Goldstein 2019, stage A

**Specification.** After the retrieval, R1 to R6 of the sufficiency test are met for the equilibrium network ([audit](NOREPINEPHRINE_REFERENCE_AUDIT.md), section 6). The nine equations of Appendix 2 were implemented in amounts (nmol) and rates (nmol per minute): d x / d t = S r(x) with the 9 x 17 stoichiometry matrix S (rank 9, as Appendix 1 states), r_j = k_j x_s(j), r_1 = k_1. Flux basis and balance: every reactant counts as one catecholamine ring, so the total amount changes only through the boundary fluxes, d(sum x)/dt = TYR_Uptake - (TYR_Loss + DOPA_Loss + DOPAC_Loss + DHPG_Loss + NE_Loss), which is the balance checked by gate G1. No concentrations or volumes enter the model. Values: Tables 1 to 7 read from images and transcribed ([source note](../neurogenesis_ne/data/SOURCE.md)).

**Verification gates** (numerical claims only; both groups pass every gate):

| Gate | Frozen tolerance | Control / Lewy body |
|---|---|---|
| G1 ring balance, 1000 min, LSODA and Radau | 1e-10 | 3.6e-15 / 3e-15 |
| G2 equilibrium residual (nmol/min) | 1e-9 | 5.3e-15 / 5.6e-17 |
| G3 smallest amount (nmol), steady state and integrations | >= -1e-9 | 9.8e-32 / 1.4e-34 |
| G4 agreement of LSODA, Radau and the algebraic equilibrium (relative) | 1e-6 | 2.9e-15 / 6.7e-16 |
| G6 linear solve against the integration to 1e6 min (relative) | 1e-8 | 2.8e-15 / 6.7e-16 |
| G7 analytic against finite-difference sensitivities (largest relative discrepancy) | 0.01 | 7.8e-09 / 9.2e-09 |
| G8 largest real part of the eigenvalues (per min) | < 0 | -0.0012 / -0.00073 |

**Reproduction targets and verdicts** (publication reproduction, not validation):

| Target | As frozen | Rounding-aware (Erratum 1) |
|---|---|---|
| P1 amounts and rates from the printed constants (strict half-unit rule) | 16 of 52 (control 13 of 26, Lewy body 3 of 26) | 33 of 52 (control 26 of 26, Lewy body 7 of 26) |
| P2 ratios and percentages printed in the text, from the printed Table 7 | 9 of 19 | 16 of 19 (3 source-inconsistent) |
| G5 constants recomputed from the printed amounts and rates | 21 of 34 | 33 of 34 |
| decision of D3 on P1 and P2 (71 targets) | **Not reproduced** (25 of 71) | **Not reproduced** (49 of 71, 69 percent against the 80 percent bar) |
| P3 a single change of kVMAT_DA, kLAAAD, kU1 or kTH does not reproduce the Lewy body pattern (computed) | 4 of 4 hold | not applicable |
| P5 derived amounts (Table 2 x 545 g; DAc and NEc relations) | 11 of 14 | not applicable |
| P6 derived rates (Appendix 2 factors on Table 1) | 12 of 12 | not applicable |

The frozen tolerance (half a unit of the last printed digit of the target) cannot be met in general because Table 7 prints the constants to two significant digits; this was noticed from the printed numbers while transcribing, before any model was run, and is the reason for Erratum 1, which added the rounding-aware criteria next to the frozen ones. Both decisions are reported and neither replaces the other. Under both, the control group is the part that works: every control amount and rate (26 of 26) lies inside the interval implied by the rounding of the printed constants. The frozen P1 misses are rounding (for example kTH 0.00020 against an amount that needs 0.000205).

**The one inconsistent constant.** All 19 rounding-aware P1b failures are Lewy body targets and follow from a single printed value. Table 7 prints kMAO_DA = 1.10 for Lewy body disease against 0.30 in controls. Table 6 gives MAO_DA 0.004 nmol/min and Table 5 DAc 0.05 nmol, which imply 0.08 per minute; the Results text gives 27 percent of control (0.081). The table image was re-read at twice the resolution and does print 1.10. Post hoc test of the explanation (labelled exploratory; the printed constant is not replaced in any frozen result):

| Lewy body kMAO_DA | Lewy body rounding-aware P1b targets met | E12 kMAO_DA |
|---|---|---|
| printed 1.10 | 7 of 26 | not met |
| implied by tables 5 and 6 0.08 | 26 of 26 | met |
| text 27 percent of control 0.081 | 26 of 26 | met |

**Printed inconsistencies of the source** (listed in Erratum 1 before the run; not corrected):

| Item | Printed | Against |
|---|---|---|
| Lewy body kMAO_DA | Table 7: 1.10 | Tables 5 and 6: 0.08; Results: 27 percent of control |
| kVMAT_DA over kMAO_DA, controls | Results: "about 7 times" | Table 7: 12.5 |
| kVMAT_NE over kMAO_NE, controls | Results: "about 11 times" | Table 7: 12.0 |
| Lewy body DAc | Table 5: 0.05 nmol (Appendix 2: DOPACc 2 nmol) | Table 5 DOPACc 5.5 nmol gives 0.13 |
| NEc | Table 3: 2.1; Table 5: 0.3 nmol | DHPGc / 33.8 gives 1.8 and 0.41 |
| fall in the vesicular uptake constant, Lewy body | Discussion: 25.4 percent | Table 7 and Results: 74 percent of control (26 percent) |
| a combined fall | Discussion: 53.2 percent for 25.4 percent x 208 percent | the product is 52.8 percent (52.6 to 53.1 with rounding) |

**Dynamics** (post hoc): the slowest relaxation time of the linear network is 840 minutes in controls and 1370 minutes in Lewy body disease; the fastest are 0.05 and 0.26 minutes. Normalized sensitivities of every amount to every constant are in the post hoc CSV files. The published model is an equilibrium analysis; its time-dependent behaviour is not a published result and none is claimed.

**What was not reconstructed:** the empirical-estimate step and the optimizer that projects the estimates onto A r = 0 (the inputs and formulas are not fully in the retrieved text), the digitized curves of Figure 3 (the conclusion was recomputed instead), the postmortem comparisons of Figures 4 and 5 (P4), the 2022 extension.

## 5. Process record: what was retrieved and what was refused

The [retrieval log](../results/phase-0.8/retrieval_log.tsv) has 29 entries with hashes. In short: the scripted download of the Goldstein 2019 PMC page returned a reCAPTCHA page (not bypassed); the reading tool returned the first 39,942 of 81,537 characters verbatim and tables as images; the publisher host was outside the session network, and after the owner approved it a scripted nine-request download of the article, table and supplement pages was **denied by the session's permission classifier** and was not repeated in smaller steps, with another tool or with a script; the identical call, repeated once as the session instructions required, was denied again; **the owner then granted permission for that exact command and it ran once** (nine pages, HTTP 200); the supplement PDF and the table images turned out to sit on the publisher's content host, which the owner approved in a further environment update; the PDF and the seven images were then fetched one request each. PubMed served browser-verification pages for six records and was not worked around; the second environment update added eight dataset hosts to the proxy but the reading tool did not pick them up; the ADHD-200 host has a certificate that does not match its name (verification not disabled); two publisher pages redirected to hosts the session does not allow; the archive collection page is a sign-in shell. Reports of the reading tool are model output and are labelled by how much was verbatim. Forty-six statements of the Goldstein article text were verified by script against the publisher page (`tools/verify_phase08_sources.py`, [log](../results/phase-0.8/verify_goldstein_stdout.log)); the table values were read visually and checked by identities in the tests.

## 6. Parameter provenance

[NOREPINEPHRINE_PARAMETER_PROVENANCE.md](NOREPINEPHRINE_PARAMETER_PROVENANCE.md) classifies the 17 constants, the amounts and the inputs. Flagged transfers: a rat myocardial microdialysate value sets the extracellular NE amount of a human heart model; a rat brain vesicle result (dopamine as a better VMAT substrate than NE by 1.23) sets the transport constant used to estimate cytoplasmic dopamine; the 2022 extension uses putamen (brain) DOPAL and DOPAC in a cardiac model. Unknown for any central model: NET Km and Vmax in cortical tissue, regional DBH kinetics, cortical NE turnover, alpha-2 constants in cortex, calibrated basal NE.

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


Contradictions kept: ADHD-200 947 datasets (roadmap) against 973 participants (search sources); NET PET null in 2014, lower in right attention networks in 2019, higher in the pons in 2025 with different tracers and reference regions. Nothing in these datasets is an enzyme activity or a transporter capacity.

## 9. Opportunities and contradictions

(a) No central noradrenergic terminal model with tabulated parameters was found. (b) The contradiction among human NET PET results needs the tracer and reference-region differences to be modeled before any NET deficit is assumed. (c) NET clears dopamine in prefrontal cortex, which a coupled model would have to represent. (d) The only complete NE terminal biochemistry is a first-order equilibrium analysis of the human heart with printed inconsistencies; a central model needs saturable transport, region-specific inputs and its own provenance. These are gaps and questions, not predictions or discoveries, and none has had a targeted novelty review.

## 10. Recommendation for Phase 0.9 (not started; owner approval needed)

1. Decide whether stage B (the 2022 extension, CC BY-NC, supplement tables and code not retrieved) is wanted.
2. Read the primary central papers in full and fill a parameter-by-parameter provenance table for a central terminal: voltammetric NE release and uptake in prefrontal cortex and bed nucleus, NET and DAT knockouts, microdialysis with reuptake and alpha-2 drugs, and sensor kinetics, with the observation model of each method.
3. Write the central structure only after step 2, with explicit compartment volumes and amount-based fluxes, NET with dopamine as a co-substrate, and alpha-2 feedback; keep unresolved parameters unknown or bounded.
4. Keep coupled dopamine-NE and human-level work under the scope and governance review the roadmap requires.

## 11. Verification record

* Tests (verification only): `tests/test_phase08_records.py`, `test_phase08_protocol.py`, `test_phase08_ne_network.py` and `test_phase08_reconstruct_score.py`, 55 tests, check the records, the frozen protocol text (hash), the rubric against the table, the decision rule, the engine on synthetic constants (balance, equilibrium, solver agreement, sensitivities, eigenvalues), the transcription of the printed tables by their identities (with the one known source inconsistency as the only allowed exception), the scorer on synthetic arrays, the verifier of the article statements on synthetic pages, and the absence of participant-level data and contact details. Whole suite 407 of 407 (`results/phase-0.8/suite_final.log`; before the run: `suite_pre_run_reconstruction.log`, 406 of 406). They support numerical and record-consistency claims only.
* Manifest: `manifests/phase08-sha256.txt`.
* Commands: `python -m unittest tests.test_phase08_records tests.test_phase08_protocol tests.test_phase08_ne_network tests.test_phase08_reconstruct_score -v`; `python -m experiments.phase08.reconstruct --out OUT` (3 s; refuses a non-empty directory); `python -m experiments.phase08.posthoc --run results/phase-0.8/reconstruction --out OUT`; `python -m unittest discover -s tests`; `sha256sum -c manifests/phase08-sha256.txt`.

## 12. Limits and what was not done

* The reconstruction is of the published equilibrium analysis only; it says nothing about central neurons, saturable transport, autoreceptor feedback or any person. Reproduction is not validation.
* The table values were read from images; the transcription passed the identities listed in the tests, and the one inconsistency found (kMAO_DA) was checked at twice the resolution, but a visual transcription can still contain an error that no identity detects.
* The frozen tolerances were too strict for the printed precision (Erratum 1); both verdicts are shown. The rounding-aware decision is also Not reproduced because of one inconsistent printed constant; that explanation was tested post hoc, not in the frozen run.
* Seven printed inconsistencies of the source are listed (section 4), the kMAO_DA one among them; none was corrected.
* Four papers were read in part, eight candidates and most of the central and human rows come from search summaries or abstract-level facts; the search was a sample of the literature.
* No application, agreement, payment or contact was made. No participant-level data from a controlled source were used or stored. The third-party images and the supplement PDF are not stored in the repository; 119 transcribed numbers are, and their licence position is for the owner to confirm.
* Registry: NG-031 (audit) and NG-032 (reconstruction outcome). Nothing in NG-H5 to NG-H7 or NG-027 to NG-030 changes.
