# Draft data requests (not submitted)

**DRAFTS ONLY. NOTHING HERE HAS BEEN SUBMITTED, SIGNED OR SENT.** Phase 0.8 drafted these at the owner's request ([roadmap](CATECHOLAMINE_RESEARCH_ROADMAP.md)). Submitting an application, signing a data use agreement, paying a fee or writing to a researcher needs the owner's approval, and several routes need an eligible investigator and an institutional signatory. Square brackets mark what only the owner can supply; nothing in them was guessed. No e-mail address or personal contact detail is recorded here. Each request asks for the least data that answers a prespecified question, and none asks for identifiable information.

Order of value for the model (see [HUMAN_ADHD_DATA_ACCESS.md](HUMAN_ADHD_DATA_ACCESS.md)): DR01, then DR04, then DR03 and DR02.

## DR01. NIH postmortem cortico-striatal transcriptome (NIMH Data Archive collection 3151)

*Status of what is known:* the collection page could not be read without an account, so the access rules below are what the draft would have to be checked against. The paper (Mol Psychiatry 2022; doi 10.1038/s41380-022-01844-9) reports 60 donors, caudate and anterior cingulate cortex.

* **Applicant, institution, signing official, funding, ethics status:** [owner to supply]. [Whether the archive route requires an institutional account, a data access request and a data use certification: to be confirmed on the archive pages.]
* **Scientific question:** whether, in human caudate and anterior cingulate cortex, the relative mRNA abundance of a prespecified list of catecholamine-pathway genes differs between donors with and without ADHD, and how that compares with expression-matched negative-control genes. The list is fixed in the data-access document before any table is examined.
* **Data requested, in order:** (1) the public differential-expression summary tables of the paper, if available; (2) only if (1) cannot answer the question and the owner's institution is eligible, donor-level normalized expression for the prespecified genes and the control genes, with the covariates that were used in the paper (age, sex, ancestry or principal components, RNA quality, postmortem interval, medication or toxicology indicators, batch).
* **Analysis plan (to be frozen before data arrive):** the covariate set of the original paper; multiple-testing control across the prespecified list; effect sizes with intervals; sensitivity to stimulant exposure; no use of the data to select hypotheses; a held-out collection named in advance.
* **Commitments:** no attempt to identify donors; no redistribution; storage and security as the archive requires; no upload to public repositories or to AI tools; results reported as mRNA differences and never as enzyme activity or transporter capacity.

## DR02. Healthy Brain Network

*Status:* the portal could not be read; terms are taken from the roadmap and must be confirmed.

* **Applicant, institution, signing official:** [owner to supply]. Whether independent investigators, collaborators or institutional sign-off are required: [to be confirmed on the portal].
* **Question and data:** developmental covariates of ADHD diagnosis and medication in a pediatric sample; the open imaging subset first, complete phenotypes only if a data use agreement is justified. No neurochemical measurement exists in the resource, so the draft is a low priority for the terminal-model track.
* **Commitments:** as DR01.

## DR03. ABCD through the NBDC Data Hub

*Status:* from the study page read in this phase: a Data Use Certification, the required Responsible Data and Biospecimen Use training and attestation of NIH security standards (NIST SP 800-171 or ISO/IEC 27001/27002) are required; the NIMH Data Archive stopped accepting new ABCD requests on 2 June 2025; a non-NIST workflow is announced for Fall 2026.

* **Applicant, institution, signing official, compliant computing environment:** [owner to supply]. This route is not available without an institution that can attest compliance, or until the announced workflow opens.
* **Question and data:** ADHD-related assessments, medication records and genetics as population-scale covariates for a later human-level analysis, which does not exist in this phase and needs its own scope and governance review. No neurochemical measurement exists in the resource.
* **Commitments:** as DR01; participant-level data are never placed on GitHub.

## DR04. Authors of the PET studies (regional summary data only)

*Targets:* the authors of the 2025 dual-tracer study (doi 10.1111/pcn.13911; data stated to be available on reasonable request), and of the 2014 and 2019 NET studies.

* **Requester and affiliation:** [owner to supply]. The owner must approve any contact.
* **Request (draft text):** "We are building a mechanistic terminal-level model of catecholamine transport and would like to compare model-predicted occupancy and binding with published PET results. May we ask for group-level summary data only: regional means and standard deviations of the outcome (tracer, region, reference region, quantification method) by group and by scan; the number of participants contributing to each cell; the medication history summary (naive, withdrawn, duration of washout); and, for the occupancy analysis, the paired occupancy and plasma-concentration pairs without participant identifiers. We do not ask for participant-level images or identifiable data, we will cite the work, and we will share our analysis with you before any public use."
* **Why:** the three NET studies disagree in direction and use different tracers and reference regions; group-level numbers with uncertainty and medication history are what a binding-and-occupancy model needs to be compared with them.
