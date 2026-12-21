# The unchanged reference cannot show repeated-stimulation facilitation, a fitted two-state exocytotic extension can, and a DAT-capacity insufficiency alone met none of the four endpoints in the primary cell

10 December 2026. Phase 0.6 sets the nine-state dopamine-terminal model (Best, Nijhout and Reed 2009 equations, unchanged) against the repeated-stimulation values printed in one independent study of iron-deficient PC12 cells, Wang, Gu and Ewing 2022 ([PMC9315038](https://pmc.ncbi.nlm.nih.gov/articles/PMC9315038/)), and compares competing mechanisms for them. The [protocol](../experiments/phase06/PROTOCOL.md) was frozen at 03d8008 before any benchmark schedule was integrated, with two dated errata (section 3). The frozen grid ran once at 4fcb9c5 (406.6 s, 414 arm cells, 0 numerical failures). Its raw outputs and gates were committed at 6aa0e0b before anything was scored, and the scorer ran once, its outputs committed at 0e707cd before they were inspected: 6154 claim rows and 80 surprise-rule cells. Post hoc analyses, figures and report tables are at 8bf22a0 and later and are labelled as such.

Everything here is a property of the reference equations, of parameter-only arms and of one labelled extension, compared with summary statistics of one cell line from one laboratory. Agreement can reach **benchmark agreement** (a claim the arm was fitted to) or **mechanistic compatibility** (a held-out claim met) and no more. It is not independent biological validation. The model has no iron: the "iron-deficient" and "iron-replete" conditions are parameter sets chosen by each arm. The benchmark's cells are reported to lack a dopamine transporter (search-summary level, primary papers unread), so a negative result on the DAT arm is not a test of dopamine terminals. The paper's Supporting Information, the bar values of its figures and its cited references were not read ([evidence record](PHASE_0_6_EVIDENCE.md), section 1). The hypothesis tested, Developmental Dopamine Recycling Insufficiency (DDRI), was proposed by Noah Logan and is registered as NG-H5; it is an unvalidated mechanistic hypothesis. No clinical, human or ADHD comparison was made, because AGENTS.md puts clinical applicability outside project scope.

Sections 4 to 8 report frozen verdicts. Section 9 is post hoc, written after the verdicts were read, and changes none of them. Section 10 weighs the evidence for and against DDRI, section 12 lists the limits, section 13 names the experiment that would best separate the surviving mechanisms and section 14 gives the commands and hashes.

## Executive summary (plain English)

**What was tested.** The unchanged model and 67 variants of it were each asked to reproduce four things the benchmark reports: the control cells' fraction of release rises over four stimulations (E1), the iron-deficient cells' falls (E2), the iron-deficient store stays near its starting value (E3), and repletion restores the fraction only partly (E4). The variants change the dopamine transporter (DAT), tyrosine hydroxylase (TH) and its autoreceptor feedback, or vesicular loading, or add a labelled two-state exocytotic extension (a fusion-pore state and a releasable-vesicle availability state), or combine these. Each variant had a small, fixed set of calibration targets. Every other claim was scored against a band frozen before any run, and claims an arm was fitted to are marked so they cannot be mistaken for predictions.

1. **Did Neurogenesis reproduce the observations?** Not with the unchanged equations. Release in the model is proportional to the vesicular store, so the share of the store released in a stimulation hardly moves: the control goes from 36.3% to 36.6% over four stimulations (F4/F1 = 1.008) where the paper has 56% to 87% (F4/F1 = 1.55; frozen band 1.40 to 1.71). No change to DAT, TH, the autoreceptor or vesicular loading alters that: in 228 reference-structure arm-cells at their calibrated drive F4/F1 of every condition stayed between 1.0005 and 1.014, and over all 6840 condition-by-drive rows between 1.000005 and 1.088. The unchanged model meets only the store depletion its drive was fitted to (K6) and the structural claim that its fraction does not move (K13). The extension, fitted to the two printed F4/F1 ratios and the three printed first-stimulation fractions, matches them by construction (benchmark agreement). It also meets claims it was not fitted to: stores preserved in the iron-deficient and repleted groups (K7, K7R), a signature index below 0.84 (K8) and, where availability is a state, fewer events per vesicle on repetition (K12). It misses the higher resting content (K1) unless a store-raising lesion is added, and in the arms with availability it misses the direction of fractional store loss (K6c).
2. **Which mechanism best explained them?** None alone, and the ranking depends on how fitted parameters are priced. Only arms with the exocytotic extension met E1, E2 and E4. Combined with a store-raising TH or loading lesion (to match the resting content) they met 13 of 14 claims with 8 fitted parameters (only K6c missed). They lead when a fitted parameter costs 0 to 0.5 of a claim. When it costs a full claim, single-parameter reference arms (loading, synthesis, DAT gain) lead with 6 against 5. The frozen verdict is "not distinguished within 0.5 claims at lambda 1", and the leading class changes with the price, so no class is robustly best.
3. **Was DAT dysfunction sufficient?** No. DAT-capacity reductions alone met none of E1, E2 and E4 in any of the six applicability cells. They met E3 only at bath variants with faster extracellular clearance (×10: ×0.75; ×100: ×0.25 to ×0.75) and, post hoc, on a finer drive grid for mild lesions. At the primary bath only DAT over-expression (×1.25, ×1.5) met E3, and an over-expressed transporter is not an insufficiency. DAT was never necessary: in none of 10 pairs of arms that differ only by a DAT lesion did the DAT arm meet more claims (9 pairs equal, 1 pair one claim fewer).
4. **Did vesicular loading or exocytotic dysfunction explain better?** The exocytotic extension met more claims (12 of 14, all four endpoints) than the best loading arm (9 of 13, E3 only). That is a fitted arm against arms that were not fitted to E1, E2 and E4, so it shows what the reference structure cannot represent, not that the extension is right. Loading and synthesis lesions do one thing the extension alone cannot: they set the resting content, and they predict that a lesion which lowers the store makes it fall more slowly in relative terms (K6c 1.02 to 1.26), which is the direction of the printed result (iron-deficient content unaffected while control content declines). DAT lesions predict the opposite direction (0.68 to 0.96).
5. **What persisted after simulated restoration?** In the model nothing persists by itself. Complete persistence of any component, and a lag in the recovery of states of up to 24 h, never gave the printed partial restoration (F4 of the repleted group at 0.655 of control): normalizing everything gave 0.99 and leaving the exocytotic component lesioned gave 0.43. Only a slow graded recovery of the parameters themselves (a first-order lag on every parameter value with a time constant of 48 or 96 h over the paper's 24 h repletion; in the extension arms the exocytotic parameters carry the per-event fractions) did, in 15 extension arms. This describes model parameters. It does not mean protein damage, a critical window or permanence.
6. **What was unexpected?** (a) The iron-deficient store claim K7 failed in 26 reference-structure arms because the control's calibrated store depletion (V4/V1 = 0.759) landed below the claim's band floor (0.77); on a finer drive grid (post hoc) it holds for 22 of the 37 single-lesion reference arms against 15 at the frozen drive, so that verdict depends on grid resolution. (b) Lowering the store with a loading or synthesis lesion makes it fall more slowly in relative terms, because the refill is saturable (an extension of NG-017). (c) Availability depletion collapses gross release without changing the per-event fraction (K8 met by three arms with prior 0.10). (d) Post hoc: a synthesis boost that restores the resting store hides a DAT lesion at rest and in the first stimulation, but the fourth stimulation still releases 18 to 20% less for a lesion of half capacity.
7. **What does this imply for DDRI?** The DAT-capacity operationalization is not supported as a sufficient explanation of this benchmark and is not falsified by it. The registry status stays "Unvalidated mechanistic hypothesis", decision row (iii), partly compatible: DAT-containing arms meet all four endpoints only together with the exocytotic extension, and then DAT is not needed. One part of DDRI survives as an in-model statement, that compensatory synthesis can hide a DAT lesion until stimulation is repeated. One part points the other way: a DAT lesion lowers the store and speeds its fractional loss, whereas the paper reports iron-deficient content higher than control and preserved on repetition (the only one of the 67 arms that matches both printed content results is a DAT over-expression, not a reduction). The cells are reported to lack the transporter, so these statements concern the model and the benchmark, not dopamine terminals.
8. **Which independent experiment would best distinguish the surviving mechanisms?** Repeat the paper's repeated-stimulation protocol at several onset-to-onset intervals (30 s to 16 min) in control, iron-deficient and iron-repleted cells, reading per-event fraction, per-vesicle content (from separate cells at each stimulation number), events per cell and spike shape. A pore-type mechanism predicts that the iron-deficient F4/F1 climbs toward 1 as the interval grows (0.53 to 0.99 for a 300 s pore time constant), an availability mechanism predicts event counts that recover with the interval, and every reference-structure mechanism predicts F4/F1 near 1 at every interval. Section 13 gives the design, with a pore-stabilizing and a DAT-blocking arm.

**What this does not say.** It does not say iron deficiency acts through the fusion pore, that DDRI is wrong, that PC12 cells model dopamine terminals, or anything about any person. The extension's agreement with E1, E2 and E4 is fitted, so it is not evidence for the pore state beyond showing that the reference structure needs a state of this kind to represent the published per-event fractions. The benchmark data are printed means with an undefined plus/minus, and partly unread.

## 1. What kind of result each finding is

| Class | Items | Basis |
|---|---|---|
| Established literature, not produced here | The paper's printed fractions of release, content and event directions; its proposed mechanisms (a less stable fusion pore, fewer releasable vesicles, raised TH, fewer vesicles); the Best (2009) equations; Michaelis-Menten kinetics | [Evidence record](PHASE_0_6_EVIDENCE.md), sections 3 and 4; earlier phase reports |
| Reproduced computational findings | The pool fraction released is nearly independent of the store in the reference structure (NG-019); a store-lowering loading or synthesis lesion depletes less in relative terms while a DAT lesion depletes more (NG-020, extending NG-017); the two exocytotic states are separately needed for the benchmark's claims (NG-022); the K7 verdict depends on drive-grid resolution (NG-023); rescue degeneracy of DAT with loading or synthesis (NG-026); the numerical gates | Sections 3 to 8 and 9; verification, not biology |
| Candidate novel predictions, untested | Synthesis compensation hides a DAT lesion until stimulation is repeated (NG-021); a slow graded recovery of the arm's parameter values (a time constant of 48 h or more over the 24 h repletion) reproduces partial restoration (NG-024); the interval dependence separates the pore and availability time constants (NG-025) | Post hoc or scenario results inside the model; sections 6, 9 and 13 |
| Independently supported mechanisms | None | No arm's agreement with a benchmark endpoint is independent of the fit: E1, E2 and E4 are fitted for arms with a pore state, and arms without one never reach them |

## 2. Design as frozen

### 2.1 Arms, endpoints and claim classes

| Group | Arms | What changes (parameter-only unless stated) | Fitted per arm |
|---|---|---|---|
| C1 DAT capacity | 8: `dat_v` × 0.75, 0.6, 0.5, 0.4, 0.25 (insufficiency) and × 1.25, 1.5 (gain sensitivities), and `dat@A`; `dat@P` is recorded as unreachable | `dat_v` multiplied | drive m, r\*, one severity |
| C2 synthesis | 13: `th_v` × 6, autoreceptor half-point `auto_ref` × 4, store-setter solves `th@P`, `th@A`, `auto@P` (`auto@A` unreachable) | `th_v`, `auto_ref` | m, r\*, solve |
| C3 vesicular loading | 16: `mat_v` × 4, `mat_k` × 3, `leak` × 3, and store-setter solves at the P and A targets | `mat_v`, `mat_k`, `leak` | m, r\*, solve |
| C4 exocytotic extension | 17 in four sub-arms: a hazard (κ_h), b pore only, c availability only, d pore with availability | two states added outside the reference equations (2.2) | pore rates ε_C and ε_I, three onset fractions x₀, m, r\* |
| C5 combinations | 12: DAT ×0.75 or ×0.5 with a TH or VMAT store-setter solve (4), DAT with the extension (2), a setter with the extension (2), all three (4) | as above | as above, plus a DAT severity and a solve |

Endpoints of the request: **E1 = K4** (control F4/F1), **E2 = K5** (iron-deficient F4/F1), **E3 = K7** (iron-deficient V4⁻/V1⁻, the store at the onset of the fourth stimulation over that at the first), **E4 = K9 and K10** (iron-replete F4 against control, and iron-replete F4/F1). Each of 17 claims has a class by arm that fixes whether it enters the held-out score:

| Claim | Quantity | Class by arm |
|---|---|---|
| K1, K1A | resting store I/C, content mapping P (per vesicle, 1.2485) or A (aggregate, 0.5618) | FIT where a store-setter solves the target, else HELD |
| K2, K3 | F1 ratios I/C and R/C | HELD for reference arms, FIT for extension arms (onset fractions) |
| K4, K5 | F4/F1 of control, of iron deficient | HELD for reference arms and sub-arms a, c; **FIT for b, d** |
| K6 | control V4⁻/V1⁻ | FIT for every arm (the drive m is calibrated on it) |
| K6c | V4⁻/V1⁻ of I over that of C | HELD |
| K7, K7R | iron-deficient, iron-replete V4⁻/V1⁻ | HELD |
| K8 | signature index S = (G4/G1)/(V4⁻/V1⁻) of I | HELD for reference arms and a, c; DERIVED for b, d |
| K9, K10, K11, K11A | restoration claims at the fitted fraction r\* | FIT |
| K12 | events per vesicle fall (E4/E1) in C, I and R | HELD, extension arms only |
| K13 | F4/F1 within 0.9 to 1.1 in every condition | structural, reference arms only, not in totals |

So for the extension arms three of the four endpoints are fitted by construction (E1, E2 and E4) and only E3 is held out. Bands are the printed point ± 2 SE under the lenient reading (the plus/minus read as a standard error) and are narrower under the strict reading (a standard deviation of 19 cells, "SD19"); both are scored and the strict reading is reported beside the primary one. Calibration overlap with the benchmark: none in the reference model, but the analyst knew the four endpoint directions from the request, so they are not blind predictions.

### 2.2 Equations and conventions for what is new

Concentration versus amount: every dopamine state is a concentration in µM of one effective terminal's normalized common volume (the reference model's convention), so an amount transferred from one compartment to another is the same number of µM-equivalent at weight 1 in both. Flux basis: per hour, in µM-equivalent of that volume (the engine divides by 3600 for per-second integration).

The reference store obeys `dV/dt = R − leak·V − fire·V`, with R = `mat_v`·C/(`mat_k` + C) the loading flux from cytosolic dopamine C, `leak` = 40 h⁻¹ and `fire` = 1 h⁻¹ at rest, so at rest R₀ = (leak + fire₀)·V₀. During a window the arm sets fire = m·fire₀. Holding R at R₀ over the 5 s window (T = 1/720 h), with k = leak + m·fire₀,

```
V(t) = R₀/k + (V⁻ − R₀/k) e^(−k t)                       store during the window
G    = (m − 1) fire₀ ∫₀ᵀ V dt                             evoked gross release (the resting part is not counted)
F    = G/V⁻ = (m − 1) fire₀ [ρ T + (1 − ρ)(1 − e^(−kT))/k],   ρ = R₀ / (k V⁻)
```

The store enters F only through ρ. At the first onset ρ₁ = (leak + fire₀)/(leak + m·fire₀), the same for every arm that does not change `leak`, so the pool fraction does not depend on the resting store. As the store falls ρ rises slightly: F4/F1 − 1 ≈ (∂F/∂ρ)(ρ₄ − ρ₁)/F1. At m = 320 this gives 1.0095 against the model's 1.0076 (table T01b, section 4). To raise F by the paper's factor 1.55 the closed form needs ρ₄ = 2.2, a store at the fourth onset of 0.051 of the first, against the printed control content of at least 0.66 after three stimulations (derived row D22). This is the algebra behind K13 and the audit's statements S1 and S2 ([audit](PHASE_0_6_AUDIT.md) section 1).

The extension adds two dimensionless states and carries no dopamine:

```
f = 1/(1 + exp(−x))                       pore opening (fraction of content released per event)
h = (m − 1) fire₀/(3600 × 0.56)  per second   event hazard per releasable vesicle during stimulation (fire₀ = 1 h⁻¹, so (m − 1)/(3600 × 0.56); × κ_h in the iron-deficient group of sub-arm a)
dρ/dt = −q·s·h·ρ + (1 − ρ)/τ_p            releasable fraction; q = 1 where availability is dynamic
dx/dt = ε·s − (x − x₀)/τ_s                pore log-odds; s = 1 during the 5 s window
fire(t) = fire₀ + 3600·s·h·ρ·f   per hour  replaces the constant fire in the reference release term
Ē_n = ∫ s·h·ρ dt over window n            events per vesicle (K12, E4/E1)
F_n = ∫ s·h·ρ·f dt / Ē_n                  event-weighted per-event fraction
```

Weighted balance: the transfer V → E is the same amount at weight 1, so d(C + V + E)/dt is unchanged and the total-dopamine balance error per integration segment is checked against 1e-6 µM-equivalent (section 3). At ρ = 1 and f = 0.56 the release rate equals m·fire₀, the reference arm's. Only the product h·ρ·f enters the nine equations (gate 3b), so the hazard and the pore fraction are not separately identifiable from release alone; the events per vesicle Ē_n break that tie and are the reason K12 can separate the sub-arms. Grids and bounds (τ_s = 300 or 1800 s, τ_p = 900, 3600 or 14400 s, r\* = 0.25, 0.5 or 0.75, m = 20 to 640 in factors of two) are conventions listed with their evidence class in [protocol_inputs.tsv](../evidence/phase06/protocol_inputs.tsv).

## 3. Numerical verification

Verification supports numerical claims only. Thirteen gates were run and logged before any claim was scored ([gates.json](../results/phase-0.6/run/gates.json), [run_stdout.log](../results/phase-0.6/run_stdout.log)).

| Gate | Check | Measured | Tolerance used | Passed | Passed at the frozen tolerance |
|---|---|---|---|---|---|
| 8 | scorer tests on synthetic arrays passed | 0 | 0 | yes | yes |
| 1a | control equilibrium of bath x1 equals the reference on all nine states (max abs, uM) | 0 | 1e-06 | yes | yes |
| 2a | reduction identity: wrapper at q = 0, eps = 0 equals the reference arm (max rel) | 1.93e-10 | 1e-09 | yes | yes |
| 2b | first window equals Stage A advance on the control (max rel, V_end and evoked gross) | 1.37e-09 | 1e-08 | yes | NO |
| 3a | S1: frozen-refill store equals exp(-integral of fire), reference and extension (max rel) | 3.7e-10 | 1e-09 | yes | yes |
| 3b | S4: equal (hazard x fraction) products give equal right-hand sides and trajectories | {"trajectory": 8.638891566688606e-11, "rhs": 2.4837150351503926e-16} | {"trajectory": 1e-08, "rhs": 1e-14} | yes | NO |
| 1b | every equilibrium used by 10860 runs has absolute rate residual below 1e-8 uM/h | 9.99e-09 | 1e-08 | yes | yes |
| 4 | two-state subsystem, closed form against ODE, 840 distinct conditions (max rel) | 8.65e-12 | 1e-08 | yes | yes |
| 5 | calibrations meet their targets; 4020 extension conditions, 0 unreachable | {"store": 1.199040866595169e-14, "extension": 7.682743330406083e-14} | {"store": 1e-06, "extension": 1e-09} | yes | yes |
| 6-Radau | Radau replay at m_cal agrees with LSODA on V_n, G_n, F_n (67 arms, max rel) | 2.8e-09 | 1e-05 | yes | yes |
| 6-BDF | BDF replay at m_cal agrees with LSODA on V_n, G_n, F_n (67 arms, max rel) | 3.46e-08 | 1e-05 | yes | yes |
| 6-DOP853 | DOP853 replay at m_cal agrees with LSODA on V_n, G_n, F_n (7 arms, max rel) | 1.95e-09 | 1e-05 | yes | yes |
| 7 | tolerance replay at rtol 2e-11 agrees (8 arms, max rel) | 2.25e-09 | 1e-07 | yes | yes |

* **Gate 8's measured value is an exit status.** Its label in `gates.json` reads "scorer tests on synthetic arrays passed"; the measured 0 is the exit status of the 28 synthetic-array scorer tests that gate 8 runs ([gate8_scorer_tests.log](../results/phase-0.6/run/gate8_scorer_tests.log): "Ran 28 tests", "OK"), not a count of passes.
* **Numerical failures: 0.** Over all 43440 stored segments the largest total-dopamine balance error is 4.5e-12 µM-equivalent (limit 1e-6), the lowest state value is 1.1e-4 µM (limit −1e-9), and `failures.csv` holds no row. Solver LSODA, rtol 2e-9, atol 1e-12, no random numbers, Python 3.13.18, numpy 2.3.5, scipy 1.17.0 ([run_manifest.json](../results/phase-0.6/run/run_manifest.json)).
* **Two gates fail at the tolerance frozen at 03d8008 and pass at the tolerance set before the run by Erratum 1** (4fcb9c5): 2b measured 1.37e-9 against a frozen 1e-9, and 3b's trajectory 8.64e-11 against a frozen 1e-12. Both records carry `passed_frozen = false`. Erratum 1 had quoted a smaller figure (9e-12) for the S4 trajectory than the run produced; Erratum 2 corrects it. These gates compare two computations of the same quantity at the 1e-9 level, whereas the claim bands are of order 0.1, so no verdict is near that level. The failure stays in the record.
* **Erratum 2 also discloses a code change after the run and before scoring.** Erratum 1 had promised a scorer guard that stops scoring when a gate has failed; it did not exist at run time. It was added to `score.py` after the run, with three tests, before the scorer was run (33 scorer tests, [log](../results/phase-0.6/score_tests_after_guard.log)). The run manifest holds the pre-edit hashes. Gate 1b's worst value, 9.99e-9, is just under its limit of 1e-8 (`leakx0.5`, m = 20, r\* = 0.75); the stopping rule behaved as written.
* **Tests.** The Phase 0.6 tests (reference data, audit, protocol, engine, scorer, post hoc, provenance, figures, report tables) check internal consistency and numerical identities only. No benchmark value computed from the model is asserted in any of them. The whole-suite log is [suite_final.log](../results/phase-0.6/suite_final.log).

## 4. Experiment B: the unchanged reference against the benchmark

The unchanged reference was run as an extra arm `control` in each bath variant with the same schedule and drive rule as every arm (rule R2: the grid drive at which the control's V4⁻/V1⁻ is closest to 0.805). Only K4, K6 and K13 can be evaluated for it; the other claims need an iron-deficient or replete condition and the model has no iron variable.

| Claim | Quantity | Class | Frozen band | Value | Status |
|---|---|---|---|---|---|
| K1 | resting store I/C (P) | HELD | 1.05 to 1.51 | – | NOT EVALUABLE |
| K1A | resting store I/C (A) | HELD | 0.44 to 0.68 | – | NOT EVALUABLE |
| K2 | F1 ratio I/C | HELD | 0.93 to 1.25 | – | NOT EVALUABLE |
| K3 | F1 ratio R/C | HELD | 0.77 to 1.16 | – | NOT EVALUABLE |
| K4 | control F4/F1 (E1) | HELD | 1.4 to 1.71 | 1.008 | NOT MET |
| K5 | iron-deficient F4/F1 (E2) | HELD | 0.61 to 0.84 | – | NOT EVALUABLE |
| K6 | control V4-/V1- | FIT | 0.66 to 0.95 | 0.759 | MET |
| K6c | V4-/V1- of I over that of C | HELD | 1.05 to inf | – | NOT EVALUABLE |
| K7 | iron-deficient V4-/V1- (E3) | HELD | 0.77 to 1.23 | – | NOT EVALUABLE |
| K7R | iron-replete V4-/V1- | HELD | 0.77 to 1.23 | – | NOT EVALUABLE |
| K8 | signature index S of I | HELD | 0 to 0.84 | – | NOT EVALUABLE |
| K9 | F4(R)/F4(C) (E4) | FIT | 0.55 to 0.76 | – | NOT EVALUABLE |
| K10 | iron-replete F4/F1 (E4) | FIT | 0.81 to 1.3 | – | NOT EVALUABLE |
| K11 | resting store R/C (P) | FIT | 0.88 to 1.3 | – | NOT EVALUABLE |
| K11A | resting store R/C (A) | FIT | 0.58 to 0.86 | – | NOT EVALUABLE |
| K12 | E4/E1 in C, I and R | NR | 0 to 0.95 | – | NOT REPRESENTABLE |
| K13 | F4/F1 of every condition (reference arms) | STRUCT | 0.9 to 1.1 | 1.008 | MET |

**Q1, frozen wording: "Not reproduced (control facilitation, K4)".** K4 is 1.0076 against the band 1.40 to 1.71 (E1 not met; E2 to E4 not evaluable). K6 is met because the drive was chosen to put the control's store depletion near 0.805 (nearest grid value m = 320, giving 0.759); that is calibration, not a prediction. K13 is met in every one of the 228 reference-structure arm-cells at their calibrated drive (largest F4/F1 of any condition 1.0139).

The control's F4/F1 over the six grid drives is 1.00001, 1.00004, 1.0002, 1.0017, 1.0076 and 1.0241 (m = 20 to 640). At bath ×10 the calibrated drive is 160 and K4 is 1.0043; at ×100 it is 80 and K4 is 1.0014. The closed form of section 2.2 reproduces F1 to within 1.1% and F4/F1 to within 0.42 percentage points at every drive:

| Drive m | F1 (model) | F1 (closed form) | Model / closed form | V4-/V1- (model) | F4/F1 (model) | F4/F1 (closed form at the model V4-) | Closed form minus model (percentage points) |
|---|---|---|---|---|---|---|---|
| 20 | 0.026119 | 0.02605 | 1.0027 | 0.9974 | 1 | 1.0001 | 0.0061 |
| 40 | 0.053007 | 0.052753 | 1.0048 | 0.9947 | 1 | 1.0001 | 0.011 |
| 80 | 0.10482 | 0.10402 | 1.0076 | 0.9845 | 1.0002 | 1.0004 | 0.022 |
| 160 | 0.20042 | 0.19856 | 1.0094 | 0.9233 | 1.0017 | 1.0024 | 0.068 |
| 320 | 0.36313 | 0.35941 | 1.0103 | 0.759 | 1.0076 | 1.0095 | 0.19 |
| 640 | 0.59986 | 0.59315 | 1.0113 | 0.5294 | 1.0241 | 1.0283 | 0.42 |

The reference-only multiplier at which the control releases the printed 56% of its pool in the first window is m = 575.5 (bath ×1), 575.3 (×10) and 578.9 (×100) ([reference_drive.csv](../results/phase-0.6/run/reference_drive.csv)); it was not used for scoring. The post hoc fine drive grid gives a control store depletion of 0.587 at m = 538 and 0.558 at m = 587, below K6's floor of 0.66, so in the reference structure the first-stimulation fraction and the store depletion the paper reports cannot both be matched with one drive. The traces at the calibrated drive show the structure directly: gross release falls with the store and the fraction does not move.

| Arm | Condition | m | Stimulation | V- (uM, store at onset) | G (uM, evoked gross release) | F (fraction per event; pool fraction G/V- for the reference arm) | Events per vesicle |
|---|---|---|---|---|---|---|---|
| control | C | 320 | 1 | 80.966 | 29.401 | 0.3631 |  |
| control | C | 320 | 2 | 72.767 | 26.495 | 0.3641 |  |
| control | C | 320 | 3 | 66.396 | 24.237 | 0.365 |  |
| control | C | 320 | 4 | 61.452 | 22.484 | 0.3659 |  |

**Falsification condition S2, S3 (frozen).** The audit's statement that reference arms cannot represent control facilitation or a release fall at preserved store would have been falsified if the unchanged control had met K4, or any reference arm both K4 and K5, or any K13 had failed. None happened. This is a reproduced computational finding about the model's structure, consistent with the audit, and it says nothing about biology.

## 5. Experiments C1 to C5: competing mechanisms

### 5.1 Endpoints and totals

Each arm's total T counts the claims met (13 for reference arms, 14 for extension arms, fitted claims included), P its fitted parameters, H the fraction of held-out claims met, and T − λP the penalized total at λ = 0, 0.25, 0.5 and 1. Table T03 gives the best of each group, T04a the endpoints reached under the primary (SEM) reading and T04b under the strict (SD19) reading.

| Group | Arms | Best T | An arm at best T | Fewest P | Best H | Best T (lambda 0) | (0.25) | (0.5) | (1) | Best T, SD19 reading |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 8 | 9 | datx1.5 | 3 | 0.667 | 9 | 8.25 | 7.5 | 6 | 6 |
| C2 | 13 | 9 | th@A | 3 | 0.625 | 9 | 8.25 | 7.5 | 6 | 5 |
| C3 | 16 | 9 | vmat@A | 3 | 0.625 | 9 | 8.25 | 7.5 | 6 | 6 |
| C4a | 3 | 10 | xa_k0.25 | 6 | 0.625 | 10 | 8.5 | 7 | 4 | 8 |
| C4b | 2 | 12 | xb_s300 | 7 | 0.6 | 12 | 10.25 | 8.5 | 5 | 7 |
| C4c | 6 | 9 | xc_p900_a1 | 4 | 0.5 | 9 | 8 | 7 | 5 | 6 |
| C4d | 6 | 12 | xd_s300_p900 | 7 | 0.6 | 12 | 10.25 | 8.5 | 5 | 7 |
| C5 no exo | 4 | 6 | dat0.75+th@P | 4 | 0.25 | 6 | 5 | 4 | 2 | 5 |
| C5 exo | 8 | 13 | vmat@P+xd | 8 | 0.75 | 13 | 11 | 9 | 5 | 9 |

| Group | Arms | E1 (K4) MET | E2 (K5) MET | E3 (K7) MET | E4 (K9 and K10) MET |
|---|---|---|---|---|---|
| C1 | 8 | 0 of 8 | 0 of 8 | 2 of 8 | 0 of 8 |
| C2 | 13 | 0 of 13 | 0 of 13 | 4 of 13 | 0 of 13 |
| C3 | 16 | 0 of 16 | 0 of 16 | 9 of 16 | 0 of 16 |
| C4a | 3 | 0 of 3 | 0 of 3 | 3 of 3 | 0 of 3 |
| C4b | 2 | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 |
| C4c | 6 | 0 of 6 | 0 of 6 | 6 of 6 | 0 of 6 |
| C4d | 6 | 6 of 6 | 6 of 6 | 6 of 6 | 6 of 6 |
| C5 no exo | 4 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 |
| C5 exo | 8 | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |

| Group | Arms | E1 (K4) MET | E2 (K5) MET | E3 (K7) MET | E4 (K9 and K10) MET |
|---|---|---|---|---|---|
| C1 | 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 |
| C2 | 13 | 0 of 13 | 0 of 13 | 0 of 13 | 0 of 13 |
| C3 | 16 | 0 of 16 | 0 of 16 | 1 of 16 | 0 of 16 |
| C4a | 3 | 0 of 3 | 0 of 3 | 1 of 3 | 0 of 3 |
| C4b | 2 | 2 of 2 | 2 of 2 | 0 of 2 | 0 of 2 |
| C4c | 6 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |
| C4d | 6 | 6 of 6 | 6 of 6 | 0 of 6 | 0 of 6 |
| C5 no exo | 4 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 |
| C5 exo | 8 | 8 of 8 | 8 of 8 | 0 of 8 | 0 of 8 |

Reading the three tables together:

* **E1, E2 and E4 are met only by arms with a pore state** (C4b, C4d and every C5 arm with the extension), and in every one of them they are fitted: K4 and K5 by the pore rates, K9 and K10 by r\*. No arm of C1, C2, C3, C4a, C4c or C5 without the extension met any of them in any cell of the grid (T05: 0 of 276, 444 and 540 cells for K4, K5 and K9 in C1, C2, C3; 0 of 108, 216 and 72 in C4a, C4c and C5 without extension).
* **E3 (K7) is the one endpoint that is held out for every arm**, and it is met by arms of every family except C5 without the extension. It is a weak test: the band floor 0.77 sits 0.011 above the control's own calibrated depletion (0.759), so it separates arms that deplete much faster or much slower than the control but not much else (section 8).
* **Under the strict reading, E3 and E4 are met by no arm** except one C3 arm (and one C4a arm) for E3: K9 sits at 0.755 to 0.758 for every extension arm against a strict band of 0.63 to 0.68, and K7 against 0.95 to 1.05. E1 and E2 are still met by the pore arms (K4 1.55 inside 1.52 to 1.59; K5 0.721 inside 0.69 to 0.75), because they are fitted to the printed values. The best totals under the strict reading are 9 (C5 with extension) and 8 (C4a), against 6 for the best C1 and C3 arms.

| Group | K4 | K5 | K6c | K7 | K8 | K9 | K10 | K12 |
|---|---|---|---|---|---|---|---|---|
| C1 | 0 of 276 | 0 of 276 | 20 of 276 | 162 of 276 | 0 of 276 | 0 of 276 | 276 of 276 | – |
| C2 | 0 of 444 | 0 of 444 | 28 of 444 | 279 of 444 | 0 of 444 | 0 of 444 | 444 of 444 | – |
| C3 | 0 of 540 | 0 of 540 | 140 of 540 | 362 of 540 | 0 of 540 | 0 of 540 | 540 of 540 | – |
| C4a | 0 of 108 | 0 of 108 | 24 of 108 | 98 of 108 | 78 of 108 | 0 of 108 | 108 of 108 | 102 of 108 |
| C4b | 72 of 72 | 72 of 72 | 36 of 72 | 46 of 72 | 66 of 72 | 72 of 72 | 72 of 72 | 0 of 72 |
| C4c | 0 of 216 | 0 of 216 | 0 of 216 | 190 of 216 | 180 of 216 | 0 of 216 | 216 of 216 | 216 of 216 |
| C4d | 216 of 216 | 216 of 216 | 4 of 216 | 188 of 216 | 216 of 216 | 216 of 216 | 216 of 216 | 216 of 216 |
| C5 no exo | 0 of 72 | 0 of 72 | 0 of 72 | 44 of 72 | 0 of 72 | 0 of 72 | 72 of 72 | – |
| C5 exo | 192 of 192 | 192 of 192 | 0 of 192 | 171 of 192 | 192 of 192 | 192 of 192 | 192 of 192 | 192 of 192 |

### 5.2 Claim by claim

The arms below are one per mechanism: the unchanged control, a DAT lesion of half capacity, a TH and a loading lesion each solved to the per-vesicle content target, the pore-only and pore-with-availability extensions, and two combinations. `n/r` means the arm has no counterpart of the observable. A value in brackets after the status gives the claim's class for that arm.

| Claim | Quantity | control | datx0.5 | th@P | vmat@P | xb_s300 | xd_s1800_p3600 | vmat@P+xd | dat0.5+vmat@P+xd |
|---|---|---|---|---|---|---|---|---|---|
| K1 | resting store I/C (P) | – | 0.732 not met [H] | 1.25 MET [F] | 1.25 MET [F] | 1 not met [H] | 1 not met [H] | 1.25 MET [F] | 1.25 MET [F] |
| K1A | resting store I/C (A) | – | 0.732 not met [H] | 1.25 not met [H] | 1.25 not met [H] | 1 not met [H] | 1 not met [H] | 1.25 not met [H] | 1.25 not met [H] |
| K2 | F1 ratio I/C | – | 1 MET [H] | 0.995 MET [H] | 1 MET [H] | 1.09 MET [F] | 1.09 MET [F] | 1.09 MET [F] | 1.09 MET [F] |
| K3 | F1 ratio R/C | – | 1 MET [H] | 0.997 MET [H] | 1 MET [H] | 0.964 MET [F] | 0.964 MET [F] | 0.964 MET [F] | 0.964 MET [F] |
| K4 | control F4/F1 (E1) | 1.01 not met [H] | 1.01 not met [H] | 1.01 not met [H] | 1.01 not met [H] | 1.55 MET [F] | 1.55 MET [F] | 1.55 MET [F] | 1.55 MET [F] |
| K5 | iron-deficient F4/F1 (E2) | – | 1.01 not met [H] | 1.01 not met [H] | 1.01 not met [H] | 0.721 MET [F] | 0.721 MET [F] | 0.721 MET [F] | 0.721 MET [F] |
| K6 | control V4-/V1- | 0.759 MET [F] | 0.759 MET [F] | 0.759 MET [F] | 0.759 MET [F] | 0.88 MET [F] | 0.892 MET [F] | 0.892 MET [F] | 0.892 MET [F] |
| K6c | V4-/V1- of I over that of C | – | 0.89 not met [H] | 0.954 not met [H] | 0.929 not met [H] | 1.05 MET [H] | 0.988 not met [H] | 0.955 not met [H] | 0.867 not met [H] |
| K7 | iron-deficient V4-/V1- (E3) | – | 0.675 not met [H] | 0.724 not met [H] | 0.705 not met [H] | 0.928 MET [H] | 0.881 MET [H] | 0.852 MET [H] | 0.773 MET [H] |
| K7R | iron-replete V4-/V1- | – | 0.744 not met [H] | 0.738 not met [H] | 0.73 not met [H] | 0.915 MET [H] | 0.898 MET [H] | 0.884 MET [H] | 0.854 MET [H] |
| K8 | signature index S of I | – | 1.01 not met [H] | 1.01 not met [H] | 1.01 not met [H] | 0.745 MET [D] | 0.0433 MET [D] | 0.0432 MET [D] | 0.0433 MET [D] |
| K9 | F4(R)/F4(C) (E4) | – | 1 not met [F] | 0.997 not met [F] | 1 not met [F] | 0.758 MET [F] | 0.755 MET [F] | 0.755 MET [F] | 0.755 MET [F] |
| K10 | iron-replete F4/F1 (E4) | – | 1.01 MET [F] | 1.01 MET [F] | 1.01 MET [F] | 1.22 MET [F] | 1.22 MET [F] | 1.22 MET [F] | 1.22 MET [F] |
| K11 | resting store R/C (P) | – | 0.936 MET [F] | 1.14 MET [F] | 1.13 MET [F] | 1 MET [F] | 1 MET [F] | 1.13 MET [F] | 1.11 MET [F] |
| K11A | resting store R/C (A) | – | 0.936 not met [F] | 1.14 not met [F] | 1.13 not met [F] | 1 not met [F] | 1 not met [F] | 1.13 not met [F] | 1.11 not met [F] |
| K12 | E4/E1 in C, I and R | n/r | n/r | n/r | n/r | 1 not met [H] | 0.0484 MET [H] | 0.0484 MET [H] | 0.0484 MET [H] |
| K13 | F4/F1 of every condition (reference arms) | 1.01 MET [S] | 1.01 MET [S] | 1.01 MET [S] | 1.01 MET [S] | n/a | n/a | n/a | n/a |

What the matrix shows:

* **Reference-structure arms fail the same four claims for the same reason**: K4, K5, K9 (and K8, the signature index, 1.01) are fixed near 1 by the first-order structure, and K7 and K7R fail (K7 values 0.51 to 0.75 against a floor of 0.77) because the lesioned store does not deplete more slowly than the control's. The only claims they meet are those that either are trivially near 1 (K10, K2, K3, K11) or were solved by the store-setter (K1).
* **K6c separates the families by sign.** A DAT lesion gives K6c below 1 (the lesioned store falls proportionally faster than the control's; 0.89 at half capacity). TH and loading lesions that lower the store give values above 1 (the cap on refill makes the smaller store lose less in relative terms, an extension of NG-017). Among the arms shown only the pore-only arm reached 1.05 (1.0546); among all 17 extension arms only it and `xa_k0.25` (1.081) did, and every arm with availability (sub-arms c and d, combinations included) is below 1 (0.87 to 0.99). The pore-only value depends on the pore time constant (1.0447 at 1800 s). Over all 67 arms `datx1.5` is the only one that meets both K1 and K6c; section 9.2 gives the full sign rule.
* **The extension arms with availability meet K12 and K8, and the pore-only arm meets K8 and not K12**, which is why the two states are separately needed (section 5.3).
* **Both K1 variants cannot hold at once**: a store-setter solve to the per-vesicle target (K1) leaves the aggregate target (K1A) not met, and the reverse. The benchmark does not decide between the two mappings (sign of the iron-deficient content change depends on it).

Representative arms (the full severity tables are in [severity_table.csv](../results/phase-0.6/run/severity_table.csv) and the complete list in `report_tables.md`, T07):

| Group | Arm | Map | m_cal | r* | T | P | H | T-0.25P | T-0.5P | T-P | T (SD19) | Endpoints met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | datx1.5 | P | 320 | R0.5 | 9 | 3 | 0.667 | 8.25 | 7.5 | 6 | 6 | --3- |
| C1 | dat@A | A | 320 | R0.5 | 6 | 3 | 0.25 | 5.25 | 4.5 | 3 | 4 | ---- |
| C2 | th@A | A | 320 | R0.5 | 9 | 3 | 0.625 | 8.25 | 7.5 | 6 | 5 | --3- |
| C2 | thx0.25 | P | 320 | R0.75 | 7 | 3 | 0.444 | 6.25 | 5.5 | 4 | 4 | --3- |
| C2 | auto@P | P | 320 | R0.5 | 6 | 3 | 0.25 | 5.25 | 4.5 | 3 | 5 | ---- |
| C3 | vmat@A | A | 320 | R0.5 | 9 | 3 | 0.625 | 8.25 | 7.5 | 6 | 6 | --3- |
| C3 | kmx2 | P | 320 | R0.5 | 8 | 3 | 0.556 | 7.25 | 6.5 | 5 | 4 | --3- |
| C3 | vmat@P | P | 320 | R0.5 | 6 | 3 | 0.25 | 5.25 | 4.5 | 3 | 5 | ---- |
| C4a | xa_k0.25 | P | 640 | R0.5 | 10 | 6 | 0.625 | 8.5 | 7 | 4 | 8 | --3- |
| C4b | xb_s300 | P | 160 | R0.5 | 12 | 7 | 0.6 | 10.25 | 8.5 | 5 | 7 | 1234 |
| C4b | xb_s1800 | P | 160 | R0.5 | 11 | 7 | 0.4 | 9.25 | 7.5 | 4 | 6 | 1234 |
| C4c | xc_p3600_a4 | P | 640 | R0.5 | 9 | 6 | 0.5 | 7.5 | 6 | 3 | 6 | --3- |
| C4c | xc_p900_a1 | P | 640 | R0.5 | 9 | 4 | 0.5 | 8 | 7 | 5 | 6 | --3- |
| C4d | xd_s1800_p3600 | P | 640 | R0.5 | 12 | 7 | 0.6 | 10.25 | 8.5 | 5 | 7 | 1234 |
| C5 no exo | dat0.5+th@P | P | 320 | R0.5 | 6 | 4 | 0.25 | 5 | 4 | 2 | 5 | ---- |
| C5 no exo | dat0.5+vmat@P | P | 320 | R0.5 | 6 | 4 | 0.25 | 5 | 4 | 2 | 5 | ---- |
| C5 exo | dat0.5+vmat@P+xd | P | 640 | R0.5 | 13 | 9 | 0.75 | 10.75 | 8.5 | 4 | 9 | 1234 |
| C5 exo | th@P+xd | P | 640 | R0.5 | 13 | 8 | 0.75 | 11 | 9 | 5 | 9 | 1234 |
| C5 exo | vmat@P+xd | P | 640 | R0.5 | 13 | 8 | 0.75 | 11 | 9 | 5 | 9 | 1234 |
| C5 exo | dat0.75+xd | P | 640 | R0.5 | 12 | 8 | 0.6 | 10 | 8 | 4 | 7 | 1234 |
| C5 exo | dat0.5+xd | P | 640 | R0.5 | 11 | 8 | 0.6 | 9 | 7 | 3 | 7 | 1234 |

Per-stimulation traces of three extension arms at their calibrated drives (`xb_s300` at m = 160, the others at the grid edge m = 640). The per-event fraction F is fitted to the printed first-stimulation values and F4/F1 ratios, so its columns are inputs; the store, the gross release G and the events per vesicle are outputs. The gross release of the availability arms falls about 12-fold over four stimulations in control (29.4 to 2.4 µM), a model property that no value read from the paper constrains:

| Arm | Condition | m | Stimulation | V- (uM, store at onset) | G (uM, evoked gross release) | F (fraction per event; pool fraction G/V- for the reference arm) | Events per vesicle |
|---|---|---|---|---|---|---|---|
| xd_s1800_p3600 | C | 640 | 1 | 80.966 | 29.44 | 0.56 | 0.7953 |
| xd_s1800_p3600 | C | 640 | 2 | 72.162 | 8.7487 | 0.6964 | 0.1838 |
| xd_s1800_p3600 | C | 640 | 3 | 71.941 | 3.5255 | 0.7995 | 0.0625 |
| xd_s1800_p3600 | C | 640 | 4 | 72.191 | 2.3851 | 0.87 | 0.03847 |
| xd_s1800_p3600 | I | 640 | 1 | 80.966 | 31.472 | 0.61 | 0.7953 |
| xd_s1800_p3600 | I | 640 | 2 | 70.891 | 6.8756 | 0.5505 | 0.1838 |
| xd_s1800_p3600 | I | 640 | 3 | 70.952 | 2.1621 | 0.4933 | 0.0625 |
| xd_s1800_p3600 | I | 640 | 4 | 71.293 | 1.199 | 0.44 | 0.03847 |
| xd_s1800_p3600 | R0.5 | 640 | 1 | 80.966 | 28.582 | 0.54 | 0.7953 |
| xd_s1800_p3600 | R0.5 | 640 | 2 | 72.541 | 7.4288 | 0.5828 | 0.1838 |
| xd_s1800_p3600 | R0.5 | 640 | 3 | 72.478 | 2.7749 | 0.6218 | 0.0625 |
| xd_s1800_p3600 | R0.5 | 640 | 4 | 72.731 | 1.8203 | 0.6569 | 0.03847 |
| xb_s300 | C | 160 | 1 | 80.966 | 16.238 | 0.56 | 0.3943 |
| xb_s300 | C | 160 | 2 | 78.757 | 20.09 | 0.7351 | 0.3943 |
| xb_s300 | C | 160 | 3 | 75.155 | 21.176 | 0.8244 | 0.3943 |
| xb_s300 | C | 160 | 4 | 71.221 | 21.031 | 0.87 | 0.3943 |
| xb_s300 | I | 160 | 1 | 80.966 | 17.51 | 0.61 | 0.3943 |
| xb_s300 | I | 160 | 2 | 78.148 | 14.926 | 0.5306 | 0.3943 |
| xb_s300 | I | 160 | 3 | 76.333 | 13.222 | 0.4762 | 0.3943 |
| xb_s300 | I | 160 | 4 | 75.106 | 12.103 | 0.44 | 0.3943 |
| vmat@P+xd | C | 640 | 1 | 80.966 | 29.44 | 0.56 | 0.7953 |
| vmat@P+xd | C | 640 | 2 | 72.162 | 8.7487 | 0.6964 | 0.1838 |
| vmat@P+xd | C | 640 | 3 | 71.941 | 3.5255 | 0.7995 | 0.0625 |
| vmat@P+xd | C | 640 | 4 | 72.191 | 2.3851 | 0.87 | 0.03847 |
| vmat@P+xd | I | 640 | 1 | 101.09 | 39.42 | 0.61 | 0.7953 |
| vmat@P+xd | I | 640 | 2 | 86.072 | 8.3804 | 0.5505 | 0.1838 |
| vmat@P+xd | I | 640 | 3 | 85.856 | 2.6217 | 0.4933 | 0.0625 |
| vmat@P+xd | I | 640 | 4 | 86.087 | 1.4495 | 0.44 | 0.03847 |

![Frozen claim values of every arm against the published value and the frozen band (primary cell)](../results/phase-0.6/figures/fig1_endpoints_vs_bands.png)

Figure 1 shows the four endpoint quantities of every arm against the published value and the frozen band. Its table view is [fig1_endpoints_vs_bands.csv](../results/phase-0.6/figures/fig1_endpoints_vs_bands.csv).

![Fraction of release at each stimulation: published values and one arm per mechanism class](../results/phase-0.6/figures/fig2_fraction_of_release.png)

Figure 2 sets the fraction of release at each stimulation in control, iron-deficient and iron-repleted conditions against the printed values (the printed values are the only data in the figure; the model values are one arm per class at its calibrated drive). Table view: [fig2_fraction_of_release.csv](../results/phase-0.6/figures/fig2_fraction_of_release.csv).

![Claim status of every non-grid arm and the best severity of each grid family](../results/phase-0.6/figures/fig3_claim_scorecard.png)

Figure 3 is the status of every claim for every non-grid arm. Table view: [fig3_claim_scorecard.csv](../results/phase-0.6/figures/fig3_claim_scorecard.csv).

### 5.3 Decision rows Q2, Q3, Q4 and the NG-H5 status

**Q2, best mechanism (frozen rule).** The class of the arm with the highest penalized total, at each penalty. The ranked set is every non-grid arm plus the best severity of each grid family.

| λ | Highest T − λP | Leading arms | Class |
|---|---|---|---|
| 0 | 13 | `vmat@P+xd`, `th@P+xd`, and the four DAT versions of them | C5 |
| 0.25 | 11 | `vmat@P+xd`, `th@P+xd` (the DAT versions within 0.5) | C5 |
| 0.5 | 9 | `vmat@P+xd`, `th@P+xd` | C5 |
| 1 | 6 | `th@A`, `vmat@A`, `km@A`, `leak@A`, `datx1.5` | C1, C2, C3 |

Scorer verdict, verbatim: **"not distinguished within 0.5 claims at lambda 1"**. Two things follow. No class is robustly best, because the leader changes with the price of a fitted parameter. At λ = 1 the best extension arms (T − P = 5) are 1 claim behind the best single-parameter arms (6), which are themselves not distinguishable from one another (a DAT gain, a TH or loading lesion at the aggregate target). Under the strict (SD19) reading the verdict is "not distinguished within 0.5 claims at lambda 0.5, 1".

**Q3, DAT sufficiency (frozen rule).** Sufficiency is per endpoint: some C1 arm in grid mode meets it. Necessity in a combination requires T − λP with DAT to exceed that without DAT at all four penalties.

| Endpoint | Primary cell | Insufficiency arms only | Other cells |
|---|---|---|---|
| E1 (K4) | none | none | none in any of the six cells |
| E2 (K5) | none | none | none |
| E3 (K7) | `datx1.25`, `datx1.5` (gain) | none | ×10: `datx0.75`; ×100: `datx0.25` to `datx0.75` |
| E4 (K9, K10) | none | none | none |

| Combination with DAT | Arm without DAT | T with / without | P with / without | Meets E1 to E4 | Necessary |
|---|---|---|---|---|---|
| `dat0.75+th@P` | `th@P` | 6 / 6 | 4 / 3 | no | no |
| `dat0.5+th@P` | `th@P` | 6 / 6 | 4 / 3 | no | no |
| `dat0.75+vmat@P` | `vmat@P` | 6 / 6 | 4 / 3 | no | no |
| `dat0.5+vmat@P` | `vmat@P` | 6 / 6 | 4 / 3 | no | no |
| `dat0.75+xd` | `xd_s1800_p3600` | 12 / 12 | 8 / 7 | yes | no |
| `dat0.5+xd` | `xd_s1800_p3600` | 11 / 12 | 8 / 7 | yes | no |
| `dat0.75+vmat@P+xd` | `vmat@P+xd` | 13 / 13 | 9 / 8 | yes | no |
| `dat0.5+vmat@P+xd` | `vmat@P+xd` | 13 / 13 | 9 / 8 | yes | no |
| `dat0.75+th@P+xd` | `th@P+xd` | 13 / 13 | 9 / 8 | yes | no |
| `dat0.5+th@P+xd` | `th@P+xd` | 13 / 13 | 9 / 8 | yes | no |

DAT is not necessary in any pair: at λ = 0 the DAT arm ties in nine pairs and is one claim lower in one (`dat0.5+xd` loses K11, the replete store ratio 0.8695 against a floor of 0.88), and the extra fitted parameter lowers it at every λ above 0. The bath variants change which DAT-insufficiency arms meet E3 but not the conclusion (table T12 in section 5.4).

**Q4, loading against exocytosis.** The best C3 arm (`km@A`, `leak@A`, `vmat@A`) has T − λP of 9, 8.25, 7.5 and 6 at the four penalties and reaches E3 only (9 of 16 C3 arms do). The best C4 arms (`xb_s300` and the six `xd` arms) have 12, 10.25, 8.5 and 5 and reach all four endpoints (8 of 17 C4 arms reach E1, E2 and E4; 17 of 17 reach E3). The wording follows Q2: the exocytotic arms lead at λ ≤ 0.5 and trail by one claim at λ = 1. The comparison is not like for like: E1, E2 and E4 are fitted for the C4 arms and not for the C3 arms.

**NG-H5 status, decision row (iii).** "Unvalidated mechanistic hypothesis; partly compatible." Six DAT-containing arms (all with the extension: `dat0.75+xd`, `dat0.5+xd` and the four DAT, setter and extension combinations) meet E1 to E4, so row (ii) does not apply, and none has DAT necessary under Q3, so row (i) does not apply. The strict reading gives the same row, with no DAT-containing arm meeting E1 to E4 and six meeting E1 and E2. The status is never "Falsified" in this phase, by the frozen rule (the benchmark preparation has no established DAT counterpart and the tested object is a model operationalization).

**Smallest defensible model (frozen rule, applied to `arms.csv` after scoring, because `score.py` has no code for it).** Among arms with T at least T_max − 1 = 12, the fewest fitted parameters is 7:

| Arm with fewest P among T >= T_max - 1 | T | P | Components | H | T_max | Smallest defensible |
|---|---|---|---|---|---|---|
| xb_s300 | 12 | 7 | 1 | 0.6 | 13 | yes |
| xd_s1800_p14400 | 12 | 7 | 2 | 0.6 | 13 | tie on P, more components |
| xd_s1800_p3600 | 12 | 7 | 2 | 0.6 | 13 | tie on P, more components |
| xd_s1800_p900 | 12 | 7 | 2 | 0.6 | 13 | tie on P, more components |
| xd_s300_p14400 | 12 | 7 | 2 | 0.6 | 13 | tie on P, more components |
| xd_s300_p3600 | 12 | 7 | 2 | 0.6 | 13 | tie on P, more components |
| xd_s300_p900 | 12 | 7 | 2 | 0.6 | 13 | tie on P, more components |

`xb_s300` (pore behaviour only, one component) is the smallest defensible model by the frozen tie rule (fewer components). Its held-out fraction H is 0.6, which clears the frozen threshold of 0.5, but that rests on K6c = 1.0546 against a floor of 1.05: with the slower pore (`xb_s1800`, K6c = 1.0447) or two of the DAT Michaelis-constant variants of section 9.5 (K6c 1.040 and 1.042) the claim is lost, H becomes 0.4 and the frozen wording would be "descriptively adequate and not predictive". It also fails K12 and K1. It is therefore a description of the benchmark's per-event fractions with the minimum number of components, not a supported mechanism.

### 5.4 Robustness: bath, interval, identifiability

Applicability variants change the bath's clearance rate (×1, ×10, ×100) and the schedule (120 s or 125 s onset to onset). The primary cell is bath ×1, 120 s.

| Cell | Leading classes by lambda (Q2) | DAT-insufficiency arms that meet E3 (Q3) | DAT-containing arms that meet E1 to E4 (NG-H5) |
|---|---|---|---|
| B1_P120 | lambda 0: C5; lambda 0.25: C5; lambda 0.5: C5; lambda 1: C1, C2, C3 | none | dat0.75+xd, dat0.5+xd, dat0.75+vmat@P+xd, dat0.75+th@P+xd, dat0.5+vmat@P+xd, dat0.5+th@P+xd |
| B1_P125 | lambda 0: C5; lambda 0.25: C5; lambda 0.5: C5; lambda 1: C1, C2, C3 | none | dat0.75+xd, dat0.5+xd, dat0.75+vmat@P+xd, dat0.75+th@P+xd, dat0.5+vmat@P+xd, dat0.5+th@P+xd |
| B10_P120 | lambda 0: C4, C5; lambda 0.25: C4, C5; lambda 0.5: C4; lambda 1: C1, C2, C3 | datx0.75 | none |
| B10_P125 | lambda 0: C5; lambda 0.25: C5; lambda 0.5: C5; lambda 1: C1, C2, C3 | datx0.75 | none |
| B100_P120 | lambda 0: C4; lambda 0.25: C4; lambda 0.5: C4; lambda 1: C3, C4 | datx0.25, datx0.4, datx0.5, datx0.6, datx0.75 | dat0.75+xd, dat0.5+xd |
| B100_P125 | lambda 0: C4; lambda 0.25: C4; lambda 0.5: C4; lambda 1: C3, C4 | datx0.25, datx0.4, datx0.5, datx0.6, datx0.75 | dat0.75+xd, dat0.5+xd |

* **Q1 is unchanged in every cell**: K4 is 1.0076, 1.0043 and 1.0014 at ×1, ×10 and ×100 (calibrated drives 320, 160 and 80).
* **Q2 depends on the bath.** At ×10 the leading classes at λ = 0 and 0.25 are C4 and C5 and at λ = 0.5 C4 alone; at ×100 C4 leads at every λ, tied with C3 at λ = 1 (unreachable targets shrink the ranked set: at ×10 the P-target vesicular-loading solves in combination with a DAT lesion fall outside their bounds, leaving 6 of the 10 DAT pairs; at ×100 every P-target store-setter solve and `dat@A` do, because the highest store reachable inside the bounds, 1.189 for `vmat`, is below the 1.2485 target, leaving the 2 pairs without a setter).
* **Q3 depends on the bath only for E3**: DAT-insufficiency arms meet it at ×10 (×0.75) and ×100 (×0.25 to ×0.75), never E1, E2 or E4. At ×10 no DAT-containing arm meets E1 to E4 (`dat0.75+xd` K7 0.758 and `dat0.5+xd` 0.736 against the floor 0.77, while `xd` itself is at 0.777). At ×100 `dat0.75+xd` and `dat0.5+xd` do.
* **The 125 s schedule changes no Q1 or Q3 verdict**; at ×10 it changes Q2 (C5 leads at λ ≤ 0.5, as at the primary cell).

**Identifiability of the extension timescales** (T13). The best totals do not depend on τ_p at all, and for the pore-with-availability arm do not depend on τ_s: the data constrain the existence of the two states, not their speeds.

| Sub-arm | Best T | Arms at best T | Best T by tau_s (s) | Best T by tau_p (s) |
|---|---|---|---|---|
| a | 10 | xa_k0.25 | 1800.0: T 10 | 3600.0: T 10 |
| b | 12 | xb_s300 | 300.0: T 12, 1800.0: T 11 | 3600.0: T 12 |
| c | 9 | xc_p900_a1, xc_p900_a4, xc_p3600_a1, xc_p3600_a4, xc_p14400_a1, xc_p14400_a4 | 1800.0: T 9 | 900.0: T 9, 3600.0: T 9, 14400.0: T 9 |
| d | 12 | xd_s300_p900, xd_s300_p3600, xd_s300_p14400, xd_s1800_p900, xd_s1800_p3600, xd_s1800_p14400 | 300.0: T 12, 1800.0: T 12 | 900.0: T 12, 3600.0: T 12, 14400.0: T 12 |

The pore-only arm prefers τ_s = 300 s (T 12 against 11 at 1800 s), by the one borderline claim K6c. Section 9.4 shows what an experiment could constrain.

## 6. Experiment D: restoration and persistence

Scenarios D set each component of an arm either persisting in the replete condition (r = 0) or restored (r = 1), D6 starts the restoration from the iron-deficient equilibrium with control parameters and lets the states relax for 0.25 to 24 h before the schedule, and D6b recovers the parameters themselves by a first-order lag over the paper's 24 h repletion before the schedule. A pattern reproduces the restoration pattern only if K7R, K9, K10 and K11 are all met with no fitted restoration fraction. No scenario is read as protein damage, a critical window or permanence: the model supplies no parameter recovery time constant and its states relax within about 5 h (audit, section 6).

| Arm | Scenario | K7R | K9 | K10 | K11 | F4(R)/F4(C) | F4/F1 (R) | V4-/V1- (R) | Reproduces |
|---|---|---|---|---|---|---|---|---|---|
| xd_s1800_p3600 | D1 | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| xd_s1800_p3600 | D4 | MET | NOT MET | NOT MET | MET | 0.4264 | 0.6869 | 0.8991 | no |
| xd_s1800_p3600 | T0.25h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| xd_s1800_p3600 | T4h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| xd_s1800_p3600 | T24h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| xd_s1800_p3600 | tau2h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| xd_s1800_p3600 | tau12h | MET | NOT MET | NOT MET | MET | 0.9405 | 1.515 | 0.8974 | no |
| xd_s1800_p3600 | tau24h | MET | NOT MET | NOT MET | MET | 0.8312 | 1.339 | 0.898 | no |
| xd_s1800_p3600 | tau48h | MET | MET | MET | MET | 0.6878 | 1.108 | 0.8985 | yes |
| xd_s1800_p3600 | tau96h | MET | MET | MET | MET | 0.5726 | 0.9225 | 0.8988 | yes |
| xb_s300 | D1 | MET | NOT MET | NOT MET | MET | 0.989 | 1.593 | 0.8843 | no |
| xb_s300 | D4 | MET | NOT MET | NOT MET | MET | 0.4263 | 0.6869 | 0.9461 | no |
| xb_s300 | T0.25h | MET | NOT MET | NOT MET | MET | 0.989 | 1.593 | 0.8843 | no |
| xb_s300 | T4h | MET | NOT MET | NOT MET | MET | 0.989 | 1.593 | 0.8843 | no |
| xb_s300 | T24h | MET | NOT MET | NOT MET | MET | 0.989 | 1.593 | 0.8843 | no |
| xb_s300 | tau2h | MET | NOT MET | NOT MET | MET | 0.989 | 1.593 | 0.8843 | no |
| xb_s300 | tau12h | MET | NOT MET | NOT MET | MET | 0.9416 | 1.517 | 0.8916 | no |
| xb_s300 | tau24h | MET | NOT MET | NOT MET | MET | 0.8339 | 1.343 | 0.9059 | no |
| xb_s300 | tau48h | MET | MET | MET | MET | 0.6901 | 1.112 | 0.922 | yes |
| xb_s300 | tau96h | MET | MET | MET | MET | 0.5736 | 0.9242 | 0.9334 | yes |
| vmat@P+xd | D1 | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| vmat@P+xd | D3 | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8703 | no |
| vmat@P+xd | D4 | MET | NOT MET | NOT MET | MET | 0.4264 | 0.6869 | 0.8991 | no |
| vmat@P+xd | T0.25h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8682 | no |
| vmat@P+xd | T4h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8966 | no |
| vmat@P+xd | T24h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| vmat@P+xd | tau2h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| vmat@P+xd | tau12h | MET | NOT MET | NOT MET | MET | 0.9405 | 1.515 | 0.8927 | no |
| vmat@P+xd | tau24h | MET | NOT MET | NOT MET | MET | 0.8312 | 1.339 | 0.8866 | no |
| vmat@P+xd | tau48h | MET | MET | MET | MET | 0.6878 | 1.108 | 0.8813 | yes |
| vmat@P+xd | tau96h | MET | MET | MET | MET | 0.5726 | 0.9225 | 0.878 | yes |
| dat0.5+vmat@P+xd | D1 | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| dat0.5+vmat@P+xd | D2 | MET | NOT MET | NOT MET | NOT MET | 0.9891 | 1.594 | 0.8535 | no |
| dat0.5+vmat@P+xd | D3 | MET | NOT MET | NOT MET | NOT MET | 0.9891 | 1.594 | 0.8495 | no |
| dat0.5+vmat@P+xd | D4 | MET | NOT MET | NOT MET | MET | 0.4264 | 0.6869 | 0.8991 | no |
| dat0.5+vmat@P+xd | T0.25h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8691 | no |
| dat0.5+vmat@P+xd | T4h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8967 | no |
| dat0.5+vmat@P+xd | T24h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| dat0.5+vmat@P+xd | tau2h | MET | NOT MET | NOT MET | MET | 0.9891 | 1.594 | 0.8971 | no |
| dat0.5+vmat@P+xd | tau12h | MET | NOT MET | NOT MET | MET | 0.9405 | 1.515 | 0.8849 | no |
| dat0.5+vmat@P+xd | tau24h | MET | NOT MET | NOT MET | MET | 0.8312 | 1.339 | 0.8647 | no |
| dat0.5+vmat@P+xd | tau48h | MET | MET | MET | MET | 0.6878 | 1.108 | 0.8428 | yes |
| dat0.5+vmat@P+xd | tau96h | MET | MET | MET | MET | 0.5726 | 0.9225 | 0.8258 | yes |
| th@P | D1 | NOT MET | NOT MET | MET | MET | 1 | 1.008 | 0.759 | no |
| th@P | D7 | NOT MET | NOT MET | MET | MET | 0.9952 | 1.007 | 0.7244 | no |
| th@P | T0.25h | NOT MET | NOT MET | MET | MET | 0.9967 | 1.008 | 0.7116 | no |
| th@P | T4h | NOT MET | NOT MET | MET | MET | 0.9999 | 1.008 | 0.758 | no |
| th@P | T24h | NOT MET | NOT MET | MET | MET | 1 | 1.008 | 0.759 | no |
| th@P | tau2h | NOT MET | NOT MET | MET | MET | 1 | 1.008 | 0.759 | no |
| th@P | tau12h | NOT MET | NOT MET | MET | MET | 0.999 | 1.008 | 0.7513 | no |
| th@P | tau24h | NOT MET | NOT MET | MET | MET | 0.9976 | 1.008 | 0.7415 | no |
| th@P | tau48h | NOT MET | NOT MET | MET | MET | 0.9966 | 1.007 | 0.7339 | no |
| th@P | tau96h | NOT MET | NOT MET | MET | MET | 0.9959 | 1.007 | 0.7293 | no |

The published values are F4(R)/F4(C) = 0.655 (band 0.55 to 0.76), F4/F1 of the replete group 1.056 (band 0.81 to 1.30) and restoration of 0.30 of the gap (derived row D18).

* **Nothing persists without a graded parameter recovery.** Normalizing everything (D1) overshoots: F4(R)/F4(C) is 0.989 for the extension arms. Leaving only the exocytotic component lesioned (D4) undershoots: 0.426, with F4/F1 of 0.69. Persistence of the DAT or loading component alone (D2, D3) changes the replete store ratio (K11 fails for D2 and D3 in `dat0.5+vmat@P+xd`) and not the per-event fraction.
* **A lag in states does nothing at the scale of hours.** In D6 every observation time from 0.25 to 24 h gives the D1 value for the pore and availability states (they recover within the 120 s gap), and for the store the effect is limited to observation times below about 4 h (`vmat@P+xd` V4/V1 0.868 at 0.25 h, 0.897 at 8 h).
* **A slow recovery of the parameters does.** With a time constant of 2, 6, 12 or 24 h, F4(R)/F4(C) is 0.989, 0.983, 0.941 and 0.831 (not met). With 48 and 96 h it is 0.688 and 0.573 (both inside 0.55 to 0.76) and K7R, K9, K10 and K11 are all met, in 15 extension arms (T09 below). The three arms plotted in Figure 5 differ from one another by at most 0.0026 in F4(R)/F4(C) (0.0042 in F4/F1), so these 15 are not independent evidence.
* The reference-structure arm `th@P` cannot reproduce the pattern in any scenario: F4(R)/F4(C) stays at 0.995 to 1 and F4/F1 at 1.007 to 1.008.

| Arm | Scenarios (K7R, K9, K10, K11 all MET) |
|---|---|
| dat0.5+th@P+xd | tau48h(48), tau96h(96) |
| dat0.5+vmat@P+xd | tau48h(48), tau96h(96) |
| dat0.75+th@P+xd | tau48h(48), tau96h(96) |
| dat0.75+vmat@P+xd | tau48h(48), tau96h(96) |
| dat0.75+xd | tau48h(48), tau96h(96) |
| th@P+xd | tau48h(48), tau96h(96) |
| vmat@P+xd | tau48h(48), tau96h(96) |
| xb_s1800 | tau48h(48), tau96h(96) |
| xb_s300 | tau48h(48), tau96h(96) |
| xd_s1800_p14400 | tau48h(48), tau96h(96) |
| xd_s1800_p3600 | tau48h(48), tau96h(96) |
| xd_s1800_p900 | tau48h(48), tau96h(96) |
| xd_s300_p14400 | tau48h(48), tau96h(96) |
| xd_s300_p3600 | tau48h(48), tau96h(96) |
| xd_s300_p900 | tau48h(48), tau96h(96) |

![Iron-replete group in the extension arms: relaxation of states (D6) against recovery of parameters (D6b)](../results/phase-0.6/figures/fig5_restoration_state_vs_parameter_lag.png)

Figure 5 shows F4(R)/F4(C) for the extension arms against the observation time (D6) and against the parameter time constant (D6b) with the printed band. Table view: [fig5_restoration_state_vs_parameter_lag.csv](../results/phase-0.6/figures/fig5_restoration_state_vs_parameter_lag.csv). A parameter time constant of 48 h recovers 39% of the deficit in the 24 h (1 − e^(−24/48)) and 96 h recovers 22%. In the paper's own restoration fraction for the fourth-stimulation fraction of release (derived row D18, 0.30 of the gap), the model's values are 0.37 at 48 h and 0.14 at 96 h (from F4(R)/F4(C) of table T08 and the fitted F4 of 0.87 for control and 0.44 for iron deficient), so the printed 0.30 lies between the two time constants that reproduce the pattern. This is a statement about what the model needs, a candidate prediction (NG-024), and it says nothing about what iron repletion does to any protein.

## 7. Experiment E: mechanism-specific rescue and observational degeneracy

Starting from the iron-deficient condition, one component is restored at a time by r = 0.25, 0.5, 0.75 and 1 with the others held. The rescue fraction of an observable is (O_rescued − O_I)/(O_C − O_I). A component rescues an observable if the fraction is at least 0.8 and fully rescues the phenotype if it rescues every defined observable; two components are observationally degenerate if their rescue-fraction vectors differ by less than 0.2 in every observable.

| Arm | Component that fully rescues | Components that do not | Observationally degenerate pairs | Observables defined |
|---|---|---|---|---|
| xd_s1800_p3600 | exo | none | none | F41 |
| xb_s300 | exo | none | none | F41, V41 |
| th@P | synth | none | none | V41 |
| vmat@P | load | none | none | V41 |
| datx0.5 | dat | none | none | V41 |
| dat@A | dat | none | none | V41 |
| vmat@P+xd | none | exo, load | none | F41, V41 |
| th@P+xd | none | exo, synth | none | F41, V41 |
| dat0.5+xd | none | dat, exo | none | F41, V41 |
| dat0.75+xd | none | dat, exo | none | F41, V41 |
| dat0.5+th@P | none | dat, synth | none | V41 |
| dat0.5+vmat@P | none | dat, load | dat~load | V41 |
| dat0.75+th@P+xd | none | dat, exo, synth | dat~synth | F41, V41 |
| dat0.5+vmat@P+xd | none | dat, exo, load | dat~load | F41, V41 |

* **Single-component arms are trivial**: the one component rescues the phenotype (exocytosis for `xb_s300` and `xd_s1800_p3600`, synthesis for `th@P`, loading for `vmat@P`, DAT for `datx0.5` and `dat@A`).
* **Combinations have no single rescuer** (`vmat@P+xd`, `th@P+xd`, `dat0.5+xd`, `dat0.75+xd`, `dat0.5+th@P`, `dat0.5+vmat@P`): the per-event fraction is rescued by the exocytotic component and the store by the others, and the two sets of observables are independent. This is the general answer to "does restoring one pathway rescue the phenotype": not when two pathways were lesioned.
* **Two degenerate pairs**: DAT and loading (`dat0.5+vmat@P`, `dat0.5+vmat@P+xd`) and DAT and synthesis (`dat0.75+th@P+xd`). Their rescue-fraction vectors differ by less than 0.2 in every defined observable, so these observables cannot tell a restored DAT from a restored loading or synthesis step. The reference combination `dat0.5+vmat@P` has one defined observable (the store ratio), so its degeneracy is a weak statement; in `dat0.5+vmat@P+xd` and `dat0.75+th@P+xd` the per-event fraction and the store ratio are both defined and the pair is still degenerate. **Measurements that would separate them**: cytosolic dopamine (DAT restoration raises it, loading restoration lowers it), extracellular clearance in the presence of a DAT blocker (the DAT component only), TH activity or phosphorylation and L-DOPA accumulation after decarboxylase blockade (the synthesis component only), and a VMAT pharmacology step (the loading component only). None of these is in the benchmark.

## 8. Unexpected results and their inspection

The frozen surprise rule (prior of at least 0.75 and NOT MET, or at most 0.25 and MET) fired in 80 cells of the primary cell. By claim and direction:

| Claim | Direction | Cells | Arms (first six) |
|---|---|---|---|
| K1 | expected not met, met | 11 | autox1.5, autox2, datx1.25, datx1.5, kmx0.5, leakx0.5 ... |
| K11 | expected met, not met | 1 | dat0.5+xd |
| K6c | expected not met, met | 11 | datx1.5, km@A, kmx2, kmx4, leak@A, leakx2 ... |
| K7 | expected met, not met | 26 | auto@P, autox1.5, autox2, autox4, autox8, dat0.5+th@P ... |
| K7R | expected met, not met | 28 | auto@P, autox1.5, autox2, autox4, autox8, dat0.5+th@P ... |
| K8 | expected not met, met | 3 | xa_k0.25, xa_k0.5, xa_k2 |

Each group was inspected in the actual traces and against the five checks the project requires (numerical artefact, equation structure, bounds, measurement definition, prior literature) and a prospective falsifier.

| Group (cells) | Trace and equation structure | Artefact | Bounds and definitions | Literature | Prospective falsifier |
|---|---|---|---|---|---|
| **K7 and K7R expected met, not met (26 and 28; all reference-structure arms)** | The control calibrated to V4/V1 = 0.759 depletes below the claim's floor (0.77) by its own drive; a lesion arm depletes at the same drive and cannot reach the floor unless the lesion slows depletion. Values 0.51 to 0.75. | Gates pass; Radau, BDF and DOP853 replays agree to 3.5e-8; the grid spacing is a factor of 2 (checked post hoc, section 9.1) | The K7 floor (0.77) is set by the printed relative error of one IVIEC mean and sits 0.035 below the K6 centre (0.805); the drive grid is coarse; the prior of 0.75 assumed arms would sit near the control's depletion | The paper's "unaffected" (Q05) is a qualitative statement | Per-vesicle content at all four stimulation numbers in iron-deficient and control cells with at most 5% error, which would shrink the band |
| **K1 expected not met, met (11)** | Store-raising gain lesions (DAT gain, TH gain, raised autoreceptor half-point, loading capacity up, Km down, leak down) raise the resting store by construction | none | The prior of 0.01 was set for insufficiency arms and was not conditioned on the sign of the lesion; design weakness, not a finding | Audit section 5 lists the resting ratios | none needed (identity) |
| **K6c expected not met, met (11)** | The loading and synthesis lesions that lower the store lose less in relative terms (K6c 1.06 to 1.26). Refill is saturable (`mat_v`·C/(`mat_k` + C)) and release is first order in the store, so a smaller store loses proportionally less per window. `datx1.5` raises recycling and with it the refill | none | The claim is a ratio of ratios; the band floor 1.05 is the analyst's reading of "unaffected" against "declines significantly" | Extends NG-017 (store size under capped refill) from retention on a 1 Hz train to store ratio over four windows; the 6 min time scale differs | A preparation in which store size is lowered by a route other than the transporter, measured at every stimulation |
| **K8 expected not met, met (3; `xa_k0.25`, `xa_k0.5`, `xa_k2`)** | Availability depletion collapses gross release after the first window whatever the hazard multiplier (S 0.04 to 0.36 against a band ceiling of 0.84) | none | The prior of 0.10 assumed a hazard change alone does not move S; with q = 1 the availability state always does | Paper's event counts fall in every group (Q10) | Gross release per stimulation at several intervals (section 13) |
| **K11 expected met, not met (1; `dat0.5+xd`)** | A DAT lesion lowers the resting store (0.73 at half capacity); at r = 0.5 the replete store is 0.8695, 0.0105 below the floor, and at r = 0.75 (0.936) K9 and K10 are lost (0.891 and 1.435): no point of the three-point r grid meets K9, K10 and K11 together | none | K11 is fitted through r\*, which is selected from three points; ties between r = 0.25 and 0.5 go to 0.5 | none | none needed (the claim is a fitted one) |

The K6c and K7 groups are the two that changed the design: they show that the iron-deficient store claim is not a sharp test, and that the sign of fractional store loss separates DAT from loading and synthesis lesions. The first became a post hoc check (section 9.1) and the second a candidate prediction (section 9.2).

## 9. Post hoc analyses (written after the frozen verdicts were read; none changes a verdict)

The analyses below were planned in the protocol's post hoc list and written after the scorer's outputs were read, in [posthoc.py](../experiments/phase06/posthoc.py) (commit 8bf22a0). Their outputs are in [results/phase-0.6/posthoc/](../results/phase-0.6/posthoc/) with a provenance manifest. They use the committed frozen outputs as inputs. They are labelled post hoc so that they cannot be mistaken for the frozen verdicts.

### 9.1 The iron-deficient store claim against drive-grid resolution (NG-023)

The frozen drive grid doubles at every step (20, 40, …, 640), so the control's store depletion lands at 0.759 and not at the claim's centre 0.805. A grid 8 times finer (20·2^(k/8), 41 drives) puts the control at 0.805 at m ≈ 273.6. K7 at that drive, for the single-lesion reference arms:

| arm | n_points | n_K6_and_K7 | m_min_K6_and_K7 | m_max_K6_and_K7 | m_at_control_target | V41_I_there | K7_there |
|---|---|---|---|---|---|---|---|
| datx0.75 | 41 | 9 | 134.5 | 269.1 | 273.6 | 0.775 | True |
| datx0.6 | 41 | 8 | 134.5 | 246.8 | 273.6 | 0.7499 | False |
| datx0.5 | 41 | 7 | 134.5 | 226.3 | 273.6 | 0.7278 | False |
| datx0.25 | 41 | 4 | 134.5 | 174.5 | 273.6 | 0.6342 | False |
| datx1.5 | 41 | 12 | 134.5 | 349 | 273.6 | 0.8442 | True |
| thx0.5 | 41 | 11 | 134.5 | 320 | 273.6 | 0.8346 | True |
| autox2 | 41 | 8 | 134.5 | 246.8 | 273.6 | 0.7619 | False |
| vmatx1.5 | 41 | 8 | 134.5 | 246.8 | 273.6 | 0.7599 | False |
| leakx0.5 | 41 | 7 | 134.5 | 226.3 | 273.6 | 0.726 | False |
| th@P | 41 | 9 | 134.5 | 269.1 | 273.6 | 0.7721 | True |
| vmat@P | 41 | 8 | 134.5 | 246.8 | 273.6 | 0.7572 | False |
| km@P | 41 | 8 | 134.5 | 246.8 | 273.6 | 0.757 | False |
| leak@P | 41 | 8 | 134.5 | 246.8 | 273.6 | 0.7552 | False |
| th@A | 41 | 14 | 134.5 | 415 | 273.6 | 0.8947 | True |
| vmat@A | 41 | 14 | 134.5 | 415 | 273.6 | 0.908 | True |
| km@A | 41 | 14 | 134.5 | 415 | 273.6 | 0.9091 | True |
| leak@A | 41 | 14 | 134.5 | 415 | 273.6 | 0.936 | True |
| dat@A | 41 | 2 | 134.5 | 146.7 | 273.6 | 0.5723 | False |

K7 is met by 22 of the 37 single-lesion reference arms at the control-matched drive, against 15 of 37 at the frozen drive (m = 320). The arms that gain are those whose depletion is close to the control's (mild DAT lesions: `datx0.75` reaches 0.775, 0.005 above the floor; TH and loading lesions solved to the aggregate target). DAT lesions of ×0.6 and below, `dat@A` (0.572), the autoreceptor arms ×2 and up, loading capacity up, Km down, leak down and the three P-target store-setters (0.755 to 0.757) stay below. A drive range over which K6 and K7 both hold exists for every arm (from m ≈ 134.5), and its upper end is the lowest for strong DAT lesions (146.7 for `dat@A`) and the highest for store-lowering loading and synthesis lesions (415). So the frozen E3 verdict for a DAT-insufficiency arm is "not met" only for strong lesions, and the claim separates DAT from other families by degree, not by kind. This is a measurement-definition finding about the claim and the drive grid, not about the mechanism.

### 9.2 Store against transmission: recycling and exocytosis signatures

For selected arms at their calibrated drives, the resting store, the store at the fourth onset, the first and fourth gross release, all as ratios of the iron-deficient group to control, and the per-event fraction ratio F4/F1 of the iron-deficient group:

| Arm | Resting store I/C | Store at onset of stim. 4, I/C | K6c | G1 I/C | G4 I/C | F4/F1 (I) | Store up, release down | Faster fractional loss | Slower fractional loss | Per-event fraction changes |
|---|---|---|---|---|---|---|---|---|---|---|
| datx0.75 | 0.87 | 0.832 | 0.957 | 0.87 | 0.834 | 1.009 | False | False | False | False |
| datx0.5 | 0.732 | 0.651 | 0.89 | 0.733 | 0.653 | 1.01 | False | True | False | False |
| dat@A | 0.562 | 0.38 | 0.676 | 0.559 | 0.378 | 1.008 | False | True | False | False |
| thx0.5 | 0.828 | 0.863 | 1.04 | 0.832 | 0.867 | 1.007 | False | False | False | False |
| th@A | 0.562 | 0.635 | 1.13 | 0.572 | 0.645 | 1.006 | False | False | True | False |
| vmatx0.5 | 0.696 | 0.778 | 1.12 | 0.692 | 0.769 | 1.003 | False | False | True | False |
| vmat@A | 0.562 | 0.655 | 1.17 | 0.557 | 0.646 | 1.002 | False | False | True | False |
| kmx2 | 0.834 | 0.883 | 1.06 | 0.833 | 0.88 | 1.005 | False | False | True | False |
| leakx2 | 0.701 | 0.793 | 1.13 | 0.702 | 0.792 | 1.005 | False | False | True | False |
| xb_s300 | 1 | 1.05 | 1.05 | 1.08 | 0.576 | 0.7213 | True | False | True | True |
| xd_s1800_p3600 | 1 | 0.988 | 0.988 | 1.07 | 0.503 | 0.7213 | False | False | False | True |
| vmat@P+xd | 1.25 | 1.19 | 0.955 | 1.34 | 0.608 | 0.7213 | True | False | False | True |
| dat0.5+vmat@P+xd | 1.25 | 1.08 | 0.867 | 1.34 | 0.552 | 0.7213 | True | True | False | True |
| dat0.5+th@P | 1.25 | 0.978 | 0.784 | 1.24 | 0.972 | 1.008 | False | True | False | False |

![Iron-deficient group against control at stimulation 4, every arm at its calibrated drive](../results/phase-0.6/figures/fig4_store_transmission_signatures.png)

Figure 4 plots, for every arm, the store and gross release of the iron-deficient group relative to control at the fourth stimulation, and the signature plane (K6c against the per-event fraction ratio). Table view: [fig4_store_transmission_signatures.csv](../results/phase-0.6/figures/fig4_store_transmission_signatures.csv). The signatures are:

* **Recycling-type (DAT lesions).** The store falls with the lesion (0.87, 0.73 and 0.56 for ×0.75, ×0.5 and `dat@A`), gross release falls in proportion (first and fourth stimulation ratios within 0.003 of the store ratios), the store loses a larger fraction by the fourth onset (K6c 0.957, 0.89 and 0.676) and the per-event (pool) fraction does not move (F4/F1 1.008 to 1.01). Release and content fail together.
* **Loading- and synthesis-type lesions that lower the store.** The store is lower at rest and loses a smaller fraction (K6c 1.04 to 1.17 for the arms in the table; 1.02 to 1.26 over the 13 store-lowering TH and loading arms of the grid), so the deficit narrows over the four stimulations; F4/F1 is unchanged.
* **Exocytosis-type (pore arms).** Store and release dissociate. In `xb_s300` the resting store is equal to control (1.0), the store at the fourth onset is higher (1.05) and the fourth-stimulation gross release is 0.576 of control's. In `vmat@P+xd` the iron-deficient store is raised (1.25 at rest, 1.19 at the fourth onset) while release is raised in the first stimulation (1.34) and lower in the fourth (0.608). These are the two states of "stores normal or elevated while transmission deteriorates" and "apparent insufficiency despite adequate intracellular dopamine" that the model can show, and only the pore arms show them.
* **Availability and pore are separable.** `xb_s300` keeps events per vesicle constant (0.394 at every stimulation, table T01c) and changes only the per-event fraction. The availability-only arms (`xc`) lose events per vesicle with repetition (E4/E1 at m = 640: 0.157, 0.048 and 0.019 for τ_p = 900, 3600 and 14400 s, that is a 6-, 21- and 53-fold fall) and keep the per-event fraction constant (F4/F1 = 1 to within 3e-15 in all 1080 xc cells). Only the arms with both states meet the per-event claims and the event-count claim together (NG-022).

**A sign rule over all 37 single-lesion reference arms** (read from the frozen K1 and K6c values at the primary cell after scoring; post hoc). The sign of K6c − 1 depends on the family and on the direction of the resting-store change, and the two families are opposite at equal direction:

| Family (arms) | Resting store lowered: arms | K6c | Resting store raised: arms | K6c |
|---|---|---|---|---|
| DAT capacity and `dat@A` (8) | 6 | 0.676 to 0.957 | 2 | 1.032 to 1.057 |
| TH, autoreceptor, loading capacity, Km, leak and their store-setters (29) | 13 | 1.017 to 1.261 | 16 | 0.883 to 0.987 |

A reduction of the transporter therefore predicts that the lower store falls faster, a reduction of synthesis or loading that the lower store falls slower, and the printed iron-deficient result (content preserved, K6c at least 1.05) is on the second side for a lowered store. Only `datx1.5`, a DAT over-expression, combines a raised resting store inside the K1 band with K6c at least 1.05 (1.22 and 1.057); no extension arm does, and the store-raising synthesis and loading setters give K6c 0.93 to 0.96. The rule holds in 196 of the 210 evaluable single-lesion arm-cells of the six applicability cells; the 14 exceptions are the six TH capacity arms and `th@A` at bath ×100 (both periods), where K6c is within 0.7% of 1 (0.994 to 1.007) because the calibrated drive is low (m = 80).

### 9.3 Does synthesis compensation conceal a DAT lesion? (NG-021)

Each pair is an arm with a DAT lesion against the same arm without it, both with the resting store restored to the same target by a synthesis or loading setter. Ratios are with DAT over without DAT:

| with_dat | without_dat | V0_ratio | G1_ratio | V_pre4_ratio | G4_ratio | G41_with | G41_without |
|---|---|---|---|---|---|---|---|
| dat0.75+th@P | th@P | 1 | 0.9989 | 0.9218 | 0.9214 | 0.6731 | 0.7297 |
| dat0.5+th@P | th@P | 1 | 0.9976 | 0.821 | 0.8197 | 0.5996 | 0.7297 |
| dat0.75+vmat@P | vmat@P | 1 | 1.001 | 0.9122 | 0.9148 | 0.6521 | 0.7133 |
| dat0.5+vmat@P | vmat@P | 1 | 0.9974 | 0.8044 | 0.8043 | 0.5752 | 0.7133 |
| dat0.75+th@P+xd | th@P+xd | 1 | 0.9992 | 0.9657 | 0.9657 | 0.03629 | 0.03755 |
| dat0.5+th@P+xd | th@P+xd | 1 | 0.9983 | 0.919 | 0.9191 | 0.03457 | 0.03755 |
| dat0.75+vmat@P+xd | vmat@P+xd | 1 | 1 | 0.9602 | 0.9608 | 0.03532 | 0.03677 |
| dat0.5+vmat@P+xd | vmat@P+xd | 1 | 0.998 | 0.9076 | 0.9084 | 0.03347 | 0.03677 |

At matched resting stores the first-stimulation release is unchanged (ratios 0.997 to 1.001), so the lesion is concealed at rest and at first stimulation. By the fourth onset the store is 0.80 to 0.82 of the compensated arm's for a half-capacity lesion and 0.91 to 0.92 for a three-quarter-capacity lesion, and gross release follows (0.80 to 0.82 and 0.91 to 0.92); the within-arm fourth-to-first release ratio falls from 0.73 to 0.60 (TH setter) and from 0.71 to 0.58 (loading setter) at half capacity. In the extension arms, whose gross release has collapsed after the first stimulation, the effect is smaller (0.91 to 0.97 at the fourth stimulation). This is the in-model form of the DDRI statement "compensatory synthesis conceals transporter insufficiency until sustained stimulation". It is post hoc, in a preparation the benchmark does not model (a transporter-expressing one), and the benchmark's observables (per-event fraction, content) cannot test it.

### 9.4 Interval dependence of the fitted extension (NG-025)

The extension was calibrated at one onset-to-onset interval (120 s). Changing the interval at fixed parameters gives the following F4/F1 (per-event fraction) for the pore-with-availability arms and, for contrast, two reference-structure arms, and the following events-per-vesicle ratio E4/E1:

| arm | cond | F41 30 s | F41 60 s | F41 120 s | F41 240 s | F41 480 s | F41 960 s |
|---|---|---|---|---|---|---|---|
| xd_s300_p3600 | C | 1.71 | 1.67 | 1.55 | 1.34 | 1.13 | 1.02 |
| xd_s300_p3600 | I | 0.526 | 0.603 | 0.721 | 0.856 | 0.952 | 0.992 |
| xd_s1800_p3600 | C | 1.59 | 1.58 | 1.55 | 1.51 | 1.43 | 1.29 |
| xd_s1800_p3600 | I | 0.692 | 0.702 | 0.721 | 0.755 | 0.81 | 0.881 |
| xd_s1800_p900 | C | 1.59 | 1.58 | 1.55 | 1.51 | 1.43 | 1.29 |
| xd_s1800_p14400 | C | 1.59 | 1.58 | 1.55 | 1.51 | 1.43 | 1.29 |
| datx0.5 | C | 1.01 | 1.01 | 1.01 | 1.01 | 1.01 | 1 |
| datx0.5 | I | 1.01 | 1.01 | 1.01 | 1.01 | 1.01 | 1.01 |
| th@A | C | 1.01 | 1.01 | 1.01 | 1.01 | 1.01 | 1 |
| th@A | I | 1.01 | 1.01 | 1.01 | 1.01 | 1.01 | 1 |

| arm | E4/E1 30 s | E4/E1 60 s | E4/E1 120 s | E4/E1 240 s | E4/E1 480 s | E4/E1 960 s |
|---|---|---|---|---|---|---|
| xd_s1800_p900 | 0.0484 | 0.0863 | 0.157 | 0.28 | 0.471 | 0.706 |
| xd_s1800_p3600 | 0.0187 | 0.0287 | 0.0484 | 0.0863 | 0.157 | 0.28 |
| xd_s1800_p14400 | 0.0112 | 0.0137 | 0.0187 | 0.0287 | 0.0484 | 0.0863 |

![Interval dependence of the fitted extension (post hoc, calibrated at 120 s only)](../results/phase-0.6/figures/fig6_interval_dependence_posthoc.png)

Figure 6 plots these dependences with the printed values at 120 s as reference points. Table view: [fig6_interval_dependence_posthoc.csv](../results/phase-0.6/figures/fig6_interval_dependence_posthoc.csv). Results:

* **The per-event fraction ratio depends on the interval through the pore time constant**: for τ_s = 300 s the iron-deficient F4/F1 is 0.526 at 30 s and 0.992 at 960 s, and the control's falls from 1.71 to 1.02; for τ_s = 1800 s the ranges are 0.692 to 0.881 and 1.59 to 1.29. The reference-structure arms give 1.01 at every interval.
* **The events-per-vesicle ratio depends on the interval through the availability time constant** and not on the pore: 0.0484 at 30 s and 0.706 at 960 s for τ_p = 900 s, 0.0187 to 0.28 for 3600 s and 0.0112 to 0.0863 for 14400 s. Control and iron-deficient values are identical (differences below 3e-10) because the availability state does not depend on the pore.
* **So the frozen grid, which constrained neither time constant (T13), would be constrained by an interval series.** The prediction is conditional on the extension's structure and is not independent of it.

### 9.5 Sensitivity to the reference parameters

Twenty-two one-parameter-at-a-time variants of the printed parameters (the Stage A3 variant set) were run for ten representative arms (the drive re-calibrated on the variant's control each time):

| Claim | Cells (22 variants x 10 arms) | Status differs from base | Where (first four) |
|---|---|---|---|
| K4 | 220 | 0 |  |
| K5 | 220 | 0 |  |
| K6c | 220 | 2 | xb_s300/dat_k_1.6; xb_s300/dat_k_2 |
| K7 | 220 | 21 | datx0.5/dat_v_x0.5; th@P/dat_v_x0.5; dat0.5+vmat@P+xd/dat_v_x0.5; th@P/dat_v_x2 ... |
| K8 | 220 | 0 |  |
| K12 | 220 | 0 |  |
| K13 | 220 | 0 |  |

K4, K5, K8, K12 and K13 never change status in 220 cells each. K6c changes in two cells (`xb_s300` with the DAT Michaelis constant raised to ×1.6 and ×2: 1.0403 and 1.0418, below the floor 1.05). K7 changes in 21 of 220 cells, all marginal because the control's depletion moves relative to the band floor. In total 23 of 1540 claim cells change status. None of the headline verdicts of sections 5 to 7 rests on a claim that moves in this analysis, except the borderline K6c of the smallest defensible model.

### 9.6 Reproducibility of the post hoc job and of the frozen grid

The post hoc job was run twice into the same path (first run 05:36 to 05:42, rerun 05:48 to 05:55, same code except the added provenance manifest); the seven CSV files are byte-identical (`sha256sum -c` of the first-run hashes, [posthoc_rerun_comparison.log](../results/phase-0.6/posthoc_rerun_comparison.log)).

The whole frozen grid was then run a second time at 8bf22a0 into a fresh directory (same command with another `--out`; 377.4 s, 414 arm-cells, 0 numerical failures, every gate passing at its erratum tolerance) and scored by the same scorer. Seven raw data files (calibrations, drive selection, failure list, reference drive, schedules, scenario schedules, systems) are byte-identical to the committed run, and so are eight of the ten scored files (arms, claims, observables, rescue, robustness, scenarios, severity table, surprises). The scorer prints the committed verdict lines (Q1 "Not reproduced (control facilitation, K4)", Q2 "not distinguished within 0.5 claims at lambda 1", NG-H5 row iii). Four files are not byte-identical, for stated reasons:

| File | What differs |
|---|---|
| `gates.json` | The detail text of gate 8 holds the hashes of the scorer and its tests, which changed when the guard was added after the first run (Erratum 2) |
| `run_manifest.json` | Command, git HEAD, uncommitted paths, protocol hash (Erratum 2 was added after the first run), elapsed time (406.6 s against 377.4 s) and the hashes of `score.py` and its tests |
| `score_manifest.json` | The hashes of the inputs `gates.json` and `run_manifest.json` |
| `verdict.json` | Parsed content equal. The bytes differ only in the key order of `persistence_reproducing_sd19`, which `score.py` builds by iterating a Python set of arm names, whose order depends on the process's string hash seed. This formatting nondeterminism was left unfixed so that the code that produced the committed scoring stays unchanged |

Commands and actual output are in [rerun_comparison.log](../results/phase-0.6/rerun_comparison.log), with the rerun's stdout ([rerun_run_stdout.log](../results/phase-0.6/rerun_run_stdout.log)) and scoring stdout ([rerun_score_stdout.log](../results/phase-0.6/rerun_score_stdout.log)). The rerun's own directory (10 MB) is not committed; the log holds its hashes. It shows that the computation is deterministic on this platform and software version. It is not an independent replication, since it uses the same code, solver and platform.

## 10. Evidence for and against DDRI

DDRI is the hypothesis NG-H5, proposed by Noah Logan: developmental iron restriction causes a persistent DAT insufficiency that impairs dopamine recycling and produces a disproportionate failure of sustained neurotransmission despite compensatory synthesis. The benchmark tests one operationalization (a chronic DAT-capacity reduction with or without compensation) against one cell line's repeated-stimulation values. Results are listed by what they bear on, with equal weight given to the entries that count against it.

**Against, or limiting, DDRI as operationalized**

| # | Evidence | Where | Class |
|---|---|---|---|
| 1 | DAT-insufficiency arms alone never meet E1, E2 or E4 in any of six applicability cells, and no reference-structure arm can: the pool fraction is fixed near 1 by the first-order release | 4, 5.1, 5.3 | frozen verdict; structural |
| 2 | A DAT lesion lowers the resting store (0.87 to 0.56 of control), whereas the paper's per-vesicle content is higher (1.25) and `dat@P` is unreachable. With the aggregate target (0.56) `dat@A` reaches the store ratio (K1A) and then fails K4, K5, K6c (0.676), K7 (0.513), K7R and K8, meeting only K2 and K3 among the held-out claims (H = 0.25; K2 and K3 are F1 ratios near 1, which any arm that leaves the pool fraction unchanged gives) | 5.2 | frozen verdict |
| 3 | DAT lesions predict a faster fractional store loss (K6c 0.68 to 0.96), the paper reports iron-deficient content unaffected while control declines (K6c at least 1.05). Directionally opposite. The only one of the 67 arms that meets both the raised resting content (K1) and K6c at least 1.05 is a DAT over-expression (`datx1.5`: 1.22 and 1.057), the opposite sign to a DDRI lesion; both claims were held out and it appeared in the surprise list (section 8). This concerns the reference structure, not iron biology | 5.2, 8, 9.2 | frozen claims, HELD; sign rule post hoc |
| 4 | The signature index S of a DAT arm is 1.01 (release falls with the store), the data give S at most 0.72 (K8 not met by any reference arm) | 5.2 | frozen claim, HELD |
| 5 | DAT was not necessary in any of 10 pairs; the DAT arm met no more claims and the extra parameter lowers its penalized score | 5.3 | frozen verdict |
| 6 | The paper's own explanations are pore stability, releasable-vesicle depletion, raised TH and fewer vesicles, none of which is recycling. PC12 cells reportedly express a norepinephrine transporter and no dopamine transporter (search-summary level) | evidence record sections 2 and 6 | established literature; applicability |

**For, or not against, DDRI**

| # | Evidence | Where | Class |
|---|---|---|---|
| 1 | In the model, synthesis or loading compensation that restores the resting store hides a DAT lesion at rest and in the first stimulation and not later (fourth stimulation 0.80 to 0.82 of the compensated arm at half capacity) | 9.3 | post hoc, in-model |
| 2 | Six DAT-containing arms with the exocytotic extension meet E1 to E4 at the primary cell and two at bath ×100, so the benchmark does not exclude a DAT contribution | 5.3 | frozen verdict; E1, E2 and E4 fitted |
| 3 | DAT arms are not distinguished from loading and synthesis arms by the store-ratio rescue in the reference combinations (degeneracy), so the benchmark cannot exclude DAT on rescue grounds | 7 | frozen verdict |
| 4 | The benchmark has no recycling observable (no clearance, no extracellular time course, no transporter status) | evidence record | measurement limit |

**What would change the assessment.** A DAT-expressing, iron-deficient preparation in which per-vesicle content is preserved or higher than control while release per event falls would make the recycling operationalization not the dominant route, and a preparation in which content falls faster in iron deficiency, with the DAT blocker mimicking it, would support it (the protocol's prospective falsifier, section "Falsification conditions"). Neither exists in the repository. DDRI therefore stays an unvalidated mechanistic hypothesis, "partly compatible" by decision row (iii), and is not falsified by this phase.

**Discovery watch.** What the phase found for each requested item:

| Item | Finding | Section | Registry |
|---|---|---|---|
| Recycling against exocytosis signatures | DAT: store and release fall together, faster fractional store loss, per-event fraction unchanged. Pore: per-event fraction changes, store and release dissociate | 9.2 | NG-020, NG-022 |
| Availability and release efficiency dysregulating independently | Separate states with separate signatures: events per vesicle (availability) and per-event fraction (pore); both are needed together | 9.2 | NG-022 |
| Stores normal or elevated while transmission deteriorates | Pore arms: store 1.0 to 1.25 at rest, 1.05 to 1.19 at the fourth onset, fourth-stimulation release 0.58 to 0.61 of control | 9.2 | NG-022 |
| Apparent insufficiency despite adequate intracellular dopamine | Same arms; adequate store, falling per-event fraction | 9.2 | NG-022 |
| Synthesis compensation concealing transporter dysfunction | Yes in the model, at rest and first stimulation, not by the fourth | 9.3 | NG-021 |
| The Phase 0.5A3 vesicular bottleneck (NG-017) | Extends to the sign of K6c for store-lowering lesions over four windows | 5.2, 8 | NG-020 |
| Whether DDRI is insufficient alone | DAT alone is not sufficient (E1, E2, E4) and not necessary in any pair | 5.3 | NG-H5 |
| Established, reproduced, novel and independently supported | Section 1 | 1 | all |

## 11. Registry and index changes

`evidence/discoveries.json` has one updated entry (NG-H5, status qualifier and evidence added; never "Falsified") and eight new entries. Each new entry carries the originating commit, an executable command, alternative explanations, the prospective falsifier and the validation it would need. [DISCOVERIES.md](../DISCOVERIES.md) has the matching index rows.

| ID | Claim in one line | Status | Commit |
|---|---|---|---|
| NG-H5 | DDRI: DAT-capacity operationalization not sufficient and not necessary for the benchmark endpoints; partly compatible (row iii); not falsified | Unvalidated mechanistic hypothesis (qualified) | 03d8008 |
| NG-019 | In the reference structure the pool fraction released per stimulation is set by drive and leak, not by the store; F4/F1 1.0000 to 1.088 against the benchmark's 1.55 | Reproduced computational finding | 0e707cd |
| NG-020 | A DAT lesion predicts faster fractional store loss (K6c 0.68 to 0.96), store-lowering loading and synthesis lesions slower (1.02 to 1.26) | Reproduced computational finding | 0e707cd |
| NG-021 | Compensation of the resting store conceals a DAT lesion at rest and first stimulation, not by the fourth (0.80 to 0.82 at half capacity) | Candidate novel prediction | 8bf22a0 |
| NG-022 | The benchmark's per-event fractions need a pore-like state and its event counts an availability state; neither alone meets both | Reproduced computational finding | 0e707cd |
| NG-023 | The K7 verdict depends on the drive-grid resolution (15 of 37 arms at m = 320, 22 of 37 at m ≈ 273.6) | Reproduced computational finding | 8bf22a0 |
| NG-024 | A slow graded recovery of the arm's parameter values (48 to 96 h time constant over the 24 h repletion) reproduces the printed partial restoration in the extension arms; persistence and state lag do not | Candidate novel prediction | 0e707cd |
| NG-025 | The fitted extension's F4/F1 and E4/E1 depend on the interval through τ_s and τ_p; reference arms do not | Candidate novel prediction | 8bf22a0 |
| NG-026 | Rescue of the store and per-event fraction is degenerate between DAT and loading or synthesis; no single component rescues a combination | Reproduced computational finding | 0e707cd |

No literature search was made for the candidate predictions beyond the evidence record and the repository's earlier phases, so none is claimed as new to the field; "novel" means untested here. NG-016 is reserved by the unmerged `phase-0.5b-1` branch and is not used.

## 12. Limits and what was not done

* **The benchmark is thin.** Printed means of one cell line from one laboratory with an undefined plus/minus, no raw data, magnitudes of several endpoints unread (figure bars, Supporting Information, cited references; two attempts to read cited references were refused by the session's permission classifier and were not retried or worked around, see the evidence record). Bands are the analyst's two-standard-error readings, and the strict reading removes E3 and E4 for every arm (section 5.1).
* **The preparation lacks the hypothesis's transporter** (search-summary level, primary papers unread), so no DAT result here is a statement about dopamine terminals.
* **Fitted claims are not tests.** For arms with a pore state E1, E2 and E4 are fitted by construction, and the extension's rank rests on them. Only K7, K7R, K12 and K6c are held out for it, and K7 is a weak test (section 8). The count T includes fitted claims, which is why the penalized ranking changes the leader.
* **Borderline claims.** K9 sits at 0.755 to 0.758 against a band edge of 0.76 for every extension arm; the smallest defensible model rests on K6c = 1.0546 against 1.05; the restoration fraction r\* has three grid values; the xd arms' calibrated drive m = 640 is the grid edge (the control's store depletion there is 0.892, not 0.805); the gross-release collapse of the availability arms (about 12-fold over four stimulations at m = 640) is a model property that no value read constrains.
* **Frozen-rule readings.** The smallest-defensible-model rule is frozen but `score.py` had no code for it; it was applied after scoring to `arms.csv` ([report_tables.py](../experiments/phase06/report_tables.py), table T07b). Two gate tolerances failed at their frozen values (section 3) and one scorer guard was added after the run and before scoring (Erratum 2).
* **Model scope.** One effective terminal, deterministic schedules, no iron, no extracellular time course or clearance, no spike kinetics or calcium, uniform vesicle content, one-way coupling (pore and availability do not depend on content), vesicle number constant across conditions in mapping P. Drive m is a nuisance parameter and the map from 100 mM K⁺ to m is not established.
* **Selection.** The best severity of a grid family is chosen by the scoring rule (three to seven severities), a multiplicity the severity tables expose. Priors were the analyst's and were not conditioned on the sign of a lesion (K1), which produced 11 predictable surprise cells.
* **Not done.** Norepinephrine, spike kinetics, calcium, the benchmark's peak-current and half-width observations (Q11 to Q14), per-vesicle heterogeneity, any clinical, diagnostic or human comparison, and any ADHD analysis, by the charter. No claim is made about protein damage, a critical window or permanence.

## 13. The experiment that would best distinguish the surviving mechanisms

**Surviving arms**: the pore state (efficiency of release per event), the availability state (events per vesicle), a store-setting lesion in loading or synthesis, and a DAT contribution that the benchmark neither supports nor excludes. They differ in four observables the benchmark does not report together.

**Design.** The paper's protocol (four 5 s stimulations with 100 mM K⁺) in control, iron-deficient and iron-repleted cells, in a preparation with measured transporter status (ideally one pair with and one without a dopamine transporter), repeated at onset-to-onset intervals of 30, 60, 120, 240, 480 and 960 s. At each stimulation number and interval, read in separate cells: release per event, molecules per vesicle before the stimulation (from other cells, as in the paper), events per cell and spike shape; and at 24, 48 and 96 h after repletion for the restored condition. Add one arm with a pore-stabilizing manipulation and one with a transporter blocker, and measure cytosolic dopamine and extracellular clearance where possible.

| Measurement | Reference-structure arms (DAT, TH, loading) | Pore state (`xb`, `xd`) | Availability state (`xc`, `xd`) |
|---|---|---|---|
| Iron-deficient F4/F1 against interval | about 1.01 at every interval | rises toward 1 with the interval; 0.53, 0.60, 0.72, 0.86, 0.95, 0.99 for τ_s = 300 s (0.69 to 0.88 for 1800 s) | 1 (no pore) |
| Control F4/F1 against interval | about 1.01 | falls toward 1: 1.71 to 1.02 (τ_s = 300 s) | 1 |
| Events per vesicle E4/E1 against interval | not defined | constant (0.394 per stimulation at the calibrated drive) | recovers with the interval: 0.048, 0.086, 0.157, 0.28, 0.47, 0.71 for τ_p = 900 s |
| Iron-deficient content fall relative to control (K6c) | DAT 0.68 to 0.96, store-lowering loading or synthesis 1.02 to 1.26 | 1.05 (pore only) | 0.99 |
| Effect of a pore stabilizer on iron-deficient F4/F1 | none | restores toward control | none |
| Effect of a transporter blocker on content over repetition | faster fractional fall in a transporter-expressing preparation | none | none |
| Recovery after repletion (F4(R)/F4(C)) | complete or none | graded with the parameter time constant: 0.69 at 48 h, 0.57 at 96 h (0.99 at 2 h) | as pore |

**Why this experiment.** It is the only single design that separates all four groups on measured quantities: the interval dependence of F4/F1 (pore time constant), of events per vesicle (availability time constant), of content (DAT against loading and synthesis through the sign of K6c) and of the restoration time course (graded parameter recovery against persistence). It addresses the two frozen identifiability gaps (T13). Measurements beyond the paper that resolve the degenerate pairs of section 7: cytosolic dopamine, extracellular clearance with a DAT blocker, TH activity or phosphorylation with L-DOPA accumulation after decarboxylase blockade, and VMAT pharmacology. Requirements for any external test (raw data, a measured transporter status, several intervals and stimulus strengths) are listed in the protocol.

## 14. Reproduction and records

```
python -m unittest discover -s tests                                                  # whole suite, log results/phase-0.6/suite_final.log
python -m experiments.phase06.audit                                                   # Experiment A (no benchmark schedule)
python -m experiments.phase06.run --out results/phase-0.6/run --workers 4             # gates, grid, scenarios, replays (406.6 s)
python -m experiments.phase06.score --run results/phase-0.6/run                       # frozen claims, arms, decisions
python -m experiments.phase06.posthoc --run results/phase-0.6/run --out results/phase-0.6/posthoc --workers 4
python -m experiments.phase06.figures --run results/phase-0.6/run --posthoc results/phase-0.6/posthoc --out results/phase-0.6/figures
python -m experiments.phase06.report_tables --run results/phase-0.6/run --posthoc results/phase-0.6/posthoc --out results/phase-0.6/report_tables.md
sha256sum -c manifests/phase06-sha256.txt                                             # code, data, results, figures, documents
```

* **Environment.** Python 3.13.18, numpy 2.3.5, scipy 1.17.0, matplotlib 3.10.8, Linux x86_64. LSODA with rtol 2e-9 and atol 1e-12 for every run, Radau, BDF and DOP853 for replays. No random numbers. `run` refuses to write into a directory that already holds a run.
* **Commits.** Protocol freeze 03d8008; hypothesis registration 7bfb094; pre-run code and tests 4fcb9c5; frozen grid raw outputs 6aa0e0b (run at 4fcb9c5); scorer outputs 0e707cd; post hoc, figures and report tables 8bf22a0. The report, registry, checkpoint and manifest are in the commit that follows 8bf22a0.
* **Records.** [run_manifest.json](../results/phase-0.6/run/run_manifest.json) (command, git HEAD, versions, solver settings, SHA-256 of every source and input file, the protocol hash at freeze and at run time), [score_manifest.json](../results/phase-0.6/run/score_manifest.json), [posthoc_manifest.json](../results/phase-0.6/posthoc/posthoc_manifest.json), [figures_manifest.json](../results/phase-0.6/figures/figures_manifest.json), actual stdout and stderr in `results/phase-0.6/*.log`, the SHA-256 manifest [manifests/phase06-sha256.txt](../manifests/phase06-sha256.txt), the suite log and the rerun comparison ([rerun_comparison.log](../results/phase-0.6/rerun_comparison.log)). The manifests record uncommitted files at generation time; the code they name was committed unchanged in 8bf22a0.
* **Tests executed.** Pre-run suite 259 tests ([suite_pre_run.log](../results/phase-0.6/suite_pre_run.log)); scorer tests after the guard 33 ([score_tests_after_guard.log](../results/phase-0.6/score_tests_after_guard.log)); the final suite, run after all code, test and registry edits and before the manifest was written, is 292 tests, all OK ([suite_final.log](../results/phase-0.6/suite_final.log)). The rerun of the frozen grid is in section 9.6. Phase 0.6 tests are verification only. Nothing in this report is independent biological validation.
