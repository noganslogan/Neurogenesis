# Phase 0.8 executive summary (plain English)

15 December 2026. This is the short version of the [technical report](PHASE_0_8.md). Phase 0.8 was the first step of the norepinephrine (noradrenaline) track: find out what models already exist, pick one to rebuild the way we rebuilt the dopamine model, collect evidence about how norepinephrine works in the brain, and map which human ADHD datasets we could really use. Nothing here assumes the DDRI idea is right, and nothing here says anything about any person or about treatment.

## The short answer

We did not rebuild a norepinephrine model in this phase, because the numbers it needs could not be retrieved, and we did not invent them. What we did produce is a map: which models exist, which one to rebuild first, exactly what is missing, what the brain-specific evidence looks like, and which human datasets are realistic. One step needs your decision (see the end).

## 1. Which norepinephrine model, and why

The best match we found is a 2019 model by Goldstein and colleagues. It follows the whole chain in a nerve terminal: making dopamine, converting it to norepinephrine, packing it into vesicles, releasing it, taking it back up, and breaking it down. That is closer to our dopamine model than anything else we found. It describes nerves in the **human heart**, not the brain. We searched for a brain model with the same kind of detail and did not find one. The brain models we found describe firing circuits or a single brain nucleus, not the chemistry inside a terminal. The search was a sample of the literature, not a complete review, so "none found" is not "none exists".

## 2. Was it reproduced?

No. The model's key numbers are in image tables and a supplement that we could not read in this session. The website refused our automated download of the article, and a second attempt to download the journal's table and supplement pages was refused by the session's safety check. We did not work around either refusal and we did not guess any value. Before the numbers were available we wrote down, and committed, the exact tests the rebuild will have to pass, so nobody can adjust the pass marks later.

## 3. What biology does it include, and not include?

Included: making the precursor, turning dopamine into norepinephrine, loading into vesicles, release, uptake back into the terminal, and breakdown by the usual enzymes. Not found in what we could read: the brake that norepinephrine puts on its own release (alpha-2 feedback), one of the two breakdown enzymes (COMT), spread of the transmitter through tissue, and the difference between slow background firing and bursts. The heart is also not the brain: in the front of the brain, the norepinephrine transporter also clears dopamine, so heart numbers cannot simply be reused.

## 4. What is still missing

The model's own tables. And, for a brain version: how fast the norepinephrine transporter works in cortex, how active the enzyme that makes norepinephrine is in each region, how quickly brain norepinephrine is replaced after it is depleted, how strong the self-braking is, and a trustworthy baseline level. We listed where each might come from (for example voltage-sensing probe studies in mouse cortex and rat brain, knockout mice, and microdialysis studies) and which of them we could not find at all.

## 5. Which human datasets are realistic

* **Open now:** one small brain-scan dataset (ds002424; no chemistry in it), and, according to search summaries, ADHD-200 and public genetic summary statistics (their terms still need to be read on the official pages).
* **Published numbers:** three PET studies of the norepinephrine transporter in adults with ADHD. They **disagree**: one found no difference, one found lower binding in some attention-network regions, one found higher binding in the pons. They used different tracers and reference regions. We keep all three.
* **By request to authors:** summary tables from those studies.
* **Controlled access, needs an eligible institution:** the NIH postmortem brain gene-expression study (the most valuable for us), the Healthy Brain Network phenotypes, and the ABCD study.

None of them measures how well a transporter works or how much transmitter is released. Gene expression is not enzyme activity and PET binding is not transport capacity. We drafted data requests but **submitted nothing**, signed nothing and contacted nobody.

## 6. Anything genuinely new?

A gap, not a discovery. We found no published brain-terminal norepinephrine model with tabulated parameters, and the human transporter PET results conflict. Whether either is novel needs a proper literature review that we have not done, so we do not claim novelty.

## 7. What Phase 0.9 should look at (not started)

First settle the Goldstein retrieval and rebuild it under the pre-written tests. In parallel, read the key brain papers in full and build a table of brain-specific numbers, with where each came from and how it was measured, before drawing any brain model. Anything that couples dopamine and norepinephrine or touches human data needs the extra review the roadmap already asks for.

## What this does not say

It does not say the heart model is right for the brain, that norepinephrine transport is deficient in ADHD, that DDRI is right or wrong, or anything about diagnosis or treatment. It did not need any individual's data and used none.

## What needs your decision

1. **Allow the download that was refused**, or send the Goldstein 2019 article tables and appendix: the article page, its seven table pages and the supplement page from the journal site. Without them the rebuild cannot start.
2. **Licences.** The 2022 follow-up paper is non-commercial-use licensed, so its tables and code should not be copied into our BSD-licensed files; the 2019 paper's licence terms were not visible.
3. **Phase 0.9.** Whether to start it, and whether the central-evidence work may begin before the heart model is rebuilt.
