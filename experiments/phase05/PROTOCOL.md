# Prospective comparison freeze • Phase 0.5 Stage A • 9 December 2026

Can a chronic cap on tyrosine hydroxylase (TH) capacity make a single dopamine terminal show an intact onset followed by accelerated waning of sustained output over 15 to 60 minutes? This is prediction P3 of the owner's draft hypothesis ([HYPOTHESIS.md](HYPOTHESIS.md)), the only one of its five predictions this repository can address. Baseline 714fec4 supplies every reference equation. One effective terminal, equal model volumes, deterministic hypothetical schedules. Nothing is fitted and no biological recording is scored. A result is a statement about these equations, not about tissue, iron status or any person.

**Out of scope, not tested here.** P1, P2 and P5 are epidemiological or clinical and fall under the project rule that clinical applicability is outside scope. P4 needs animal data that this repository does not hold. The norepinephrine half of the mechanism needs a separate module and a scope decision (see Stage C in the session record). Iron does not appear in the model. The link from iron status to TH capacity is unmodelled, so "TH capacity fraction" below is a dimensionless parameter and is never converted to an iron level.

## What was looked at before this freeze

Disclosed because it shaped the design. All of it is archived output from the baseline commit; no new simulation was run to design this protocol.

* Phase 0.2C-1 `interventions.csv`: a ±10% change in `th_v` moves the resting store by −2.85% and +2.67% (elasticity about 0.27 to 0.29) and changes per-pulse release at pulse 100 by under 0.005%. This is a 100 s window from a shared conditioned start, so it does not speak to 15 to 60 minutes.
* Phase 0.2C-2 `budget_control_capacity_0.6_b0.0.csv`: in the intense 1 s train, synthesis is 0.13% to 1.4% of release, but net disposal falls from 43% of release at pulse 10 to 3.2% at pulse 1000, and by pulse 1000 synthesis (0.0072 µM-equivalent per cycle) is 45% of net disposal (0.0160). Late in an intense train the store is no longer dominated by loss, and TH may matter there.
* Phase 0.2A `recovery.csv`: under sustained 3× tonic drive for 1 h, synthesis falls to about 14 µM/h from 27.3 and the store crossings are at 0.231, 0.553, 1.127 and 1.907 h.

**Consequence.** An earlier statement by the analyst that TH capacity cannot matter on 15 to 60 minute timescales in this structure was too strong. It holds for mild sustained drive, where the store turns over by synthesis in about 3 h (80.97 µM / 27.3 µM/h), and is open for intense drive. The prior for the reference arm is therefore stated as **not predicted in either direction under intense drive**. This is the reason the schedule sweep below is part of the freeze.

## Systems

All systems are the unmodified Best reference with two multiplicative lesions, each applied as a one-parameter scaling.

* **TH capacity fraction φ.** `th_v → φ·th_v`. TH velocity in the model is `substrate·auto·th_v·T·B4/(…)` so `th_v` multiplies the flux linearly. φ stands for active enzyme amount; it is not an iron concentration.
* **DAT capacity fraction d.** `dat_v → d·dat_v`. A competing lesion, because early iron deficiency is reported to lower DAT (rodent literature found by search, unaudited).

**Chronic systems** are re-equilibrated at their own parameters, absolute rate residual below 1e-8 µM/h, before any schedule: (φ, d) ∈ {1, 0.75, 0.5, 0.25, 0.1} × {1} and {1, 0.5, 0.1} × {0.75}, eight systems. φ = 1, d = 1 is the reference and the normalizer for every ratio below.

**Acute bound systems** start from the reference equilibrium and apply φ ∈ {0.5, 0.1, 0} at schedule onset. Chronic φ = 0 has no non-trivial equilibrium and is not run. The acute φ = 0 case is an upper bound on how much any TH capacity can matter on a given schedule.

## Extension E1 (activity-dependent TH activation), a named variant

The reference has no mechanism by which TH output can rise with activity; under drive its autoreceptor term lowers synthesis. Without such a mechanism TH cannot be limiting under demand except through the late-train regime above. E1 adds one, kept separate from the reference. Every parameter of E1 is **unknown**: evidence class *structural assumption*, no source locator, grids below are bounds and not estimates.

State `a ∈ [0, 1]` (dimensionless, carries no dopamine mass). With release flux `J = fire(t)·V` (µM/h) and the reference resting flux `J₀ = fire₀·V₀` (fire₀ = 1/h, V₀ = 80.966 µM the reference vesicular store):

    ρ    = J / J₀
    s(ρ) = max(0, ρ − 1) / ( max(0, ρ − 1) + ρ50 )
    da/dt = (s − a) / τ_a
    A(a) = 1 + (A_max − 1)·a
    th_v,eff = φ · A(a) · th_v

At rest ρ ≤ 1 for every chronic system here (their stores are not above the reference), so s = 0, a = 0 and A = 1: **E1 leaves every resting equilibrium identical to the reference**, verified numerically and not assumed. `a` is a pure activity filter with no mass, so the total-dopamine balance `d(C+V+E)/dt = AADC − cda_loss − CATAB − removal` is unchanged. All transfers (MAT, release, DAT) keep the reference flux basis, µM/h in the common normalized volume with equal weights, and the existing weighted-balance check applies unchanged.

Because ρ is built from instantaneous release flux, E1 responds to gross release, not to firing frequency. During a 0.3 s pulse at 900/h, ρ is of order 900 and s saturates; between pulses ρ < 1 and `a` decays, so under the 1 s train `a` settles near the 0.3 duty fraction (not at 1).

Grid, seven arms in all: **REF** (no E1) and E1 at (A_max, τ_a in s, ρ50) ∈ (2,60,1), (5,60,1), (20,60,1), (5,10,1), (5,600,1), (5,60,10). ρ50 = 1 is chosen to favour activation at weak drive; the single ρ50 = 10 arm tests that expectation and is not assumed monotone. Evidence on the biology of E1, from search snippets only and unaudited: phosphorylation of TH Ser40 is reported to relieve dopamine feedback inhibition and to rise with depolarization, with threshold and Ser40-independent effects also reported, and the in-situ effect on synthesis is contested. The reference's own `th_ki_c` = 110 µM (a reported assay value) sits against a reported nanomolar high-affinity dopamine site on TH. That conflict is preserved here and not reconciled.

**Deferred.** The proposal also listed a pooled-vesicle extension with preferential release of newly synthesised dopamine. It is not in this Stage A. A pool split alone produces faster depletion with TH intact and so cannot test TH capacity, and the preferential-release rule needs a tracer of newly synthesised dopamine and a preference coefficient with no source. Carrying an unsourced rule into a frozen test would only test the rule. Recorded as a deviation from the proposal.

## Schedules (all hypothetical, none mapped to stimulation, firing or current)

* **S0 single pulse.** One 0.3 s pulse at 900/h from rest, then 10 s of rest. Used for early peak and clearance.
* **S1 sustained elevation.** `fire = k·fire₀` continuously for 3600 s, k ∈ {3, 10, 30}. k = 3 is the Phase 0.2A schedule.
* **S2 pulse train.** 0.3 s at 900/h each 1 s, 3600 pulses. The first 1000 pulses are the Phase 0.2C-2 control schedule.

## Observables

All excesses are over the system's own resting extracellular dopamine (EDA).

* **Onset response** `e_on`: S1, EDA(5 s) minus rest; S2, peak excess of pulse 1. S0 peak excess is the same quantity as pulse 1.
* **Waning** `W_T = e(T)/e_on` with e(T) the same excess at T ∈ {900, 1800, 3600} s: S1, EDA(T) minus rest; S2, peak excess of pulse T.
* **Onset ratio** `O = e_on(system)/e_on(reference)` and **retention** `R_T = W_T(system)/W_T(reference)`, both against the reference system φ = 1, d = 1 in the same arm and schedule. R_T < 1 is extra waning attributable to the lesion.
* **Clearance** `C`: S0 time after pulse offset for EDA minus rest to fall to half of its value at offset (the definition of `post_half_excess_s` in Phase 0.2B).
* Also recorded, not scored: resting store ratio V/V_ref, synthesis, release flux, gross release per pulse, full state samples.

**Signature SIG**, an analyst operationalization of "normal at onset, dwindling by 15 to 30 minutes, a fraction by about 60", because the draft gives no numbers: `O ≥ 0.80` and `R_1800 ≤ 0.80` and `R_3600 ≤ 0.50`. These thresholds are conventions, not biology. The 0.80 onset floor was set looser than the 0.85 that the archived elasticity would have put on the expected value at φ = 0.5, so that the verdict does not hinge on a borderline. Graded `O` and `R_T` are reported for every system, so no conclusion depends on the thresholds alone, and the verdicts are also reported at O ≥ 0.9 and 0.7.

## Frozen predictions

Each is scored once on the chronic systems unless stated. The prior is recorded so that a failed prior is visible.

* **P1 Reference structure.** In arm REF, some chronic TH-only system (φ ∈ {0.5, 0.25, 0.1}, d = 1) satisfies SIG on some schedule. *Prior: uncertain.* Expected null under S1 (store turnover by synthesis about 3 h); open under S2 for the late-train reason above.
* **P2 Extension sufficiency.** In some E1 arm, some chronic TH-only system satisfies SIG on some schedule. Record the smallest A_max on the grid that does, per schedule, as the activation the hypothesis would require. *Prior: more likely than P1 but unknown.*
* **P3 Monotonicity.** In every arm and schedule, chronic TH-only `R_T` does not rise as φ falls, at each T. A violation is reported as a result and not smoothed.
* **P4 Discrimination.** At S0, chronic TH-only systems φ ∈ {0.5, 0.25} have `|C/C_ref − 1| ≤ 0.10`, and the chronic DAT-only system (1, 0.75) has `C/C_ref ≥ 1.20` (capacity scaling alone gives 1/0.75 = 1.33). If both hold, clearance time separates a TH lesion from a DAT lesion even where sustained output does not.
* **P5 Competing route.** On S2 in arm REF, the chronic DAT-only system (1, 0.75) has `R_1800 ≤ 0.95`, and its S0 early peak ratio exceeds 1. This is the NG-009 direction (raised early peak, lowered late output) and was derived for acute reduction, so a chronic mismatch is informative, not a contradiction of NG-009.
* **P6 Acute bound.** On every schedule in arm REF, the acute φ = 0 system has `R_T ≤` that of acute φ = 0.5 at each T, which makes it the lower bound on any TH-capacity effect there.

A prediction that fails is reported as failed. Nothing is retuned after scoring.

## Numerical acceptance

Equilibria at absolute rate residual below 1e-8 µM/h. Integrator LSODA at rtol 2e-9, atol 1e-12, as in the Phase 0.2C engine. Total-dopamine balance error below 1e-6 µM-equivalent and minimum state above −1e-9 µM per integration segment, otherwise the run is recorded as a numerical failure and excluded from scoring and listed. Verification gates before scoring: φ = 1, d = 1 reproduces the reference equilibrium to 1e-6 µM on all nine states; E1 resting equilibria equal REF to 1e-9 µM; the first ten pulses at the Phase 0.2C-2 low-turnover system reproduce the archived control to 1e-5 µM-equivalent; a Radau cross-check of one S1 and the first 50 pulses of one S2 run agrees with LSODA to 1e-6 relative; every resting E1 state has `a = 0`. Passing these supports a numerical claim only.

## Outputs and records

Everything goes to `results/phase-0.5/`, a fresh path; no archived output is touched. The run records commands, package versions, source and output SHA-256, solver settings and stdout. The model is deterministic and uses no random numbers. Failed predictions, numerical failures and exclusions stay in the record.

## Erratum after freeze (9 December 2026, recorded in the implementation commit)

The verification gate "every resting E1 state has `a = 0`" was worded too literally. For the reference system (φ = 1, d = 1), ρ − 1 is zero at equilibrium, and solver drift of about 1e-10 µM in the integrated store lifts ρ fractionally above 1 over a 60 s rest, so the filter reaches 3.1e-15. For the other seven chronic systems ρ < 1 and `a` is exactly 0. The first test written to the frozen wording failed on this and the failure is preserved in the commit history of `tests/test_phase05.py`. The gate is restated as `a < 1e-12`, floating-point zero; the resulting change to the TH multiplier is about 6e-14. No equation, parameter, threshold, schedule or prediction is changed by this erratum.
