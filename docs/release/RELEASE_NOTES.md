# Neurogenesis 0.3.0 — Phase 0.3 verification release (release candidate)

**Status: prepared for owner review. NOT published, NOT tagged, no DOI minted.**
Date prepared: 2026-12-10. Branch: `release/phase-0.3-verification` (base HEAD `c31e7963bb034a6d376affc254c69feec5fd6f38`).

> Version assumption: no version number was documented anywhere in the
> repository before this audit. **0.3.0 is the auditor's assumption** for the
> Phase 0.3 verification release. The owner must confirm or change it before
> any tag or Zenodo deposit.

## What this release is

A computational reconstruction and numerical verification of the nine-state
dopamine homeostasis model of Best, Nijhout & Reed (2009,
doi:10.1186/1742-4682-6-21), scoped to the Phase 0.3 verification result,
including the Phase 0.4 correction. Later exploratory branches are excluded.

## Auditor-verified result (2026-12-10)

Four vesicular dopamine (vda) equilibrium values stated in Best et al. (2009),
p. 11, reproduced in a fresh Python 3.12.3 venv from
`requirements-phase01-lock.txt`:

| Genotype | DAT | Published µM | Reproduced µM (fresh run) | Relative deviation |
|---|---:|---:|---:|---:|
| DAT-tg | 1.5× | 98.9 | 98.906886 | +0.006963% |
| WT | 1.0× | 81 | 80.966213 | −0.041712% |
| DAT+/− | 0.5× | 59 | 59.288725 | +0.489365% |
| DAT−/− | 0.0× | 11.4 | 11.433929 | +0.297624% |

Maximum absolute relative deviation: **0.489365%**. Caveat: the DAT+/−
published value carries only two significant figures, so this deviation is
within the rounding of the printed value itself; it is evidence of numerical
reproduction of a published model, not of biological accuracy.

- Full test suite: **38/38 passed** before and after the correction below
  (`python -m unittest discover -s tests -v`; logs in
  `docs/release/verification-logs/`).
- Fresh reconstruction CSV differed from the archived
  `results/phase-0.3/reconstruction_check.csv` only at ~1e-11 µM.
- Algebraic cross-checks: the separately transcribed solver
  (`experiments/phase03/independent_equilibrium.py`) reproduced all four
  values (max residual 2.49e-13 µM/h). The in-package algebraic reduction
  (`neurogenesis/checks.py::reduced_equilibrium()`) matched the ODE
  equilibrium to ≤1.1e-10 µM in vda at DAT 1.5/1.0/0.5 but **failed at
  DAT 0.0** (brentq bracket error) — disclosed limitation.

## Change in this release candidate

- **Critical fix:** `experiments/phase03/reconstruction_check.py` no longer
  prints the retracted NG-011 "DISAGREES ON SIGN" tissue-direction verdict.
  It prints the model store ratios with the Phase 0.4 retraction / NG-013
  notice. Numerical outputs are unchanged (fresh CSVs before and after the
  fix are byte-identical).
- `CITATION.cff`: added `version: 0.3.0` and `date-released: 2026-12-10`.
- Added `.zenodo.json` (BSD-3-Clause, creator Noah Logan, ORCID
  0009-0000-4737-2555), this file, and `docs/release/AUDIT_REPORT.md` with
  verification logs and fresh reproduction outputs under `docs/release/`.

## Known unresolved issues (do not publish without owner accepting these)

Figure 7 amplitude/peak-timing discrepancy unresolved; no held-out
biological validation; parameters not locally identifiable (NG-005);
NADPH/NADP inputs are from Yao & Kim (2025), not Best (2009); original
initial vector and MATLAB code unrecovered; Fig 7A underlying third-party
panel permissions not established; `reduced_equilibrium()` fails at DAT 0;
historical runs used Python 3.13.x in places against the 3.12 pin; this
audit's interpreter was Python 3.12.3, not the lock file's stated 3.12.16.
Full ranked list: `docs/release/AUDIT_REPORT.md`.

## License

Original software: BSD-3-Clause, © 2026 Noah Logan (root `LICENSE`).
Third-party materials retain their own terms; see `docs/REDISTRIBUTION.md`
and the audit report appendix.
