# Neurogenesis development requirements

- Read CHECKPOINT.md and SCIENTIFIC_CHARTER.md before changing model code, parameters or protocols.
- Preserve the reference commit and its historical outputs. Put new executions under a phase-specific run directory or an explicitly named fresh output path. Keep numerical failures and deviations visible.
- Keep every parameter and protocol input traceable to a specific source locator, units, evidence class and applicability context. Mark unknowns explicitly. Preserve contradictory evidence.
- Show algebra and concentration versus amount conventions for new or modified equations. For a compartment transfer, state the flux basis and verify weighted balance.
- Distinguish verification, publication reproduction and independent biological validation in tests, plots, documentation and commit messages. A passing solver test supports a numerical claim only.
- Freeze protocol mappings, observables and parameters before scoring held-out data. Record pre-existing calibration overlap, exclusions and measurement limits. Preserve failed comparisons.
- Record executable commands, code and data hashes, package versions, solver settings, random seeds and actual stdout or stderr. Report tests as executed only when logs exist.
- Add tests for substantive changes. Run the existing suite and preserve its output. Keep reference-model changes reviewable separately from exploratory scenarios.
- Audit attribution and redistribution before adding external artifacts. Keep third-party licenses attached to their files.
- Keep Phase 0 work scoped to this dopamine terminal. Commit coherent milestones and update CHECKPOINT.md. Clinical applicability remains outside project scope.

- Read DISCOVERIES.md before designing an experiment. Inspect unexpected findings in the actual traces and check numerical artifacts, equation structure, bounds, measurement definitions, prior literature and a prospective independent falsifier.
- Update the machine-readable discovery registry and its index when evidence or status changes. Record the originating commit and an executable command. Keep rejected hypotheses and contradictory outcomes permanently. Register acceptance rules before estimating parameters. Locks on earlier hypotheses and reference results survive later phases.
