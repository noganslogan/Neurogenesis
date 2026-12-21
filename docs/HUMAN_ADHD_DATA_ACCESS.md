# Human ADHD data access

Phase 0.8 parallel track, 15 December 2026. An inventory of the human datasets named in the [catecholamine roadmap](CATECHOLAMINE_RESEARCH_ROADMAP.md): what they measure, who they sample, how ADHD was defined, which regions and medication information exist, how access works, what may be redistributed, what confounds them, and whether any of them can independently constrain a model parameter or a prediction. The machine-readable record is [evidence/phase08/human_datasets.json](../evidence/phase08/human_datasets.json); sources and every failed or blocked retrieval are in [sources.tsv](../evidence/phase08/sources.tsv) and the [retrieval log](../results/phase-0.8/retrieval_log.tsv). This is evidence acquisition. It is not a human mechanistic analysis, it makes no clinical claim, and it does not use participant-level data from any controlled source.

## 1. What was and was not obtained

* **Official page read in full:** the ABCD data-sharing page (hash recorded) and the OpenNeuro ds002424 metadata files. Only aggregate counts of ds002424 were computed; participant rows were not stored.
* **Paper read in part:** the 2025 dual-tracer PET study (about 53 percent of the page verbatim; the rest summarized by the reading tool).
* **Search summaries only:** the NIH postmortem transcriptome, the two earlier NET PET studies, the PGC ADHD GWAS, ADHD-200 and the Healthy Brain Network. The operator pages could not be read: the archive page is a sign-in shell, PubMed served a browser-verification page, the publisher page redirected to a host the session does not allow, the ADHD-200 page has a certificate that does not match its host name, and the portal reset the connection. None was worked around.
* **Contradictions kept:** ADHD-200 is stated as 947 datasets (362 ADHD, 585 controls) in the roadmap and as 973 participants (776 training: 491 controls, 285 ADHD; 197 test) in search-result sources; NET PET results disagree in direction (null in 2014, lower in right attention networks in 2019, higher in the pons in 2025, with different tracers and reference regions).

## 2. Datasets and realistic access

| Id | Dataset | Record evidence level | Realistic access | Can it constrain a parameter or prediction? |
|---|---|---|---|---|
| HD01 | NIH postmortem cortico-striatal transcriptome of ADHD | search summary only | controlled donor-level data through the NIMH Data Archive account route (not verified); public summary tables probably in the paper supplement (not verified). Needs an eligible investigator and institutional sign-off | prediction only: direction and size of mRNA differences of prespecified pathway genes; no kinetic parameter |
| HD02 | Human NET PET in adult ADHD, Vanicek et al. 2014 | search summary only | article is public; regional summary data by request to the authors | prediction only: bounds the NET binding difference; null result |
| HD03 | Human NET PET in adult ADHD, Ulke et al. 2019 | search summary only | article public; summary data by request to the authors | prediction only: effect-size range for NET availability; contradicts HD02 |
| HD04 | Longitudinal dual-tracer DAT and NET PET with methylphenidate in adult ADHD, Oya et al. 2025 | paper read in part | article open (CC BY-NC); data on reasonable request | parameter for a later drug model: methylphenidate EC50 and occupancy at DAT and NET; no Vmax |
| HD05 | Psychiatric Genomics Consortium ADHD genome-wide association summary statistics (Demontis et al. 2023) | search summary only | public summary statistics (terms to be read; the download page was not readable) | prediction only: enrichment of catecholamine genes among risk loci; no kinetics |
| HD06 | ADHD-200 consortium | search summary only | open download according to search summaries (CC BY-NC; terms to be read) | none for terminal kinetics |
| HD07 | Child Mind Institute Healthy Brain Network | search summary only | partly open; complete phenotypes need a data use agreement and institutional sign-off | none for terminal kinetics |
| HD08 | Adolescent Brain Cognitive Development (ABCD) Study | official page read | controlled access: Data Use Certification, training, NIH security attestation (NIST or the announced non-NIST workflow) | none for terminal kinetics |
| HD09 | OpenNeuro ds002424: working memory and reward in children with and without ADHD | official page read | open (CC0) | none |

*Record evidence level* tells how much of the row was verified; rows marked "search summary only" must be checked against the operator page before they are relied on.

## 3. Priorities for the model

1. **HD01, the NIH postmortem transcriptome.** The only molecular dataset in human cortico-striatal tissue on the roadmap. It can test prespecified predictions about relative mRNA of the catecholamine pathway; it cannot give an enzyme activity or a transporter capacity. The candidate gene list below is fixed here, before any differential-expression table was looked at in this phase.
2. **HD04 and the other PET studies.** Regional binding and occupancy by a transporter blocker are the closest human observables to a transporter model, and they have to be modeled as binding and occupancy, not as uptake capacity. The three NET studies disagree, which is itself a result to carry forward.
3. **HD05, public GWAS summary statistics.** A prior on whether catecholamine genes are enriched among risk loci; no kinetic information.
4. **HD06 to HD09.** Imaging and behavioral cohorts: no direct neurochemical measurement and no terminal-level constraint in this track.

Fixed candidate list (before any table was examined): TH, DDC, DBH, SLC6A2, SLC6A3, SLC18A2, ADRA2A, DRD2, MAOA, COMT; iron and copper handling (TFRC, SLC11A2, FTH1, FTL, SLC31A1, ATP7A); vesicle release machinery (SNAP25, STX1A, VAMP2, SYT1); plus unbiased pathway analysis, expression-matched negative-control genes drawn without reference to function, and a second brain collection or the companion methylome as the held-out dataset. Gene-level mRNA differences must not be read as enzyme activity.

## 4. Access conditions in one place

* **Controlled, institutional:** ABCD (Data Use Certification, required Responsible Data and Biospecimen Use training, attestation of NIH security standards through the NBDC Data Hub; the NIMH Data Archive no longer accepts new or renewal ABCD requests since 2 June 2025; a non-NIST workflow is announced for Fall 2026 after a delay), the NIH transcriptome donor-level data (archive account and request; not verified), HBN complete phenotypes (data use agreement; not verified).
* **By request to authors:** participant-level or regional summary PET data.
* **Open:** ds002424 (CC0); ADHD-200 and the PGC summary statistics according to search summaries, with terms still to be read.
* **Eligibility of the owner is unknown.** The roadmap notes that an independent investigator, an institutional signatory or collaborators may be required. No application, agreement, payment or contact was made. Draft requests are in [HUMAN_ADHD_DATA_REQUEST_DRAFTS.md](HUMAN_ADHD_DATA_REQUEST_DRAFTS.md) and need the owner's decision and details.

## 5. Common confounds that apply to every row

Medication history and washout; age and sex; site and scanner; smoking; diagnostic heterogeneity and comorbidity; small samples; ancestry and ascertainment for genetic data; postmortem interval and RNA quality for tissue. PET binding is not transporter capacity, gene expression is not enzyme activity, imaging activity is not neurotransmitter concentration, and risk loci are not kinetic values.

## 6. Not yet investigated

Postmortem proteomics and the methylome beyond the 2024 companion study; regional DAT PET and SPECT meta-analyses in medication-naive samples; quantitative MRI iron measures; further OpenNeuro ADHD accessions; accessible direct catecholamine measurements in humans. A search for novelty has not been made, and no novelty is claimed.

## 7. Redistribution

Third-party pages, tables and data are not copied into this repository. Records hold metadata, aggregate counts and short facts with their sources. A guard test (`tests/test_phase08_records.py`) fails if a participant table or an e-mail address appears under `evidence/phase08` or `results/phase-0.8`. Public availability does not imply unrestricted redistribution.
