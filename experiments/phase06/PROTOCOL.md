# Prospective benchmark freeze • Phase 0.6 • 10 December 2026

Which biochemical mechanisms can reproduce the repeated-stimulation behaviour that an independent laboratory reported for iron-deficient and iron-repleted PC12 cells, and which cannot? The benchmark is Wang, Gu and Ewing (2022, Angew. Chem. Int. Ed. 61, e202200716, DOI 10.1002/anie.202200716, PMC9315038): four 5 s stimulations with 100 mM K⁺, 2 min apart, in control, deferoxamine-treated (iron deficient) and deferoxamine-then-ferric-ammonium-citrate (iron replete) cells. The reference equations are those of the Best (2009) reconstruction at 714fec4, unchanged. This protocol was written at 968116c (Phase 0.5 Stage A3, final), 84ae8bd (evidence record) and 0e64513 (structural audit). One effective terminal, equal model volumes, deterministic schedules. No benchmark schedule had been integrated when it was frozen. Agreement with this benchmark is, at its strongest, *benchmark agreement* or *mechanistic compatibility*. It is never independent biological validation: the data are summary statistics of one cell line from one laboratory, partly unread, with an undefined plus/minus, and no raw data are available ([evidence record](../../docs/PHASE_0_6_EVIDENCE.md)).

**Not tested here.**

* **Any clinical, diagnostic or human comparison.** AGENTS.md puts clinical applicability outside project scope. No ADHD analysis is made in this phase and none is implied.
* **Iron.** The model has no iron. Every lesion multiplier is a dimensionless parameter replacement and is never converted to an iron level, a chelator dose or a protein amount.
* **Norepinephrine, spike kinetics, calcium, the extracellular concentration time course, per-vesicle heterogeneity.** The benchmark's peak-current and half-width observations (Q11 to Q14) and calcium rise (Q15) are not modelled.
* **Whether any arm is biologically right.** The protocol asks which arms can and cannot represent the printed observations, how many fitted parameters each needs, and what a distinguishing experiment would be.

## Hypotheses under test

**NG-H5, Developmental Dopamine Recycling Insufficiency (DDRI), proposed by Noah Logan.** Developmental iron restriction causes a persistent dopamine-transporter (DAT) insufficiency, which impairs dopamine recycling and produces a disproportionate failure of sustained neurotransmission despite compensatory synthesis. DDRI is an unvalidated mechanistic hypothesis. Phase 0.6 tests one operationalization in the reference structure: **a chronic DAT-capacity reduction, with or without synthesis or loading compensation, reproduces the benchmark's repeated-stimulation endpoints.** The benchmark's preparation is PC12 cells, which search summaries report to express a norepinephrine transporter and no dopamine transporter ([pc12_applicability.tsv](../../evidence/phase06/pc12_applicability.tsv) A01, primary papers unread). A negative result therefore cannot falsify DDRI as a statement about dopamine terminals. The decision table below separates *not supported by the benchmark* from *falsified*, and never uses the second in this phase.

**Competing mechanisms**, each a separate arm built independently of the others:

| Arm | Mechanism | Where it comes from |
|---|---|---|
| C1 | DAT capacity insufficiency (reuptake, recycling) | DDRI; the Stage A3 severity grid |
| C2 | TH dysfunction (reduced or raised capacity; autoreceptor feedback as a synthesis regulator) | the paper's cited raised TH and lower D2 |
| C3 | Vesicular loading: VMAT capacity, saturation constant, leak | the paper's "synthesis and loading" account; the Phase 0.5A3 capped-refill finding (NG-017) |
| C4 | Exocytotic dysfunction, a separate extension, three sub-arms: **a** fusion probability, **b** fusion-pore behaviour (per-event fraction), **c** releasable-vesicle availability; **d** pore behaviour with availability | the paper's fusion-pore and releasable-vesicle explanations |
| C5 | Combinations of the above | the user's list; see the combination table |

Classes for Q2 below: **C1** the DAT arms, **C2** the TH and autoreceptor arms, **C3** the vmat, km and leak arms, **C4** the extension arms alone, **C5** the combinations.

The paper's "fewer vesicles" explanation enters as **mapping A** (aggregate pool) and as the vesicle number N of the extension; it is not an arm.

## What was looked at before this freeze

Disclosed because it shaped the design. **No benchmark schedule, K⁺ stimulation, lesion train, extension state or restoration scenario was integrated before this freeze.**

1. **The paper's printed values and directions** (every row of [wang2022_measurements.tsv](../../evidence/phase06/wang2022_measurements.tsv); 36 of 36 checks pass against the downloaded page), and the derived quantities of [wang2022_derived.tsv](../../evidence/phase06/wang2022_derived.tsv). The analyst also knew the four endpoint directions from the request. **They are not blind predictions.** Not read: Supporting Information, figure bar values, cited references, the paper's experimental section (see the evidence record, section 1).
2. **The Experiment A audit** (0e64513): resting equilibria of every single-component lesion in the frozen grids (store ratios in [PHASE_0_6_AUDIT.md](../../docs/PHASE_0_6_AUDIT.md) section 5), the 5 s window pool fraction from scaled stores (the only stimulation-like integration, with the other eight states at equilibrium and a scaled store), the exact frozen-refill identity, the linearization (time scales 5.03, 1.22, 0.860, 0.290, 0.148 h and 47, 5, 0.09 s) and the derived signature index bound. **These results shaped the claims below:** the store moves the pool fraction by at most 6% in 5 s, so reference arms cannot produce facilitation or a fall of release at preserved content.
3. **Search summaries** of PC12 transporter, receptor and vesicle literature (section 6 of the evidence record). Primary pages were not opened.
4. **Earlier phases**: NG-008, NG-009 (recycling sets sustained output), NG-017 (store size under a capped refill), NG-H4 (DAT-gain claim failed), and the Stage A3 post hoc diagnostics.

**Calibration overlap.** The reference parameters pre-date the benchmark and contain no PC12 data. Targets used in calibration here are the benchmark's own first-stimulation numbers and the control's store depletion (rule R2); rule-by-rule classes are in the claim table. **Selection effect.** Severity grids are conventions chosen before any run; the best-severity arm of each family is chosen by the scoring rule, which is a multiplicity the penalty and the arm-level table expose.

## Evidence classes, mappings and measurement limits (frozen)

* **Per-event fraction (the paper's "fraction of release").** A per-vesicle ratio of two population means from different cells, SCA molecules per event over IVIEC molecules per vesicle. Reference arms have only the pool fraction G/V (mapping F, below). Extension arms have the per-event fraction.
* **Mapping P (primary).** Vesicle number N is constant across conditions and stimulations, so per-vesicle content is proportional to the store V. Content targets: store ratio 1.2485 (iron deficient), 1.0888 (iron replete).
* **Mapping A (secondary).** V is proportional to N times content, with the authors' rough N ratios 0.45 and 0.66. Aggregate targets 0.5618 and 0.7186. The N ratios carry no printed uncertainty, so mapping A's bands understate its uncertainty.
* **Mapping F (auxiliary, known to be violated).** Every vesicle fuses once per stimulation, so the pool fraction equals the per-event fraction. The paper prints significant event-count declines across stimulations in all groups, so mapping F cannot hold for all four stimulations. Reference arms are scored on the pool fraction under mapping F and on the signature index; this is stated, not hidden.
* **Uniform content.** The extension assumes every vesicle holds V/N. A vesicle that has just released a fraction f holds less; the extension lumps its return into the re-priming time.
* **One-way coupling.** In the extension the pore and availability states do not depend on content, so a store change cannot change release competence. This limits C4 and is a documented non-representability, not a result.
* **Signature index** S = (G₄/G₁)/(V₄⁻/V₁⁻), with G_n the evoked gross release in stimulation n and V_n⁻ the store at its onset. In the data S = (E₄/E₁)(F₄/F₁) when N is constant, so the iron-deficient group has S ≤ 0.72 (E₄/E₁ < 1).
* **Plus/minus.** Bands use the printed plus/minus as a standard error (the lenient reading, "SEM"). Verdicts under the strict reading (a standard deviation of 19 cells, "SD19") are reported alongside and never change a verdict.

## Schedule, drive and applicability variants

Each condition starts from its own resting equilibrium (absolute rate residual below 1e-8 µM/h). Four stimulations of 5 s, onset to onset **120 s (primary)** or **125 s** (a 120 s gap after each stimulation), no stimulation after the fourth. During a stimulation the evoked release rate is `m` times the printed resting rate at the start: the reference arms use `fire = m·fire₀` and the extension arms the form below. **The map from 100 mM K⁺ to `m` is not established.** `m` is a nuisance parameter on the grid **20, 40, 80, 160, 320, 640**, the same for every arm and condition. It is **calibrated on the control only (rule R2)** and is then fixed for the other conditions of the same arm. For reference only, the multiplier at which the control reference model releases the printed 56% of its pool in the first window (mapping F) is computed and reported (about 590 by the audit's closed form); it is not used for scoring.

**Applicability variants.** B1 is the terminal as printed (`remove` 400 per hour). B2 and B3 multiply `remove` by **1, 10, 100** (B1, B2, B3) to stand for a bath that clears extracellular dopamine faster than a closed terminal. Each variant has its own control and its own store-setter solves. B1 with the 120 s schedule is **primary**. The 125 s schedule and B2, B3 are sensitivities; a verdict that changes with them is reported as applicability-dependent.

## Arms

All lesions are parameter replacements of printed `Params` values; a lesion is a dict of multipliers (`experiments/phase06/arms.py`). No reference equation is changed.

**Reference arms, grid mode (27 arms).** DAT capacity `dat_v` × {0.75, 0.6, 0.5, 0.4, 0.25}, with × {1.25, 1.5} as a gain sensitivity; TH capacity `th_v` × {0.25, 0.5, 0.75, 1.25, 1.5, 2}; autoreceptor half-point `auto_ref` × {1.5, 2, 4, 8}; vesicular loading capacity `mat_v` × {0.5, 0.75, 1.5, 2}; loading half-saturation `mat_k` × {0.5, 2, 4}; leak × {0.5, 2, 4}. Condition I is the lesion; condition C is the reference.

**Reference arms, calibrated mode, rule R1 (11 arms).** A store-setter family (th, auto, vmat, km, leak) is given the multiplier at which the resting store of condition I equals the target store ratio, solved by `brentq` on the log multiplier within the bounds below, tolerance 1e-6 relative. Targets: **1.2485 (mapping P, "@P") and 0.5618 (mapping A, "@A")**. DAT capacity is tried at the A target only (bounds 0.05 to 1); at the P target it is unreachable by construction (an insufficiency lowers the store) and is recorded as UNREACHABLE without integration. A target outside the bounds is a result, not a failure.

| Family | th | auto | vmat | km | leak | dat |
|---|---|---|---|---|---|---|
| Bounds on the multiplier | 0.05 to 4 | 1 to 16 | 0.1 to 4 | 0.1 to 16 | 0.1 to 16 | 0.05 to 1 |

**Extension C4 (17 arms alone).** A wrapper that calls the nine unchanged reference equations with `fire` replaced by a time-dependent value, and adds two dimensionless states. Notation: V store (µM-equivalent of the normalized common volume, equal weights: a change of concentration equals a change of amount), N releasable vesicles (a scale; cancels in every ratio), ρ the fraction of them available for release, f the fraction of a vesicle's content released per fusion event, h the fusion hazard per available vesicle (1/s), s(t) the stimulation indicator (1 in the 5 s windows, 0 otherwise).

    resting release          R_rest = fire₀ V                                    (reference, unchanged)
    evoked release           R_ev   = (N ρ h s)(f V/N) = s h ρ f V               (µM/s;  events/s = N ρ h s)
    fire(t) in 1/h           fire₀ + 3600 s h ρ f
    availability             dρ/dt = −q s h ρ + (1 − ρ)/τ_p,   ρ(0) = ρ₀ = 1
    pore state               dx/dt = ε s − (x − x₀)/τ_s,        f = σ(x) = 1/(1 + e^(−x)),   x(0) = x₀
    hazard (set by control)  h = (m − 1) fire₀ / (3600 F₁^C) = (m − 1)/(3600 · 0.56) per second, fire₀ = 1 per hour, times κ_h in the iron-deficient group of C4a

*Flux basis and balance.* R_ev moves amount from V to E at equal weights, so d(C + V + E)/dt = AADC − cytosolic loss − CATAB − removal holds exactly as printed; ρ and x carry no dopamine. The engine checks this balance on every segment. *Reduction identity.* With `q = 0` and `ε = 0`, `f ≡ σ(x₀)` and `ρ ≡ 1`, so fire(t) = fire₀ + 3600 h σ(x₀) = m fire₀ when σ(x₀) = F₁^C: the trajectory equals the reference arm with `fire = m·fire₀` to integrator tolerance; with s = 0 it equals the reference at all times. *Non-identifiability (S4).* Only the product h ρ f enters the nine equations, so (N, h, f₀) triples with equal products give identical V, C, E. ρ and x do not depend on V, C or E, so F_n, E_n and their ratios are properties of the two-state subsystem alone and are computed from it in closed form for calibration and for an independent check.

Observables per stimulation n, from accumulators over its window: Ē_n = ∫ s h ρ dt (events per vesicle), W_n = ∫ s h ρ f dt, **F_n = W_n/Ē_n** (the event-weighted per-event fraction, the model counterpart of the paper's fraction of release), G_n = ∫ s h ρ f V dt (evoked gross release, µM), V_n⁻ the store at onset. For reference arms F_n is replaced by the pool fraction G_n/V_n⁻ (mapping F) and Ē_n is **not representable**.

| Sub-arm | q | pore (ε, x₀) | iron-dependent parameter | grids |
|---|---|---|---|---|
| **a** fusion probability | 1 | off, f = σ(x₀) fixed | hazard multiplier κ_h of condition I | κ_h ∈ {0.25, 0.5, 2}; τ_p central |
| **b** fusion-pore behaviour | 0 | on | ε of each condition | τ_s ∈ {300, 1800} s |
| **c** releasable availability | 1 | off | re-priming time of condition I, multiplier a | a ∈ {1, 4}; τ_p ∈ {900, 3600, 14400} s |
| **d** pore with availability | 1 | on | ε of each condition | τ_s ∈ {300, 1800} s; τ_p ∈ {900, 3600, 14400} s |

Central settings: τ_s = 1800 s, τ_p = 3600 s. ρ₀ = 1 and q = 1 when availability is on. `m` is a nominal multiplier: the initial evoked release rate is exactly m·fire₀·V in arms without pore dynamics and within the first-window drift of f otherwise. The pore rate ε is solved on [−5, 5] per second. **The onset fraction x₀ is solved per condition so that the event-weighted F₁ equals the printed value: 0.56 (C), 0.61 (I), 0.54 (R).** ε is solved so that F₄/F₁ equals the printed ratio of its condition: **1.5536 (C), 0.7213 (I), 1.0556 (R)**, by `brentq` with inner solves of x₀, tolerance 1e-9. These are calibrations, listed as fitted parameters below; the extension is therefore *descriptive* for the endpoints it is calibrated on and predictive only for the claims classed HELD. Condition R of an extension arm interpolates its iron-dependent parameter between I and C by the restoration fraction r on the value scale (ε_R = ε_C + (1 − r)(ε_I − ε_C), likewise κ_h and a).

**Combinations (C5, 12 arms), extension at central settings, sub-arm d or reference only.** Store-setter solves use rule R1 at the P target given the other components.

| Arm | Components |
|---|---|
| DAT+TH | DAT capacity d ∈ {0.75, 0.5}; TH multiplier solved at the P target (synthesis compensation) |
| DAT+loading | DAT d ∈ {0.75, 0.5}; vmat multiplier solved at the P target |
| DAT+exocytotic | DAT d ∈ {0.75, 0.5} with sub-arm d |
| loading+exocytotic | vmat solved at the P target with sub-arm d; TH solved at the P target with sub-arm d |
| DAT+store-setter+exocytotic | DAT d ∈ {0.75, 0.5} with a P-target setter, vmat or th, and sub-arm d (4 arms) |

Total: 27 + 11 + 17 + 12 = 67 arms plus the unchanged control (Experiment B). Each is run at 3 bath variants × 2 schedule readings × 6 drive values.

## Common calibration and selection rules

* **R1 (baseline content).** Store-setter solve as above. The arm's baseline claim K1 (or K1A for an A-target arm) is then a calibration target.
* **R2 (drive).** For each arm and each variant cell, the control's store ratio V₄⁻/V₁⁻ is computed at every grid `m`. **m_cal is the grid value with V₄⁻/V₁⁻ closest to 0.805** (the centre of K6), ties to the smaller `m`. K6 is a calibration claim: it is MET iff the closest value lies inside its band. Every other claim of the cell is scored at m_cal. Nothing else selects `m`; no condition of any arm has its own `m`.
* **R3 (restoration of the R condition).** Condition R is the lesion moved a fraction r of the way back to control on the value scale, common to all components of the arm, for r ∈ {0.25, 0.5, 0.75}. **r\*** is the value of r at which the most of K9, K10, K11 (K11A for A-target arms) are MET; ties to the value closest to 0.5, then the smaller. K9, K10, K11 are fitted by r*, and K7R is scored at r*.
* **R4 (no other tuning).** No lesion, band, window, schedule or definition is changed after a model output has been seen.

## Scenarios D and E (run at the primary cell, at m_cal)

**D, iron restoration and persistence.** A scenario sets, per component of the arm (DAT lesion, store-setter lesion, exocytotic parameters), whether it persists (r = 0) or is restored (r = 1) in condition R. For an arm with components K, all 2^|K| patterns are run and named: **D1** nothing persists (all parameters normalize); **D2** only DAT persists (synthesis, loading and exocytosis normalize); **D3** only the loading component persists (vmat, km or leak setter); **D4** only the exocytotic component persists; **D5** two or more persist; **D7** only a synthesis setter (TH or autoreceptor) persists; **D6** all parameters normalize at time zero but states have not recovered. D6 starts from the iron-deficient equilibrium with control parameters, rests for T_obs hours and then runs the schedule, for **T_obs = 0.25, 0.5, 1, 2, 4, 8, 24 h**. **D6b**: all parameters recover on the value scale by a first-order lag, p(t) = p_C + (p_I − p_C) e^(−t/τ_param), for 24 h (the paper's repletion duration, P02) from the iron-deficient equilibrium, with **τ_param = 2, 6, 12, 24, 48, 96 h**; the schedule then runs with the parameters frozen at their value at 24 h. A pattern *reproduces the restoration pattern* iff K7R, K9, K10 and K11 (K11A) are all MET without fitting r. **No scenario is read as protein damage, a critical window or permanence.** The model supplies no parameter recovery time constant, and its state recovery is far shorter than 24 h (audit, section 6), so a deficit at 24 h is a statement about parameters.

**E, mechanism-specific rescue.** Starting from condition I, one component at a time (DAT capacity, store-setter, loading, pore ε, availability a, hazard κ_h) is restored by r ∈ {0.25, 0.5, 0.75, 1} with the others held. For each observable O in {F₄/F₁, V₄⁻/V₁⁻, E₄/E₁ (extension arms)} the **rescue fraction** is (O_rescued − O_I)/(O_C − O_I); it is undefined where |O_C − O_I| < 0.02. A component *rescues* O if the fraction is at least 0.8, and *fully rescues* the phenotype if it rescues every defined O. Two components are *observationally degenerate* if their rescue-fraction vectors differ by less than 0.2 in every observable.

## Observables

Per arm, bath, reading and m: for each condition, V_n⁻, G_n, F_n, Ē_n (extension), n = 1…4, and the resting store. Derived: F₄/F₁, V₄⁻/V₁⁻, S = (G₄/G₁)/(V₄⁻/V₁⁻), the store ratios I/C and R/C, E₄/E₁, the mapping-F pool fraction of the control at each m. Recorded, not scored: extracellular peak, resting eda, cda, synthesis flux, DAT flux, and every per-stimulation array.

## Frozen claims

Band rule: point ± 2 SE under the lenient reading, rounded to two decimals, clipped to exclude the null where the paper prints a significant difference, and set by the analyst where the paper prints only a direction. A claim is **MET**, **NOT MET**, **NOT EVALUABLE** (a needed cell failed a numerical gate or a calibration did not converge inside its bounds is NOT MET, not NOT EVALUABLE) or **NOT REPRESENTABLE** (the arm has no counterpart of the observable). Endpoints of the request: **E1 = K4, E2 = K5, E3 = K7, E4 = K9 and K10.**

| Claim | Definition (condition at its arm's m_cal) | Band | Source of the band | Class by arm |
|---|---|---|---|---|
| **K1** | resting store I/C, mapping P | 1.05 to 1.51 | W04, W05 (D04): 1.2485 ± 2 × 0.1326 = 0.98 to 1.51, lower end clipped, printed significant increase (Q07) | FIT for P-target arms, else HELD |
| **K1A** | same ratio, mapping A | 0.44 to 0.68 | D20: 0.5618 ± 2 × 0.0597 | FIT for A-target arms, else HELD |
| **K2** | F₁ ratio I/C | 0.93 to 1.25 | D08: 1.0893 ± 2 × 0.0813 | HELD for reference arms, FIT for extension arms (x₀) |
| **K3** | F₁ ratio R/C | 0.77 to 1.16 | D09: 0.9643 ± 2 × 0.0957 | as K2 |
| **K4** (E1) | control F₄/F₁ | 1.40 to 1.71 | D10: 1.5536 ± 2 × 0.0771 | HELD for reference arms and sub-arms a, c; FIT for b, d (ε_C) |
| **K5** (E2) | iron-deficient F₄/F₁ | 0.61 to 0.84 | D11: 0.7213 ± 2 × 0.0576 | as K4 (ε_I) |
| **K6** | control V₄⁻/V₁⁻ | 0.66 to 0.95 | lower bound D22 from printed means, upper end a margin below 1 for the printed significant decrease (Q04) | FIT for every arm (m_cal) |
| **K6c** | (V₄⁻/V₁⁻ of I) / (V₄⁻/V₁⁻ of C) | at least 1.05 | control declines significantly (Q04), iron deficient unaffected (Q05) | HELD |
| **K7** (E3) | iron-deficient V₄⁻/V₁⁻ | 0.77 to 1.23 | Q05 "unaffected"; ± 2√2 × 0.082, the relative error of one IVIEC mean | HELD |
| **K7R** | iron-replete V₄⁻/V₁⁻ at r* | 0.77 to 1.23 | Q06 | HELD |
| **K8** | signature index S of I | 0 to 0.84 | S ≤ 0.72 (E₄/E₁ < 1) plus 2 SE of D11 | HELD for reference arms and a, c; DERIVED for b, d |
| **K9** (E4) | F₄(R)/F₄(C) at r* | 0.55 to 0.76 | D14: 0.6552 ± 2 × 0.0512 | FIT (r*) |
| **K10** (E4) | iron-replete F₄/F₁ at r* | 0.81 to 1.30 | D12: 1.0556 ± 2 × 0.1226 | FIT (r*) |
| **K11** | resting store R/C at r*, mapping P | 0.88 to 1.30 | D05: 1.0888 ± 2 × 0.1051 | FIT (r*) |
| **K11A** | same, mapping A | 0.58 to 0.86 | D21: 0.7186 ± 2 × 0.0694 | FIT (r*), A-target arms |
| **K12** | Ē₄/Ē₁ in each of C, I, R | 0 to 0.95 | Q10: significant decline in all groups | HELD, extension arms only; NOT REPRESENTABLE otherwise |
| **K13** | F₄/F₁ of every condition of a reference arm | 0.90 to 1.10 | audit section 1: store changes the pool fraction by at most 6% | structural, reference arms only; not in the totals |

**Priors** (analyst's probability that the claim is MET, set after the audit and before any run, not derived from it; a dash is a calibration target or not representable). Classes: REF reference arms, a, b, c, d the extension sub-arms (a combination takes the class of its extension, or REF without one).

| Claim | REF | a | b | c | d |
|---|---|---|---|---|---|
| K1 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 |
| K1A | 0.30 | 0.01 | 0.01 | 0.01 | 0.01 |
| K2 | 0.85 | – | – | – | – |
| K3 | 0.90 | – | – | – | – |
| K4 | 0.02 | 0.02 | – | 0.02 | – |
| K5 | 0.02 | 0.02 | – | 0.02 | – |
| K6 | 0.75 | 0.70 | 0.70 | 0.70 | 0.70 |
| K6c | 0.10 | 0.35 | 0.45 | 0.35 | 0.45 |
| K7 | 0.75 | 0.80 | 0.80 | 0.80 | 0.80 |
| K7R | 0.75 | 0.80 | 0.80 | 0.80 | 0.80 |
| K8 | 0.02 | 0.10 | – | 0.70 | – |
| K9 | 0.03 | 0.03 | 0.70 | 0.03 | 0.70 |
| K10 | 0.85 | 0.85 | 0.70 | 0.85 | 0.70 |
| K11 | 0.60 | 0.95 | 0.95 | 0.95 | 0.95 |
| K11A | 0.40 | 0.01 | 0.01 | 0.01 | 0.01 |
| K12 | – | 0.85 | 0.02 | 0.90 | 0.90 |
| K13 | 0.90 | – | – | – | – |

The priors of K1, K1A, K11 and K11A apply to arms where the claim is not a calibration target. The priors of K9 and K10 are the priors that an interior r exists. The audit predicts REF arms fail K4, K5, K8, K9 and pass K10 and K13 trivially.

## Scoring

* **Total agreement T** = the number of MET claims among the data claims that apply to the arm (K1 or K1A, K2 to K11 or K11A, and K12 for extension arms: 13 for reference arms, 14 for extension arms), FIT and DERIVED claims included. **Fitted parameters P** counted per arm: 1 for m; 1 for r* where the arm has an iron-dependent component; 1 per R1 solve; 1 per chosen DAT severity or grid severity; 2 for the pore rates ε_C and ε_I; 3 for the three onset fractions x₀ of an extension arm; 1 for κ_h or a. **Penalized total T_λ = T − λP for λ in 0, 0.25, 0.5, 1.**
* **Held-out score H** = the number of HELD claims MET over the number of HELD claims evaluable. DERIVED and FIT claims are excluded from numerator and denominator.
* Arms whose T_λ differ by less than 0.5 claims are *not distinguished*. An arm is *robustly best* if it is first at all four λ.
* **The smallest defensible model** is the arm of fewest P among those with T at least T_max − 1, ties to fewer components; if its H is below 0.5 it is reported as descriptively adequate and not predictive.
* Claims in grid-mode arms are scored per severity; the family's best severity is the one with the highest T_0, ties to the lowest P. This is a selection among 3 to 7 severities, reported with the full severity table.

## Decision rules (frozen with the claims)

Rows apply to the primary cell (B1, 120 s) and are read from `claims.csv` by `score.py`; nothing is judged by hand.

| Question | Rule | Outcome wording |
|---|---|---|
| **Q1 Reference reproduction (Experiment B)** | unchanged reference, control: K4 MET and K6 MET | "Reproduced" else "Not reproduced (control facilitation, K4)". The iron-dependent endpoints E2 to E4 are NOT EVALUABLE in B because the unchanged reference has no iron variable. |
| **Q2 Best mechanism** | the class (C1, C2, C3, C4, C5) of the arm with the highest T_λ, at each λ | "robustly best" if the same class leads at all four λ; "depends on the penalty" otherwise; "not distinguished" within 0.5 claims |
| **Q3 DAT sufficiency** | any C1 arm in grid mode with E1 and E2 and E3 and E4 MET | per endpoint: sufficient iff some C1 arm meets it. Necessity in a combination: T_λ(with DAT) > T_λ(same arm without DAT) at all four λ |
| **Q4 Loading versus exocytosis** | best C3 arm against best C4 arm on E1 to E4 and on T_λ | wording by Q2 |
| **Q5 Persistence** | per arm, the scenarios D1 to D6b that reproduce the restoration pattern | listed; none read as damage or permanence |
| **Q6 Rescue** | components that fully rescue, and degenerate pairs | listed |
| **Q7 Surprises** | claims with prior at least 0.75 NOT MET, or at most 0.25 MET | listed automatically; each triggers the DISCOVERIES.md inspection |
| **NG-H5 status** | (i) some DAT-containing arm meets E1 to E4 and DAT is necessary under Q3: *Unvalidated mechanistic hypothesis, mechanistic compatibility* in this preparation; (ii) otherwise, if no DAT-containing arm meets E1 and E2: *Inconclusive*, the benchmark does not test the DAT mechanism and the reference-structure DAT arm cannot represent E1 and E2; (iii) otherwise *Unvalidated mechanistic hypothesis*, partly compatible | Never *Falsified* in this phase: the benchmark preparation has no established DAT counterpart (A01) and the tested object is a model operationalization |

## Falsification conditions (for the statements this phase makes)

* **S2 and S3 (structure).** The audit's statement that reference arms cannot represent control facilitation or a release fall at preserved store is falsified if the unchanged reference control meets K4 at m_cal, or any reference arm meets both K4 and K5, or any K13 fails. Prior of falsification: 0.02.
* **Extension adequacy.** The extension is inadequate if sub-arm d cannot reach its calibration targets (ε or x₀ outside bounds) in any cell, or cannot meet K12 at any m. Prior of that: 0.05.
* **DDRI in a DAT-expressing preparation (prospective falsifier, not tested here).** DAT arms predict a *faster* store decline across repeated stimulation in iron deficiency than in control (K6c below 1). If a DAT-expressing, iron-deficient preparation shows content preserved relative to control while release falls, the recycling operationalization is not the dominant route. This is a statement for a future measurement.

## Numerical acceptance and verification gates

Equilibria at absolute rate residual below 1e-8 µM/h. LSODA at rtol 2e-9, atol 1e-12 (the Stage A settings). Per integration segment the total-dopamine balance error is at most 1e-6 µM-equivalent and the state minimum at least −1e-9 µM, ρ lies in [0, 1] and f in (0, 1); otherwise the cell is a numerical failure, is excluded from scoring and listed in `failures.csv`, and any claim needing it is NOT EVALUABLE. Gates are run and logged before any claim is scored; passing them supports numerical claims only. A failed gate stops scoring until its cause is found; the fix is a dated erratum and the failure stays in the record.

1. The control equilibrium of every bath variant reproduces the reference to 1e-6 µM; every lesion equilibrium meets the residual.
2. The schedule runner at `q = 0, ε = 0` reproduces a direct reference run with `fire = m·fire₀` to 1e-9 relative on every V_n⁻ and G_n (reduction identity), and reproduces the Stage A `advance` integrator on the control to 1e-9 relative.
3. With loading and leak removed, the store after a window equals exp(−∫fire) to 1e-9 (S1), and two (N, h, f₀) triples with equal product give trajectories identical to 1e-12 (S4).
4. The two-state subsystem solved by ODE and by closed-form piecewise solutions with Gauss-Legendre quadrature agree on F_n and Ē_n to 1e-8 relative.
5. Calibrations meet their targets: store solves to 1e-6 relative, x₀ and ε to 1e-9; a root at a bound is reported UNREACHABLE.
6. Radau, BDF and DOP853 replays (rtol 2e-9, atol 1e-12) of every arm's primary cell at m_cal agree with LSODA on V_n⁻, G_n and F_n to 1e-5 relative, DOP853 on a stated subset; disagreement is a reported discrepancy.
7. A tolerance replay (rtol 2e-11) of the control and one lesion per family agrees to 1e-7 relative.
8. `score.py` is written and tested on synthetic arrays before any model output exists; its SHA-256 and every source file's are recorded in the run manifest.

## Identifiability, uncertainty and sensitivity (frozen outputs, labelled by status)

For each claim and arm class: the fraction of the cells (m × τ_s × τ_p × bath × reading) where the claim is MET (robustness), and the set of grid values at which T is maximal for each extension parameter (what the data constrain). Verdicts under the SD19 reading. The one-parameter-at-a-time sensitivity of the headline held-out claims to the 22 reference-parameter variants of Stage A3 is **post hoc** and does not change a verdict.

## Post hoc analyses planned (labelled, separate files, never change a verdict)

Inspection of actual traces of every surprise; interstimulus-interval dependence of F₄/F₁, E₄/E₁ and V₄⁻/V₁⁻ in the surviving extension arms (a candidate distinguishing experiment); identifiability profiles over (τ_s, τ_p); the 22-variant sensitivity; the comparison of state lag and parameter lag in D6, D6b.

## Outputs and records

Everything goes to `results/phase-0.6/run/`, a fresh path; the run refuses to write into a directory that already holds a run. Deterministic, no random numbers. Records: commands, git HEAD, package versions, solver settings, the SHA-256 of every source file and data file, actual stdout. Files: `systems.csv`, `calibrations.csv`, `schedules.csv`, `observables.csv`, `claims.csv`, `arms.csv`, `scenarios.csv`, `rescue.csv`, `robustness.csv`, `failures.csv`, `gates.json`, `verdict.json`, `run_manifest.json`. Raw outputs are committed before scoring, scorer outputs before any inspection. Code: `experiments/phase06/engine.py`, `run.py`, `gates.py`, `score.py`, with `tests/test_phase06_*.py`. Failed fits, unreachable targets, numerical failures and exclusions stay in the record.

## Requirements for any external test (not part of this protocol)

A held-out test needs a preparation outside this benchmark with a measured transporter status, per-event and per-vesicle observables over repeated stimulation at several intervals, and raw data. For the distinctions this phase cannot make: single-vesicle fraction of release against time since the last stimulation; event counts against interval and K⁺ strength; spike kinetics per event; pharmacological pore and actin manipulation; vesicular loading blockade; iron-replete measurements at more than one time after repletion; a dopamine-transporter-expressing iron-deficient preparation with the same repeated-stimulation readout.

## Erratum after freeze

*None at the time of freezing (03d8008).* Every later entry is dated, states which model evaluations preceded it, and cannot change a claim, band, prior, rule or decision row.

### Erratum 1 • 10 December 2026 • written after the engine, gates and scorer were coded and before the frozen grid was run

**Model evaluations that preceded this entry (all of them; none was scored against a claim).**

1. *Identity checks while writing `engine.py`.* The reduction identity, the closed-form subsystem against its ODE, the exact frozen-refill identity (S1), equal-product trajectories (S4) and the first window against the Stage A `advance` integrator. Only residuals between two computations of the same quantity were printed.
2. *The arm catalog was built for the three bath variants* to test the R1 solves. The solved multipliers and the arms whose target lies outside its bounds were printed. These are calibration outputs, not claim values, but they have been seen: in bath ×10 and ×100 several store-setter arms are unreachable.
3. *A smoke run of `run.py --smoke`* (arms `control`, `datx0.5`, `xd_s1800_p3600`; bath ×1; 120 s) wrote to a scratch directory outside the repository. The gate lines and the replay residuals it printed were read; they compare two computations. The scorer was run on that scratch output with its output redirected to a file that was not read, only the exit status was checked. No claim value, store ratio, fraction or ratio of the model was read, and none was written to the repository.
4. *The unit tests of `tests/test_phase06_engine.py`* run the control and one DAT lesion for two drive values to test file shapes and identities. No benchmark value is asserted in any Phase 0.6 test.

**Gate tolerances that the identity checks showed to be below the integrator's noise.** Both failures were found in step 1 before any grid existed, and both stay in `gates.json` (`passed_frozen`).

* *Gate 2, second statement (Stage A `advance` on the control, frozen 1e-9 relative).* Measured 1.4e-9 at m = 640 (about 6e-12 at m = 20 and 9e-12 at m = 160). The two runs integrate different accumulator sets (11 and 14 state variables) at rtol 2e-9, so LSODA's step sequences differ and agreement is at the level of the tolerance. Adopted: 1e-8 relative, about 5 × rtol.
* *Gate 3, second statement (equal (N, h, f₀) products, frozen 1e-12 on trajectories).* Measured 9e-12. The two hazard-times-fraction products differ by rounding at 1e-16, which the adaptive stepper amplifies to about 1e-11. Adopted: the nine right-hand sides agree to 1e-14 relative (the algebraic identity) and the trajectories to 1e-8.

Every other gate keeps its frozen tolerance. A gate that fails in the run stops scoring (`score.py` refuses a run directory whose `gates.json` holds a failed gate).

**Readings made explicit while writing the scorer (none changes a claim, band, prior, rule or decision row).**

* *Bands are closed intervals.* A value on a band end is MET.
* *The counted claims.* T, P and H use the claims "that apply to the arm": K1 and K11 for mapping-P arms, K1A and K11A for A-target arms (rule R1 at the A target), K12 for extension arms only. The other member of each pair is evaluated and reported in `claims.csv` with `counted = False`. H is taken over the HELD claims among the counted ones that are MET or NOT MET.
* *Condition R of a claim.* K3, K7R, K9, K10, K11 (K11A), K12 and K13 use the condition R at the arm's r*. r* is chosen from K9, K10 and K11 (K11A) only (rule R3), so K3 and K7R stay held out of the choice.
* *Values of K12 and K13.* MET iff the quantity lies inside its band in each of C, I and R(r*); the value written is the largest E₄/E₁ (K12) and the F₄/F₁ farthest from 1 (K13).
* *Missing data.* A needed condition that failed a numerical gate gives NOT EVALUABLE. A needed condition whose calibration (pore rate or onset fraction) did not converge inside its bounds gives NOT MET, the reading of the parenthesis in the claims paragraph. An arm whose R1 target lies outside its bounds in a bath variant is UNREACHABLE there: listed with the stated range, not integrated, given no T and left out of that variant's rankings.
* *Experiment B.* The unchanged reference is run as an extra arm `control` in each bath variant, not one of the 67 arms. Q1 reads its K4 and K6 at m_cal; its E2 to E4 are NOT EVALUABLE.
* *Q2 to Q4.* The ranked set is every arm that is not a grid arm plus, for each grid family (dat, th, auto, vmat, km, leak), the severity of highest T at λ = 0, ties to the lowest P and then to the first in catalog order. The class leading at a λ is the set of classes of all arms within 0.5 claims of the top T_λ; one class leading at all four λ is "robustly best". Q3 reads every C1 grid arm literally and also lists the subset with a DAT multiplier below 1. Necessity of DAT in a combination compares it with the arm of the same components without DAT (`without_dat` in `systems.csv`, for example `dat0.5+xd` against `xd_s1800_p3600`).
* *NG-H5 row.* Uses the DAT arms with a multiplier below 1. The gain arms ×1.25 and ×1.5 are sensitivities of the grid, and an over-expressed transporter is not a DAT insufficiency, so a success of a gain arm cannot support the hypothesis. A DAT-only arm that meets E1 to E4 counts as one in which DAT is necessary.
* *Rescue E.* "Fully rescues" and the degeneracy statement are evaluated at r = 1 (the component restored completely); every r is written to `rescue.csv`. The observables are F₄/F₁, V₄⁻/V₁⁻ and, for extension arms, E₄/E₁.
* *Scenarios.* D and E run at the arm's m_cal of the primary cell. In every condition R of a scenario the onset fraction x₀ is solved to the printed iron-replete first-stimulation fraction 0.54, rescue of the exocytotic component interpolates that target between the iron-deficient and control values, and the other rescues keep 0.61. A draft of `cells.py` used the control's 0.56 for D6; it was changed to 0.54 before any scenario was run so that every condition R is calibrated alike.
* *Robustness* counts every grid multiplier, not only m_cal, with r* chosen by rule R3 at each; the primary verdicts use m_cal only.
* *Surprises.* Every counted claim of every arm that has a frozen prior; calibration targets (a dash in the priors table) and K1, K1A where they are FIT are skipped; K13 is evaluated for reference arms.
* *Reference-only multiplier.* The multiplier at which the control releases 56% of its pool in the first window is found by `brentq` on the log multiplier with first-window integrations and written to `reference_drive.csv` for each bath variant. It is not used for scoring.
* *Equilibria.* `neurogenesis.model.equilibrium` returns only when the absolute rate residual is below 1e-8 µM/h and raises otherwise; a condition that cannot be equilibrated is a numerical failure of that run.
* *Replays.* Radau and BDF for every arm that has a drive multiplier; DOP853 for `control`, `datx0.5`, `thx0.5`, `vmatx0.5`, `xb_s1800`, `xd_s1800_p3600`, `dat0.5+xd`; the rtol 2e-11 replay for `control`, `datx0.5`, `thx0.5`, `autox2`, `vmatx0.5`, `kmx2`, `leakx2`, `xd_s1800_p3600`. Each compares V_n⁻, G_n and F_n of the conditions C, I, R0.25, R0.5 and R0.75 at the primary cell's m_cal.

**Additions.** `RESCUE_DEGENERATE = 0.2` in `protocol_constants.py` (the value printed in the scenarios paragraph). Raw files besides those listed in the outputs paragraph: `scenario_schedules.csv`, `reference_drive.csv`, `drive_selection.json`, `gate8_scorer_tests.log`. Files written by the scorer besides those listed: `severity_table.csv`, `surprises.csv`, `score_manifest.json`; `observables.csv`, `scenarios.csv` and `rescue.csv` are derived from the raw files by the scorer. Applicability variants are 3 bath variants × 2 schedule readings.

### Erratum 2 • 10 December 2026 • written after the frozen grid was run and before any claim value, band comparison, ranking or decision row was read

**Model evaluations that preceded this entry.** The frozen grid, run once: `python -m experiments.phase06.run --out results/phase-0.6/run --workers 4` at git HEAD 4fcb9c5 (untracked at the time and not read by the run: `experiments/phase06/README.md`, `experiments/phase06/posthoc.py`, `tests/test_phase06_posthoc.py`). It took 406.6 s and covered 207 arm entries in three bath variants (69 per bath: the 67 arms, the unchanged control and the recorded `dat@P` entry), 414 cells, 26 arm entries unreachable by construction or bound, and no numerical failure. What was read before this entry: the gate lines and the arm count of `results/phase-0.6/run_stdout.log`, `gates.json` and `run_manifest.json`. What was not opened: `schedules.csv`, `calibrations.csv`, `scenario_schedules.csv`, `systems.csv`, `drive_selection.json` and `reference_drive.csv`. No fraction, store ratio, drive multiplier, claim value or arm total of the model has been seen.

**Gate outcomes** (`gates.json`; the tolerance is the one in force after Erratum 1; "frozen" is the tolerance printed at the freeze).

| Gate | Measured | Tolerance | Frozen tolerance | Outcome |
|---|---|---|---|---|
| 8 scorer tests on synthetic arrays | 0 failures | 0 | 0 | pass |
| 1a control equilibrium of bath ×1 equals the reference (max abs, µM) | 0.0 | 1e-6 | 1e-6 | pass |
| 2a reduction identity (max rel) | 1.93e-10 | 1e-9 | 1e-9 | pass |
| 2b first window equals Stage A `advance` (max rel) | 1.37e-9 | 1e-8 | 1e-9 | pass, **frozen tolerance failed** |
| 3a S1 frozen-refill identity (max rel) | 3.70e-10 | 1e-9 | 1e-9 | pass |
| 3b S4 equal products: trajectories / right-hand sides (max rel) | 8.64e-11 / 2.48e-16 | 1e-8 / 1e-14 | 1e-12 / 1e-12 | pass, **frozen tolerance failed (trajectories)** |
| 1b equilibrium residuals, 10 860 runs (max abs, µM/h) | 9.99e-9 | 1e-8 | 1e-8 | pass |
| 4 two-state subsystem against closed form, 840 conditions (max rel) | 8.65e-12 | 1e-8 | 1e-8 | pass |
| 5 calibrations meet their targets, 4 020 extension conditions (max rel) | store 1.20e-14, extension 7.68e-14, 0 unreachable | frozen | frozen | pass |
| 6 replay at m_cal, 67 arms: Radau / BDF (max rel on V_n, G_n, F_n) | 2.80e-9 / 3.46e-8 | 1e-5 | 1e-5 | pass |
| 6 replay at m_cal, 7 arms: DOP853 | 1.95e-9 | 1e-5 | 1e-5 | pass |
| 7 replay at rtol 2e-11, 8 arms | 2.25e-9 | 1e-7 | 1e-7 | pass |

Gate 2b by drive multiplier (max rel): 7.7e-12 (m = 20), 1.3e-11 (40), 1.8e-13 (80), 9.1e-12 (160), 4.6e-10 (320), 1.4e-9 (640). The values in Erratum 1 came from single-drive smoke checks and differ from the grid's: the S4 trajectory residual of the run is 8.6e-11, not 9e-12, because the gate covers more drives and arms than the smoke check. Both values are far below the adopted 1e-8 and above the frozen 1e-12 and 1e-9 for the reason Erratum 1 gives (adaptive step sequences amplify rounding). The frozen outcome of these two gates stays in `gates.json` (`passed_frozen = false`) and in `run_manifest.json` (`gates_passed_frozen`). Gate 1b's worst residual sits just under its limit, which is how the stopping rule of `neurogenesis.model.equilibrium` behaves (it returns at the first 144 h chunk whose residual is below 1e-8 and raises otherwise); it says the criterion is binding for some slowly relaxing lesions (the worst is `leakx0.5` at m = 20, R0.75), not that any equilibrium failed it.

**An edit after the run, disclosed.** Erratum 1 states that `score.py` refuses a run directory whose `gates.json` holds a failed gate. At the time of the run that guard did not exist. It was added after the run and before any scoring: `read_gates` and `failed_gates` and a guard at the start of `write_all` (a run without `gates.json`, or with a gate that did not pass at its recorded tolerance, is not scored; a gate that passed only at the adopted tolerance is scored and listed in `score_manifest.json` as `gates_failed_at_frozen_tolerance`), the hashes of `gates.json` and `run_manifest.json` among the scorer inputs, and three tests in `tests/test_phase06_score.py`. No scoring function, constant, band, prior or rule was edited. The SHA-256 values the run manifest holds for these two files are those of the files as they stood when the run ended (`score.py` 1b35fac0…, the score tests e4c8a71f…), and gate 8 ran against those; the files after the edit are recorded in `score_manifest.json` and in `manifests/phase06-sha256.txt`. The scorer tests were rerun after the edit: 33 tests, all pass, log `results/phase-0.6/score_tests_after_guard.log`. This erratum itself changes the hash of this protocol file (the run manifest holds the hash of the file as it stood with Erratum 1: ff017e11…).
