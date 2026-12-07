# Reproduce the reconstruction check

From the repository root, with the Phase 0.1 locked requirements installed:

```sh
python -m experiments.phase03.reconstruction_check
```

It solves each genotype's equilibrium at the Figure 7 DAT capacities and compares the vesicular store against the four values Best 2009 states on page 11. It writes `results/phase-0.3/reconstruction_check.csv` and prints the direction comparison against independent measurements of DAT−/− and DAT-tg striatal tissue dopamine.

No parameter is fitted and no figure is digitized. The independent measurements are entered as published directions and ratios relative to wild type; the DAT-tg tissue-dopamine entry carries a direction only, because a magnitude there would require calibration this project does not have.
