# Catecholamine research expansion and human ADHD evidence roadmap

Owner-approved planning direction, 2026-12-15. Proposed work, not completed experiments. Preserve the dopamine reference, archived outputs, publication branches and release v0.3.0. Phase 0.7 on the Claude research branch is the scientific baseline for this expansion. This is authorization to investigate a separately namespaced norepinephrine reference, not to change the verified dopamine equations or make clinical claims. Existing Phase 0 dopamine-only scope and prior hypothesis verdicts remain intact; later coupled/human research requires explicit scope and governance review before execution.

## Rationale

NG-H5 (DDRI) remains an unvalidated mechanistic hypothesis. Phase 0.7 found a structural gap between tonic and evoked dopamine release and only modest additional sustained-release deficits at measured DAT lesion sizes. Investigate independent mechanisms, not just iron or DAT. Norepinephrine (NE; noradrenaline) shares upstream catecholamine synthesis and may interact with dopamine through NET-mediated clearance in prefrontal cortex. Establish normal function before testing disease hypotheses.

## Proposed milestones and acceptance gates

| Phase | Work | Exit evidence |
|---|---|---|
| 0.8 / NE-R0 | Norepinephrine reference reconstruction and source audit | Search for existing central biochemical models; reconstruct Goldstein et al. 2019 myocardial reference separately if it is the best fully specified source. Equation/parameter/source inventory, independent implementation, tests, reproduced published outputs within preregistered tolerances or explicit discrepancies. No peripheral-to-central parameter transfer without evidence. |
| 0.9 / NE-R1 | CNS norepinephrine terminal model | Region/species-specific provenance for synthesis, vesicular storage, release, NET, metabolism and alpha-2 feedback; independent calibrated central data, held-out predictions, sensitivity/identifiability. Unresolved parameters remain unknown or bounded. |
| 1.0 / CA-R0 | Coupled dopamine–NE model | Separate DA and NE terminals with shared extracellular compartments, NET-mediated DA uptake, appropriate substrate competition, regional DAT/NET differences, conservation and limiting-case checks; preserve original reference. |
| 1.1 / CA-R1 | Pharmacological benchmark | Independently measured neurochemical responses to atomoxetine, methylphenidate, amphetamine and guanfacine where available; mechanism-specific drug models and held-out response curves. No medication recommendations. |
| 1.2 / CA-R2 | Human ADHD mechanistic hypothesis discrimination | Approved research scope and data access, observation models, prespecified competing hypotheses, covariate and uncertainty analysis, independent replication; no diagnostic or causal claim without evidence. |

Numbers are planning labels, distinct from existing publication/phase branches. Human evidence acquisition can run in parallel. Each experimental phase must have frozen protocols, reproducible manifests and decision gates before scoring; owner review before advancing beyond 0.8.

## Biochemical architecture

Tyrosine --TH (iron, BH4, oxygen)--> L-DOPA --AADC (PLP/vitamin B6)--> cytosolic dopamine --VMAT2--> vesicular dopamine --DBH (copper, ascorbate, oxygen)--> vesicular NE. Include regulated vesicular exocytosis, leak, NET uptake, cytosolic and extracellular metabolism (MAO/COMT pathways as applicable), and alpha-2 autoreceptor control. Distinguish terminal dynamics from locus coeruleus firing, alpha-1/alpha-2/beta postsynaptic signaling and network behavior; add these only with independent evidence. Treat tonic vs evoked release separately when evidence justifies it. Use explicit compartment volumes and amount-based flux conservation; no copying striatal parameters into cortical NE neurons.

Reference candidates and future benchmarks:
- Goldstein, Pekker, Eisenhofer & Sharabi (2019), cardiac NE kinetic model, 17 reactions: https://doi.org/10.1172/jci.insight.130441 ; full text https://pmc.ncbi.nlm.nih.gov/articles/PMC6777815/ . Peripheral sympathetic model, not a CNS reference; inspect supplements, equations, assumptions and license.
- Morón et al. (2002), NET-mediated DA uptake in low-DAT brain regions: https://pubmed.ncbi.nlm.nih.gov/11784783/ .
- Bymaster et al. (2002), atomoxetine effects on extracellular NE and DA in rat PFC: https://pubmed.ncbi.nlm.nih.gov/12431845/ .
- Search central microdialysis, voltammetry, GRABNE/other NE sensor time series, NET knockout and alpha-2 perturbation experiments, locus coeruleus firing models and primary kinetic data. Specific central model and raw-data availability not yet established; sensor signals need explicit observation models.

## Parallel human ADHD evidence acquisition

Prioritize molecular and neurochemical data for terminal models; imaging/behavioral data are later circuit-level constraints.

| Source | Data / access route | Use and limitations |
|---|---|---|
| NIH postmortem cortico-striatal transcriptome | 60 ADHD/control donors, caudate and anterior cingulate; https://doi.org/10.1038/s41380-022-01844-9 ; https://nda.nih.gov/edit_collection.html?id=3151 | First priority. Obtain public tables and confirm controlled-access requirements for donor-level data. Gene expression is not enzyme activity or transporter capacity. Broad pathway analysis, not just catecholamines. |
| Human NET PET, Vanicek et al. 2014 | https://pubmed.ncbi.nlm.nih.gov/25338091/ | Null group difference; extract tracer, region, uncertainty and medication history. |
| Human NET PET, Ulke et al. 2019 | https://pubmed.ncbi.nlm.nih.gov/31732713/ | Reduced binding in right attention networks; compare methods and regions, not a universal NET deficit. |
| Longitudinal dual-tracer DAT/NET PET, 2025 | https://pubmed.ncbi.nlm.nih.gov/41128391/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12757760/ | Regional baseline and methylphenidate occupancy measures; request anonymized regional/participant summaries where allowed. PET binding is not Vmax or transmitter release; model binding and occupancy separately. |
| Psychiatric Genomics Consortium ADHD | https://www.med.unc.edu/pgc/download-results/ ; Demontis et al. 2023 https://doi.org/10.1038/s41588-022-01285-8 (27 significant loci, 76 candidate genes) | Public GWAS summary statistics; pathway enrichment with LD, gene mapping, multiple testing and ancestry controls; risk loci do not establish causation or kinetic values. |
| ADHD-200 | https://preprocessed-connectomes-project.org/adhd200/ ; https://preprocessed-connectomes-project.org/adhd200/download.html | 947 shared MRI/resting fMRI datasets (362 ADHD, 585 controls), phenotypes, preprocessed public download; site/motion/age confounding; no direct catecholamine measurement. |
| Child Mind Institute Healthy Brain Network | https://data.healthybrainnetwork.org/ ; https://fcon_1000.projects.nitrc.org/indi/cmi_healthy_brain_network/FAQ.html | Pediatric MRI, EEG and psychiatric phenotypes; imaging subset open, complete phenotypes require DUA and institutional sign-off. Confirm eligibility, collaborator needs and terms. |
| ABCD | https://abcdstudy.org/scientists/data-sharing/ ; https://www.nbdc-datahub.org/access-data | Approximately 12,000 longitudinal participants, imaging, genetics, cognition and developmental variables; controlled access and approved secure environment. |
| OpenNeuro | https://openneuro.org/ ; candidate accession ds002424 https://openneuro.org/datasets/ds002424 (identity, ADHD phenotype and license not verified) | Search task fMRI/EEG, attention and inhibition; verify accession, sample and actual release license before use. |

Additional searches: human postmortem proteomics, methylome and iron-sensitive quantitative MRI; regional DAT PET/SPECT with medication-naive samples; accessible direct catecholamine measurements where available. Obtain data dictionaries, raw vs derived distinction, ethics/access terms, sample counts, case definitions, treatment history, age, sex, region, site, comorbidity and uncertainty. Record contradictions and overlapping samples. Never equate blood iron with brain iron, mRNA with protein abundance, PET binding with functional uptake, or MRI activity with neurotransmitter concentration.

### Acquisition workflow
1. Build a machine-readable source/access inventory with DOI/accession, evidence grade, version, license, access status, available variables, intended observable, confounders and missing information.
2. Retrieve only permitted public aggregate tables and metadata; log provenance and checksums. Do not put individual-level controlled data, identifiable information or restricted raw data on GitHub or into AI tools. No access applications, DUA signing, payments or researcher outreach without owner approval.
3. Draft access requests for the NIH transcriptome collection, HBN/ABCD as appropriate and PET authors. Note independent investigator/institutional eligibility and collaborators needed. Publicly available does not imply unrestricted redistribution.
4. Prespecify candidate pathways (TH, DDC, DBH, SLC6A2, SLC6A3, SLC18A2, ADRA2A, DRD2, MAOA, COMT, iron/copper transport, vesicle trafficking and broader unbiased pathways), negative controls and held-out datasets; avoid confirmation bias.
5. Keep evidence acquisition separate from human mechanistic inference. No ADHD clinical claims, patient prediction, diagnosis or treatment. Do not declare novelty without targeted literature review.

## Immediate next task

Phase 0.8 / NE-R0: reference selection, source/parameter audit and faithful standalone norepinephrine reconstruction. Run only if source specification is sufficient; otherwise deliver a documented gap analysis and request a decision before inventing parameters. In parallel, inventory the above human datasets and draft the highest-priority data request; no submission. Preserve Phase 0.7 and the existing reference. Update CHECKPOINT and report results, including failures; no Phase 0.9 execution yet.
