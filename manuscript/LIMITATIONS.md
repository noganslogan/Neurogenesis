# Scientific limitations (standalone)

This file expands the "Scientific limitations" section of paper.md. It is
deliberately unsoftened.

1. **Scope of success is four numbers.** The only quantitatively
   replicated results are four printed vesicular dopamine equilibrium
   values. Everything else is qualitative, unresolved, withdrawn, or not
   attempted (REPLICATION_COVERAGE.md).
2. **The headline deviation is weak evidence.** 0.489365% is the maximum
   absolute relative deviation across those four values. The DAT+/−
   printed target ("59") has two significant figures; the deviation is
   within the target's own rounding. The number must never be quoted as
   model accuracy.
3. **Figure 7 failed.** Stimulated-release transients disagree in
   amplitude (+89.23% WT peak at 300 ms) and timing; Figure 7C disagrees
   at both pulse widths; the DAT-null/WT ratio is 13.78 vs ≈10 stated.
   Causes could not be discriminated; no fitting was performed to close
   the gap, by the project's own rule.
4. **The replication is conditional.** NADPH/NADP come from Yao & Kim
   (2025), not the 2009 paper; the initial vector is reconstructed from
   rounded Figure 1 labels; the pterin total (360 µM) is inferred from
   those labels; the original code, solver and raw traces were never
   recovered (12 unresolved evidence entries).
5. **Parameters are not measurements.** Of 39 inputs, many are
   target-calibrated, selected from wide ranges, phenomenological, or
   undocumented model choices; at least one (th_k4) contradicts its cited
   source. NG-005: eight summaries cannot locally identify 39 inputs.
6. **The auxiliary solver is fragile.** `reduced_equilibrium()` fails at
   DAT 0.0 and is valid, by its own comments, only near the nominal model.
7. **No biological validation.** No held-out dataset validates the model;
   the West 2024 pilot is insufficient for full-transient validation.
   Single-terminal, normalised-volume results do not transfer to tissue
   or clinical scales; the one tissue-level comparison the project made
   (NG-011) was withdrawn.
8. **Tests prove less than they appear to.** 42 passing tests establish
   that this implementation is internally consistent and regression-free.
   They cannot establish that the printed equations were the ones the
   original authors ran, or that the model describes biology.
9. **AI provenance.** Most implementation and much analysis were
   AI-generated under human direction, and the release audit was
   AI-assisted. No human peer review has occurred. Readers should weight
   the work accordingly until human review happens.
10. **Environment pinning is package-level only.** Interpreter patch
    versions varied across the project's runs (3.12.3 audited; lock
    header 3.12.16; some archived runs 3.13.x) while package pins held.
