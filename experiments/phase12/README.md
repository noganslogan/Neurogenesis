# Phase 1.2 experiments

- Frozen protocol: `PROTOCOL.md` (committed before execution; amendments appended).
- Target inventory: `targets.tsv`.
- Report: `../../docs/PHASE_1_2.md`.

Run from the repository root in the lock-file environment, plus `pymupdf` and `sympy`. E-D also needs GNU Octave. The full command order is in the report, §12.

| Script | Experiment | Output |
|---|---|---|
| `digitize_fig7.py` | Figure 7 B/C/D digitizer (validated against Phase 0.1) | `results/phase-1.2/digitize/` |
| `ea_targets.py`, `ea_summary.py`, `ea_a49_secondary.py` | E-A printed targets | `results/phase-1.2/ea/` |
| `ea_inconsistencies.py` | E-A inconsistency audit I1–I14 | `results/phase-1.2/ea/inconsistencies.csv` |
| `fig7.py` | E-B cross-validation, E-C hypotheses, E-F timing | `results/phase-1.2/fig7/` |
| `x1_fig7d_exploratory.py` | **Exploratory, post hoc** panel D probe | `results/phase-1.2/exploratory/` |
| `ed_yaokim.py` (+ `yaokim/`) | E-D cross-implementation (Octave) | `results/phase-1.2/ed/` |
| `ee_ablation.py`, `ee_rank_conservative.py` | E-E ablation, diagnostic power, identifiability | `results/phase-1.2/ee/` |
| `ng013_correction.py` | NG-013-C1 normalisation | `results/phase-1.2/ng013/` |
| `make_figures.py` | Figures from saved outputs | `results/phase-1.2/figures/` |

`yaokim/yaokim_rate_functions_extract.m` is an unmodified extract of Yao & Kim's code (BSD-3, © 2025 Tianyong Yao, Ruby Kim). Its licence is in `yaokim/LICENSE_YaoKim_BSD3.txt`.
