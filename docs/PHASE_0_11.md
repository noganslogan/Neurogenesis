# Phase 0.11 | Tissue-content anchoring of the coupled catecholamine model: striatum yes, prefrontal cortex no

21 December 2026. Branch `claude/determined-galileo-34wrj9` (main merged with `research/phase-0.10-biological-validation`, 48bb783). Protocol frozen at 3f9697b, evidence at ed9318b, raw runs at 44cf6be, scores and post hoc at e6f1385. Everything below is a property of the Phase 0.9 engine under one anchoring rule and eight sourced tissue values; none of it is independent biological validation. No parameter was fitted and none was invented. Clinical applicability is outside project scope.

![Predicted against observed resting concentrations](../results/phase-0.11/figure_anchored_vs_observed.png)

## 1. Bottom line

You asked for a working NE and DA model with the same amount of variance as the initial DA model. You chose the yardstick "no worse than the DA reference on the same real measurements". By that yardstick **the coupled model is not there yet**, and this phase shows where the error lives.

* **Striatal DA.** The Phase 0.10 miss (0.109 nM against 6.95 nM, 64-fold) was mostly an unanchored amount scale: the coupled model's default host fraction D = 0.01 holds 1.44 µmol/L tissue DA, 18 to 53 times less than any of four sourced striatal values. Setting D from sourced tissue DA, with no extracellular value used, raises resting DA 16- and 20-fold (to 1.74 and 2.17 nM). What remains (observed over predicted 3.2 for the mouse source, 4.0 for the rat source against the same 6.95) is the size of the DA reference's own native miss (6.95 over 2.02 = 3.4). The one eligible mouse source meets the parity rule (|log2 error| 1.68 against a bound of 1.78). Two rat sources near 75 nmol/g cannot be reached at all: at the 0.75 volume bound the model holds 48.2 µmol/L.
* **Prefrontal cortex.** Anchoring does not help and mostly hurts. For the three sourced tissue DA values in the ordinary range (0.13 to 0.30 nmol/g) the predicted resting DA falls to 0.05 to 0.11 nM, **22 to 49 times below the observed 2.38 nM**, in all 72 designs of the Phase 0.10 grid and all 48 draws of the Phase 0.9 envelope. NET carries 82 to 83 percent of DA clearance in the model, and no single multiplier from 0.001 to 30 on NET capacity, DAT capacity or DA release reaches the observed value (post hoc). One source (8.28 nmol/g, 28 to 63 times the others, with a region label that is inconsistent inside its own paper) reproduces 2.38 nM. Resting NE comes out 2.4 to 5.5 times below the observed 1.59 nM.
* **So the miss in the prefrontal cortex is not an amount-scale artefact.** The first suspect is the clearance side, whose cortical capacity rests on one synaptosome ratio and one mouse slice slope; the first measurement problem is the 60-fold spread in tissue DA. The NE terminal's amount scale is roughly consistent between tissue content and extracellular concentration (N from tissue lies within 2.8-fold of the Phase 0.10 interval); the DA terminal's is not (D from the three ordinary values lies 71 to 220-fold below it).
* **The 43 placeholder NE inputs were not touched.** This audit isolates amount scale. Rebuilding the NE terminal under your "enzyme constants only" transfer policy is the next structural step and waits for these resting-scale questions.

## 2. What was done

1. **Pick-up.** The NE and coupled work lives on `claude/charming-brown-10yr5l` (Phases 0.5 A3 to 0.8), `research/central-catecholamines-r1` (0.9) and `research/phase-0.10-biological-validation` (0.10); `main` stopped at 0.5. The tip was merged into this branch (documentation conflicts only, resolved by union; `main` and the research branches are untouched). Baseline suite on the merge: **429 of 429** ([log](../results/phase-0.11/baseline_suite.log), Python 3.13.18, not the 3.12 pin).
2. **Diagnosis before design** ([script](../experiments/phase011/design_time.py), [stdout](../results/phase-0.11/design_time.log)). With the existing engine and no measurement: the striatal DA-only arm gives 0.1087 nM against Best's native 2.0237 nM because D/E = 0.0476 where Best's concentration convention is equal volumes, and DAT is 1.44-fold faster; the default coupled model implies tissue DA/NE of 0.927/1.543 µmol/L in PFC and 1.445 DA in striatum.
3. **Protocol frozen at 3f9697b** ([PROTOCOL.md](../experiments/phase011/PROTOCOL.md)): NG-H8, claims C1 to C6 with analyst priors, the evidence rules, the anchoring algebra, your parity rule, a decision table, gates and prospective falsifiers. Five errata were appended afterwards; the frozen text is unchanged (a test hashes it).
4. **Evidence under the frozen rules.** Three Europe PMC queries, 60 records each in returned order, 180 decisions with reasons ([screening.tsv](../evidence/phase011/screening.tsv)). Twelve values from eight accepted sources were extracted and each was checked by script against the cached full text ([log](../results/phase-0.11/verify_evidence.log), source hashes in [sources.tsv](../evidence/phase011/sources.tsv)).
5. **Anchored runs** (E0 defaults, E1 primary, E2 robustness; 6 min 19 s; [run.log](../results/phase-0.11/run.log)), committed raw, then scored once by the frozen scorer ([score.log](../results/phase-0.11/score.log), [scores](../results/phase-0.11/scores/)), then labelled post hoc analyses ([posthoc.log](../results/phase-0.11/posthoc.log)).

**The anchoring rule.** Tissue amount per litre is host fraction times concentration per host: c_DA = D (y16 + y17) + N (y3 + y4) + E y11 and c_NE = N (y5 + y6) + E y8 (µmol/L tissue). The two host fractions D and N are solved so the model equals two sourced contents; carrier capacities come from `capacities(cfg)` and do not depend on D or N (a test). No extracellular concentration, uptake value or release rate enters the solve, so the extracellular means are held-out. D and N are effective host fractions of the model's normalized stores, not anatomy: tissue content constrains only terminal number density times per-terminal volume times the normalized store.

## 3. Evidence

| Source (PMCID) | Species, arm | Region | DA | NE | Unit, n |
|---|---|---|---:|---:|---|
| PMC12984789 | Wistar male, comparator strain, 323 g | PFC | 0.28 ± 0.03 | 2.10 ± 0.08 | nmol/g, 12 |
| PMC9921060 | Sprague-Dawley male, healthy control, about 80 days | PFC | 20.18 ± 2.55 | 433.32 ± 12.78 | ng/g, derived 10 |
| PMC7653031 | Wistar male, 4 months, ad libitum | PFC | 1268.12 ± 134.00 | 476.17 ± 48.41 | ng/g, n not printed |
| PMC6861655 | Fischer 344 male, 12 weeks, comparator strain | PFC | 0.30 ± 0.05 | 1.05 ± 0.06 | nmol/g, 6 |
| PMC13361798 | C57/Black male, 4-6 months, aCSF vehicle | striatum | 34.1594 ± 5.8863 | | pmol/mg, 8 |
| PMC12984789 | same Wistar males as PFC | striatum | 75.94 ± 1.73 | | nmol/g, 12 |
| PMC13130313 | Wistar male, 3 months, saline vehicle | striatum | 75.17 ± 7.47 | | pmol/mg, n not printed |
| PMC10294933 | Wistar male, 2.5-3 months, intact control | striatum | 26.5 ± 2.5 | | nmol/g, n not printed |

In model units (µmol/L tissue) the PFC DA values are 0.28, 0.132, 8.28 and 0.30, a **63-fold spread** (0.132 to 8.28); PFC NE is 1.05 to 2.82 (2.7-fold). Of 180 records, 172 were rejected for stated reasons (most often control means printed only in a figure or as statistics). Two records were excluded as **unit unresolved**: a PFC table printing "pg/g" (about 1000-fold implausible, probably pg/mg) and a striatal table printing no unit while the Methods say ng/g; I did not guess either. Limits: open-access full text only, ordered by Europe PMC relevance (dominated by 2018 to 2026 papers); the sources differ in strain, dissection and age; tissue content and the extracellular means come from different animals and laboratories; Europe PMC's full-text endpoint failed about half of the requests, so full text was taken from NCBI's own PMC Open Access Subset on AWS Open Data (Erratum 4).

## 4. Results (frozen scorer, run once)

**Parity** (log2 of predicted over observed, anchored; bound = the DA reference's own |log2| error, 1.246 for NE as the largest among the prefrontal DA series):

| Series | Bound | Anchored predictions, nM (|log2|) | Met | Verdict |
|---|---:|---|---|---|
| PAN95-DA (obs 2.38) | 0.234 | 0.049 (5.62), 0.103 (4.53), 0.109 (4.44), 2.462 (0.05) | 1 of 4 | conditional |
| ENG06-DA (obs 4.80) | 1.246 | same predictions (6.63, 5.55, 5.46, 0.96) | 1 of 4 | conditional |
| PAN95-NE (obs 1.59) | 1.246 | 0.291 (2.45), 0.562 (1.50), 0.667 (1.25), 0.676 (1.23) | 1 of 4 | conditional |
| J98-DA (obs 6.95) | 1.780 | 2.168 (1.68) | 1 of 1 | indeterminate (fewer than 3) |
| SAM96-DA (obs 6.50) | 1.683 | 1.740 (1.90) | not scored | descriptive only |

No anchored prediction lies inside the printed ± band except the 8.28 nmol/g source for PAN95-DA. The unanchored coupled model (0.331 nM DA, 0.412 nM NE in PFC; 0.109 nM in striatum) is the Phase 0.9 default, unchanged.

**Claims against their priors** ([claims.csv](../results/phase-0.11/scores/claims.csv)):

| Claim | Prior | Outcome | Detail |
|---|---:|---|---|
| C1 striatal default DA content at least 10x below every sourced value | 0.90 | met | 18, 24, 52, 53 times below |
| C2 anchored striatal DA at least 10-fold up and J98 parity met | 0.50 | met | 16.0x and 20.0x; one mouse source meets |
| C3-DA PFC default DA within 3x of every sourced value | 0.50 | **not met** | 3.31, 3.09, 0.11, 7.04 times |
| C3-NE PFC default NE within 3x of every sourced value | 0.60 | met | 0.55 to 1.47 times |
| C4 PFC anchored eDA and eNE within 2x of unanchored | 0.60 | **not met** | |log2| for DA 1.60 to 2.90 |
| C5 PFC parity on PAN95-DA, ENG06-DA, PAN95-NE | 0.15, 0.25, 0.30 | conditional, 1 of 4 each | the met source differs by series |
| C6 D from tissue DA within 2x of the Phase 0.10 range 0.234 to 0.313 | 0.10 | **not met** | D 0.0014 to 0.0033 for three sources, 0.340 for the outlier |

**Decision table.** PFC: A (amount scale) not supported, B (flux structure) not supported by the frozen criteria. B fails its first criterion because the default DA content is not within a factor of 3 of any sourced DA value (two are 3.1 and 3.3, just outside, and the other two far outside); its second criterion holds in 3 of 4. Striatum: indeterminate, two eligible sources (fewer than 3). **NG-H8 as registered is therefore inconclusive.** What the frozen table cannot say is stated below as reading, not as a verdict.

**Robustness (E2, descriptive).** Over the 72 Phase 0.10 designs (ECS, DAT share, captured fraction f, NET affinity) the three ordinary-DA sources lose PAN95-DA parity in **72 of 72** designs and in **48 of 48** envelope draws; the outlier source meets it in 54 of 72 and 17 of 48. NE parity is conditional everywhere (18 to 63 of 72; 4 to 26 of 48).

**Numerical checks** (verification only). Equilibrium residual at most 1.3e-12 per hour at every feasible solution, Radau agreement within 1e-14 relative, live balance within 4.4e-16 µmol/L tissue, content residual below 1e-6; all gates G1, G2, G4 and G5 pass for the 6 feasible sources; the two infeasible ones are retained with their reason.

## 5. Reading the results

* **Striatum (supports A, with n = 3).** Anchoring removes a factor of about 16 to 20 of the 64-fold miss; the remainder is of the DA reference's own size. Flux ledgers at the observed 6.95 nM give sink over source 3.1 (mouse) and 3.9 (rat), against 3.4 for the DA reference (6.95 over 2.02). With tissue anchoring the central striatal arm behaves like Best's model re-expressed in tissue units. Two limits: the single mouse source and two feasible rat sources make this thin, and typical rat striatal DA (about 75 nmol/g, two sources) is unreachable, because at the 0.75 volume bound the model holds 48.2 µmol/L. Best's normalized store is too small, by a factor of about 1.6, to hold typical rat striatal content inside a physical volume, which is the same conclusion as Phase 0.10's inverse volumes reached from the other side.
* **Prefrontal DA (a flux-structure problem, conditional on the tissue values).** The default D = 0.01 already held more tissue DA than three of the four sourced values, so anchoring lowers D (to 0.0014 to 0.0033) and with it the predicted resting DA. At the observed 2.38 nM the model's clearance exceeds its release by a factor of 21 to 47, 82 to 83 percent of it through NET. Post hoc, no single multiplier between 0.001 and 30 on NET capacity, DAT capacity or DA tonic release closes this (release depletes its own store), so more than one structural element would have to change. The Phase 0.10 reading that only enormous host fractions (D 0.23 to 0.31) match the extracellular data is the same fact seen from the other side: those D would hold roughly 20 to 30 µmol/L DA (linear scaling of the default content), 71 to 220 times the three ordinary sourced contents.
* **Prefrontal NE.** The amount scale of the NE terminal is consistent: N from tissue NE (0.0085 to 0.033) lies within 2.8-fold of the Phase 0.10 extracellular range (0.0238 to 0.1189); two of the four values are inside it or within 1.1-fold. Predicted resting NE is 2.4 to 5.5 times low; post hoc a 3 to 8-fold lower NET capacity or a 3 to 12-fold higher NE release would match it, with DA then still 5 to 47 times low. For the three ordinary-DA sources the NET multiplier that matches NE leaves DA 5 to 21 times low, so one NET parameter does not reconcile the two transmitters.
* **The outlier.** PMC7653031 (8.28 nmol/g) is the only source for which the coupled model gets prefrontal DA right; it is also the one whose region label is inconsistent ("frontal cortex" in Methods) and whose DA is 28 to 63 times the others. It was accepted by the frozen rule and is kept. Nothing here shows it is right or wrong; it shows that the prefrontal DA conclusion hinges on a tissue value that three independent sources contradict and that cannot be adjudicated from the repository.
* **What parity means here.** For the owner's yardstick: striatal DA meets it for the one eligible mouse source; prefrontal DA and NE meet it for at most 1 of 4 sources per series. Parity with the DA reference is not achieved in the region where NE and DA have to work together.

## 6. What this does not show

No biological validation (tissue content and extracellular means are from different animals and laboratories; eight sources; open access only). The anchoring is an exactly determined two-parameter solve and carries the 43 placeholder NE inputs unchanged; E2(b) measures their influence, not their correctness. D and N are not anatomical fractions. Post hoc multipliers are existence statements for this structure. The DA reference's own resting miss (2.02 against 6.95 nM) is a measurement-versus-model gap that nothing here explains. No clinical, developmental or drug inference.

## 7. Process record, deviations and failures kept visible

* A first run of the new tests failed one assertion (my test demanded timestamps on hand-entered probe rows that never had them); the failing log is kept ([tests_attempt1_manual_rows_failure.log](../results/phase-0.11/tests_attempt1_manual_rows_failure.log)) and the test was changed to require an explanation instead of inventing a time.
* Errata 1 to 5 of the protocol: transient 5xx handling; pass-based prefetch; the AWS Open Data route after Europe PMC's full-text endpoint failed about half of requests (two prefetch attempts were stopped by me); fixed scoring details written before any value was read; and a clarification (behavioural testing common to all arms is flagged and not excluding) written after reading one candidate's card. Its effect: sources whose control animals had behavioural tests are eligible; under a stricter reading almost none would be.
* A tool bug (text assembly without spaces between XML elements, which undercounted region mentions) and an under-inclusive table detector were found and fixed before any decision was logged; a safety check for tables with analyte, units and values but no region word found nothing that changes a verdict.
* `source_id` collided for the paper that contributes both PFC and striatum; IDs were made region-specific before any run.
* Host access: the owner allowed `www.ebi.ac.uk` in this session; PubMed and PMC pages serve CAPTCHA or proof-of-work pages to scripts and were not worked around; three API hosts were refused and not requested.
* Environment: Python 3.13.18 (the repository pins 3.12). `experiments/phase010/requirements.txt` and `requirements-phase01-lock.txt` pin different `python-dateutil` versions (4.0.0 against 2.9.0.post0) and cannot be installed together; CI uses only the lock. Not resolved here.
* The `flags` text of the PMC7653031 rows in `evidence/phase011/measurements.tsv` (committed at ed9318b, before any run) says the DA value is "5 to 60 times other sources". The verified range is 28 to 63 times. The file is left unchanged because its hash is recorded in `results/phase-0.11/raw/manifest.json`; this report states the correct range.
* The discovery identifiers NG-014 to NG-016 on `phase-0.5b-1` still collide with those on `main`; unchanged.

## 8. What would settle it (decisions and measurements)

1. **Prefrontal clearance.** NET- and DAT-specific clearance of DA and NE in the same cortical preparation (Km, Vmax, in vivo extraction fraction); the model's cortical NET capacity rests on a mouse synaptosome ratio (frontal 0.45 against caudate 3.44 pmol/min/mg) and a mouse striatal slice slope. The extraction fractions printed with the no-net-flux means (41 percent DA, 51 percent NA in Pan and Lai) are clearance-related and are not used yet.
2. **Matched tissue and extracellular values in the same animals** (the prospective falsifier of the protocol), with a stated dissection; this resolves the 63-fold spread.
3. **More striatal tissue values** (one mouse source is too few) and the question why typical rat striatal DA exceeds what the model can hold.
4. **Your decision:** whether to proceed to the NE-terminal rebuild with enzyme constants only (the 43 placeholders unchanged here), or first to a prefrontal clearance phase. I recommend clearance first, since a rebuilt NE terminal would inherit the same cortical NET capacity.

## 9. Registry and reproduction

NG-H8 and NG-036 to NG-039 in [DISCOVERIES.md](../DISCOVERIES.md) and [discoveries.json](../evidence/discoveries.json). Commands (Python 3.13.18; numpy 2.3.5, scipy 1.17.0):

```sh
python -m unittest discover -s tests -v                      # full suite
python -m experiments.phase011.run OUT --sources evidence/phase011/measurements.tsv
python -m experiments.phase011.score results/phase-0.11/raw OUT2
python -m experiments.phase011.posthoc results/phase-0.11/raw OUT3.csv
python -m experiments.phase011.figure results/phase-0.11 OUT4.png
sha256sum -c manifests/phase011-sha256.txt
```

Retrieval (needs `PHASE011_CACHE`, network, and is not byte-reproducible because the sources change): `python -m experiments.phase011.evidence search|prefetch|lines QUERY` and `python -m experiments.phase011.verify_evidence`.
