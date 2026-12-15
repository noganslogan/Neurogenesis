# Two independent datasets fix a transporter lesion and its neurochemical consequences in DAT-expressing striatum, but the evoked-release values are in plots and the iron-deficient rat values are read at abstract level

15 December 2026. This record lists what was read, how, and what it supports for the Phase 0.7 benchmark of the DAT-capacity mapping ([protocol](../experiments/phase07/PROTOCOL.md), [audit](PHASE_0_7_AUDIT.md)). Every value is in [measurements.tsv](../evidence/phase07/measurements.tsv) with its source, locator, error term, evidence class and role; ratios, standard errors and bands are in [derived.tsv](../evidence/phase07/derived.tsv); the sources are in [sources.tsv](../evidence/phase07/sources.tsv). `python -I tools/verify_phase07_sources.py --jones PAGE` recomputes the derived numbers and checks 26 printed phrases of the Jones et al. article against a downloaded copy of its page (all 26 found, the page hash recorded; the output is in [verify_phase07_stdout.log](../results/phase-0.7/verify_phase07_stdout.log)). The searches that found the sources used generic scientific terms only. Nothing here is a model result.

## 1. What was read and how

| Source | Preparation | How read | Script-verified |
|---|---|---|---|
| S01 Jones et al. 1998 PNAS, PMC19957 | mouse DAT+/+, +/-, -/-: slice voltammetry, in vivo no-net-flux microdialysis, homogenates | raw page downloaded and parsed with the standard library | **yes** (26 phrases) |
| S02 Kramer et al. 2021 Cell Rep, PMC8240967 | mouse DAT-P2A-Flpo heterozygote: single-pulse slice voltammetry | web-fetch tool, verbatim Results and legends; a direct download hit a reCAPTCHA interstitial, which was not bypassed | no |
| S03 Erikson, Jones, Beard 2000 J Nutr | rat, post-weaning iron deficiency: DAT density, uptake, K+ release | abstract sentences quoted by a search tool; page not opened (the fetch tool could not resolve the PubMed or DOI hosts) | no |
| S04 Nelson et al. 1997 J Nutr | rat: microdialysis, cocaine challenge | abstract sentences quoted by a search tool | no |
| S05 Beard et al. (listed as 1994), Pharmacol Biochem Behav | rat: microdialysis dopamine, DOPAC, HVA | abstract sentences quoted by a search tool; year and volume not verified | no |
| S06 Unger et al. 2008 J Nutr, PMC3415866 | PC12 cells and rat: D2 receptor protein | web-fetch tool, verbatim text | no |
| S07 Unger et al. 2014 Exp Neurol, PMC4318655 | rat: no-net-flux microdialysis, tissue dopamine | web-fetch tool, first 39,943 of 83,307 characters verbatim | no |
| S08 Li et al. 2011 J Nutr, PMC3223871 | rat prefrontal cortex | web-fetch tool, verbatim | no |
| S09 Pino et al. 2017 Front Mol Neurosci, PMC5434142 | mouse, mild iron restriction | web-fetch tool, verbatim | no |
| S10 Beard, Erikson, Jones 2003 J Nutr | neonatal rat | abstract sentences quoted by a search tool | no |

The web-fetch tool returns the first part of a page verbatim and a model-written summary of the rest; the readers of S02 and S06 to S09 reported that the summaries wrongly said Methods and Results were absent and used only the verbatim part. Those rows are classed "tool-read verbatim text, not independently script-verified".

## 2. The lesion and what it did in DAT heterozygous mice (S01, S02)

| Quantity | Wild type | Heterozygote | Ratio | Error | Where |
|---|---|---|---|---|---|
| Clearance rate constant k = Vmax/Km, slices | 16 per s | 9 per s | **0.5625** (input) | none printed | S01 Results; "consistent with the roughly 50% reduction in DAT sites" cited from an earlier study |
| Decay time constant tau, slices | 0.409 | 0.648 | 0.631 as tau ratio inverse (input) | p < 0.0001, 22 transients per genotype | S02 Fig. 2G |
| Basal extracellular dopamine, no-net-flux, nM | 6.95 ± 0.51 | 12.2 ± 0.79 | **1.755 ± 0.172** | SEM, 4 animals | S01 Fig. 2 |
| Probe recovery | 54 ± 5 percent | 52 ± 4 percent | equal | SEM | S01 |
| Extracellular 3-MT, nM | 1.6 ± 0.1 | 3.0 ± 0.6 | 1.875 ± 0.393 | SEM, 4 to 6 | S01 Table 1 |
| Tissue DOPAC/dopamine | 0.06 | 0.08 | 1.33 (interval 1.15 to 1.55) | rounding only | S01 Fig. 3 legend |
| Tissue HVA/dopamine | 0.09 | 0.3 | 3.33 (interval 2.63 to 4.12) | rounding only | S01 Fig. 3 legend |
| Tissue DOPAC level | | "the same in all three types of mice" | 1 | text | S01 Discussion |
| Tissue dopamine (derived from the two lines above) | 1 | | **0.75** (0.60 to 0.92) | derived, not printed | derived.tsv D07 |
| Evoked release per pulse, slices | 1 | "lowered to a similar extent" as uptake | about 0.56 (0.39 to 0.73) | words only; Fig. 1 not read | S01 Discussion |
| Peak-evoked dopamine, single pulse | 1 | +32 percent (dorsal striatum), +30 percent (accumbens core) | 1.32 | no error, no p printed; 80 transients from 4 pairs of mice | S02 Fig. 2 |
| TH protein, Western | 1 | -59 percent | 0.41 | n = 3 | S01 Fig. 4 |
| Maximal TH activity | 1 | "unaltered (data not shown)" | 1 | text | S01 Results |

Two facts follow from the printed numbers without any model. The tonic extracellular flux, concentration times clearance, is 12.2 × 9 over 6.95 × 16 = **0.99** of wild type, while the evoked release per pulse is about **0.56**. And with equal DOPAC levels, the printed DOPAC/dopamine ratios put the heterozygote's tissue dopamine near three quarters of wild type; in the knockout the same arithmetic gives 3.8 percent against the printed "less than 5 percent".

## 3. The iron-deficient rat (S03 to S07, S10)

| Quantity | Result | Source and class |
|---|---|---|
| DAT density (Bmax) | caudate putamen -30 percent, nucleus accumbens -20 percent; affinity unchanged | S03, abstract text quoted by a search tool |
| Synaptosomal dopamine uptake | decreased significantly (magnitude not read) | S03 |
| Potassium-stimulated release | not affected | S03 |
| Extracellular dopamine, caudate putamen, conventional microdialysis | +30 percent, tissue dopamine no different; response to cocaine significantly attenuated | S04 |
| Extracellular dopamine, DOPAC, HVA, caudate putamen, 4 h of dialysis | +53, +57, +30 percent (P < 0.001) | S05 |
| Extracellular dopamine, no-net-flux, striatum | higher (p < 0.01), extraction fraction lower (p < 0.05); means in figures only | S07, tool-read |
| Tissue dopamine, striatum | decreased (p < 0.05); DOPAC and HVA not different; values in Figure 2 | S07 |
| D2 receptor protein, caudate | about -50 percent total, more than -70 percent in the membrane fraction (cytosolic -25); returned to control after 2 weeks of iron | S06, tool-read |
| Severity of the model (S07) | haemoglobin 63 against 144 g/L, hematocrit 22.4 against 43.0 percent, striatal iron 18.6 against 24.3 µg/g (5 weeks from day 21) | S07 Table 1, SEM, n = 12 to 13 |

The two studies that report extracellular dopamine with a number disagree on its size (+30 against +53 percent) and use conventional microdialysis, whose recovery was not reported for these groups; the no-net-flux study reports only the direction.

## 4. Lesion sizes used as inputs

| Arm family | DAT capacity scale | Basis |
|---|---|---|
| Jones heterozygote | **0.5625** | k ratio 9 over 16 (printed, same study) |
| Kramer heterozygote | **0.6312** | tau ratio 0.409 over 0.648 |
| Rat caudate putamen | **0.70** | Bmax -30 percent |
| Rat nucleus accumbens | **0.80** | Bmax -20 percent |
| Rat stress | 0.50 | uptake falling by more than density is possible (S03 does not give the magnitude); unmeasured |
| D2 remaining fraction (rat, input) | 0.5 and 0.3 | total and membrane D2 protein (S06); autoreceptor half-point multiplied by 2 and 3.33 |
| D2 remaining fraction (mouse, hypothesis) | 0.5 and 0.3 | not measured in the heterozygote; the knockout shows down-regulated presynaptic D2 (cited in S01) |
| TH scale (mouse, contradictory arm) | 0.41 | protein; activity reported unaltered |

## 5. How the data fall short of the model's needs

1. **The heterozygote tissue dopamine is not printed**; it is derived (0.75, with a wide interval) from two rounded ratios and a text statement.
2. **The evoked release figures are in plots.** J2 rests on the word "similar" and K1 (Kramer) has no error term.
3. **The iron-deficient rat values are abstract-level** or direction-only: no group means, error terms or n for extracellular dopamine, tissue dopamine or uptake were read.
4. **No benchmark measures repeated stimulation in a transporter-expressing, iron-deficient terminal.** Four generic searches found no voltammetry of evoked or repeated release in iron-deficient rodents; the search was not exhaustive.
5. **Presynaptic D2 share** was not investigated in the rat study.
6. **Terminal density** is unmeasured in the iron-deficient rat; whole-tissue values are per tissue, not per terminal (see the Phase 1.2 correction NG-013-C1 on the unmerged publication branch).

## 6. Contradictory evidence, kept

See the table in section 7 of the [audit](PHASE_0_7_AUDIT.md): TH protein against activity, rat tissue dopamine no change against lower, striatum higher against prefrontal cortex lower extracellular dopamine, one heterozygote with raised peaks against another with lowered release per pulse, mouse mild restriction without DAT change against rat deficiency with DAT loss.

## 7. Not read, and access notes

* Figures 1 to 4 of S01 (the heterozygote evoked trace, tissue dopamine bars, synthesis bars) and every figure of S06 to S09.
* The Methods and Discussion of S02 beyond the verbatim part, and its stimulation intensity.
* The full text of S03, S04, S05 and S10; the uptake magnitude of S03, group means of S04 and S05.
* The PubMed, DOI, Europe PMC and cdn hosts are outside the session's network allowlist; only the PMC article host is allowed. No attempt was made to widen it for this record. A second PMC download returned a reCAPTCHA interstitial and was not repeated.
* Whether the 2014 and 2008 papers' reference lists contain the unread rat values was not checked; no reference list was downloaded.
