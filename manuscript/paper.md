---
title: "Computational Reconstruction and Partial Replication of the Best, Nijhout and Reed (2009) Model of Dopamine Homeostasis"
tags:
  - Python
  - computational neuroscience
  - dopamine
  - replication
authors:
  - name: Noah Logan
    orcid: 0009-0000-4737-2555
    corresponding: true
    affiliation: 1
affiliations:
  - name: Independent Researcher, Ohio, United States
    index: 1
date: 10 December 2026
bibliography: references.bib
---

# Abstract

Best, Nijhout and Reed (2009) published a nine-state ordinary differential
equation model of dopamine synthesis, storage, release and reuptake in a
single dopaminergic nerve terminal [@best2009]. The original code was not
recovered. Neurogenesis (v0.3.0) is an independent Python reconstruction of
the printed equations and parameters. This article reports a **partial**
replication. Four vesicular dopamine equilibrium values printed in the
original paper (p. 11) — for dopamine transporter (DAT) capacities of
1.5×, 1.0×, 0.5× and 0× wild type — were reproduced with a maximum absolute
relative deviation of 0.489365% **across those four values only**; that
figure is not a measure of overall model accuracy, and two of the four
printed values carry only two to three significant figures, so the
deviation is within the rounding of the printed values themselves. Other
outputs did not replicate: the Figure 7 stimulated-release transients
disagree in amplitude and peak timing and remain unresolved. The
reconstruction is conditional on inputs not present in the original paper,
including fixed NADPH/NADP concentrations taken from a later reconstruction
[@yaokim2025] and an initial state seeded from rounded Figure 1 outputs.
The software passes 42 tests; those tests establish implementation
regression and internal consistency, not biological validity. No result in
this article validates the model against new biological data, establishes
any disease mechanism, or supports clinical application.

# Introduction

Computational models are frequently cited long after their code has become
unavailable. Best, Nijhout and Reed (2009), "Homeostatic mechanisms in
dopamine synthesis and release: a mathematical model" [@best2009],
*Theoretical Biology and Medical Modelling* 6:21
(doi:10.1186/1742-4682-6-21), proposed that interacting feedback mechanisms —
substrate inhibition and product inhibition of tyrosine hydroxylase (TH),
D2 autoreceptor feedback, vesicular storage and DAT-mediated reuptake —
stabilise dopamine in a single nerve terminal. A curated SBML encoding
exists in BioModels (MODEL1502230000), but it is non-curated, omits some
initial concentrations, and its vesicular transporter (VMAT) reaction
differs from the printed equation, so it cannot substitute for the original
code, which the present project did not recover.

This article documents an independent reconstruction (Neurogenesis) built
from the printed paper, and asks a narrow question: which printed results
can be recovered from the printed specification alone, and which cannot?
The answer is mixed, and the mixed answer is the result. Four printed
equilibrium values are recovered closely (Results). The Figure 7 transient
comparisons are not (Unresolved discrepancies). Earlier phases of the
project also produced interpretations that were subsequently withdrawn;
those corrections are part of the record and are reported in the
Discussion.

Terminology is used strictly throughout. **Numerical verification** means
evidence that the reconstruction solves its own equations as intended
(solver residuals, conservation checks, regression tests).
**Computational replication** means recovering results printed in the
original paper using independently written code. **Biological validation**
means agreement with biological measurements not used in constructing the
model; this project contains none that is adequate, and none is claimed.
**Clinical applicability** is outside the scope of both the original model
as reconstructed here and this article.

# Mathematical framework

The model describes nine concentrations (µM) in an effective single
terminal, with time in hours, following the printed Methods of
@best2009 as transcribed in the release documentation (`docs/MODEL.md`).
The states are dihydrobiopterin ($B_2$, 41 µM seed), tetrahydrobiopterin
($B_4$, 319), cytosolic tyrosine ($T$, 126), L-DOPA ($L$, 0.36), cytosolic
dopamine ($C$, 2.65), vesicular dopamine ($V$, 81), extracellular dopamine
($E$, 0.002), homovanillic acid ($H$, inferred), and a lumped tyrosine
pool ($P$, inferred). With $s(x,K)=x/(K+x)$, TH flux is

$$J_{\mathrm{TH}}=g_T\,g_E\,V_{\mathrm{TH}}\,
\frac{T B_4}{T B_4+K_{\mathrm{TH},T}B_4+
K_{\mathrm{TH},T}K_{\mathrm{TH},4}(1+C/K_{i,C})}$$

where $g_T$ is substrate inhibition and $g_E$ is the autoreceptor factor.
The remaining fluxes are tyrosine import, AADC decarboxylation, vesicular
transport minus a linear leak, DAT uptake, fractional release
($\mathrm{fire}\cdot V$), extracellular catabolism, first-order removal,
and first-order losses, combined as

$$\begin{aligned}
\dot B_2 &= J_{\mathrm{TH}}-J_{\mathrm{DRR}}, &
\dot B_4 &= J_{\mathrm{DRR}}-J_{\mathrm{TH}},\\
\dot T &= J_{\mathrm{in}}-J_{\mathrm{TH}}-J_{\mathrm{exch}}-J_{T\mathrm{loss}}, &
\dot L &= J_{\mathrm{TH}}-J_{\mathrm{AADC}},\\
\dot C &= J_{\mathrm{AADC}}-J_{\mathrm{MAT}}+J_{\mathrm{DAT}}-J_{C\mathrm{loss}}, &
\dot V &= J_{\mathrm{MAT}}-J_{\mathrm{rel}},\\
\dot E &= J_{\mathrm{rel}}-J_{\mathrm{DAT}}-J_{\mathrm{cat}}-J_{\mathrm{rem}}, &
\dot H &= J_{C\mathrm{loss}}+J_{\mathrm{cat}}-J_{H\mathrm{loss}},\\
\dot P &= J_{\mathrm{exch}}-J_{P\mathrm{loss}}.
\end{aligned}$$

$B_2+B_4$ is conserved; the reconstruction integrates on the conservation
surface selected by its seed, with pterin total 360 µM *by construction*
from the Figure 1 labels. Compartment volumes are not specified in the
original; concentrations are therefore bookkeeping in a common normalised
volume convention, and a physical, extensive interpretation would require
geometry the paper does not supply (`docs/MODEL.md`).

# Computational methods

Neurogenesis v0.3.0 [@loganneurogenesis2026] implements the equations in
Python (`neurogenesis/model.py`) using SciPy's BDF integrator
(rtol $10^{-9}$, atol $10^{-12}$ µM), integrating in 144 h blocks (at most
five) until the maximum absolute derivative is below $10^{-8}$ µM/h.
Genotype conditions scale DAT capacity: 1.5× (DAT-tg), 1.0× (WT), 0.5×
(DAT+/−), 0× (DAT−/−), following the conditions attached to the printed
values on p. 11 of @best2009.

**Parameters.** All 39 inputs are tabulated in the release
(`neurogenesis/data/parameters.tsv`) with units, source locator, and an
evidence class: reported assay values, values selected from published
ranges, target-calibrated values, author inferences/normalisations, and
undocumented model choices ("starred" capacities in the original whose
estimation procedure is unknown). Mixed-species and mixed-preparation
provenance (human recombinant TH, rat uptake, liver enzyme assays) is
preserved per parameter in `manuscript/PARAMETER_PROVENANCE.md`.

**Initial conditions.** The original initial vector is unknown. Seven
states were seeded from the rounded Figure 1 equilibrium labels printed in
the original; $H$ and $P$ were inferred from their own balance equations
at those seeds (`neurogenesis/model.py::seed()`,
`neurogenesis/data/states.tsv`).

**Cofactors.** Best et al. do not specify NADPH/NADP. The reconstruction
uses fixed 330 µM / 26 µM from §4.1 of the later reconstruction by
@yaokim2025. The equilibrium result is therefore a *conditional*
replication: conditional on a 2025 source for two inputs of a 2009 model.

**Tests.** The release suite (42 tests at v0.3.0) was executed in a clean
clone in the finalisation audit: 42/42 passed
(`docs/release/verification-logs/`). The tests cover model bookkeeping,
phase protocols, and — added in finalisation — a guard that the Phase 0.3
script cannot overwrite its historical output by default. What they
establish is regression protection and internal consistency of *this*
implementation. What they cannot establish is agreement with the original
authors' code (unavailable), correctness of the printed equations as a
description of biology, or validity against biological data.

**Auxiliary algebraic solver.** A separately transcribed algebraic
equilibrium solver (`experiments/phase03/independent_equilibrium.py`)
reproduced all four equilibrium values with maximum reduced-equation
residual $2.49\times10^{-13}$ µM/h; it shares the model's equations and
parameters and is a numerical cross-check, not independent validation.
The in-package reduction (`neurogenesis/checks.py::reduced_equilibrium()`)
agreed with the ODE equilibrium to ≤$1.1\times10^{-10}$ µM in vesicular
store at DAT fractions 1.5, 1.0 and 0.5, but **fails at DAT fraction 0.0**
with a root-bracket error (`ValueError: f(a) and f(b) must have different
signs`). It hard-codes the pterin total (360 µM), uses a bracket stated in
its own comments to be valid only for the nominal model, and contains an
unguarded singularity. It is an auxiliary nominal-point cross-check and is
described as nothing more throughout.

# Results

## Equilibrium values (replicated)

| Condition | DAT | Published $V$ (µM) | Reconstructed $V$ (µM) | Relative deviation |
|---|---:|---:|---:|---:|
| DAT-tg | 1.5× | 98.9 | 98.906886 | +0.006963% |
| WT | 1.0× | 81 | 80.966213 | −0.041712% |
| DAT+/− | 0.5× | 59 | 59.288725 | +0.489365% |
| DAT−/− | 0.0× | 11.4 | 11.433929 | +0.297624% |

: Published versus reconstructed vesicular dopamine equilibrium values
(Best et al. 2009, p. 11; archived output
`results/phase-0.3/reconstruction_check.csv`; audit-recomputed in
`docs/release/AUDIT_REPORT.md` §1). []{label="tab:equilibrium"}

The maximum absolute relative deviation across these four values is
0.489365% (DAT+/−). All four reconstructed values round to the printed
values. Two qualifications are inseparable from this result. First, the
printed DAT+/− value "59" has two significant figures: a deviation of
0.489% is smaller than the rounding granularity of the printed number, so
the agreement, while real, is weak evidence — it cannot distinguish the
reconstruction from any implementation landing within the same rounding
interval. Second, the result is conditional on the reconstructed initial
conditions, the inferred pterin total, and the 2025 cofactor inputs
described above.

## Coverage

Beyond the four equilibrium values, the project's phase reports
(Phases 0.1–0.4, archived in the release) attempted the original's
Figure 1–11 outputs. Equilibrium and qualitative kinetic behaviour were
recovered in several cases; the Figure 7 stimulation transients were not
(see below); and no output was validated against held-out biological data.
`manuscript/REPLICATION_COVERAGE.md` tabulates coverage output by output,
distinguishing "replicated", "qualitatively recovered", "unresolved" and
"withdrawn" — including outputs whose initial apparent agreement did not
survive the Phase 0.4 corrections.

# Unresolved discrepancies

**Figure 7 (stimulation transients).** In Phase 0.1, the simulated WT peak
extracellular dopamine for a 300 ms pulse was 5.178 µM against
approximately 2.736 µM digitised from the printed figure — a +89.23%
discrepancy; a 150 ms pulse reduced but did not resolve the mismatch, and
Figure 7C disagreed at both pulse widths. The reconstructed DAT-null/WT
extracellular peak ratio was 13.78 against approximately 10 stated in the
original. The archived SBML encoding also uses different VMAT kinetics and
units from the printed reference. Candidate causes — pulse-width and
stimulation-protocol mapping, sensor/geometry (observation-volume)
mapping, compartment-volume conventions — could not be discriminated with
the recovered evidence, and the project's own reports do not license
condition-specific fitting to close the gap. This discrepancy is
**unresolved**, and it is the principal reason this article claims only
partial replication.

**Stimulation amplitude and timing.** The release coefficient `fire`
(h⁻¹) is a fractional loss rate of the vesicular pool, not a firing
frequency; converting stimulation protocols in Hz to model forcing
requires release probability, available-pool fraction and a
terminal-recruitment mapping that the original paper does not provide
(`docs/MODEL.md`). Sustained-activity and Figure 7 protocols are therefore
not calibrated to neuronal firing frequencies in this reconstruction.

**Autoreceptor normalisation.** The autoreceptor reference concentration
(0.002024 µM) is normalised to the model's own rounded WT equilibrium, so
agreement at that point partly recovers a calibration choice rather than
an independently measured receptor threshold; at fixed exponent, the
feedback curve is invariant under a joint rescaling of the reference and
weight (`docs/MODEL.md`).

# Discussion

The equilibrium agreement shows that the printed equations and parameters
of @best2009 are, for these four endpoints, sufficiently specified to be
re-implemented by a third party — a non-trivial finding given that two
inputs had to be sourced from a 2025 paper and the initial vector had to be
reconstructed from rounded figure labels. The Figure 7 failure shows the
converse for the transient results: the printed specification does not
determine the stimulation protocol and observation mapping tightly enough
to recover them. Both halves belong in the record; reporting only the
first would misrepresent the replication.

**Corrections to earlier project interpretations.** Phase 0.3
(§§3–4, discovery NG-011) compared modelled per-terminal vesicular stores
against whole-tissue dopamine measurements in DAT-overexpressing mice and
reported a sign disagreement. Phase 0.4 withdrew that comparison: whole
tissue in DAT-tg animals is dominated by a reported 30–36% loss of
dopamine neurons [@salahpour2008; @jones1998], so a per-terminal store and
a whole-tissue concentration are different observables. The corrected
statement (NG-013) is that the per-terminal direction is not contradicted,
while a magnitude gap of roughly 20% and any independent biological
validation remain unresolved. During the release audit, the executable
Phase 0.3 script was found still printing the withdrawn verdict; it was
corrected on the release branch, with numerical outputs unchanged, and the
correction is documented in the audit report. A single-terminal model
cannot, in general, be scored against whole-tissue measurements without an
explicit aggregation model (terminal density, innervation loss, tissue
volume), which neither the original paper nor this reconstruction
supplies.

**Identifiability.** The release's own analysis (NG-005) finds that eight
summary observables cannot locally identify the model's 39 inputs. Several
parameters are target-calibrated or undocumented model choices, and the
autoreceptor curve is phenomenological. Consequently, even exact
equilibrium agreement would not imply that the parameter set is the one
the original authors used internally, nor that individual parameters are
biologically measured quantities.

# Scientific limitations

1. Partial scope: only four printed equilibrium values are quantitatively
   replicated; Figure 7 transients are unresolved.
2. Printed-value precision: two of four targets carry two–three
   significant figures, capping the strength of the agreement claim.
3. Conditional inputs: NADPH/NADP from @yaokim2025; initial vector
   reconstructed; pterin total inferred from Figure 1.
4. Original code, solver settings and raw traces were never recovered;
   agreement with the authors' implementation cannot be tested directly.
5. No held-out biological validation exists in this work; the West 2024
   dataset pilot archived in the release is explicitly insufficient for
   full-transient validation.
6. Structural and practical identifiability are limited (NG-005);
   parameters must not be interpreted as measured biological constants.
7. The auxiliary algebraic solver fails at DAT 0.0 and is nominal-point
   only (see Computational methods).
8. Single-terminal, normalised-volume bookkeeping: results do not
   transfer to tissue, systems or clinical scales without additional
   models that are not provided here.
9. Interpreter patch-level inconsistency in the project's history (lock
   file header states Python 3.12.16; audited runs used 3.12.3, archived
   runs 3.13.x), although package pins matched in every audited case.

# Reproducibility and software availability

Neurogenesis v0.3.0 is archived at doi:10.5281/zenodo.25034987
(frozen release commit `1c408d1ef1946eabc504dac14c61b57fe4ff955b`) and
developed at https://github.com/noganslogan/Neurogenesis under the
BSD-3-Clause licence. The code depends only on open-source software
(NumPy, SciPy, matplotlib; `requirements-phase01-lock.txt`). Commands:

```sh
python -m unittest discover -s tests -v
python experiments/phase03/reconstruction_check.py
python experiments/phase03/independent_equilibrium.py
```

The reconstruction script writes a fresh output file by default and
refuses to overwrite the historical archived CSV without an explicit
`--force` flag. Verification logs, hashes and the independent audit report
are preserved in `docs/release/` of the archived release. Figure scripts
and source data for this article are in `manuscript/figures/` and
`manuscript/data/` of the publication branch. The original article
[@best2009] is CC BY 2.0; no third-party figure is reproduced in this
article, and material whose redistribution permission was not established
(underlying Figure 7A panels) is excluded from the software release
archive via `export-ignore` and is not used here.

# Author contributions

Noah Logan originated Neurogenesis, developed its research questions and
hypotheses, established its scientific objectives, directed its
investigations, and made the decisions regarding research progression and
publication. AI tools contributed substantially to the software
implementation, including most coding, detailed experimental design,
mathematical and numerical analysis, literature work, debugging and
documentation (see AI assistance disclosure). Muse performed a separate
AI-assisted computational audit of the v0.3.0 release. AI tools are not
authors, and AI-assisted verification is not independent human peer
review. Noah Logan is responsible for the scientific claims of this
article and their stated limitations.

# AI assistance disclosure

This project is human-directed and substantially AI-assisted, and the
extent of that assistance is material to how the work should be read.
ChatGPT and Claude contributed substantially to the original
implementation: most coding, detailed experimental design, mathematical
and numerical analysis, literature work, debugging and documentation.
Muse (Merlin) performed a separate computational audit of the release
(executing the test suite and reproduction, cross-checking the algebraic
solver, and drafting release documentation) and assisted in preparing
this manuscript, including its claim-to-evidence matrix. No AI output is
presented as human work; no human peer review of this manuscript has yet
taken place. Whether substantial AI assistance of this scope is eligible
under this journal's authorship expectations was **not** determinable
from the published author guidelines at the time of writing and is listed
as a question for the editors in the submission-readiness documentation
accompanying this manuscript (`manuscript/JOURNAL_REQUIREMENTS.md`). The
author confirms that he directed the research, reviewed the AI-assisted
outputs relied upon, and takes responsibility for the final claims.

# Conflicts of interest and funding

The author declares no conflicts of interest. No funding was received for
this work. No institutional affiliation is claimed beyond that stated in
the author metadata.

# References
