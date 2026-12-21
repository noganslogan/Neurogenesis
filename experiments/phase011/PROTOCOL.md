# Phase 0.11 | Tissue-content anchoring audit of the coupled catecholamine model (CA-R0)

Frozen 21 December 2026, before any tissue-content value was extracted, before any anchored model run and before any score was computed. Everything below the line "Errata (appended after freeze)" was added after the freeze and does not alter the text above it (a test hashes the frozen part). The reference packages `neurogenesis` and `neurogenesis_ne`, the Phase 0.9 engine `neurogenesis_ca` and all earlier results are used unchanged.

Branch lineage: `claude/determined-galileo-34wrj9` = `main` (010dadc) merged with `research/phase-0.10-biological-validation` (d903085) at 48bb783. Baseline suite on that merge: 429 of 429 passed (Python 3.13.18; the repository pins 3.12; log `results/phase-0.11/baseline_suite.log`).

## 0. Owner decisions that shape this protocol (21 December 2026)

1. **Yardstick for "the same amount of variance as the initial dopamine model":** the coupled model is held to *no worse than the DA reference on the same real measurements under one frozen rule*. It passes an observable where its log-error is not larger than the DA reference's on a comparable observable (section 7). This is a parity rule against the reference's own misfit, not a claim that the reference explains much variance; the reference reproduces its paper's printed values (Fig. 1 steady states within about 1 percent, the four Figure 7 stores within 0.489 percent) and misses real resting extracellular dopamine by a factor (section 7).
2. **Transfer policy for any later NE rebuild:** only in-vitro enzyme constants (Km, Ki of TH, AADC, VMAT2, MAO) may be inherited from Best et al., as flagged transfers with sensitivity tests; capacities, densities, DAT or NET values and anything tuned to striatum are never copied. No NE rebuild is done in this phase.
3. **First step:** the anchoring audit described here, run once, with every outcome reported.

## 1. Question and why it is asked

The Phase 0.9 and 0.10 reports state that the coupled model misses resting extracellular concentrations (rat mPFC DA 0.331 nM against 2.38 ± 0.70, NE 0.412 against 1.59 ± 0.37; mouse striatal DA 0.108 against 6.95 ± 0.51) and read the miss as a source-versus-clearance scale error whose cause the data could not assign. Two things were not used: the **amount** of each amine that tissue actually holds (HPLC tissue content), and the fact that the two regions share the same arbitrary host fractions D = N = 0.01 (`evidence/phase09/regional_provenance.tsv`: "assumed, design, no histological estimate").

**Question.** If the effective host fractions D and N of the coupled model are set so that the model's tissue DA and NE equal sourced tissue contents (an exactly determined solve, no fit to any extracellular value), do the predicted resting extracellular DA and NE meet the parity rule of section 7? Which of two explanations survives for each region:

* **A, amount scale:** the resting miss is mainly an artefact of an unanchored amount scale.
* **B, flux structure:** the amount scale is already adequate and the miss lies in release per unit store, clearance capacity or its partition.

Tissue content constrains only the **product** of terminal number density, per-terminal cytosol volume and the model's normalized store. It does not identify a per-terminal store (Phase 0.9 audit: "Do not identify tissue content with per-terminal stores"). D and N below are therefore *effective host fractions of the model's normalized stores* and are not anatomical volume fractions; the Phase 0.10 microscopy check (about 0.018 percent for whole boutons) is not used to set them and is not contradicted by them.

## 2. Registered hypothesis and claims (NG-H8)

**NG-H8.** In the coupled model the resting extracellular DA and NE miss is an amount-scale artefact in a region whose default host fractions misstate tissue content (expected: dense DA terminals, striatum), and a flux-structure miss in a region where they do not (expected: sparse DA, noradrenergic-rich prefrontal cortex). Registered before any evidence extraction. Analyst priors are subjective and recorded now; they are not evidence.

| Id | Claim (all tested as written in section 8) | Prior |
|---|---|---|
| C1 | Striatum: the default tissue DA implied by the DA-only striatal arm (1.445 µmol/L tissue, section 3) is below every sourced striatal tissue DA value by a factor of at least 10 | 0.90 |
| C2 | Striatum: anchoring D to each sourced DA content raises predicted resting extracellular DA at least 10-fold above the unanchored 0.108 nM, and for mouse WT (J98) meets the parity bound for at least one source | 0.50 |
| C3 | PFC: the default implied tissue DA (0.927) and NE (1.543 µmol/L tissue) each lie within a factor of 3 of every sourced rat PFC value | DA 0.50, NE 0.60 |
| C4 | PFC: anchoring changes predicted resting eDA and eNE by less than a factor of 2 relative to the unanchored values for every source | 0.60 |
| C5 | PFC: parity is met for PAN95-DA, ENG06-DA and PAN95-NE (reported separately; number met out of 3 per source) | 0.15, 0.25, 0.30 |
| C6 | PFC: the host fraction D implied by tissue DA lies within a factor of 2 of the D implied by the Phase 0.10 extracellular inverse (0.234 to 0.313) | 0.10 |

C3 and C6 cannot both hold. A failed claim is reported as failed.

## 3. Known at design time (disclosure)

* The Phase 0.9 and 0.10 results and registry, including the Phase 0.10 inverse (D 0.234 to 0.313, N 0.0238 to 0.1189 from the PAN95 pair) and the flux ledger (sink over source 6.84 DA and 3.63 NE in cortex, 62.0 for striatal DA).
* Existing-engine diagnostics run before this freeze, using no measurement: the DA-only striatal arm at default D gives 0.1087 nM against Best's native 2.0237 nM (ratio 0.0537; the volume ratio D/E = 0.0476 and a 1.44-fold faster DAT account for it); the PFC DA-only arm gives 1.6146 nM; sweeping D from 0.005 to 0.20 in the striatal arm moves eDA from 0.0547 to 1.5017 nM. The default coupled model implies tissue DA/NE of 0.9272/1.5429 µmol/L tissue in PFC and 1.4438/0.00749 in striatum; the DA-only striatal arm, the primary striatal configuration, implies 1.4447 DA. At D = 0.20 the DA-only striatal arm holds 22.5 µmol/L tissue DA at eDA = 1.50 nM. Script `experiments/phase011/design_time.py`, actual stdout `results/phase-0.11/design_time.log`, both run before this freeze and using no tissue measurement.
* The Phase 0.7 evidence file already holds one rat PFC tissue-DA value (M91, Li et al. 2011, 107 ng/g control, n = 4) and a dialysate value from juvenile rats (7 weeks old). Under the adult rule (section 5) it is excluded; it is disclosed here because it was seen.
* The five extracellular series (section 7) were read in Phase 0.10; the repository holds their values. PAN95 was used there for the diagnostic inverse; J98 informed the striatal DAT scale (16 per s). Neither is used to fit anything here.
* My own recollection of typical rat and mouse tissue contents is unsourced and is not an input.
* One exploratory Europe PMC search with the frozen `Q-PFC` text (lite records, 25 per page) was run before this freeze and logged; I saw the titles and PMCIDs of its first 25 records and no abstract, table or value. The frozen procedure screens those records again in the same order regardless. Before that, five curl probes (PubMed page, PMC page, three API hosts) were made and are entered by hand in the retrieval log.
* Public sources reachable: Europe PMC REST only (PubMed and PMC pages serve CAPTCHA or proof-of-work pages to scripts and are not worked around; three other hosts were refused by the proxy and one was then allowed by the owner). All requests are logged with SHA-256 in `results/phase-0.11/retrieval_log.tsv`.

## 4. Models, conventions and algebra

**Configurations (unchanged code, default parameters from `evidence/phase09/parameters.tsv`).**

* `PFC`: `CoupledCatecholamineModel` with region `pfc` of `evidence/phase09/regions.json` (dat_share 0.225, uptake 0.45), full mixing (the Phase 0.9 default; no diversion of NET-captured DA), ECS E = 0.21, NET Km for NE 0.0395 µM, for DA 0.06 µM. Unknowns: D = `da_fraction`, N = `ne_fraction`.
* `STR`: `CentralDAModel` with region `striatum` (dat_share 0.9988735, uptake 3.44). Unknown: D only. The DA-only arm is the comparator of the DA reference; NET carries 0.11 percent of striatal DA clearance in the coupled arm.
* Tissue carrier capacities are set by `capacities(cfg)` from the regional uptake normalization and do not depend on D or N (verified by a test, gate G6). Anchoring therefore moves only the amount scale of the stores. Phase 0.10 used the same convention for its inverse.

**Amount basis.** All states are µM per their own host (cytosol, including vesicular content expressed per cytosol) or per ECS. Amount per litre of tissue = host (or ECS) fraction × concentration. With state indices of `CoupledCatecholamineModel.names`: cytosolic and vesicular DA of the DA terminal y16, y17; DA of the NE terminal y3, y4; cytosolic and vesicular NE y5, y6; extracellular NE y8; extracellular DA y11.

$$c_{\mathrm{DA}}^{\mathrm{model}} = D\,(y_{16}+y_{17}) + N\,(y_3+y_4) + E\,y_{11},\qquad
c_{\mathrm{NE}}^{\mathrm{model}} = N\,(y_5+y_6) + E\,y_8\qquad(\mu\mathrm{mol/L\ tissue}).$$

Lumped product pools (y7, y18) are excluded: they are not DA or NE. The sum $c_{\mathrm{DA}}+c_{\mathrm{NE}}$ with the product pools is the model's `amount()` accounting; a test checks that the three partitions add to it. The host-weighted balance of the engine (live budget ≤ 1e-7 µmol/L tissue) is re-checked at every solution (gate G5).

**Observed content to model units.** For a source reporting mass of analyte per gram wet tissue, $c^{\mathrm{obs}}[\mu\mathrm{mol/L}] = (m[\mathrm{ng/g}]/M)\times\rho$ with $\rho = 1.0$ g/mL (the density the Goldstein reconstruction also assumed; brain is about 1.04, a 4 percent effect that is small against between-study spread) and free-base molecular weights M(DA) = 153.18 and M(NE) = 169.18 g/mol. Values printed as pmol/mg or nmol/g are already µmol/L at ρ = 1. If a source states a salt (hydrochloride, bitartrate), its salt weight is used and flagged; if it is unstated the free base is assumed and flagged (a possible 24 percent error for DA hydrochloride). Per-protein units are excluded.

**Anchoring solve.** Unknown $x=(\ln D,\ln N)$ for `PFC` (one unknown $\ln D$ for `STR`). Residual

$$F(x) = \big[\ln(c_{\mathrm{DA}}^{\mathrm{model}}/c_{\mathrm{DA}}^{\mathrm{obs}}),\ \ln(c_{\mathrm{NE}}^{\mathrm{model}}/c_{\mathrm{NE}}^{\mathrm{obs}})\big]$$

with the model re-equilibrated at each trial (`equilibrium()`, residual below 1e-8 per hour). `scipy.optimize.root(method="hybr", tol=1e-12)` from $(\ln 0.01,\ln 0.01)$; if it does not converge, `least_squares` on bounds ln in [−12, 0] with xtol = ftol = gtol = 1e-14. A solution is **feasible** only if D, N > 0, $(D+N)(1+\mathrm{ves}) + E \le 1$ (the engine's own volume bound, ves = 0.05), the equilibrium residual is below 1e-8 per hour and the content residual is below 1e-6 relative. Infeasible and failed solves are retained and scored as indeterminate, never clipped or replaced.

Because D and N are exactly determined by two contents, **no extracellular value, uptake value, release rate or other measurement enters the solve**.

## 5. Evidence rules (applied mechanically, no outcome-based selection)

**Search.** Europe PMC REST `search`, default relevance order, page size 25, cursor paging, `resultType=core`. Three frozen queries (open-access full text only; this is a stated bias toward recent open-access papers):

* `Q-PFC`: `("prefrontal cortex") AND (norepinephrine OR noradrenaline) AND dopamine AND HPLC AND rat AND (tissue OR content) AND ("ng/g" OR "pmol/mg" OR "nmol/g" OR "ng/mg") AND OPEN_ACCESS:y`
* `Q-STRM`: `("striatum") AND dopamine AND HPLC AND mouse AND (wild-type OR "wild type" OR control) AND (tissue) AND ("ng/mg" OR "pmol/mg" OR "nmol/g" OR "ng/g") AND OPEN_ACCESS:y`
* `Q-STRR`: `("striatum" OR "caudate putamen") AND dopamine AND HPLC AND rat AND (tissue) AND ("ng/mg" OR "pmol/mg" OR "nmol/g" OR "ng/g") AND OPEN_ACCESS:y`

**Stopping rule.** Records are screened in returned order. Stop a query when K eligible sources are accepted (K = 8 for Q-PFC, 6 for each striatal query) or after 60 records are screened, whichever comes first. Every screened record is logged in `evidence/phase011/screening.tsv` with the rule that accepted or rejected it. No record may be skipped, reordered or added.

**Automated screening is limited.** A script may reject a record only for (a) open-access full text unavailable from Europe PMC, (b) no occurrence of the species term, or (c) no occurrence of `HPLC`, `chromatograph` or `LC-MS`. Every other decision is made by reading the extracted text and is logged with its reason. The script prints the matching table rows and sentences; it never selects a value.

**Order of work.** The evidence tables (`screening.tsv`, `measurements.tsv`, `sources.tsv`) are committed before the first run that reads them. E0 may be written and unit-tested on synthetic contents earlier, but no measured value enters any model call before that commit.

**Eligibility (all must hold).** Species rat for PFC and for rat striatum, mouse for mouse striatum (strain recorded). Adult: authors say adult, or at least 8 weeks of age, or body weight at least 250 g (rat) or 20 g (mouse) at sampling. Sex stated; male or the male subgroup if reported separately (mixed unseparated groups excluded). Region: "prefrontal cortex" or "medial prefrontal cortex" as the authors label it (frontal cortex, cortex without qualifier, orbitofrontal or cingulate only: excluded); "striatum" or "caudate putamen" (nucleus accumbens only: excluded). Group: the untreated, vehicle, saline, sham or wild-type control arm of the study, sampled without prior drug, lesion, stress, diet or genetic manipulation of the animals in that arm. Method: HPLC (or LC-MS/MS) of tissue homogenate. PFC sources must report both DA and NE for the same samples. The control mean must be readable from printed text or a table (not figure-only) with unit, n and error type stated or marked unstated. If an arm has several control groups the first listed in Methods is used and the others are noted.

**Record kept per accepted source** (`evidence/phase011/measurements.tsv`): PMCID, DOI, license string from Europe PMC, species, strain, sex, age or weight, region definition, method, analyte, group, mean, error, error type, n, printed unit, locator, read level, a check phrase of at most 25 words, conversion flags. Third-party text is cached outside the repository; only numbers, hashes and short phrases enter it.

**Read levels.** `OA full text (script-extracted, checked)`; `abstract (verbatim Europe PMC)`; `search summary` (the WebSearch tool: leads only, never an input). Only the first two may supply a number to the model.

**No pooling.** The accepted values for one analyte and region are reported individually and as a minimum to maximum range. They are not averaged into a pseudo-distribution; heterogeneous ranges carry no implicit probability (Charter). Strain-matched subsets (Sprague-Dawley for PAN95, Wistar for ENG06) are secondary.

## 6. Experiments

**E0 (default scale audit, no anchoring).** Model-implied tissue DA and NE of the unchanged coupled model against each sourced value: $\log_2(c^{\mathrm{model}}/c^{\mathrm{obs}})$. Tests C1 and C3.

**E1 (primary anchoring).** For each accepted source and region, solve D (and N) as in section 4 at the primary configuration, equilibrate, record predicted resting eDA and eNE in nM, the six fluxes of the extracellular ledger (source, DAT, NET, other sinks), and the sink-over-source ratio at the *predicted* concentrations and at the observed concentrations (the Phase 0.10 ledger, at the anchored amount scale). Tests C2 to C6.

**E2 (robustness, descriptive).** (a) The Phase 0.10 grid of 72 designs for PFC (`experiments.phase010.run.grid`: ECS 0.21/0.18/0.24, DAT share default/alternative, captured fraction f = 1/0.05/0, NET affinity 0.0395/0.032/0.047/0.179 µM, with kx 0.219 for the last), re-anchored per source. (b) The Phase 0.9 design envelope: seed 190926, 48 draws log-uniform half to double of the 17 inputs `th regen dbh vm leak alpha tau_n kn kx net dat d_th_v d_mat_v d_leak d2 d_dat_k activation` (columns of `density_d` and `density_n` of the original 19-column stream are drawn and discarded so the other columns equal the Phase 0.9 draws; D and N are solved, not drawn), re-anchored per source. Reported as uniform, conditional or lost, never as a probability.

**E3 (consistency).** For PFC, D and N from tissue content against the Phase 0.10 extracellular inverse (D 0.234 to 0.313, N 0.0238 to 0.1189): ratio and log2. Tests C6.

All E1 outputs are archived raw and committed before the scorer is run.

## 7. Scoring: the owner's yardstick

**Extracellular series scored** (nM; no-net-flux means as in Phase 0.10, no recovery division; only series already in the repository, none added):

| Series | Region and species | Observed | Model | Status |
|---|---|---:|---|---|
| PAN95-DA | rat mPFC, conscious male Sprague-Dawley | 2.38 ± 0.70 | PFC | scored |
| PAN95-NE | same animals | 1.59 ± 0.37 | PFC | scored |
| ENG06-DA | Wistar mPFC | 4.80 ± 0.40 | PFC | scored |
| J98-DA | mouse striatum WT, 4 animals | 6.95 ± 0.51 SEM | STR | scored |
| SAM96-DA | Wistar striatum | 6.50 ± 0.11 | STR | descriptive only, no verdict |

**DA reference.** `neurogenesis.model.equilibrium()` of the unchanged reference gives resting eDA = 2.023684 nM (computed, not typed). Its log-error against each DA series: PAN95-DA −0.2340, ENG06-DA −1.2461, J98-DA −1.7800, SAM96-DA −1.6835 (log2 of model over observed). It has no NE counterpart.

**Parity rule (frozen).** For a DA series s and an anchored prediction p from source k: **parity met** iff $|\log_2(p/o_s)| \le |\log_2(R/o_s)|$ with R the DA reference value. For PAN95-NE the DA reference has no counterpart; the bound is the largest DA-reference |log2 error| among DA series in the same region class, here ENG06-DA, **1.2461** (a factor 2.372). Aggregation per series over its eligible sources: **met uniformly** (all), **not met** (none), **conditional** (otherwise), **indeterminate** (fewer than 3 eligible sources, or any gate failure for the cell). A secondary descriptive reading reports whether p lies inside the printed ± band; it carries no verdict.

**Decision table (per region).**

* **A supported** if for at least 75 percent of eligible sources (i) the default implied content is more than a factor of 3 below the sourced value, (ii) anchoring reduces |log2 error| of predicted eDA by at least 2.0, and (iii) parity is met for at least one source.
* **B supported** if for at least 75 percent of eligible sources (i) the default implied content is within a factor of 3 of the sourced value (both analytes in PFC) and (ii) the anchored error still exceeds the parity bound.
* **Otherwise mixed or inconclusive.** A and B are not exhaustive.

## 8. Verification gates (numerical claims only)

G1 equilibrium residual below 1e-8 per hour at each solution. G2 content reproduced to 1e-6 relative. G3 synthetic round trip: contents computed from known D, N (not from data) are inverted to 1e-6 relative. G4 Radau (rtol 2e-10, atol 2e-13) reproduces predicted eDA and eNE within 1e-6 relative at every primary solution. G5 live amount balance ≤ 1e-7 µmol/L tissue over a 60 s tonic simulation at each primary solution. G6 tissue carrier capacities identical for any D and N at fixed region. G7 unit conversion tests (ng/g to µmol/L, salt flag). G8 reference equilibrium reproduces 2.023684 nM. A gate failure makes the cell indeterminate. The full existing suite is rerun and its output kept. These gates support numerical claims only; nothing here is independent biological validation.

## 9. Prospective falsifiers (independent, not run here)

* Amount scale (A) in striatum: a tissue DA measurement and a no-net-flux concentration from the same animals and a second laboratory. If the anchored prediction misses by more than the DA reference's error there, A is rejected for that preparation.
* Flux structure (B) in PFC: NET- and DAT-specific clearance of DA and NE in the same cortical preparation with tissue content and tonic release. If measured clearance capacity is at the model's value and the resting level is still low, release per store is implicated; if capacity is several-fold lower, the Moron-based partition is the cause.

## 10. Limits stated in advance

Tissue content and extracellular concentration come from different animals, laboratories and strains (the match is by species, region and sex only). Open-access sources are a biased sample. HPLC tissue content includes metabolically inactive and non-terminal pools if any. The conversion ρ = 1.0 and free-base weights are conventions. The primary configuration inherits all 43 placeholder inputs; E2(b) measures the effect of that, not its correctness. The extracellular series are heterogeneous (anesthesia, probe, recovery handling) and were read from abstracts for PAN95, ENG06 and SAM96. D and N are normalization factors, not anatomy. A result here supports a numerical or structural statement about this model only.

---

## Errata (appended after freeze)

**Erratum 1 (21 December 2026, after the freeze and after the first five Q-PFC cards were printed, before any value was extracted).** Records 2 to 5 of `Q-PFC` returned HTTP 500 or 503 from Europe PMC on the first attempt and were shown as 'full text unavailable'. A server error is transient and is not unavailability, and leaving it as a rejection would let server load steer selection. From now on `full_text_xml` retries 5xx and 429 answers after 5, 15 and 30 s, logging every attempt; a record is rejected under rule (a) only if the final status is not 200 (404, or persistent 5xx). Records 2 to 5 are re-fetched under this rule. No eligibility rule, query, stopping rule or scoring rule changes.

**Erratum 2 (21 December 2026, written before any tissue value was extracted and before any run that reads one).** The frozen text leaves seven scoring details open. They are fixed here, in the scorer `experiments/phase011/score.py`, and nowhere else; none changes a query, a rule of eligibility, a bound or a threshold of the frozen text.

1. *Eligible source.* A source is eligible for a series when its tissue species equals the series' `tissue_species` (`experiments/phase011/series.py`), its primary solve is feasible and it passes gates G1, G2, G4 and G5. PFC sources need both analytes. Fewer than 3 eligible sources for a series gives **indeterminate** for the series verdict (the per-source rows are still reported).
2. *Unanchored reference values* for all comparisons are the E0 defaults: coupled PFC eDA 0.3306 and eNE 0.4123 nM, DA-only striatum eDA 0.1087 nM.
3. *Decision A, criterion (i)*: for PFC the default implied content must lie more than a factor of 3 below the sourced value for **both** DA and NE; for striatum for DA. *Criterion (ii)*: the reduction of |log2 error| of predicted eDA is measured on the region's primary DA series, PAN95-DA for PFC and J98-DA (mouse sources) or SAM96-DA (rat sources; computed although descriptive) for striatum. *Criterion (iii)*: parity met on at least one scored series for at least one eligible source of the region.
4. *Decision B, criterion (i)*: for PFC the default implied content is within a factor of 3 of the sourced value for **both** analytes. *Criterion (ii)*: parity not met on at least 2 of the 3 scored PFC series (PAN95-DA, PAN95-NE, ENG06-DA); for striatum parity not met on the region's primary DA series as in item 3.
5. *Claim C6*: D from tissue DA lies within a factor of 2 of the Phase 0.10 range 0.234 to 0.313, i.e. in [0.117, 0.626]. N is reported against 0.0238 to 0.1189 for information only.
6. *Claim C2* is evaluated on the striatal sources of both species for the 10-fold rise, and parity on J98-DA for mouse sources only.
7. *E2 summaries* count, for each PFC source, the designs (72 grid points) and draws (48) in which parity is met per series, and call a series uniform, conditional or lost over them by the same all, some or none rule as the primary verdict. A design or draw in which the solve is infeasible counts as not met and is also counted separately.

**Erratum 3 (21 December 2026, still before any value was extracted).** About half of the first 17 `Q-PFC` full-text requests failed with HTTP 500, 503 or a timeout even after the per-record retries of Erratum 1, which cost about 90 s per failing record and loaded a struggling service. Retrieval is therefore separated from screening. `python -m experiments.phase011.evidence prefetch QUERY` requests every listed record once per pass, 1.5 s apart, in up to three passes separated by 120 s; a record that fails in all three passes is *unavailable* under rule (a) and is listed in `evidence/phase011/queries/QUERY_unavailable.tsv`. Screening reads the cache only. This supersedes the per-record schedule of Erratum 1 (whose requests for ranks 1 to 17 are in the log and stay there); it changes no query, order, eligibility rule, stopping rule or scoring rule. Because the unavailable set is decided by server behaviour and not by content, it is reported with its size, and a conclusion that depends on records that could not be read is marked as such.

**Erratum 4 (21 December 2026, still before any value was extracted).** In a later attempt the Europe PMC full-text endpoint answered 6 of 30 requests and failed the rest with HTTP 500, 503 or a timeout, so the passes of Erratum 3 could not finish. Full text is now taken first from the PMC Open Access Subset on AWS Open Data (`https://pmc-oa-opendata.s3.amazonaws.com/PMCid.version/PMCid.version.xml`, versions 1 to 3, with the sibling `.json` carrying the license code and open-access flag). This is NCBI's own bulk distribution of the same JATS XML, on a host family (`*.amazonaws.com`) that the session already allowed; no access control or CAPTCHA is involved and no new host was requested. Europe PMC `fullTextXML` remains the fallback for records not in that subset (one attempt per pass). Search, ordering, eligibility, stopping and scoring rules are unchanged. The two attempts to prefetch through Europe PMC alone were stopped by me and are in the log. Where the metadata JSON gives a license code it replaces the Europe PMC license string in the evidence tables.

**Erratum 5 (21 December 2026; written after reading the card of `Q-PFC` rank 5 and before any value was extracted or any model call read one).** The eligibility rule excludes control arms "sampled with prior drug, lesion, stress, diet or genetic manipulation". Rank 5's control animals (Wistar males) had open-field, forced-swim and sucrose tests before sampling, as the control arms of most neuroscience studies do. Read literally, that would exclude almost every source. One reading is applied to all sources: behavioural testing applied equally to every arm of a study is **not** a manipulation of the control arm under this rule and is recorded as a flag (`behavioural tests before sampling`); drug, lesion, diet, genetic, early-life, enrichment or chronic-stress interventions are manipulations and exclude the arm. A strain used as the comparator group of a disease-model strain (for example Wistar controls for WAG/Rij) counts as an untreated control arm and is flagged `comparator strain`. This clarification was made with knowledge of one candidate value (rank 5); every later record is judged by it.

