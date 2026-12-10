# In the unchanged reference model the store moves the pool fraction released in a 5 s window by at most 6 percent, so facilitation, release that falls at preserved content, and event number are outside what its equations can represent

Phase 0.6 Experiment A, 10 December 2026. A structural and measurement-compatibility audit of the reference model against the benchmark paper's observables, done before any benchmark schedule was integrated and before the protocol was frozen. It computes resting states and linear time scales of the unchanged reference model and of the frozen single-component lesions, and checks two exact identities of the release equation. It is verification only. It says nothing about whether any mechanism is biologically right. Evidence record: [`PHASE_0_6_EVIDENCE.md`](PHASE_0_6_EVIDENCE.md). Outputs: [`results/phase-0.6/audit/`](../results/phase-0.6/audit/), log [`audit_stdout.log`](../results/phase-0.6/audit_stdout.log).

## 1. The release equation and what it can and cannot vary

Amounts are in µM-equivalent of the model's normalized common volume with equal compartment weights, so a change of concentration equals a change of amount. The vesicular store V (state `vda`) obeys

    dV/dt = MAT − R,   MAT = mat_v C/(mat_k + C) − leak V,   R = fire · V

with C the cytosolic dopamine. `fire` is a printed constant, 1 per hour at rest. R is the gross vesicular release flux; the amount leaving V per unit time equals the amount entering the extracellular compartment, so the weighted balance d(C + V + E)/dt = AADC − cytosolic loss − catabolism − removal holds as printed and release cancels.

**Mean-field decomposition.** Let a cell hold N vesicles, a fraction ρ of them releasable, each releasable vesicle fuse with hazard h per second, and each event release a fraction f of the vesicle's content V/N. Then

    events per second   = N ρ h
    per-vesicle content = V / N
    release per event   = f V / N
    R = (N ρ h)(f V / N) = ρ h f V        so  fire ≡ ρ h f

N cancels. The reference equations see only the product ρ h f. Any two parameterizations with the same product give identical V(t), C(t) and E(t). Consequences, each with a check:

| Statement | Basis | Check |
|---|---|---|
| S1. With loading and leak removed the pool fraction released in a window of length T is exactly 1 − exp(−fire T) for every initial store. | closed form of dV/dt = −fire V | store 10, 81 and 250 µM, fire 50 and 200 per hour, 5 s: largest departure 2.6e-12 |
| S2. With refill, G/V⁻ differs from 1 − exp(−kT) only through the net loading M during the window: ΔF/F ≈ M̄ T / (2 V⁻) to leading order in kT. The first-order part in V⁻ cancels. | G = V⁻(1 − e^{−kT}) + ∫₀ᵀ M(s)(1 − e^{−k(T−s)}) ds | table below |
| S3. Content and the rate of fractional release are separate inputs of the equation (V is a state, fire a constant), but no state couples fire to activity history or to content. Facilitation or depression of release at fixed content is therefore not representable; it needs a new state. | structure of `fluxes()` | by inspection; tested in the engine tests |
| S4. N, ρ, h and f are not separately identifiable from the reference observables, and events per stimulation and per-event fraction cannot be computed from it. | the product ρ h f is all that appears | invariance test with the extension (engine tests) |

**S2 numerically.** The pool fraction F released in 5 s at constant drive m times the printed baseline, from a store scaled to the stated fraction of the reference store with the other states at equilibrium:

| store | m = 10 | m = 50 | m = 200 | leading-order bound M_max T/(2 V⁰) |
|---|---|---|---|---|
| 0.4 | 0.0142 | 0.0698 | 0.2573 | 0.152 |
| 0.7 | 0.0140 | 0.0683 | 0.2493 | 0.087 |
| 1.0 | 0.0138 | 0.0676 | 0.2457 | 0.061 |
| 1.3 | 0.0138 | 0.0672 | 0.2437 | 0.047 |

The largest relative deviation from the closed form is 0.061 (store 0.4, m = 200), inside the bound in every row. **The reference model cannot move the pool fraction between stimulations by more than a few percent by changing the store alone**, whereas the benchmark's control cells show a 1.55-fold rise in the per-event fraction (87 over 56 percent). Even the extreme row, a store at 40 percent of reference, moves F by 4 to 6 percent. The printed control content after three stimulations is at least 0.66 of the unstimulated value (derived row D22), so the store of about 10 percent of reference that a 55 percent rise would need on the leading-order bound is not available.

## 2. What the benchmark measures and what the model has

The measurement-compatibility map is [`observable_map.tsv`](../evidence/phase06/observable_map.tsv). Classes: **D** directly representable, **A** representable with a named auxiliary assumption, **U** not representable. The rows that decide the protocol:

| Observable | Reference arms | Extension (C4) | Why |
|---|---|---|---|
| per-vesicle content before stimulation n | A (mapping P: N constant, content proportional to V) | D | the model has a store, not a vesicle count |
| aggregate vesicular pool | A (mapping A: V proportional to N × content with the authors' rough 45 and 66 percent) | D | the sign of the iron-deficient baseline comparison depends on this choice (section 4) |
| events per cell, molecules per event | U | D | no event in a continuous flux |
| fraction of release per event | A (mapping F: every vesicle fuses once, so the pool fraction equals the per-event fraction) | D | the printed event counts fall across stimulations, which violates mapping F in the data |
| gross release per cell G_n and the signature index S = (G₄/G₁)/(V₄/V₁) | A | D | S equals (E₄/E₁)(F₄/F₁) in the data when N is constant |
| spike kinetics, calcium rise, extracellular concentration | U | U | not built |
| reuptake flux, synthesis flux | not measured | not measured | no datum bears on the transporter or synthesis arms directly |

**The signature index is the one benchmark quantity that needs no unread value.** In the iron-deficient group the data give S = (E₄/E₁) × 0.721 with E₄/E₁ below 1 (events fall significantly in every group), so S is at most 0.72 (at most 0.84 at two standard errors under the wider reading). In the reference arms S differs from 1 only by the bound of section 1. A fall in release at preserved store is a fall in S, and the reference cannot make S fall without making the store fall with it.

## 3. Mapping F is violated by the data

The paper's fraction of release is a per-event quantity. A reference arm can only supply the pool fraction G/V. The two coincide if every vesicle takes part once per stimulation. The paper reports that the number of events per cell falls across the four stimulations in all three groups. So the pool-level fraction in the data is (events/N) × (per-event fraction), and its ratio between stimulations is S, not F₄/F₁. The protocol therefore scores reference arms on both the pool-level fraction ratio under mapping F (stated as an auxiliary assumption known to be violated) and on S, and scores per-event values only for the extension.

## 4. TH abundance, catalytic capacity and realized flux

The reference carries the TH step as one capacity `th_v` multiplying a substrate factor, a feedback factor and a saturable rate. Protein abundance and catalytic capacity per enzyme enter only as their product, so they cannot be separated inside the reference. The realized resting flux is a computed output and is not proportional to `th_v` because the autoreceptor and substrate factors respond:

| th_v multiplier | realized TH flux, µM/h | ratio to reference | autoreceptor factor | store ratio |
|---|---|---|---|---|
| 0.25 | 14.66 | 0.54 | 2.16 | 0.682 |
| 0.5 | 19.72 | 0.72 | 1.45 | 0.828 |
| 1 | 27.30 | 1 | 1.00 | 1 |
| 1.5 | 34.07 | 1.25 | 0.83 | 1.120 |
| 2 | 40.69 | 1.49 | 0.74 | 1.215 |

A halved capacity lowers the realized flux by 28 percent, a doubled one raises it by 49 percent. Reduced autoreceptor sensitivity (the paper's D2 explanation, `auto_ref` raised) acts on the same flux: the multipliers 1.5, 2, 4 raise the realized flux to 41.0, 56.7 and 99.5 µM/h and the store to 1.22, 1.39 and 1.63 times reference.

## 5. What each arm can reach at rest (calibration feasibility)

Equilibrium store ratios for the frozen single-component grids ([`resting_states.csv`](../results/phase-0.6/audit/resting_states.csv); maximum equilibrium residual 9.1e-09 µM/h):

| Arm and multiplier | store ratio |
|---|---|
| DAT capacity 0.75 / 0.6 / 0.5 / 0.4 / 0.25 | 0.870 / 0.787 / 0.732 / 0.680 / 0.610 |
| DAT capacity 1.25 / 1.5 (sensitivity, not an insufficiency) | 1.118 / 1.222 |
| TH capacity 0.25 / 0.5 / 0.75 / 1.25 / 1.5 / 2 | 0.682 / 0.828 / 0.924 / 1.064 / 1.120 / 1.215 |
| autoreceptor half-point 1.5 / 2 / 4 / 8 | 1.219 / 1.385 / 1.634 / 1.653 |
| loading capacity 0.5 / 0.75 / 1.5 / 2 | 0.696 / 0.867 / 1.233 / 1.459 |
| loading half-saturation 0.5 / 2 / 4 | 1.204 / 0.834 / 0.690 |
| leak 0.5 / 2 / 4 | 1.437 / 0.701 / 0.417 |

The two baseline targets of the benchmark are the per-vesicle content ratio 1.249 (mapping P) and the aggregate-pool ratio 0.562 (mapping A, with the rough vesicle number). **No dopamine-transporter insufficiency can reach the first target, and none in the grid reaches the second** (the lowest store is 0.610 at capacity 0.25). Increasing TH, reducing autoreceptor sensitivity, increasing loading capacity, lowering the half-saturation constant or lowering the leak all reach the first target within the grids; a leak increase near ×3 reaches the second. Which of the two targets is the right one decides which families are directionally compatible with the baseline comparison, and the printed data do not decide it.

## 6. Time scales and what they imply for restoration

Linearization at the reference equilibrium gives eight relaxation times: 5.03, 1.22, 0.860, 0.290, 0.148 h and 47, 5.0 and 0.09 s. The two slowest (5.03 and 1.22 h) load the vesicular store by 0.3 and 1.2 percent of their largest component, so they hardly move it; the store itself relaxes with the 0.860 h mode (loading 0.55) and with the 47 s and 5 s modes (loading 1.0 and 0.99). The slowest relaxation time shifts between 5.00 and 5.15 h across every lesion in the grid. After a step of all parameters to their reference values the slowest mode retains exp(−24/5.03) = 0.85 percent of its excursion at 24 h, and the store's own 0.860 h mode about 1e-12 or less.

**So in this model ordinary state lag cannot hold a deficit for 24 h.** A deficit that is still present 24 h after repletion has to sit in parameters (protein abundance, machinery), which the model holds fixed and does not turn over. The experiment named "parameters normalize but states lag" can only matter at observation times shorter than about 5 h, and a persistence claim at 24 h is a claim about parameter recovery, for which the model supplies no time constant. The protocol carries parameter recovery as a first-order lag with a swept time constant and does not read the sweep as evidence of protein damage.

## 7. Applicability

See [`PHASE_0_6_EVIDENCE.md`](PHASE_0_6_EVIDENCE.md) section 6 and [`pc12_applicability.tsv`](../evidence/phase06/pc12_applicability.tsv). The point that changes the arms: search summaries report a norepinephrine transporter and no dopamine transporter in wild-type PC12 cells, and the cells sit in a bath. The transporter arm therefore has no established biological counterpart in the benchmark preparation and its outcome can be "not applicable", which is different from "falsified". An open-bath variant (removal rate raised) is part of the frozen grid so that the transporter arm is evaluated also where recycling is weak.

## 8. What the extension must add, and what it must not change

An arm that can express the benchmark's endpoints needs three new states beside the nine reference states (releasable fraction ρ, an activity-dependent per-event fraction, and accumulators) and a vesicle number N as a parameter. It is a wrapper: the nine reference equations are called unchanged with `fire` replaced by the time-dependent product, and with the extension switched off (ρ and f constant) the trajectory is identical to the reference. Its algebra, parameters and reduction identity are in the frozen protocol.

## 9. Reproduction

```
python -m experiments.phase06.audit            # writes results/phase-0.6/audit/ and prints the tables above
python -m unittest tests.test_phase06_audit
```

Verification of the model's own algebra and linearization only; it supports numerical claims and nothing about biology.
