# The benchmark paper reports a falling per-event fraction of release at preserved vesicle content, but its iron-deficient content is higher, its cells reportedly lack a dopamine transporter, and most of its repeated-stimulation values are only plotted

Phase 0.6 evidence record, written 10 December 2026 before any Phase 0.6 simulation. It documents what the benchmark paper (Wang, Gu and Ewing 2022) measured, what this repository could read of it, what the printed numbers say and do not say, and how well a PC12 preparation maps onto the dopamine-terminal model. The scoring protocol is frozen separately in [`experiments/phase06/PROTOCOL.md`](../experiments/phase06/PROTOCOL.md). The structural comparison of the model with these measurements is in [`PHASE_0_6_AUDIT.md`](PHASE_0_6_AUDIT.md). Nothing here is independent biological validation of anything; it is a source record.

## 1. What was read, and what was not

The article page on PMC (PMC9315038, CC BY-NC-ND 4.0) was downloaded on 10 December 2026 (SHA-256 `c1d2c1a5…eff70c`, 201934 bytes) and read in full: abstract, introduction, Results and Discussion, the legends of Figures 1 to 6, the conclusion, the data availability statement and the 75-entry reference list. The values transcribed in [`evidence/phase06/wang2022_measurements.tsv`](../evidence/phase06/wang2022_measurements.tsv) were checked against that page by an executable script ([`tools/verify_wang2022.py`](../tools/verify_wang2022.py), 36 of 36 checks pass, log [`verify_wang2022.log`](../results/phase-0.6/evidence/verify_wang2022.log)). The first run of that checker failed 10 phrase checks because of the checker's own defects (a Unicode hyphen in the source and a misspelled word in the expected phrases); that log is kept as [`verify_wang2022_attempt1_checker_defects.log`](../results/phase-0.6/evidence/verify_wang2022_attempt1_checker_defects.log). The 12 printed numeric values passed in both runs.

**Not read**, and therefore not used for any number in this repository:

| Item | Why it matters | State |
|---|---|---|
| Bar values of Figures 2 to 5 where the text prints no number: release per event at the 4th stimulation, content after 3 stimulations, event counts per stimulation | They carry the repeated-stimulation endpoints in magnitude. Only directions are printed. | Figure images sit on a host this session cannot reach; the figure data were not obtained any other way |
| Supporting Information PDF (Figures S1 to S4, Tables S1 to S9) | p values, per-stimulation release and event counts, calcium imaging, the vesicle-number estimate, any methods detail | The PMC link returns a "Preparing to download" proof-of-work page to automated clients. It was not bypassed. |
| The full text of every cited reference, above all Gu, Larsson and Ewing 2019 (PNAS 116:21409), the source of the repetitive-stimulation paradigm | Definitions of the paradigm and the control values over four stimulations | A batch download of cited PMC pages and a helper-agent read of one of them were denied by the session's permission classifier. Neither was retried or worked around. |
| Any experimental section | The main text has none | The methods are stated only as far as the Results text states them |

Consequences are carried through the protocol: endpoints whose magnitude needs an unread value are scored by direction only or marked not evaluable; every statement about PC12 transporters and receptors below rests on web-search summaries of primary papers that were not opened and is labelled so.

## 2. What the paper measured

| Item | Printed content |
|---|---|
| Preparation | PC12 cells, a line whose large dense-core vesicles hold mainly dopamine and a small fraction of norepinephrine (NE/DA 0.003 to 0.53), no detectable epinephrine |
| Iron deficiency | 100 µM deferoxamine mesylate (DFOM), 24 h |
| Iron repletion | 100 µM DFOM for 24 h, then 100 µM ferric ammonium citrate (FAC) for 24 h. Whether DFOM remains during recording is not stated in the text read. |
| Stimulation | 5 s of 100 mM K⁺ solution, "every 2 min", four stimulations. Onset-to-onset spacing and end-to-onset gap are not distinguished by the sentence (a 120 s period and a 115 s gap are both consistent). |
| Release readout (SCA) | carbon fiber disk electrode above a single cell, +700 mV versus Ag/AgCl; each spike is one exocytotic event; molecules per event by Faraday's law |
| Content readout (IVIEC) | flame-etched nanotip inserted into the cell, vesicles adsorb and rupture, molecules per vesicle. One electrode per cell, so the content before the 4th stimulation comes from other cells that received three stimulations. |
| Fraction of release | molecules released per event during a stimulation divided by molecules stored in individual vesicles before that stimulation. A per-vesicle quantity from two population means, not a fraction of a pool. |
| Group size and tests | n greater than 18 cells in every legend; Wilcoxon matched pairs within a group (SCA), Mann-Whitney between groups and for all IVIEC comparisons. p values are in tables of the unread Supporting Information. |
| Plus/minus | The text and legends read do not say SD or SEM. This record treats the definition as unknown. |
| Data | available from the corresponding author on request; no public deposit |

## 3. Printed values

| Quantity | Control | Iron deficient (DFOM) | Iron replete (DFOM+FAC) |
|---|---|---|---|
| SCA molecules per event, 1st stimulation | 96 900 ± 8 500 | 128 000 ± 9 300 | 102 000 ± 8 000 |
| IVIEC molecules per vesicle, no stimulation | 169 000 ± 11 500 | 211 000 ± 17 200 | 184 000 ± 12 600 |
| Fraction of release, 1st stimulation (percent) | 56 ± 2 | 61 ± 4 | 54 ± 5 |
| Fraction of release, 4th stimulation (percent) | 87 ± 3 | 44 ± 2 | 57 ± 4 |
| Relative vesicle number (rough estimate, percent of control) | 100 | 45 | 66 |

The fraction of release printed for the 1st stimulation agrees with the ratio of the two printed means within its own plus/minus in all three groups (57.3, 60.7 and 55.4 percent from the means against 56, 61 and 54 printed; derived rows D01 to D03). That supports reading the 4th-stimulation fraction as SCA(4th)/IVIEC(after 3), which fixes how the unprinted 4th-stimulation numbers relate to the printed fractions.

Printed directions (Figures 2 to 4, magnitudes unread): release per event rises significantly from the 1st to the 4th stimulation in control, falls significantly in iron-deficient cells, and rises slightly and not significantly in iron-replete cells. IVIEC content after three stimulations is significantly lower in control and "unaffected" in the other two groups. Iron-deficient content is significantly higher than control both before stimulation and after three stimulations. Events per cell at the 1st stimulation are fewer in iron-deficient cells, higher in iron-replete cells than in iron-deficient cells and still lower than control, and fall across the four stimulations in all three groups. Peak current falls in iron-deficient cells; the half-width of the spike rises in control and falls in iron-deficient cells and does not change in iron-replete cells. The calcium rise on the first stimulation is larger in iron-deficient and larger still in iron-replete cells.

## 4. Where the paper differs from the brief

1. **Iron-deficient content is higher, not unchanged.** "Content preserved" is true of the change across stimulation (before the 4th stimulation against before the 1st). In absolute terms the iron-deficient vesicle holds 1.25 times the control content (D04: 1.249 ± 0.133 if the plus/minus is a standard error). The iron-replete group sits at 1.09.
2. **Vesicle number may be lower, so the aggregate pool may be lower while the per-vesicle content is higher.** With the authors' rough vesicle-number estimate the product of relative number and relative content is 0.56 (iron deficient) and 0.72 (iron replete) of control (D20, D21). Whether "content" means the aggregate store or the per-vesicle content therefore decides the sign of the baseline comparison. The model's store is an aggregate quantity. This is carried as two named mappings in the protocol.
3. **The facilitation figure is a per-vesicle ratio of means from different cells.** Fraction of release is not G/V of a pool.
4. **The 4th-stimulation numbers are plots.** Derived bounds only (section 5).
5. **"Persistence" is 24 h of repletion in a cell line.** The authors' discussion cites rat work in which dopamine transporter and D2 changes reverse on repletion while TH and phosphorylated TH changes persisted after 35 days of iron-sufficient diet. That is evidence about which components persist in one in vivo model; it is cited by the authors and was not opened here.
6. **The authors' explanations are not recycling-based.** They propose a less stable fusion pore (protein kinase C, actin, cofilin), activity-induced depletion of releasable vesicles, increased TH raising synthesis and loading, and fewer vesicles. These are the competing mechanisms of this phase.

## 5. Derived quantities and what the data can resolve

Derived values (first-order error propagation, groups treated as independent, plus/minus read as a standard error unless marked) are in [`wang2022_derived.tsv`](../evidence/phase06/wang2022_derived.tsv), generated by [`experiments/phase06/reference_data.py`](../experiments/phase06/reference_data.py). The reading that the plus/minus is a standard deviation of 19 cells is carried alongside (smaller errors).

| Derived quantity | Value (SEM reading) | Reading |
|---|---|---|
| Content ratio to control, iron deficient / iron replete (D04, D05) | 1.249 ± 0.133 / 1.089 ± 0.105 | Higher than control in iron deficiency |
| Release per event, 1st stimulation, ratio to control (D06, D07) | 1.321 ± 0.151 / 1.053 ± 0.124 | Release at the first stimulation tracks content (the ratio of the fractions is 1.09 ± 0.08 and 0.96 ± 0.10, D08, D09) |
| Fraction of release, 4th / 1st stimulation (D10 to D12) | 1.554 ± 0.077 / 0.721 ± 0.058 / 1.056 ± 0.123 | Facilitation, depression, no change |
| 4th-stimulation fraction ratio to control (D13, D14) | 0.506 ± 0.029 / 0.655 ± 0.051 | Both treated groups remain far below control |
| Restoration fraction (I − R)/(I − C) (D15 to D18) | content 0.64 ± 0.60; release per event 0.84 ± 0.52; fraction at 1st 1.4 ± 1.8; fraction at 4th 0.30 ± 0.11 | Only the 4th-stimulation fraction is resolved as incompletely restored; the others cannot distinguish a common restoration fraction from different ones |
| Lower bound of control content after 3 stimulations (D22) | at least 0.659 of the unstimulated content | From SCA(4th) > SCA(1st) and F4 = 0.87. Together with the printed significant decrease: between 0.66 and 1. |

What follows for the benchmark: the data resolve the direction of the facilitation, the depression and the incomplete restoration of the 4th-stimulation fraction; they do not resolve the magnitude of the control content decline, any event count, or whether the restoration of different quantities is common or separate.

## 6. Applicability of a PC12 preparation to the terminal model

The full 13-row table is [`pc12_applicability.tsv`](../evidence/phase06/pc12_applicability.tsv). The rows that decide the use of the arms:

- **Reuptake (A01).** Search summaries report a native norepinephrine transporter and no dopamine transporter in wild-type PC12 cells, with DAT after NGF treatment in one 1996 study and in transfected cells, and no quantitative comparison of the transporters in one preparation. The dopamine-transporter arm has no established counterpart in this preparation. A verdict of "not applicable to PC12" is available for it and is distinct from "falsified".
- **Geometry (A02).** The model clears a closed extracellular compartment; the cell sits in a bath. The recycling that the model attributes to reuptake is expected to be smaller. A bath-like variant (removal multiplied) is carried as an applicability sensitivity.
- **Autoreceptor and synthesis (A05, A06).** A D2-like agonist is summarized as lowering TH activity and quantal size by about half in PC12 cells (Pothos 1998); the paper cites lower D2 level in iron-deficient PC12 cells and a search summary of that study reports D2 protein back at control level 24 h after iron. The direction of the TH change is itself contested: iron is a TH cofactor (lower activity expected) while the paper cites raised TH and phosphorylated TH. Both signs are carried.
- **Vesicles and pools (A04, A09, A12).** Large dense-core vesicles hold about 170 000 molecules in this paper, against about 33 000 in a summarized mouse striatal estimate. Recovery of the releasable pool is summarized at more than an hour. Only dimensionless ratios can be compared with the model.
- **Measurement model (A13).** The fraction of release mixes releasing-vesicle means with sampled-vesicle means from other cells. A composition change could move it without any vesicle changing its own fraction. This alternative is not implemented here and is listed as a needed measurement.

Result pages named by the search tool, none opened by the analyst: DAT/NET/VMAT: PMC2716352, PMC2859979, PMC6782463, PMC5572231, BMC Neurosci 10:65, UniProt citation 8125921, Springer BF00967715, the University of Kentucky record of the PKA and VMAT trafficking study, and a Czech union-catalogue record on DAT at PC12 neurite tips. D2 and TH: PMC6793067 (Pothos 1998) and PMC3627552. Vesicles: PMC2663028, an eScholarship document, a 2000 PC12 study on Utrecht's repository and PMC3596796. Iron: PMC3415866 (Unger 2008) and further rat studies on persistent dopamine-system change.

## 7. What was already examined, and calibration overlap

- **Examined before the freeze:** every printed value and statement in sections 2 and 3, and the derived quantities of section 5. The four search summaries of section 6.
- **Not examined:** every item in section 1's table.
- **Overlap with model construction:** none. The reference model (Best 2009) and the project's construction set (rat striatal slice and tissue data; see `docs/VALIDATION.md`) pre-date the benchmark and contain no PC12 data. The analyst, however, knew the directions of the four endpoints from the request before any run, so those endpoints are not blind predictions: agreement with them is benchmark agreement at most.
- **Pre-existing model results that bear on this paper:** Phase 0.5 Stage A3 (NG-H4 rejected, NG-017, NG-018) found that the model's fade under a dopamine-transporter deficit is a store-size and recycling effect and that its release is first order in the store.

## 8. Classification

Under the charter, comparisons of model output with these values can reach *benchmark agreement* or *mechanistic compatibility* at best. They are not independent biological validation: the data are summary statistics of one cell line from one laboratory, with unknown uncertainty definition, partly unread, and not available as raw data.

## 9. Reproduction

```
python -I tools/verify_wang2022.py PATH_TO_DOWNLOADED_PMC9315038_HTML
python -m experiments.phase06.reference_data --write      # rewrites wang2022_derived.tsv
python -m unittest tests.test_phase06_reference
```
