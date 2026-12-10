# Neurogenesis checkpoint

## Phase 0.6 • Independent biological benchmark and DDRI mechanism discrimination: grid run, scored, post hoc analyses and report • 10 December 2026

The frozen grid (protocol 03d8008 with two dated errata) was run once at 4fcb9c5 (406.6 s; 414 arm-cells from 69 arms, 3 bath variants and 2 schedule readings, 52 of them unreachable by their store-setter bounds; 0 numerical failures; largest balance error 4.5e-12 µM-equivalent), raw outputs committed at 6aa0e0b before any scoring, scored once (0e707cd; 6154 claim rows, 80 surprise cells), then labelled post hoc analyses, six figures and report tables (8bf22a0). **Results, primary cell (bath ×1, 120 s):** Q1 "Not reproduced (control facilitation, K4)": the unchanged reference gives F4/F1 = 1.008 against the printed 1.55 (band 1.40 to 1.71), because release is first order in the store, and no reference-structure arm met E1, E2 or E4 in any of six applicability cells. Arms with a fitted two-state exocytotic extension meet E1, E2 and E4 by construction and E3 as a held-out claim; the best of them meet 13 of 14 claims with 8 fitted parameters (only K6c missed) against 9 of 13 for the best loading, synthesis or DAT arm. Q2 "not distinguished within 0.5 claims at lambda 1" (the extension leads at penalties up to 0.5 per fitted parameter, single-parameter reference arms at 1, by 6 against 5). Q3: DAT capacity is not sufficient (E1, E2, E4 never; E3 only for DAT gains at the primary bath and for mild lesions at faster clearance) and not necessary (0 of 10 pairs). NG-H5 decision row (iii), "partly compatible", never "Falsified" by the frozen rule. The smallest defensible model is the pore-only arm `xb_s300`, whose held-out fraction rests on K6c = 1.0546 against 1.05 (the rule was applied to `arms.csv` after scoring, since `score.py` has no code for it). Restoration: only a slow graded recovery of parameter values (time constant 48 to 96 h over the 24 h repletion) reproduced the printed partial restoration, in 15 extension arms; persistence of any component and a lag in states never did. **Registry:** NG-H5 qualified; NG-019 to NG-026 added (reproduced: the pool fraction is independent of the store; the K6c sign rule, DAT lesions lose a lowered store faster and TH or loading lesions slower, and the only arm matching both printed content results is a DAT over-expression; the two exocytotic states are separately needed; the K7 verdict depends on drive-grid resolution; rescue degeneracy. Candidate novel predictions, untested: compensation hides a DAT lesion until the fourth stimulation; graded recovery; interval dependence). **Process record kept visible:** gate tolerances 2b and 3b failed at their frozen values (1.37e-9 against 1e-9; 8.6e-11 against 1e-12) and pass at the erratum tolerances set before the run (Erratum 2 also corrects a figure quoted in Erratum 1); the scorer guard promised by Erratum 1 was added after the run and before scoring; a draft first-window formula was wrong, replaced by a closed form with tests; a second run of the frozen grid reproduced its seven raw data files and eight of the ten scored files byte for byte; the other files differ only in recorded hashes, paths, timings and, in `verdict.json`, the key order of one dictionary (set iteration order depends on the string hash seed; `score.py` was left unchanged). Whole suite 292 of 292 (`results/phase-0.6/suite_final.log`); Phase 0.6 tests are verification only. Nothing here is independent biological validation: E1, E2 and E4 are fitted for the extension arms, the benchmark cells are reported to lack the transporter (search-summary level), and the paper's Supporting Information, figure bar values and cited references remain unread (two read attempts were refused by the session's permission classifier and not worked around). Clinical applicability is outside project scope; no ADHD or clinical analysis was made. [Report](docs/PHASE_0_6.md), [protocol](experiments/phase06/PROTOCOL.md), [outputs](results/phase-0.6/), [registry](DISCOVERIES.md), [manifest](manifests/phase06-sha256.txt). Not done: an independent dataset, an interval series, reading the unread sources; any successor phase waits for the owner's go-ahead. `main` was not changed by this phase.

## Phase 0.6 • Independent biological benchmark and DDRI mechanism discrimination: evidence, audit and protocol frozen • 10 December 2026

Phase 0.6 benchmarks the reference model against an independent PC12 repeated-stimulation study of iron deficiency and repletion (Wang, Gu and Ewing 2022, PMC9315038) and discriminates mechanisms, with the hypothesis Developmental Dopamine Recycling Insufficiency (DDRI, proposed by Noah Logan) registered as NG-H5 before any benchmark run. Three commits so far, nothing integrated yet on the benchmark schedule. **Evidence record (84ae8bd):** the paper's page was read in full and 36 printed values and statements are transcribed with provenance and checked by script (36 of 36); Supporting Information, figure bar values and the cited references are unread (two download requests were denied by the session's permission classifier and were not worked around). The paper differs from the request in six ways, the largest being that the iron-deficient per-vesicle content is higher than control, not unchanged (1.25 times), and that its fraction of release is a per-vesicle ratio of means from different cells, not a pool fraction. **Structural audit (0e64513):** the reference release is `fire·V`, so the pool fraction released in 5 s moves by at most 6% with the store; facilitation, release that falls at preserved content and event counts are outside what its equations represent, and no DAT insufficiency can raise the store. Search summaries report no dopamine transporter in wild-type PC12 cells, so the DAT arm may be not applicable rather than falsified. **Protocol freeze (03d8008):** 67 arms plus the unchanged control (DAT, TH and autoreceptor, vesicular loading, a separately named exocytotic extension with fusion-probability, pore and availability sub-arms, and combinations), common calibration rules (store-setter solve at the content targets, drive calibrated on the control's store depletion only), 16 claims with bands from the printed data and analyst priors, complexity-penalized scoring, persistence scenarios D1 to D7, D6, D6b, rescue E, and a decision table that cannot return "Falsified" for DDRI in this phase. [Protocol](experiments/phase06/PROTOCOL.md), [evidence](docs/PHASE_0_6_EVIDENCE.md), [audit](docs/PHASE_0_6_AUDIT.md), [registry entry NG-H5](DISCOVERIES.md). 48 Phase 0.6 tests pass (verification of internal consistency only); the whole suite is rerun after the engine exists. Not done: engine, gates, scorer, the run, scoring, post hoc analyses, figures and the report.

## Phase 0.5 Stage A3 • DAT route: grid run and scored, NG-H4 rejected • 10 December 2026

The frozen grid (protocol 1c0ceea) was run once and its 22 claims were scored once, as written. 120 jobs, 0 numerical failures, all gates passed; 16 claims met and 6 not met (C2, C6, C9a, C12a, C13b, C13c), summed priors 15.1. The decision table gave **rejected**, registry status "Falsified hypothesis (tested variant: chronic DAT-capacity lesion)", because C2 was not met: the d = 1.5 system's retention at pulse 300 is 0.9497 against a frozen floor of 0.98. Two of the eight claims with a prior of 0.75 or more failed, C9a (0.90) and C2 (0.85). What held: graded depth and onset ordering; a DAT lesion crosses 0.9 after 220, 113 and 71 pulses (d = 0.75, 0.6, 0.5) against 3267, 1784 and 1692 for TH systems matched on first release; the early fade survives autoreceptor ablation and synthesis compensation; R1000(0.75) is at or below 0.90 in 22 of 22 parameter variants; the clearance and recovery contrasts. These restate the recycling dependence of NG-008 and NG-009 and say nothing about biology. Post hoc inspection (hypotheses, predictions and numeric rejection rules committed at 72f8df6 before any new integration; all ten items met; no verdict changed): the gain-system dip spans pulses 11 to 340, is not a numerical artefact (replays to 4.2e-8 and an independent loop to 7.0e-10), and a TH-capacity gain matched on first release dips the same way, so the early swing is a store-size effect under a capped vesicular refill shared by DAT and TH (NG-017); the competitive-block miss on C9a is elementary kinetics that Phase 0.2C-2 section 6 had already recorded and the prior ignored (NG-018); the floor deficit left under autoreceptor ablation is loss only (supply ratio 1.0001), which contradicts the frozen note on C6. Process record: the first launch was stopped by the analyst after about five minutes because the matched-TH root finder omitted d (no array written or read; kept in `results/phase-0.5A3/run_attempt1_aborted/`; protocol erratum 2). Whole suite 146 of 146 at the report commit (`results/phase-0.5A3/suite_final.log`; 144 of 144 at f207b92 in `suite_post_run.log`); verification only. [Report](docs/PHASE_0_5_A3.md), [outputs](results/phase-0.5A3/run/), [post hoc outputs](results/phase-0.5A3/posthoc/), [registry](DISCOVERIES.md). Not done: any human or clinical comparison (outside project scope); a successor protocol (Stage A4), the train-interval question and noradrenaline, which wait for the owner's go-ahead; the primary literature pages, which stayed unopened; and the identifier overlap between NG-014 to NG-016 on `phase-0.5b-1` and NG-014 and NG-015 on `main`, which is unresolved because that branch is not merged. `main` was not changed by this stage.


## Phase 0.5 Stage A3 • DAT route: audit and freeze • 10 December 2026

Read-only audit of archived Stage A data and of the separately authored `phase-0.5b-1` tables (3392cd3), then a protocol freeze for NG-H4 (1c0ceea). No lesion, ablation, compensation or schedule was integrated and nothing was scored. The audit found that the DAT-only (d = 0.75) late-floor release deficit is 82% lowered synthesis and 18% higher loss fraction, with an early recycling loss in pulses 11 to 100, fade onset at pulse 220 against pulses 1664 to 1966 for TH caps of 0.5 or less, and a resting TH flux that follows the autoreceptor factor within 0.006. Stage A and the separately written atlas code agree on the pulse-1000 DAT-only ratio 0.6335. The analyst's earlier statement "recycling, not synthesis" was corrected in the audit note. The model lowers synthesis at lower DAT, whereas knockout studies are reported at search-summary level to show raised synthesis; the conflict is preserved, not reconciled. The [frozen protocol](experiments/phase05a3/PROTOCOL.md) fixes 22 scored claims with analyst priors, a decision table, feedback ablation, synthesis compensation, 22 parameter variants, acute blocks, two train intervals, recovery probes and amplitude-matched clearance. [Audit note](docs/PHASE_0_5_A3_AUDIT.md), [outputs](results/phase-0.5A3/), [registry entry NG-H4](DISCOVERIES.md). 12 new audit tests, full suite 66 of 66 before the freeze (`results/phase-0.5A3/suite_before_freeze.log`) and again at the registry commit (`results/phase-0.5A3/suite_at_registry.log`). Not done: the engine, runner and scorer, and every model run, which wait for the owner's go-ahead; any human or clinical comparison, which is outside project scope; the primary literature pages, which could not be fetched; and the identifier overlap between NG-014 to NG-016 on `phase-0.5b-1` and NG-014 and NG-015 on `main`, which is unresolved because that branch is not merged.


## Phase 0.5 Stage A • 9 December 2026

Tested the one model-addressable prediction (P3) of the owner's draft iron hypothesis. Protocol frozen at d594e8c with the hypothesis preserved verbatim, before any engine code or run; scorer and 16 gates committed at b040072 and the grid run at 24384fb. Five of six frozen predictions were not met and P6 was met; 54 of 54 tests pass (38 existing unchanged); 77 jobs ran with 0 numerical failures. A chronic TH-capacity cap lowers the onset response together with the store (onset ratio 0.81 at φ = 0.5, 0.65 at 0.25, 0.45 at 0.1), so intact onset and failed sustained output did not dissociate through TH capacity alone; the extension with activity-dependent TH activation made TH limiting under sustained drive but not without the same onset cost. A 25% DAT cut gave the only onset-intact (0.88) pulse-train waning, R₁₈₀₀ = 0.75, though not the full signature. Two frozen measures failed on the observable: half-excess clearance time tracks pulse amplitude as peak^0.81, and extracellular retention departs from store-based retention by up to 0.12. NG-H3 is falsified for the uncompensated variant only. The compensated variant the draft describes is untested and is proposed as Stage A2, not frozen. Gate erratum recorded. Runs used Python 3.13.18, not the 3.12 pin. No iron, development, noradrenaline or biological data entered. See the [report](docs/PHASE_0_5.md) and [reproduction guide](experiments/phase05/README.md).


## Phase 0.4 • 7 December 2026

Protocol frozen at af8caa6 with a derivation before any run. The store is pinned to cytosolic dopamine by the vesicular balance, and total dopamine is set by synthesis, so no concentration-dependent loss term can invert the store's direction. Confirmed: P1 met, no exponent up to 4 inverts it; P2 met, switching autoreceptor feedback off removes 97.54% of the excess, with synthesis rising 3.2-fold from 1x to 3x capacity when the feedback is on and staying flat when it is off; P3 not met, none of 30 configurations flips the sign; P5 met, recycling holds at 70x to 176x across the grid. NG-011 is retracted: the comparison used whole-tissue dopamine, which in the DAT-tg line is dominated by 30-36% neuron loss, while the model describes one terminal; corrected per terminal the direction agrees and about a 20% magnitude gap remains, with the reported VMAT2 reduction unmodelled. NG-013 records the scope limit. All 38 tests pass; extension defaults reproduce the reference. See the [report](docs/PHASE_0_4.md).


## Phase 0.3 • 7 December 2026

The reconstruction reproduces all four vesicular store values Best states for the Figure 7 genotypes, worst relative deviation 0.489%, bounded by the paper's printed precision. This needs no digitization or drive calibration and is the strongest reproduction test available, so the reconstruction is faithful. Separately, the reference model's store rises monotonically with transporter capacity, while measurement shows tissue dopamine falls above wild type in DAT-overexpressing mice; the same pairing of faster uptake with smaller stores is reported in the spontaneously hypertensive rat. That is an open model limitation above wild-type capacity (NG-011). Every transport perturbation run in this project lowered DAT capacity, the direction where the model agrees, so the Phase 0.2C-2 recycling results stand. The Phase 0.2C-2 peak-ratio failure claim is retracted and replaced. See the [report](docs/PHASE_0_3.md).


## Phase 0.2C-2 • 6 December 2026

Protocol frozen at 2700d7d before any run. Sixteen 1,000-pulse trains applied an acute reuptake reduction to the 0.2C-1 turnover pair; the unblocked runs recover the archived control to 8.0e-11 uM-equivalent. Three of four frozen predictions were met and P4 was not, which makes the gap compression a floor effect rather than a differential correction. Over a train the terminal recaptures about 95% of what it releases and synthesises under 1%, so sustained output is set by recycling on this timescale. Reduced reuptake raises early extracellular peaks, lowers late output past a crossover, and reverses the sign of the turnover contrast. Capacity scaling and competitive Km raising are not interchangeable. All 38 tests passed locally. See the [scientific report](docs/PHASE_0_2C_2.md) and [reproduction guide](experiments/phase02c2/README.md). Independent biological validation remains open and the reference model's own DAT-overexpression and timing failures are unresolved.


## Phase 0.2C-1 • 6 December 2026

Started at f8f90a7. Preregistration and 25 baseline tests at c967a7f; 8,000 pulses and held-over control at 5f3992c; independent budgets, scores and interventions at 6b0e201; long rest, flux clamps and regression tests at 338e4a3. All 28 final tests passed locally. See the [scientific report](docs/PHASE_0_2C_1.md) and [reproduction guide](experiments/phase02c1/README.md). Short-interval release ordering reverses at pulse 904. Two forced-flux experiments reached the domain boundary; late effects remain unknown. A calibrated mapping and independent biological validation remain outstanding.


## Phase 0.2A • protocol freeze
Recovery controls executed. A fixed 5 µM deficit retains large one-at-a-time effects. Matching resting storage through compensated leak largely removes them. The separately named instantaneous H1 equation is now executable; its parameter remains unfitted.
Figure 7 reconstruction executed. Independent WT drive factors are 0.558939 (B) and 0.555080 (C). Cross-panel and four-genotype scores, raster diagnostics, log sensitivities and both Km interpretations for D are in results/phase-0.2A. Physical origin remains unidentified.

Verified main at fd62311. All 16 pre-existing tests passed in the current environment. Starting source hashes, dependency versions and actual stdout are in results/phase-0.2A. Measurement mappings and H1 predictions are frozen in experiments/phase02a/PREREGISTRATION.md. The separate external_reference.csv now records the unchanged-model score. Published electrical stimulus and tissue normalization do not identify k; no fit is authorized by the measurement protocol.

## Phase 0.1 · December 5, 2026

The Phase 0 reference is tagged as [phase-0-reference](https://github.com/noganslogan/Neurogenesis/releases/tag/phase-0-reference) at commit 05b742bf1a5469d0fc60adbc29703a3d2f436369. The tag is published as an archival pre-release through GitHub. The original model, parameters, tests, evidence and original run files remain byte-identical. The first checkpoint and file inventory are preserved at that tag and retained below.

| Completed | Evidence |
|---|---|
| Scientific infrastructure | [README](README.md), [AGENTS](AGENTS.md), [scientific charter](SCIENTIFIC_CHARTER.md), [roadmap](ROADMAP.md), [equations](docs/MODEL.md), [rights and license recommendation](docs/REDISTRIBUTION.md) |
| Executed tests | 12/12 baseline, 16/16 expanded local suite. GitHub Actions run 47533281488 executed 16/16 with a preserved artifact. [Actual logs](results/phase-0.1/verification/) |
| Numerical reproduction | Fresh Figures 1–11 runs and archived CVODE SBML audit, with [new outputs](results/phase-0.1/) and [manifests](manifests/) |
| Discrepancy investigation | 300/150 ms Figure 7 experiments, KO balance, time-axis raster diagnostic, SBML expression probe, and normalized volume scenarios |
| Sensitivity and uncertainty | 39 inputs, eight outcomes, 12 interaction pairs, 96 reproducible joint samples and separate assay endpoints |
| Independent validation preparation | [Dataset inventory](docs/VALIDATION.md) and unfitted West 2024 mouse dlCPu uptake comparison, six animals per sex |

Figure 7B WT is 5.178 µM at 300 ms and 2.690 µM at 150 ms versus 2.736 µM digitized. Figure 7C still disagrees at both widths. The reconstructed DAT-null/WT ratio is 13.78 versus approximately 10 stated for the publication's model. The SBML VMAT operator and native units remain different from the printed reference. Original MATLAB, exact driving protocol and original cofactors remain unverified. Effective geometry and sensor scale require external information. The independent uptake pilot compares reported estimates and is insufficient for full-transient biological validation. The software license is recommended pending owner adoption. See the [full Phase 0.1 report](docs/PHASE_0_1.md).

## Historical Phase 0 record


This snapshot preserves the existing Best, Nijhout & Reed (2009) reconstruction. The project was recovered from the working directory before further scientific work. There were 40 substantive files and six generated Python bytecode files. The six cache files are included in the ZIP only. The directory had no Git history when recovered.

## Completed work

- The nine-state Python model, protocols, numerical checks, plot generation, figure digitization and independent SBML audit are present. The environment is described in two requirements files and the historical run record.
- The archived evidence includes the publication PDF, unmodified BioModels MODEL1502230000 revision 2 SBML, 104 bibliographic records, 39 model parameters or inputs, nine state definitions, 28 study-context records, ten figure-protocol entries, twelve unresolved entries and 365 figure readings.
- The 20 result files include ten PNGs spanning Figures 1–11, 34,389 plotted trace rows, 56 comparison metrics, 390 pointwise errors, 23 curve scores, 26 numerical checks/sensitivity rows, a run manifest, the SBML diagnostics, a 101-row unmodified SBML trajectory, 18 SBML expression comparisons and the historical test log.

## Reproduction status

All seven printed Figure 1 concentrations round to the published values in this reconstruction. For wild type, the TH-block half-time was 159.565 min versus 160 min, and the half-excess clearance time was 0.067045 s versus 0.067 s. DAT knockout gave approximately 36.95 min and 6.10 s, respectively. The conserved pterin total was inferred from the rounded figure. The two fixed redox cofactors were supplied by Yao and Kim (2025). These are conditional numerical reproduction results. Independent biological validation remains open.

Figure 7B remains discrepant. The WT peak was 5.177505 µM vs approximately 2.736111 µM digitized from the plotted curve, a difference of +2.441394 µM (+89.23%). The independent tight Radau peak differed from the Python BDF peak by about 0.000000038 µM. The experimental protocol interpretation remains open. Results include alternative Figure 7D scenarios and the separate Fig 4 drive sensitivity.

## Test and provenance history

The saved results/tests.txt documents the earlier 11-test run with one failure from a tiny negative L-DOPA concentration during complete TH blockade. The earlier session subsequently integrated log L-DOPA for that protocol, added an analytical test and executed 12 tests successfully. The successful output went to the terminal. The old failure log is deliberately preserved. No tests or simulations were rerun to create this snapshot.

The prior results/run.json fingerprints its own run. The parameter evidence text and SBML audit tool have changed since that manifest. The snapshot hashes below identify the files actually delivered. The working directory contains the two original downloaded scientific artifacts. Earlier temporary PDF extracts, working figure crops and downloaded dependency wheels were outside the project and were unavailable at recovery.

## Work remaining

The original 2009 MATLAB files and numerical traces have not been recovered. The archived SBML has distinct transport kinetics, cofactor initialization and declared concentration units. It cannot serve as a reference for the entire time course. Figure-derived targets have finite resolution. Some primary assay attributions are still unresolved. See evidence/unresolved.tsv, evidence/studies.tsv, results/curve_scores.csv and results/sbml_audit.json.

The scientific charter, permanent AGENTS.md, mathematical model narrative, consolidated discrepancy report, roadmap, release license and CI workflow were still outstanding at this checkpoint. The docs and .github/workflows directories were empty. This checkpoint adds only preservation metadata. Resume from these files without regenerating or overwriting the historical outputs.

## File inventory

SHA-256 covers every pre-existing source, research and result file. Generated bytecode is excluded from the scientific inventory.

| Path | Bytes | SHA-256 |
|---|---:|---|
| .gitignore | 49 | 4c6431068cb8907928b159cd5ea719bea22f0e57118c3946781a0e1eb88a32e9 |
| evidence/Best2009.pdf | 1976244 | 90ba1221d2e5a7b1f98e5a7f4d941fb3eb63b127131b83dd98f22fb222f75f28 |
| evidence/MODEL1502230000_url.xml | 60134 | ba0c03d504047bed845cc00516a89d7294b30846fc23a1bf117dd04918b1856f |
| evidence/bibliography.csv | 23182 | 5723a2004f29c7a198872631ad7dab7e7a9b1849bd12f82e508dc02f345cab2f |
| evidence/figure_readings.csv | 19530 | 4a89674ffcb518cd8fd55b036fcedb67d86107950e79c4b15075c1cd23789b9b |
| evidence/protocols.tsv | 1620 | bd4e5bad726707224e259d6f56645212b956be997fbb9077befb803817576016 |
| evidence/studies.tsv | 5815 | fa74d5959e0f458336a12578787173328fe38fd3c9a7dd188158c1a5d23c7119 |
| evidence/unresolved.tsv | 1733 | f5213ca2bed5c2a65abf4731fda01dc687da83d202316941867fd020cec14f0f |
| neurogenesis/__init__.py | 72 | 5d77d2871a1f2206da45841daa98457402c30c8fcc9f163557377a96de773498 |
| neurogenesis/checks.py | 3898 | 8b97c0d4e2f0e61020b059eaa8b1a4b8cf04f6d10592434efbac5a61ceda37dd |
| neurogenesis/data/parameters.tsv | 5879 | 6a8e61cf2339e35017ed681b61c305eef0c02a3677c2065b6a63e620fe9b5b9a |
| neurogenesis/data/states.tsv | 590 | 79fb1e84f5d860e78a5bdd654814830ba30d4237f3871db0b188bc0e04a87dde |
| neurogenesis/model.py | 3811 | 573b95d33214384430dd074742dad867737f9138a1c75dfb9844107c8e68cb74 |
| neurogenesis/protocols.py | 4066 | 4afe42e62087f1a12c7c1b6e3c7486dfb1ef6b81b34f0f09197a7751ec65090f |
| neurogenesis/reproduce.py | 13671 | 6360b6a96b42860f635a65f86bae6b63ac260c9fe29c29653ef7273e0f3382ce |
| requirements-audit.txt | 80 | 69c5ccd05cb76b2837701b83cc267cc93ef1718d67e2bbfd3245e67ac9928de6 |
| requirements.txt | 46 | 815360a00e0e1d7a128cade3de11b66d3fe997cbd6e2c69f8081eb9bc8b88197 |
| results/curve_errors.csv | 37175 | f8b5470dc881e3037da0b567831069ce4be03e4bbfdb106bca4051d5e2e79f75 |
| results/curve_scores.csv | 1783 | 1581113e339cca17a35e52ef08601e79e46d99071fb95ff51d00b40f68139369 |
| results/fig01_equilibrium.png | 58551 | 12c9f10f381d7be51ba61c218acc3d39c0bc7e3dfc83244fc10368e8dce20c4b |
| results/fig02_kinetics.png | 68164 | b32c6f7284e892c9e8ad29f508b4f416f55b9616b2c589ece82ac19406e8cd13 |
| results/fig03_meals.png | 169431 | 34c9726b9ceff3456fb707bb59d454a2306cf4ab5a69728fa8ca8e2407e52a2a |
| results/fig04_stimulation.png | 52750 | 6a177fe7a886c863cb77e2ea256eb512f711f029711f2dd94fe0786771052111 |
| results/fig05_06_decay.png | 99491 | 64344c532726c375586c7d06ec9e9bc3216cab6a72fa94a5e163959984bb1432 |
| results/fig07_DAT_pulses.png | 208960 | c7b210a1f0cf664bb2bfbddadc2c735f55b97f9e5cf5cf07bb21d408e015dd8b |
| results/fig08_limits.png | 81933 | 6d9a109278004878da90876ccd6080e875023ce9980a5e3d8212dfe7d3fd3abc |
| results/fig09_feedback.png | 109372 | 2d843595f436bba22e8f8abaa48e12b840ef20aa3c1cfac5405c60627882402e |
| results/fig10_spikes.png | 80719 | d2baa96242cc37c85bc7b5da71d4413ec15d8dc7cfc59c81f77af558e5c2ed4f |
| results/fig11_habituation.png | 60432 | 5453eae661359a7773b159c9856f757f429a3598cc6771ec0daceddbe28bd992 |
| results/metrics.csv | 6256 | 35f50ccc820f05db0c17076e0f7f1da28418861e035cea579d835db61b7a7e1c |
| results/numerics.csv | 1636 | dd3598b32b58f0fd00a6f570f5876106d89eee1c15c172dc3864971729ec7797 |
| results/run.json | 1788 | 3d695f3796c2fb30062307e323e93e678a83f9930d9bcc5c52f16b3da0c44060 |
| results/sbml_audit.json | 23564 | cb0f496286742fbff52726ab312d1859079c1aaabeb2d5c011204b9acbb5eb48 |
| results/sbml_expression_probe.csv | 1185 | f44d34b5905139ba735e8f0bb3aecae734aba632273ad8a9186fdaf32bb22fe1 |
| results/sbml_unmodified.csv | 30173 | 5b19e121856b957a37b231afa6890c0af249665fa7b1cf527e54dd065681d404 |
| results/tests.txt | 1892 | 783473d78055a3b940f98b84171778fd0a88060c4c47b1fc00de4a918e92b40d |
| results/traces.csv | 1933755 | 2ecd32201091136b72dff07710e6feb7f137aa1baffc214e8b2e100ea5c595fc |
| tests/test_model.py | 6445 | f708bd576eb73e9b13ced8a9fda9fc2cca6568890c19cd625c9afa1aa6f9bbbd |
| tools/audit_sbml.py | 3501 | 1326132ad6b1675dc5004561e7c1160feff3ebdf0341ca189fbe46f15d351898 |
| tools/digitize.py | 4620 | c6534072cf0900a373f24e4a8d9cb1d88bd83d292659e8404149119b266ed5b0 |

### Phase 0.2A verification note

The first expanded run exposed a false assumption that a controlled vesicular deficit returned exactly to baseline at 24 h. Its actual overshoot was 0.00138% of the deficit. The corrected finite-time test compares the archived BDF endpoint with a separate Radau integration. Both logs are retained. The scenario driver records residual failures separately so one unresolved equilibrium does not censor other experiments.

### Phase 0.2A final record

The [phase report](docs/PHASE_0_2A.md) records the completed experiments and negative NG-H1 decision. The reference equations, parameters and historical outputs are preserved. See [the registry](DISCOVERIES.md), [reproduction commands](experiments/phase02a/README.md), [outputs](results/phase-0.2A/) and [source/output manifest](manifests/phase02a-sha256.txt). No biological fit or independent transient validation was established.

## Phase 0.2B release dynamics

Starting SHA 66d188a verified. Protocol freeze b62ea55 precedes the A–F calculations at 8d8167c. Baseline suite passed 21/21. The standalone DARELA SUR example and sensitivity analyses are separate from biological validation.

Phase 0.2B completed its controlled reference experiments, four H2 registry entries, detector and sensitivity analyses, source-clamp controls, standalone SUR implementation comparison and external timing pilot. Expanded tests passed 25/25 locally. The [scientific report](docs/PHASE_0_2B.md), [evidence review](docs/PHASE_0_2B_EVIDENCE.md), [commands](experiments/phase02b/README.md) and [numerical archive](results/phase-0.2B/) preserve results. Absolute optical calibration, electrical-to-release mapping, spatial geometry, raw matched FSCV traces and direct fusion measurements remain open.

Post-score normalization audit: D's 2.31-fold onset flux difference represents a change in amount per unit time with nearly identical pulse shape. Both extreme cases delivered half their own pulse amount at about 147.2 ms. The mathematical derivation and matched-dynamics plot are in the phase report.
