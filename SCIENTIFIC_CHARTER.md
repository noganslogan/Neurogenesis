# Scientific charter

Neurogenesis Phase 0 maintains a transparent and reproducible implementation of one published dopamine terminal model. Scientific provenance and falsifiability take precedence over visual presentation and feature count.

## Evidence standards

| Evidence class | Meaning and reporting requirements |
|---|---|
| Direct measurement or assay estimate | Record the preparation, species, anatomical region or tissue, method, units, conditions, sample size and estimator when available. A kinetic parameter from regression remains an estimate even when supported by measurements. |
| Selected or transferred value | Record the published range and chosen point, the source population, and the assumptions made in transferring it. Heterogeneous ranges have no implicit probability distribution. |
| Calibrated or phenomenological input | Record the target, selection procedure when known and all datasets used. Report sensitivity and possible confounding. |
| Inferred or derived value | Provide the algebra or digitization procedure and state resolution, units and assumptions. A number read from a model plot is a model output. |
| Structural assumption or fixed input | Explain role and scope. Give the evidence for any claimed biological interpretation. |
| Unresolved | Record competing values, conditions and citations without averaging. Unknown source or unit remains marked as unknown. |

See [the parameter table](neurogenesis/data/parameters.tsv), [study context](evidence/studies.tsv), [protocols](evidence/protocols.tsv) and [the unresolved register](evidence/unresolved.tsv) for the original evidence classifications.

## Acceptance criteria

1. **Verification.** A successful CI or local suite must check dimensional form, conservation identities, nonnegative trajectories under specified protocols, and solver agreement. Require baseline equilibrium residual below 1e-8 µM/h, and keep cross-integrator thresholds explicitly versioned in tests. Verify changes to software independently of publication agreement.
2. **Reproduction.** Report model outputs against the original model outcomes under source-matched conditions. A printed-value match is assessed at the published precision, with experimental outcomes and approximate digitized values labeled separately. Quantitative time-course claims require known time and observation scales, a documented tolerance reflecting source precision, and reproducible raw comparison outputs. Failed or indeterminate cases stay visible.
3. **Independent validation.** Confirm the original model did not use the test data. Define population, input, readout and unit mappings, a fit exclusion policy, uncertainty and success metrics before scoring. Require a compatible measurement model and data with adequate resolution for the scientific claim. Summaries from another estimator permit a limited comparison. Use animal-level aggregation where slices or repeated trials share animals. Do not promote a retrospective pilot to confirmatory evidence.
4. **Reproducibility.** Preserve source hashes, input values, solver settings, time base, dependencies, test logs and output manifests. Reproduction and validation depend on recorded conventions and inputs.
