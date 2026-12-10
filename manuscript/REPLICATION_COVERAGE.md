# Replication and verification coverage

Scope: outputs of Best et al. (2009) as attempted in Phases 0.1–0.4 of the
frozen release. Status vocabulary: **Replicated** (quantitative agreement
with printed values), **Qualitative** (behaviour recovered, no exact
printed target), **Unresolved** (attempted, discrepancy open),
**Withdrawn** (project interpretation corrected in Phase 0.4),
**Not attempted**.

| Original output | Status | Evidence in frozen release |
|---|---|---|
| Vesicular DA equilibria, 4 genotypes (p. 11) | **Replicated** | `results/phase-0.3/reconstruction_check.csv`; max abs rel dev 0.489365% |
| Figure 1 equilibrium state labels | Used as seeds; equilibrated WT vda 80.966 vs label 81 | `docs/MODEL.md` state table; `neurogenesis/data/states.tsv` |
| Figures 2–6, 8–11 (kinetics, meals, decay, limits, feedback, spikes, habituation) | **Qualitative / partially scored** — curve scores archived; no printed scalar targets claimed as replicated in the release summary | `results/phase-0.1/reproduction/` (fig01–fig11 PNGs, curve_scores.csv, metrics.csv) |
| Figure 7B stimulation transient (WT) | **Unresolved** — peak 5.178 vs ≈2.736 µM digitised (+89.23% @300 ms) | `results/phase-0.1/discrepancy/fig7_peaks.csv`; `docs/PHASE_0_1.md` |
| Figure 7C | **Unresolved** at both pulse widths | `docs/PHASE_0_1.md`; audit §3.3 |
| Figure 7D (Km timing variant) | **Unresolved** — Km timing listed among unresolved evidence entries | `evidence/unresolved.tsv` |
| Figure 7A underlying panels | **Not attempted as replication target**; third-party panel permissions not established; excluded from release archives | `docs/REDISTRIBUTION.md`; audit appendix |
| SBML (BioModels MODEL1502230000) equivalence | **Not equivalent** — different VMAT kinetics/units; documented divergence, not a replication route | `results/phase-0.1/sbml/` |
| Phase 0.3 §§3–4 tissue comparison (NG-011) | **Withdrawn** in Phase 0.4; replaced by NG-013 | `docs/PHASE_0_4.md` §5 |
| Held-out biological validation (any output) | **Not achieved** — West 2024 pilot insufficient | `docs/VALIDATION.md`; audit §3.4 |

## Verification coverage (distinct from replication)

| Layer | Coverage |
|---|---|
| Unit/integration tests | 42/42 at v0.3.0 finalisation (38/38 pre-guard-test) |
| Conservation/balance checks | In test suite and `neurogenesis/checks.py` (`benchmarks()`) |
| Algebraic cross-check | Separate transcription: 4/4 genotypes; in-package reduction: 3/4 (fails DAT 0.0) |
| Clean-clone reproduction | Achieved at release finalisation (documented commands only) |
| Human peer review | **None yet** — AI-assisted audit is not human peer review |
