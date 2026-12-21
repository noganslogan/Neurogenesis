# Post-hoc register • Phase 0.5 Stage A3 • inspection after scoring • 10 December 2026

**Status: post hoc. Nothing here changes a verdict.** The frozen protocol (`PROTOCOL.md`, freeze commit 1c0ceea, two dated errata) was scored once on the committed arrays (commit 445f5df). The decision table gave **rejected**, status "Falsified hypothesis (tested variant: chronic DAT-capacity lesion)". This register covers the inspection that the surprise rule requires for C2 (prior 0.85) and C9a (prior 0.90), the trace inspection that the decision table requires for C6, and a short description of the other failed claims. It is written before any new integration is run. A prediction below that fails rejects the *explanation* it tests, not the frozen verdict, and is reported as failed.

All of this is verification of the model's own equations. None of it is publication reproduction or independent biological validation.

## What had been seen before this register was written

Scored cells (`results/phase-0.5A3/run/cells.csv`): C2 failed at R₃₀₀(d = 1.5) = 0.9497; C6 at F(0.75; F1) = 0.8266 and F(0.75; F3) = 0.8266; C9a at ΔP(WT, competitive, b = 0.5) = 0.0162 (capacity form 0.4264); C12a at 18 of 22 variants (failing: `dat_v_x2`, `mat_v_x0.5`, `leak_x2`, `remove_x0.5`); C13b at R₁₀₀₀(0.75) = 0.9094 at 3 s; C13c at n₀.₉ = 282 (0.5 s) and 178 (3 s).

Also seen, by reading the stored arrays before writing this file: R_n of the eight V0 DAT systems at sixteen values of n; the per-cycle gross release, store (`vda_offset`), cytosol (`cda_offset`) and AADC, DAT and external cycle fluxes at ten values of n for d = 1.5, 1, 0.75 and 0.25; the `metrics.csv` rows of d = 1.5 and 1.25; the model's flux code (`neurogenesis/model.py`, lines 55 to 88). The reading showed that R_n of the DAT-loss systems rises above 1 before it falls (R₅₀ = 1.065 at d = 0.75), that R_n of the gain systems dips and then rises (minimum 0.855 at n = 70 for d = 1.5, 0.921 at n = 68 for d = 1.25, R₁₀₀₀ = 1.38 and 1.22), and that the absolute gross release of d = 1.5 stays above the wild type's at every sampled n.

**Not seen:** R_n of any TH-only system at n below 300; any group B array other than the scored cells; A_r and ε_r of the F arms; R or n₀.₉ of any variant other than the four named in the C12a cell; any interval array other than the scored cells. Predictions PA2, PB1, PC1 use only data of that kind. PA3 uses cycle quantities partly seen above and is therefore not fully prospective; this is marked there.

## Mechanism proposed from the equations (to be tested, not assumed)

Release is `fire·vda`. Vesicular refilling is `MAT = mat_v·cda/(mat_k + cda) − leak·vda` with `mat_k` = 3 µM, `mat_v` = 7082 µM/h, `leak` = 40 per hour. During the 1 Hz train the cytosol rises far above `mat_k` (29 µM in the wild type and 52 µM at d = 1.5 at pulse 30), so VMAT inflow is near its capacity and does not follow the reuptake flux, while release and leak stay proportional to the store. Two consequences are proposed:

* **H-A, store-size account of the early deviation.** A larger resting store depletes proportionally faster on the train (R_n < 1 early) and a smaller one more slowly (R_n > 1 early), whichever parameter sets the store, because the refill is capped. The early dip of the gain system is then a store-size and VMAT-cap effect and not specific to DAT. The later rise of the gain system comes from its larger cytosolic reservoir, which keeps VMAT saturated for longer.
* **H-B, saturation account of the competitive-block result.** The pulse peak (about 5 µM) is far above the DAT Km (0.2 µM), so DAT clearance there is nearly zero-order. A competitive block (Km → Km/(1 − b)) then barely changes the peak, and a capacity block (Vmax → (1 − b)·Vmax) changes it in proportion. The elasticity of DAT flux to Km is −Km/(Km + eda).
* **H-C, loss account of the C6 miss.** With autoreceptors off the supply ratio A_r is near 1, so the remaining floor deficit is the loss-fraction ratio ε_r alone.

## Predictions and decision rules (frozen here, before the new runs)

Each is scored MET or NOT MET exactly as written. R_n, n₀.₉, F, A_r, ε_r, ΔP and the matched first release are as defined in `PROTOCOL.md`. "Min R" is `min R_n` over n = 11 to 300.

| ID | Data | Prediction | Rejects if |
|---|---|---|---|
| PA1 | new run | TH-capacity **gain** φ_g\* (bracket [1, 4]) with first-release ratio equal to that of d = 1.5 (1.2216, tolerance 5e-4): Min R(φ_g\*) ≤ 0.90, attained at n in [40, 120] | Min R > 0.90, or attained outside [40, 120], or no root in the bracket |
| PA2 | existing | TH loss φ = 0.75 and φ = 0.5 (V0): R₅₀ ≥ 1.00 for both | either R₅₀ < 1.00 |
| PA3 | existing, partly seen | Cycle accounting, mean over cycles n = 5 to 15: net vesicular inflow `MAT_in(n) = vda_offset(n+1) − vda_offset(n) + gross(n+1)` of d = 1.5 is at most 1.15 times the wild type's, while `dat_cycle` of d = 1.5 is at least 1.4 times the wild type's | either condition fails |
| PB1 | existing | WT, ΔP rises with b under the competitive form, ΔP(0.25) < ΔP(0.5) < ΔP(0.75), and ΔP_capacity(b) > ΔP_competitive(b) at each of b = 0.25, 0.5, 0.75 | any inequality fails |
| PB2 | new run | WT, b = 0.5, pulse 10, drive multiplier m ∈ {0.03, 0.1, 0.3, 1} (drive 900·m per hour): ΔP_competitive is non-increasing in m and ΔP_competitive(0.03) ≥ 0.10 | not monotone, or ΔP(0.03) < 0.10 |
| PC1 | existing | F1 and F3 at d = 0.75, each against its own WT: abs(ln A_r) ≤ 0.05 | either exceeds 0.05 |
| PD1 | new run | Bounds of the gain dip: Min R(d = 1.1) lies in (0.9208, 1.0], Min R(d = 2.0) < 0.8552 (the d = 1.25 and d = 1.5 values), 400 pulses each against the archived wild type | either condition fails |

**Numerical replays.** The d = 1.5 dip is declared a numerical artifact only if a replay fails to reproduce it.

| ID | Replay | Agreement required |
|---|---|---|
| RA | WT, d = 1.25 and d = 1.5, 1000 pulses, with (i) Radau at rtol 2e-9 and atol 1e-12 and (ii) LSODA at rtol 1e-11 (atol 1e-12 unchanged) | gross at n ∈ {1, 10, 30, 70, 100, 150, 300, 1000} within 1e-5 relative of the archive, and R_n at the same n within 1e-5 |
| RB | independent pulse loop built on `neurogenesis.model.integrate` (BDF, rtol 1e-10, atol 1e-12), not on the Stage A `advance`, for WT and d = 1.5, 150 pulses | gross at every n within 1e-5 relative of the archive |
| RC | WT unblocked, capacity b = 0.5 and competitive b = 0.5 replayed with Radau, 10 pulses | ΔP within 1e-6 of the scored values |

## Not tested here, and why

C12a, C13b and C13c are described from the stored arrays only (values, which variants, direction). No mechanism is proposed or tested for them, and no prediction is registered, so they stay open. A test of the interval result would need a separately frozen protocol.

## Reporting

Results go to `results/phase-0.5A3/posthoc/` (logs and tables) and are summarised in `docs/PHASE_0_5_A3.md` under a heading that says post hoc. Failed predictions stay in the record. New registry entries made from this analysis are marked as post hoc observations with their own falsification conditions and are not confirmations of NG-H4.

## Addendum, written after PB2 had been seen: the capacity-block jump (a diagnostic, not a prediction)

PB2 printed capacity-form values that are not monotone in drive: +0.6968, +0.5728, +2.7483 and +0.4264 at m = 0.03, 0.1, 0.3 and 1. No prediction had been registered for the capacity form, and the value at m = 0.3 was unexpected. `experiments/phase05a3/posthoc_pb2_check.py` was written after those values had been seen. It has no pass or fail rule. It reruns the unblocked and capacity-blocked wild type at m = 0.1, 0.2, 0.3, 0.5 and 1 for 10 pulses with LSODA and with Radau, to look for a numerical artefact, and prints the per-pulse gross release, peak excess and extracellular excess at pulse offset beside the DAT capacity per 1 s cycle (dat_v/3600 = 2.222 unblocked, 1.111 at b = 0.5, in uM-equivalent of the normalised common volume). Log: `results/phase-0.5A3/posthoc/pb2_capacity_check.log`. What it showed is summarised in `docs/PHASE_0_5_A3.md`, section 4, under the post hoc heading.
