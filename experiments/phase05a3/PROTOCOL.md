# Prospective stress-test freeze • Phase 0.5 Stage A3 (DAT route) • 10 December 2026

Does the fade of gross release that a chronic reduction of dopamine-transporter (DAT) capacity produces on a hypothetical pulse train survive the Best (2009) equations' own stress tests? The lead appeared as an unrequested by-product of Stage A (NG-H3 asked about tyrosine hydroxylase, TH, and the DAT-only comparison system faded more) and was then audited read-only ([audit note](../../docs/PHASE_0_5_A3_AUDIT.md), commit 3392cd3). Baseline 714fec4 supplies every reference equation, and the Stage A engine (implemented at b040072) is imported unchanged. One effective terminal, equal model volumes, deterministic hypothetical schedules. Nothing is fitted and no biological recording is scored. A result is a statement about these equations, not about tissue, iron status, treatment or any person.

**Not tested here.**

* **Any human or clinical comparison.** AGENTS.md puts clinical applicability outside project scope. The owner's plan asks whether the lead "matches ADHD at all". That comparison was not made, and making it would need an explicit scope amendment to AGENTS.md and the charter by the owner. This protocol contains no clinical prediction.
* **Iron.** The model has no iron. The DAT capacity fraction d is dimensionless and is never converted to an iron level or to a radioligand density.
* **Stimulants.** Each acute block arm changes one kinetic parameter of DAT clearance, its capacity or its Km. They are not a model of any drug: amphetamine's reverse transport and vesicular actions are absent from the equations.
* **Norepinephrine, the Stage A activity-dependent TH extension E1, pooled-vesicle extensions, and a knockout-like combination of very low TH capacity with ablated feedback.** The model cannot represent a synthesis rise with lowered TH protein, because `th_v` is a fixed capacity.

## NG-H4, the hypothesis under test

In the Best (2009) equations, one terminal with DAT capacity `d·dat_v` (d < 1, re-equilibrated) shows, on a hypothetical train of 0.3 s pulses at a fractional release rate of 900 per hour (900 times baseline), one pulse per second, a graded fade of gross release per pulse in two phases. In the **early phase** (pulses 11 to about 300) the lesion loses more of each release to disposal than the reference does, because recapture is lower. In the **late floor** (pulses 3301 to 3600 of a 3600-pulse train) the deficit is carried mainly by lower synthesis acting through the autoreceptor curve (82% at d = 0.75, from archived data). The claim has five parts. (i) The fade deepens and starts earlier as d falls. (ii) DAT gain (d > 1) does not fade. (iii) At matched first release the DAT fade starts at least three times earlier than a TH-capacity lesion's. (iv) The early phase survives synthesis compensation, autoreceptor ablation, factor-of-two parameter variation and a change of train interval. (v) The late floor depends on the autoreceptor curve, which the model's source table classes as a phenomenological fit with the note "Ref 63 reports much smaller disinhibition", so it is **not** claimed to be robust.

## What was looked at before this freeze

Disclosed because it shaped the design. No lesion, feedback ablation, compensation, block, parameter variant or schedule was integrated to design this protocol. The only model evaluation was the reference equilibrium, used for the algebra in item 6.

1. **The Stage A archive, read at every pulse.** `results/phase-0.5/s2_pulses.npz` (SHA-256 begins 50592368831d1102), reference arm, eight chronic systems, 1 s train of 3600 pulses; audit log `results/phase-0.5A3/audit_archive.log` (7134d894ca076f73). For the DAT-only system d = 0.75: first release 0.870 of the reference; retention R below 0.9 first at pulse 220 and below 0.8 at 351; R₃₀₀ = 0.830; late-floor release ratio 0.618, made of an AADC (synthesis) ratio of 0.674 and an unrecovered-fraction ratio of 1.089, an 82% supply and 18% loss split on a log basis. TH-only systems: first release 0.924, 0.828, 0.682, 0.498 for φ = 0.75, 0.5, 0.25, 0.1; R below 0.9 first at pulse 1966 (φ = 0.5), 1664 (0.25), 1755 (0.1) and never for 0.75. Secant exponents at pulse 1000 for a 25% cut: DAT 1.587, TH 0.186. Every other number in the audit note was read too.
2. **Stage A single-pulse and verdict lines.** Unmatched half-excess clearance ratio to the reference: DAT-only 1.1513 with peak excess 0.8839 of the reference; TH φ = 0.5 and 0.25: 0.8456 and 0.7075 (peak excess ratios 0.811 and 0.652). Amplitude-based R₁₈₀₀ for DAT-only 0.7483 (Stage A scored P4 and P5 not met). A3 uses gross release per pulse, not peak amplitude, so its R differs from that definition.
3. **The `phase-0.5b-1` atlas tables**, read with `git show` at e693cb0515079f3fbb73955215d83c91c34a2e49. Resting stores at DAT 0.25, 0.5, 0.75, 1.25, 1.5 of 0.610, 0.732, 0.870, 1.118, 1.222; resting TH flux equal to the autoreceptor factor within 0.006; pulse-1000 late release of 0.1476, 0.3464, 0.6335, 1.3608, 1.6827 of wild type. Taking first release equal to the store ratio, these give R₁₀₀₀ of about 0.242, 0.473, 0.729, 1.218 and 1.378. TH-only pulse-1000 values at 0.25 to 1.5 were read as well. The atlas branch's finding IDs (NG-014 to NG-016) overlap NG-014 and NG-015 on `main`, which are different findings, so no atlas ID is cited as a finding here.
4. **Seven literature searches at search-summary level** (`results/phase-0.5A3/literature_searches.md`; the three primary pages could not be fetched). DAT-knockout tissue dopamine down 90 to 96%, extracellular dopamine about five-fold, release per pulse down about 75%, clearance far slower, **synthesis about doubled with TH protein down about 90% and autoreceptor function lost**; this conflicts in sign with the model's lower synthesis at lower DAT (audit note §5) and is preserved, not reconciled. Post-weaning iron deficiency in rats: DAT density down about 30% (caudate-putamen) and 20% (accumbens); perinatal findings mixed.
5. **The analyst's earlier chat statements and their corrections** (audit note §3): "recycling, not synthesis" was true for pulses 11 to 100 and false at the floor; the leverage hint and the constant "8.5 times" were retracted.
6. **Algebra on the reference equilibrium**, not simulation. (a) The elasticity of TH flux to cytosolic dopamine is `−th_kt·th_k4·(cda/th_ki_c)/Den` with `Den = tyr·b4 + th_kt·b4 + th_kt·th_k4·(1 + cda/th_ki_c)` = 57624.4, so it is **−0.00115**: product inhibition is nearly inert in the reference. Arm F2 below is therefore a negative control by construction. (b) `auto_weight = auto_amp/(1 − auto_floor) − 1` gives `auto(auto_ref) = 1` exactly. The reference eda (0.0020237 µM) is 1.6e-4 below the printed `auto_ref` (0.002024), so unit feedback holds at `auto_ref` and only approximately at equilibrium (1.0003). (c) `auto_amp = 0, auto_floor = 1` gives `auto ≡ 1`, identical to the code's `Feedback(autoreceptors=False)`.

**Selection effect.** d = 0.75 was singled out after Stage A's 11-system grid, and the metric families used below (R_n, floor ratio, supply share) were defined on that data. Evidence beyond that selection comes only from cells the audit did not read. **Blind cells:** every system, arm or schedule not named above, namely d ∈ {0.9, 0.6, 0.5, 0.25, 1.25, 1.5} at every pulse except pulse 1000 for d ∈ {0.25, 0.5, 1.25, 1.5}; TH φ ∈ {0.9, 0.6}; matched TH systems; all feedback, compensation, block and parameter-variant arms; intervals 0.5 s and 3 s; recovery; amplitude-matched clearance. Each claim below lists what was seen.

## Systems and arms

Every system differs from the reference only by parameter replacement of the printed `Params` values, so no equation is added or changed. Amounts are µM-equivalent in the model's normalized common volume with equal compartment weights (a change of concentration equals a change of amount), and the Stage A balance check applies unchanged. All systems are **chronic**, re-equilibrated at their own parameters to an absolute rate residual below 1e-8 µM/h, unless stated acute.

* **DAT capacity fraction d:** `dat_v → d·dat_v`. The DAT flux is `d·dat_v·eda/(dat_k + eda)`, a capacity scaling at fixed Km.
* **TH capacity fraction φ and compensation multiplier c:** `th_v → φ·c·th_v`; the TH flux is linear in `th_v`.
* **Autoreceptor shape.** `auto(eda) = amp/(1 + w·(eda/auto_ref)^power) + floor`. When `amp` or `floor` is varied, `w = amp/(1 − floor) − 1`, which keeps `auto(auto_ref) = 1`.
* **Acute block of strength b**, as in Phase 0.2C-2: capacity `dat_v·(1 − b)`; competitive `dat_k/(1 − b)`. Applied at train onset to the system's own unblocked resting equilibrium.

**Group V0, base equations, 1 s train of 3600 pulses.**

* DAT d ∈ {1.5, 1.25, 1 (wild type, WT), 0.9, 0.75, 0.6, 0.5, 0.25}.
* TH φ ∈ {0.9, 0.75, 0.6, 0.5, 0.25}.
* **Matched TH systems TH\*(d)** for d ∈ {0.75, 0.6, 0.5}: φ\* solves `g₁(φ*)/g₁(WT) = g₁(d)/g₁(WT)`, where g₁ is the first-pulse gross release, by `brentq` on φ ∈ [0.05, 1]; accepted if the two first-release ratios differ by at most 5e-4.

**Group F, feedback ablation, systems WT, d = 0.75, d = 0.5, TH φ = 0.75 in each arm.** F1: autoreceptors off (`auto_amp = 0, auto_floor = 1`). F2: product inhibition off (`th_ki_c = inf`). F3: both. Each arm's own re-equilibrated WT is its comparator.

**Group C, compensation, d = 0.75.** c ∈ {1.25, 1.5, 2, c\*}, where c\* solves `TH_rest(d = 0.75, c)/TH_rest(WT) = 1` (resting TH flux restored), tolerance 1e-6. These multipliers are hypothetical and unsourced. The comparator is the V0 WT. Because resting synthesis fixes resting disposal, c\* is expected to restore most of the resting store as well; the protocol does not assume this and records the resting store.

**Group B, acute blocks, WT and d = 0.75**, capacity and competitive, b ∈ {0.25, 0.5, 0.75}, 1 s train of 3600 pulses. Each blocked system is compared with the same chronic system unblocked.

**Group I, intervals**, 1000 pulses at 0.5 s and at 3.0 s onset interval (pulse width stays 0.3 s): WT, d = 0.75, d = 0.5, TH\*(0.75). Each interval has its own WT.

**Group R, recovery.** The V0 systems WT, d = 0.75, d = 0.5, TH\*(0.75) and TH\*(0.5) branch from the state at the end of cycle 1000 of their T1 trains. **Group K, clearance.** S0 on the V0 systems WT, d = 0.75, d = 0.5 and TH φ = 0.5, at m = 1 and at the matched m\*. Recorded, not scored: TH φ ∈ {0.9, 0.6} and the per-window budgets of every V0 train that C5 does not use.

**Group S, parameter sensitivity.** Twenty-two single-parameter variants, each re-equilibrated, each with WT, d = 0.75 and TH φ = 0.75 on the 3600-pulse train. The ×2 brackets are conventions, not sourced uncertainty ranges, so the fraction of variants that meet a claim is a robustness count and not a probability.

| Parameter | Base | Variants | Class in `parameters.tsv` |
|---|---|---|---|
| `dat_v` | 8000 µM/h | ×0.5, ×2 | model_choice, no measured per-terminal capacity |
| `dat_k` | 0.2 µM | 1.6, 2.0 | selected_from_range (0.2 to 2; Fig 7D uses 1.6) |
| `auto_amp` | 4.5 | 3.0, 1.5 (`w` renormalized) | phenomenological_fit; "Ref 63 reports much smaller disinhibition" |
| `auto_power` | 4 | 2, 8 | phenomenological_fit |
| `auto_floor` | 0.5 | 0.25, 0.75 (`w` renormalized) | phenomenological_fit |
| `th_ki_c` | 110 µM | 55, 220 | reported_assay_value, conditions unconfirmed |
| `mat_v`, `leak`, `remove`, `loss_c` | 7082, 40, 400, 10 | ×0.5, ×2 each | target_calibrated |
| `cat_v` | 30 µM/h | ×0.5, ×2 | model_choice |

Eleven of 39 parameters vary (`auto_weight` follows `auto_amp` and `auto_floor` by the renormalization above). Not varied: the upstream tyrosine, pterin and cofactor parameters, `th_kt`, `th_k4`, `th_ki_t`, `sub_gain`, `aadc_v`, `aadc_k`, `mat_k`, `cat_k`, the downstream HVA and tyrosine-pool losses, `fire` (the schedule unit) and `auto_ref` (a reference normalizer, not an uncertain input). The supply side of the late floor is therefore only partly explored, which limits C6 and C12.

**Provenance of this protocol's own inputs.** The d and φ grids, the compensation multipliers c, the ×2 brackets and the train intervals are **unknown, conventional values**: no source locator, evidence class *structural assumption*, applicable only to these hypothetical schedules. The block forms and the b values follow Phase 0.2C-2 (`experiments/phase02c2/trains.py`). The pulse (0.3 s at 900 per hour, one per second) follows Phase 0.2C-2 and Stage A, with no sourced mapping to stimulation, firing or current. Every model parameter keeps the source locator, unit and evidence class in `neurogenesis/data/parameters.tsv`.

## Schedules (hypothetical, none mapped to stimulation, firing or current)

* **T1:** 0.3 s at 900 per hour (900× the baseline `fire`), one pulse every 1.0 s, 3600 pulses. The Stage A S2 schedule. Floor window: pulses 3301 to 3600.
* **T0.5 and T3:** the same pulse every 0.5 s and every 3.0 s, 1000 pulses.
* **S0:** one pulse at drive `m·900` per hour for 0.3 s from rest, then 10 s of rest (the Stage A S0 function with a drive multiplier m).
* **Recovery probe:** from the state at the end of cycle 1000 of T1, rest at the system's resting `fire` for t ∈ {10, 30, 100, 300, 1000, 3000, 10800} s, then 10 pulses of T1. Each rest time branches from the same state.

## Observables

Pulse n has gross release g_n, the integral of `fire·V` over the 0.3 s pulse. D_n = AADC_n − external_n is the cycle's disposal (the integral of `cda_loss + CATAB + removal`), with the Stage A accumulators. WT_V is the d = 1, φ = 1 system of the same arm and variant; for compensation and block arms it is the V0 WT unless stated.

* **First-release ratio** `O(S) = g₁(S)/g₁(WT_V)`.
* **Retention** `R_n(S) = [g_n(S)/g₁(S)] / [g_n(WT_V)/g₁(WT_V)]`. Gross release, not peak amplitude, because peak and half-excess time depend on pulse amplitude through saturable clearance (NG-015 on `main`).
* **Crossing time** `n_x(S) = min{n ∈ 11..N : R_n(S) < x}`. "None" means no crossing in N pulses and counts as larger than any finite value.
* **Floor ratio** `F(S) = Σg(S)/Σg(WT_V)` over pulses 3301 to 3600. **Steady-floor criterion:** `abs(Σ external)/Σ AADC < 5e-3` over the window, for S and for WT_V.
* **Supply ratio** `A_r = ΣAADC(S)/ΣAADC(WT_V)` and **loss-fraction ratio** `ε_r = [ΣD/Σg](S)/[ΣD/Σg](WT_V)` over the window. **Supply share** `s = ln A_r/(ln A_r − ln ε_r)`, loss share `1 − s`. Because `F·ε_r = ΣD(S)/ΣD(WT_V)` exactly and `ΣD ≈ ΣAADC` under the steady-floor criterion, `ln F = ln A_r − ln ε_r` to within 0.01. Defined only when the criterion holds and `abs(ln A_r − ln ε_r) > 0.005`.
* **Secant exponent** `k_n(S) = ln[g_n(S)/g_n(WT_V)]/ln c` for a lesion of capacity fraction c; used with c = 0.75.
* **Amplitude-matched clearance.** Peak excess is over the system's own resting EDA. `m*(S)` solves `peak_excess(S, m) = peak_excess(WT, 1)` by `brentq` on m ∈ [0.3, 3], relative mismatch below 1e-6. `t_half(S, m)` is the time after pulse offset for the excess to fall to half its offset value (the Phase 0.2B `post_half_excess_s` definition, `clearance_half_s` in the Stage A engine). `C_ratio(S) = t_half(S, m*)/t_half(WT, 1)`.
* **Recovery.** `r(t) = g_probe,1(t)/g₁(S)`, the first probe pulse's release over the same system's first release from rest. `A_rec(S)` is the trapezoid integral of r over log₁₀ t across the seven probe times.
* **Block effects**, each blocked system against its own unblocked chronic system: `ΔP = peak_excess₁₀(blocked)/peak_excess₁₀(unblocked) − 1` at pulse 10, and `L₁₀₀₀ = 1 − g₁₀₀₀(blocked)/g₁₀₀₀(unblocked)`.
* Recorded, not scored: cumulative output ratio over the first N pulses, per-window budgets as in the audit, resting store, synthesis, eda, cda and vda at sampled pulses, the full per-pulse arrays.

## Frozen predictions

Each is scored once, as written. A claim is **MET**, **NOT MET** or **NOT EVALUABLE** (a cell it needs failed a numerical gate). A claim that lists several cells is met only if every cell is met, and each cell is also reported. Lettered parts (C8a, C9a and so on) are separate claims. Priors are the analyst's subjective probability that the claim is met, set after the audit and the algebra above and not derived from them. They are recorded so that a failed prior stays visible. There is no multiplicity adjustment because nothing here is a significance test.

**C1 Graded depth.** In V0, for each n ∈ {300, 1000, 3600}, R_n falls by at least 0.005 at every step along d = 1 > 0.9 > 0.75 > 0.6 > 0.5 > 0.25. *Seen:* R_n(0.75) at every n; R₁₀₀₀ at d = 0.5 and 0.25 (derived above). *Prior 0.75.*

**C2 No fade for gain.** In V0, R_n ≥ 0.98 for d ∈ {1.25, 1.5} and n ∈ {300, 3600}. *Seen:* R₁₀₀₀ at 1.25 and 1.5 (not scored). *Prior 0.85.*

**C3 Onset ordering.** In V0, `n_0.9(0.5) < n_0.9(0.6) < n_0.9(0.75) < n_0.9(0.9)`, `n_0.9(0.25) ≤ n_0.9(0.5)`, and `n_0.9(0.5) ≤ 165` (three quarters of the seen n_0.9(0.75) = 220). *Prior 0.60.*

**C4 Route timing.** In V0, for each d ∈ {0.75, 0.6, 0.5}: `n_0.9(d) ≤ 1200` and `n_0.9(TH*(d)) ≥ 3·n_0.9(d)`. *Seen:* the unmatched TH-only crossings bracket the d = 0.75 case (never at φ = 0.75, pulse 1966 at φ = 0.5). *Prior 0.85.*

**C5 Floor supply share.** In V0, for d ∈ {0.6, 0.5}, the steady-floor criterion holds and `s ≥ 0.5`. NOT EVALUABLE if the criterion fails at either d. *Seen:* s = 0.822 at d = 0.75. *Prior 0.65.*

**C6 Autoreceptor ablation removes the floor deficit.** `F(0.75; F1) ≥ 0.85` and `F(0.75; F3) ≥ 0.85`, each against its own WT. *Prior 0.60.*

**C6n Product inhibition is a negative control.** `abs(F(0.75; F2) − F(0.75; V0)) ≤ 0.02`. By the elasticity in item 6a this is expected. *Prior 0.90.*

**C7 The early phase survives autoreceptor ablation.** `R₃₀₀(0.75; F1) ≤ 0.90` and `R₃₀₀(0.75; F3) ≤ 0.90`. *Seen:* R₃₀₀ = 0.830 in V0. *Prior 0.70.*

**C8 Synthesis compensation.**
* **C8a, persistence.** At c\*, `R₃₀₀ ≤ 0.90` and `R₁₀₀₀ ≤ 0.90`. *Prior 0.75.*
* **C8b, dose-response.** F(0.75) rises by at least 0.005 at every step along the fixed multipliers 1, 1.25, 1.5, 2; `F(c*)` is at least the F of the largest fixed multiplier below c\* and at most the F of the smallest fixed multiplier above it (so a c\* close to a fixed multiplier cannot fail the step rule by coincidence); and `F(c = 2) ≥ 0.80`. *Prior 0.55.*

**C9 Acute block, b = 0.5, both forms.**
* **C9a.** `ΔP ≥ 0.10` for WT under each form. *Prior 0.90.*
* **C9b.** `L₁₀₀₀ ≥ 0.20` for WT under each form. *Prior 0.85.* C9a and C9b replicate the NG-009 direction under the A3 schedule, so they are not blind.
* **C9c.** `abs(L₁₀₀₀(d = 0.75) − L₁₀₀₀(WT)) ≤ 0.15` under each form. *Prior 0.65.*

**C10 Amplitude-matched clearance (verification-level).** `C_ratio` lies in [1.15, 1.45] for d = 0.75, in [1.5, 2.3] for d = 0.5, and in [0.93, 1.07] for TH φ = 0.5. These ranges come from capacity scaling of a saturating transporter and from the seen unmatched ratios in item 2, so the claim checks the matching implementation and is not a test of the lead. *Prior 0.85.*

**C11 Recovery discriminates the routes.** `A_rec(TH*(d)) < A_rec(d)` for d ∈ {0.75, 0.5}. *Prior 0.55.*

**C12 Parameter robustness.** N_eval is the number of the 22 variants in which WT, d = 0.75 and TH φ = 0.75 all pass the gates. C12a, C12b and C12d are NOT EVALUABLE if N_eval < 18; C12c needs only its own four arms.
* **C12a.** `R₃₀₀(0.75) ≤ 0.90` in at least ⌈0.9·N_eval⌉ variants. *Prior 0.55.*
* **C12b.** `R₁₀₀₀(0.75) ≤ 0.90` in at least ⌈0.9·N_eval⌉ variants. *Prior 0.55.*
* **C12c.** F(0.75) rises by at least 0.005 at every step along `auto_amp` 4.5, 3.0, 1.5, then arm F1. *Prior 0.65.*
* **C12d.** `k₁₀₀₀(DAT) ≥ 3·max(k₁₀₀₀(TH), 0.05)` in at least ⌈0.75·N_eval⌉ variants. *Prior 0.60.*

**C13 Train interval,** each interval against its own WT, 1000 pulses.
* **C13a.** `R₃₀₀(0.75) ≤ 0.90` at both 0.5 s and 3.0 s. *Prior 0.55.*
* **C13b.** `R₁₀₀₀(0.75) ≤ 0.90` at both 0.5 s and 3.0 s. *Prior 0.55.*
* **C13c.** `n_0.9(0.75)` at 0.5 s ≤ 220 ≤ `n_0.9(0.75)` at 3.0 s, where 220 is the seen 1 s value and "none" within 1000 pulses counts as larger. *Prior 0.65.*

## Decision rules (frozen with the claims)

Rows apply top to bottom; the first row whose rule holds is the outcome.

| Outcome | Rule | Registry status for NG-H4 |
|---|---|---|
| **Rejected** | any of C1, C2, C3 is NOT MET, **or** `R₃₀₀(0.75; c*) ≥ 0.95` (the early fade vanishes when resting synthesis is restored) | Falsified hypothesis (tested variant: chronic DAT-capacity lesion) |
| **Not evaluable** | any of C1, C2, C3 is NOT EVALUABLE | Inconclusive; failures listed |
| **Route not discriminated** | C4 is NOT MET or NOT EVALUABLE | Inconclusive for the route claim; the fade is registered as a Reproduced computational finding |
| **Conditional** | any of C7, C8a, C12a, C13a is NOT MET or NOT EVALUABLE | Unvalidated mechanistic hypothesis, conditional on the named stress; the numerical property is registered as a Reproduced computational finding |
| **Survived** | C1 to C4, C7, C8a, C12a and C13a are all MET | Unvalidated mechanistic hypothesis; the numerical property is registered as a Reproduced computational finding |

C5, C6, C6n, C8b, C9, C10, C11, C12b to C12d, C13b and C13c do not change the outcome. They set its description. If C6 is met, the late floor is autoreceptor-conditional. If C8b is met, the late floor is compensation-sensitive. If C6 is not met, the supply shortfall has another source and the traces must be inspected. If `R₁₀₀₀(0.75; c*) ≥ 0.95` while R₃₀₀ stays below 0.95, the registry text states that the late fade vanished under compensation. "Survived" means these model-internal stress tests did not remove it. It is a numerical-verification statement and not validation.

## Numerical acceptance and verification gates

Equilibria at absolute rate residual below 1e-8 µM/h. LSODA at rtol 2e-9, atol 1e-12 (the Stage A settings). Total-dopamine balance error at most 1e-6 µM-equivalent and state minimum at least −1e-9 µM per integration segment; otherwise the run is a numerical failure, is excluded from scoring and listed in `failures.csv`, and any claim needing it is NOT EVALUABLE. A variant whose equilibrium cannot be found is excluded and counted out of N_eval. Gates, run and logged before any claim is scored; passing them supports a numerical claim only. A failed gate stops scoring until its cause is found; the fix is a dated erratum and the failure stays in the record. Gate 5 is the exception: a cross-code disagreement is reported as a discrepancy and does not by itself block scoring.

1. V0 WT reproduces the reference equilibrium on all nine states to 1e-6 µM. The A3 train loop reproduces Stage A `train()` for 50 pulses to 1e-12 relative, and reproduces the archived Stage A records for the WT, d = 0.75 and TH φ = 0.5 systems to 1e-6 relative on gross at every pulse.
2. F1 by parameters equals `Feedback(autoreceptors=False)`, and F2 by `th_ki_c = inf` equals `Feedback(th_ki_c=inf)`, in the derivative to 1e-9 at the WT equilibrium and at a perturbed state.
3. Autoreceptor-shape variants satisfy `auto(auto_ref) = 1` to 1e-12, and their resting TH flux lies within 2e-3 relative of the reference.
4. The first ten pulses of the Phase 0.2C-2 low-turnover system at b = 0.5, capacity and competitive, reproduce the archived `pulses_control_capacity_0.6_b0.5.csv` and `pulses_control_competitive_0.6_b0.5.csv` gross to 1e-5 µM-equivalent, using the archived helpers `blocked` and `params`.
5. Atlas cross-code agreement: V0 DAT-only pulse-1000 gross ratios to WT of 0.1476, 0.3464, 0.6335, 1.3608, 1.6827 at d = 0.25, 0.5, 0.75, 1.25, 1.5 within 1e-4 relative.
6. Radau replays (rtol 2e-9, atol 1e-12) of the V0 WT and d = 0.75 trains over 3600 pulses agree with LSODA on gross to 1e-5 relative at n ∈ {1, 100, 300, 1000, 3600}.
7. Root-finds: matched first-release ratios within 5e-4; c\* restores resting TH flux to 1e-6; m\* matches peak excess to 1e-6 relative.
8. The scorer is written and tested on synthetic arrays before any model output exists. Its SHA-256 and every source file's are recorded in the run manifest.

## Scoring, surprises and later work

Claims are scored exactly as written. No threshold, window, system or definition is changed after a model output has been seen. If a definition proves ill-posed in implementation (for example an undefined ratio), the affected claim is reported NOT EVALUABLE with the reason, and the correction is a dated erratum at the end of this file, as in Stage A. A metric that misses what it was meant to measure is reported as a failed measure, not replaced.

**Surprise rule.** A claim with prior ≥ 0.75 that is NOT MET triggers the DISCOVERIES.md inspection before any registry statement beyond "not met": the actual traces, numerical artifacts (Radau and tolerance replays), equation structure, bounds, measurement definitions, prior literature and a prospective independent falsifier.

Analyses added after scoring are labelled post hoc, kept in separate files, and never change a verdict.

## Outputs and records

Everything goes to `results/phase-0.5A3/run/`, a fresh path; no archived output is touched and the run refuses to write into a directory that already holds a run. The run is deterministic and uses no random numbers. It records commands, git HEAD, package versions, solver settings, the SHA-256 of every source file and of the archived inputs, and the actual stdout. Roughly 120 train integrations are planned (about 25 s each in Stage A), plus S0, recovery and Radau replays. Failed claims, numerical failures and exclusions stay in the record. New code and tests are separate from the reference model: `experiments/phase05a3/engine.py`, `run.py`, `score.py` and `tests/test_phase05a3.py`.

## Requirements for any external test (not part of this protocol)

No biological data are scored here. A later test needs a held-out preparation outside the construction set: Jones (1998), Sotnikova (2005), Salahpour (2008) and Justice (1988) contributed to model construction and are for reproduction work only (`docs/VALIDATION.md`), and West et al. (2024) was used once for a retrospective, frozen-reference comparison of the `dat_v` scale, with single-pulse data only. It must report per-pulse evoked release over a long train, not peak extracellular amplitude alone, with the DAT manipulation measured, a within-preparation normalization (NG-013) and the mapping from stimulus to the model's release drive frozen before scoring. The knockout synthesis conflict (item 4) bears directly on any such comparison.

## Erratum after freeze

### 10 December 2026, before any A3 model run

At this date `engine.py`, `gates.py`, `run.py`, `score.py` and `tests/test_phase05a3.py` exist, the scorer's synthetic-array tests pass (log: `results/phase-0.5A3/a3_tests_pre_run.log`), and no A3 train, lesion, arm, block, variant, interval or recovery has been integrated. The only model evaluations made while writing the code were the reference equilibrium, the archived Stage A systems (WT, d = 0.75, TH phi = 0.5) for at most 50 pulses, the archived Phase 0.2C-2 block runs, the resting equilibria of the six autoreceptor-shape variants (gate 3), and one compensation root find on d = 0.75 inside a unit test whose value was not printed. None of them is a scored cell. Nothing below changes a claim, a threshold, a system, a schedule, an observable or a decision rule.

1. **Gate 5 precision.** The frozen ratios 0.1476, 0.3464, 0.6335, 1.3608 and 1.6827 are the atlas values rounded to four decimals. The unrounded ratios, `dat_only / wt` in the `th = 1` rows of `results/phase-0.5B-1/interaction_analysis.csv` at e693cb0, are 0.147582, 0.346360, 0.633535, 1.360784 and 1.682689. The frozen values differ from them by +1.19e-4, +1.16e-4, -5.5e-5, +1.2e-5 and +6.8e-6 relative, so a perfect cross-code match would fail the frozen 1e-4 tolerance at d = 0.25 and 0.5 on rounding alone. The run therefore compares against the unrounded ratios at 1e-4 relative (the gate record's primary value) and also reports the comparison with the four-decimal values. Gate 5 stays a discrepancy report that does not block scoring.
2. **Readings the frozen text leaves open, fixed here before output.**
   * A claim is NOT EVALUABLE if any cell it needs is missing or failed numerical acceptance, even when another of its cells is NOT MET. Every cell is reported and the claim carries a note when a NOT MET cell is present. This is the literal reading of "NOT EVALUABLE (a cell it needs failed a numerical gate)".
   * Every comparison uses the stated inequality exactly, with no tolerance.
   * C8b: "the largest fixed multiplier below c\*" is the largest fixed multiplier at most c\*, and "the smallest fixed multiplier above c\*" is the smallest at least c\*. If c\* exceeds every fixed multiplier the upper bracket cell is vacuously met and says so.
   * C12a to C12d count only variants whose WT, d = 0.75 and TH phi = 0.75 trains all completed within the acceptance (N_eval); a variant counts as failing a per-variant test only if it is evaluable.
   * Gate 8 is realised by running the `ScorerOnSyntheticArrays` test classes at the start of the run; the run directory keeps their log and records the SHA-256 of `score.py` and of the test file.
   * Gate 1 compares the V0 gross release of WT, d = 0.75 and TH phi = 0.5 with the archived Stage A record at all 3600 pulses.
   * The S0 table also records m\* and the clearance for TH phi in {0.9, 0.6} (recorded, not scored).
   * A matched TH system or the c\* system whose root cannot be found is not integrated; its job is listed in `failures.csv`, and every claim that needs it is NOT EVALUABLE.

### 10 December 2026, second entry: an aborted launch and the checks added after it

1. **What happened.** Launch 1 of the grid (code at 8ff4cee, directory `results/phase-0.5A3/run`) was stopped by the analyst about five minutes in. Its own stdout, read while it ran, showed `phi = 1.0` and a first-release target of exactly `1.0` for all three matched TH systems. Cause: `compute_roots()` built the DAT partner of each matched system as `Spec(v0_dat(d))` and omitted `d=d`, so the partner was the wild type and the root finder matched WT to WT. Every matched TH system would have been the wild type, which would have made C4 and C11 meaningless. The pre-flight gates had passed and the plumbing check made before launch had printed no values, so the defect was not seen before the launch. No train array, S0 row, recovery value, claim or score of launch 1 was written or read: its directory holds only the gate 8 log, and its stdout holds per-job timing lines, the gate lines and the roots line. Both are kept unmodified as `results/phase-0.5A3/run_attempt1_aborted/` and `results/phase-0.5A3/run_attempt1_aborted_stdout.log`. The fix is the missing argument. The protocol's definition of a matched system is unchanged.
2. **Checks added, none able to change a verdict (they can only stop scoring).** Gate 1d, system construction, run after the grid: the resting store of every V0 DAT-only system equals the atlas equilibrium table (`results/phase-0.5B-1/factorial_equilibria.csv` at e693cb0, `th = 1` rows, column `vda`) to 1e-8 relative; each matched TH system has phi strictly inside its bracket and its integrated first-release ratio equals its DAT partner's to 5e-4 with the partner a real lesion; the compensated system has c above 1 and restores the resting TH flux of the V0 WT to 1e-6. Gate 7 now also fails if a root sits at the end of its bracket or a matched target is not a lesion. Gate 1c now also compares TH phi = 0.75 and 0.25 with the archive, in addition to the three systems the frozen text names. `score.py` requires gate 1d. New tests: a job table written out literally from this protocol and compared with `grid_specs()`, a roots regression against the archived first-release ratio, and a mutation check that the original defect fails gate 7.
3. **No change** to any claim, threshold, system definition, schedule, observable or decision rule.
