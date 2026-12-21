# Phase 0.8 executive summary (plain English)

16 December 2026. This is the short version of the [technical report](PHASE_0_8.md). Phase 0.8 was the first step of the norepinephrine (noradrenaline) track: find out what models already exist, pick one to rebuild the way we rebuilt the dopamine model, collect evidence about how norepinephrine works in the brain, and map which human ADHD datasets we could really use. Nothing here assumes the DDRI idea is right, and nothing here says anything about any person or about treatment.

## The short answer

We rebuilt a published norepinephrine model, and it works for healthy hearts: from the paper's own printed rate constants our code gives back the paper's printed amounts and flows for the control group, within the rounding of those printed numbers. The official scoring we wrote down beforehand still says "not reproduced", for two honest reasons explained below, one of which is a wrong number in the paper's disease column. We did not find a published model of norepinephrine in the brain with this level of chemistry, so there is still nothing brain-specific to rebuild.

## 1. Which model, and why

A 2019 model by Goldstein and colleagues. It follows the whole chain in a nerve terminal: making dopamine, converting it to norepinephrine, packing it into vesicles, releasing it, taking it back up, and breaking it down. That is closer to our dopamine model than anything else we found. It describes nerves in the **human heart**, not the brain. The brain models we found describe firing circuits or one brain nucleus, not the chemistry inside a terminal. Our search was a sample of the literature, so "none found" is not "none exists".

## 2. Was it reproduced?

Partly. Getting the numbers took two permissions from you: you allowed one download of the journal's table and supplement pages, and you allowed the journal's image host. With them we found the model's equations and read its tables. Before computing anything we wrote down, and committed, the pass marks. The code passes every numerical check (balance of material, solver agreement, stability).

* **Healthy-heart numbers:** all 26 amounts and flows match the paper within the rounding of its printed constants. Under our original strict pass mark only 13 of 26 match, because the paper prints its constants to just two significant digits, so a strict match is impossible. We noticed that before running, added a fairer second pass mark next to the strict one, and report both.
* **Disease-group numbers:** they do not match (7 of 26) because one printed constant in the paper's table (1.10) contradicts the paper's own other tables and its text, which both imply about 0.08. If that number is read as 0.08, all 26 disease-group checks pass. That reading is our inference about the paper, not a reproduction.
* **Verdicts, as written beforehand:** "Not reproduced" under the strict marks (25 of 71 checks) and also under the fairer marks (49 of 71, just under the 80 percent bar). We kept both.
* **The paper's main message:** that no single broken step explains the heart's disease pattern. We recomputed it and it holds.
* **More wrong or inconsistent printed numbers:** six others, such as two ratios in the text that do not match the paper's own table. We kept them and corrected none.

## 3. What biology does it include, and not include?

Included: making the precursor, turning dopamine into norepinephrine, loading into vesicles, release, uptake back into the terminal, and breakdown by the usual enzymes. All steps are simple proportional ones, so nothing saturates. Not in the model: the brake that norepinephrine puts on its own release (alpha-2 feedback), one of the two breakdown enzymes (COMT), spread of the transmitter through tissue, and slow versus bursting firing. The heart is also not the brain: in the front of the brain the norepinephrine transporter also clears dopamine, so heart numbers cannot simply be reused.

## 4. What is still missing

The step that turns the paper's raw measurements into its rates (some inputs are not in what we retrieved), the paper's figures as published numbers, the follow-up 2022 model, and everything brain-specific: how fast the norepinephrine transporter works in cortex, how active the enzyme that makes norepinephrine is in each region, how quickly brain norepinephrine is replaced after depletion, how strong the self-braking is, and a trustworthy baseline level. We listed where each might come from and which we could not find at all.

## 5. Which human datasets are realistic

* **Open now:** one small brain-scan dataset (ds002424; no chemistry in it), and, according to search summaries, ADHD-200 and public genetic summary statistics (their terms still need to be read on the official pages).
* **Published numbers:** three PET studies of the norepinephrine transporter in adults with ADHD. They **disagree**: one found no difference, one found lower binding in some attention-network regions, one found higher binding in the pons. They used different tracers and reference regions. We keep all three.
* **By request to authors:** summary tables from those studies.
* **Controlled access, needs an eligible institution:** the NIH postmortem brain gene-expression study (the most valuable for us), the Healthy Brain Network phenotypes, and the ABCD study.

None of them measures how well a transporter works or how much transmitter is released. Gene expression is not enzyme activity and PET binding is not transport capacity. We drafted data requests but **submitted nothing**, signed nothing and contacted nobody.

## 6. Anything genuinely new?

Gaps and questions, not discoveries. We found no published brain-terminal norepinephrine model with tabulated parameters, the human transporter PET results conflict, and the published heart model has printed inconsistencies that a careful brain model should not inherit. Whether any of this is novel needs a proper literature review that we have not done, so we do not claim novelty.

## 7. What Phase 0.9 should look at (not started)

Read the key brain papers in full and build a table of brain-specific numbers, with where each came from and how it was measured, before drawing any brain model. Decide whether the 2022 follow-up model is wanted. Anything that couples dopamine and norepinephrine or touches human data needs the extra review the roadmap already asks for.

## What this does not say

It does not say the heart model is right for the brain, that norepinephrine transport is deficient in ADHD, that DDRI is right or wrong, or anything about diagnosis or treatment. It did not need any individual's data and used none.

## What needs your decision

1. **Licence of the transcribed numbers.** The paper's page says "Copyright 2019" and "Free access" but names no licence. The repository stores 119 transcribed numbers (facts, with their table locators; no table layout, text, image or PDF). Please confirm that is acceptable, or ask for them to be removed.
2. **Phase 0.9 and the 2022 follow-up model.** Whether to start Phase 0.9, and whether the follow-up model (non-commercial licence) is wanted at all.
3. **Network access.** The extra hosts you approved remain allowed in your environment until you remove them.
