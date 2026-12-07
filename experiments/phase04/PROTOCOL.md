# Prospective comparison freeze • Phase 0.4 • 7 December 2026

Which term in the reference makes the vesicular store rise with transporter capacity, when measurement shows striatal tissue dopamine falls above wild type? Baseline 60a4a9e supplies all equations. Nothing is fitted. No independent biological recording is scored. The target is a sign, never a magnitude, for the reasons recorded in [Phase 0.3](../../docs/PHASE_0_3.md) section 2.

## Why the store is pinned to cytosolic dopamine

At equilibrium the vesicular balance gives `mat_v·cda/(mat_k+cda) − leak·vda = fire·vda`, so

    vda = mat_v·cda/(mat_k+cda) / (leak + fire)

which is strictly increasing in cytosolic dopamine. The store therefore cannot fall unless cytosolic dopamine falls. Total dopamine balance at equilibrium is `AADC = cda_loss + CATAB + removal`. At wild type those terms are 27.299 = 26.470 + 0.020 + 0.810 µM/h, so 96.96% of all disposal is cytosolic and linear in `cda`.

Raising transporter capacity lowers extracellular dopamine, which lowers both `CATAB` and `removal`. Extracellular disposal therefore falls rather than rises, and cytosolic dopamine can only fall if synthesis falls. Synthesis is `AADC`, driven by `TH`, which carries two negative feedbacks: product inhibition through `1 + cda/th_ki_c`, inert at wild type because `cda` is 2.647 µM against a `th_ki_c` of 110 µM, and autoreceptor gain, a decreasing function of extracellular dopamine. Lowering extracellular dopamine therefore raises the autoreceptor factor and raises synthesis.

The predicted mechanism is that the autoreceptor feedback, not a missing loss term, produces the sign disagreement.

## Perturbations

Three one-factor families, each reducing to the reference at its first level.

* **Cytosolic loss curvature.** Replace `cda_loss = loss_c·cda` with `loss_c·r·(cda/r)^n`, where `r` is the wild-type cytosolic concentration 2.6469496086676427 µM held fixed across all genotypes. At `cda = r` the flux equals the reference for every `n`, so the wild-type equilibrium is preserved by construction, and `n = 1` is the reference exactly. Levels `n` ∈ {1, 1.5, 2, 3, 4}. A value of 2 corresponds to concentration-accelerated autoxidation, the chemistry the DAT-overexpressing literature reports through elevated cysteinyl-dopamine.
* **Autoreceptor feedback on synthesis.** On, the reference, or off, using the existing `Feedback(autoreceptors=False)` switch. Off is not a claim about biology; it is an attribution test.
* **Product inhibition strength.** `th_ki_c` ∈ {110 (reference, a reported assay value), 11, 2.6}. Lowering it contradicts an assay and does not preserve the wild-type equilibrium, so any wild-type drift is reported alongside.

Transporter capacity is scaled to 0, 0.5, 1.0, 1.5, 2.0 and 3.0 times wild type. 1.5 is the reported functional uptake ratio for the BAC DAT-tg line and is the scored level; 3.0 is the reported protein ratio and is descriptive.

## Frozen predictions

* **P1 — the loss term is not sufficient.** With autoreceptor feedback on and `th_ki_c` at its reference, no exponent `n` ≤ 4 brings the store at 1.5× capacity below wild type. Derived from the monotonicity argument above.
* **P2 — the autoreceptor term carries most of it.** Turning autoreceptor feedback off, with `n` = 1 and reference `th_ki_c`, removes at least 50% of the store's excess over wild type at 1.5× capacity.
* **P3 — some configuration flips the sign.** At least one cell of the grid gives a store below wild type at 1.5× capacity.
* **P4 — the agreeing direction survives.** In every configuration that satisfies P3, the store at zero capacity stays below 0.3× wild type, so the knockout direction is not broken to buy the overexpression direction.
* **P5 — the recycling result survives.** In the configuration selected by P3 and P4, a 1,000-pulse train at 900/h on a 1 s interval still recaptures more than ten times what it synthesises.

Predictions are scored on the 1.5× level. Record all other levels descriptively. Report every failure and every sign reversal. A satisfied prediction is a statement about these equations, not about tissue.

## Numerical acceptance

Equilibria accepted at an absolute rate residual below 1e-8 µM/h. Wild-type preservation under the loss family verified below 1e-6 µM on all nine states. Train balances and positivity as in Phase 0.2C-2. The default extension values must reproduce the reference bit for bit, verified by the existing 38 tests passing unchanged.

## Out of scope

No fitting, no parameter estimation, no claim that any configuration is the biology. No drug, dose or clinical interpretation. The Figure 7B amplitude and peak-timing discrepancies are untouched and remain open.
