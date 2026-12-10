# Reproduce the reconstruction check

From the repository root, with the Phase 0.1 locked requirements installed:

```sh
python -m experiments.phase03.reconstruction_check
```

It solves each genotype's equilibrium at the Figure 7 DAT capacities and compares the vesicular store against the four values Best 2009 states on page 11. By default it writes the fresh destination `results/phase-0.3/reproduction-rerun.csv` — **not** the historical archived result. The archived `results/phase-0.3/reconstruction_check.csv` is a historical output and is never overwritten by default (repository AGENTS.md fresh-destination rule, finalization fix 2026-12-10). Use `--output <path>` for another explicit fresh destination; writing to the historical file requires `--output results/phase-0.3/reconstruction_check.csv --force`, and the script refuses (exit code 2) without `--force`. It prints the model store ratios for DAT−/− and DAT-tg. It no longer prints a direction verdict against striatal tissue dopamine: that comparison (NG-011) was retracted in Phase 0.4 and replaced by NG-013 — whole-tissue ratios cannot test this single-terminal model without terminal-density normalization (see `docs/PHASE_0_4.md` section 5).

No parameter is fitted and no figure is digitized. The independent measurements are entered as published directions and ratios relative to wild type; the DAT-tg tissue-dopamine entry carries a direction only, because a magnitude there would require calibration this project does not have.
