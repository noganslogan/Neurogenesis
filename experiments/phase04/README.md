# Reproduce the attribution grid

```sh
python -m experiments.phase04.attribution
python -m experiments.phase04.recycling_robustness
python -m unittest discover -s tests -v
```

`attribution` solves equilibria over a 5 × 2 × 3 grid of cytosolic loss exponent, autoreceptor feedback on or off, and product-inhibition constant, at six transporter capacities, and scores predictions P1 to P4. It writes `results/phase-0.4/attribution.csv` and `verdicts.csv`.

`recycling_robustness` reruns the Phase 0.2C-2 low-turnover train at four points of that grid and reports the recaptured and synthesised amounts, scoring P5.

The extension lives in `neurogenesis.model.Feedback` as `loss_exponent`, `loss_reference` and `th_ki_c`. Every default reproduces the printed reference by an identity branch, so the reference results are unchanged; the 38 existing tests are the check on that.

The loss family is `loss_c·r·(cda/r)^n` with `r` fixed at the wild-type cytosolic concentration, so the flux at `r` is independent of `n` and the wild-type equilibrium is preserved by construction. Verified to 6.5e-8 µM rather than assumed.
