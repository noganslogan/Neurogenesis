---
title: "[Re] Computational Reconstruction and Partial Replication of the Best, Nijhout and Reed (2009) Model of Dopamine Homeostasis"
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
bibliography: paper.bib
---

# Abstract

Best, Nijhout and Reed (2009) [@best2009] published a nine-state ordinary
differential equation model of dopamine synthesis, storage, release and
reuptake in a single dopaminergic nerve terminal. Their original code has
not been recovered. We independently reconstructed the full printed model
in Python (Neurogenesis; archived software v0.3.0 [@loganneurogenesis2026])
and scored it against an inventory of 52 printed numerical or qualitative
targets under tolerances fixed before scoring. The reconstruction is
conditional on three reconstructed inputs absent from or not fully
specified in the 2009 paper—fixed NADPH and NADP concentrations from Yao
and Kim (2025) [@yaokim2025], and a conserved pterin total inferred from
Best et al. Figure 1—and on an inferred DRR rate-law form. Of 27 targets classified
as neither calibration targets nor algebraic consequences of other printed
numbers, 25 passed their specified tolerances; a stricter deduplicated
count (criteria in Results) is 18 of 20. Neither count is an overall
accuracy percentage, a count of independent validations, or a blind
prediction score: of the 27, 21 had been examined before the scoring
protocol was frozen (20 passed), four meal targets were archived but unseen
by the analyst (all passed), and only two Figure 11 targets were genuinely
unexposed (one passed, one failed). Some targets are duplicates or share
protocols, tolerances are heterogeneous, one target is qualitative, and two
passing pterin values may overlap unknown cofactor calibration. The two
failures in this set were a printed approximation for the fraction of
tyrosine input used for dopamine synthesis (11.33% reconstructed against
"about 10%") and an operationalization of a nine-hour decline statement
(90% decline at 4.76 h). Figure 7 was not reproduced as printed. A single
release-amplitude factor fitted to one panel-B peak was consistent with six
of seven unfitted panel-B/C peaks, but failed all four previously
unsimulated panel-D peaks; five one-parameter explanations were all
disfavoured under the frozen rules, and timing remained unresolved. Shared
rate laws agreed with Yao and Kim's separately written reduced-model code
to at most $1.1\times10^{-12}$ relative difference at clamped states, while
their stated reduced/full store ratio was not matched. Structural
ablations and a local sensitivity analysis show that several mechanisms and
parameters are weakly constrained by the printed outputs. No biological
validation, disease mechanism or clinical claim is made.

# Introduction

Computational models can remain influential after their implementations
become unavailable. Best, Nijhout and Reed (2009) proposed that substrate
and product inhibition of tyrosine hydroxylase (TH), D2 autoreceptor
feedback, vesicular storage, dopamine transporter (DAT) reuptake and
tyrosine supply jointly stabilize dopamine in one nerve terminal
[@best2009]. The article supplies equations, parameters and many numerical
outputs, but we did not recover the authors' MATLAB code, solver settings,
initial vector or raw traces. A later non-curated SBML encoding
[@biomodels1502230000] sets some initial concentrations to zero or
implausible values (NADPH/NADP and HVA to zero, tyrosine pool to 1260 µM),
and its vesicular-transport reaction does not match the printed algebra;
it therefore cannot serve as the reference implementation. Its DRR
reaction, however, uses exactly the product-of-saturations form inferred
here — evidence about a later encoder's reading, not proof of the original
computation.
Yao and Kim (2025) subsequently published a reduced four-state model derived
from the same system, with MATLAB code for that reduced model
[@yaokim2025], but not a public implementation of the full nine-state model.

This article asks which results are determined by the printed specification
when it is re-implemented independently, which are merely consequences of
printed arithmetic, and which cannot be recovered without additional
information. The distinction matters because agreement with a calibrated or
algebraically forced number is weaker evidence than agreement with an
unfitted dynamic output, while disagreement can indicate either a
reconstruction error or an inconsistency or omission in the printed record.

We use four terms strictly. **Numerical verification** is evidence that this
code solves its stated equations (residuals, conservation and regression
tests). **Computational replication** is recovery of printed results with
independently written code. **Biological validation** would require
agreement with biological data not used to construct or calibrate the model;
none is claimed here. **Clinical applicability** is outside the scope of
the model and article.

The archived v0.3.0 software contains the reference reconstruction and an
initial four-value equilibrium check. The broader target inventory,
Figure 7 cross-validation, specification audit, cross-implementation
comparison, ablations and corrections reported here are subsequent analyses
and are not contents of the v0.3.0 Zenodo archive. Their protocol,
exposure history, amendments, outputs and failures are preserved in the
repository so that readers can distinguish prespecified scoring from
exploratory follow-up.

# Model and mathematical framework

## States, units and conventions

The state vector is
$(B_2,B_4,T,L,C,V,E,H,P)$: dihydrobiopterin, tetrahydrobiopterin,
cytosolic tyrosine, L-DOPA, cytosolic dopamine, vesicular dopamine,
extracellular dopamine, homovanillic acid (HVA) and a lumped tyrosine pool.
Concentrations are in µM, time in hours and fluxes in µM h$^{-1}$
(Best et al. Figure 1; schematic here is Figure 1 of this article). The equations use a common normalized-volume convention.
Best et al. assume equal vesicular and non-vesicular cytosolic volume and
do not supply an absolute terminal-associated extracellular volume, so
opposite concentration terms across compartments imply unit volume ratios.
An extensive physical interpretation would require geometry and an
observation-volume calibration that the paper does not provide.

![Nine-state model schematic. Blood tyrosine and fixed NADPH/NADP are inputs, not states. TH is tyrosine hydroxylase, AADC aromatic L-amino-acid decarboxylase, MAT vesicular monoamine transport minus leak, DAT dopamine transporter, and DRR dihydropteridine reductase. Extracellular dopamine inhibits TH through the autoreceptor factor.](figures/fig0_model_schematic.png){#fig:schematic}

The seven Best et al. Figure 1 labels $B_2=41$, $B_4=319$, $T=126$, $L=0.36$,
$C=2.65$, $V=81$ and $E=0.002$ µM seed the reconstruction. $H$ and $P$ are
initialized from their balance equations at those values. This seed is not
presented as the authors' initial vector. In a prior sensitivity experiment,
20 randomized seeds renormalized to the same pterin total gave the same
equilibrium vesicular store to nine decimal places at four DAT capacities.
That result is limited to the tested store, seeds and conservation surface;
it does not remove dependence on the conserved total $B_2+B_4=360$ µM,
which is inferred by adding the two rounded Best et al. Figure 1 labels, or on the fixed
cofactors.

Both pterin concentrations are therefore conditioned, not freely
predicted. The dynamics conserve $B_2+B_4$ exactly, so the equilibrium
pair $(B_2,B_4)$ lies on the one-dimensional surface fixed by the inferred
360 µM total: given that total, the split between the two forms is
determined by the TH/DRR balance, which itself depends on the borrowed
fixed NADPH (330 µM) and NADP (26 µM) inputs and on the inferred DRR rate
law below. Scoring $B_2=41$ µM and $B_4=319$ µM as two passing targets
thus double-counts one conserved quantity: at most the split is tested, and
even the split is conditional on cofactor values and a DRR form that Best
et al. did not fully specify, so unknown calibration overlap through those
inputs cannot be excluded. This is why the deduplicated counts in Results
remove one member of the pterin pair, and why the two pterin passes carry
an explicit caveat in the headline count.

## Rate laws

Let $s(x,K)=x/(K+x)$. The substrate-inhibition and autoreceptor factors are

$$
g_T=\frac{0.56}{1+T/160},\qquad
g_E=\frac{4.5}{1+8(E/0.002024)^4}+0.5 .
$$

TH flux, including product inhibition by cytosolic dopamine, is

$$
J_{\mathrm{TH}}=g_Tg_E(125)
\frac{TB_4}{TB_4+46B_4+46\cdot60(1+C/110)} .
$$

The dihydropteridine reductase flux used in the reconstruction is

$$
J_{\mathrm{DRR}}=
200s(B_2,100)s(\mathrm{NADPH},75)
-80s(B_4,10)s(\mathrm{NADP},75),
$$

with NADPH $=330$ µM and NADP $=26$ µM fixed at values reported by
Yao and Kim (2025), because Best et al. do not specify them. The explicit
bisubstrate product-of-saturations, forward-minus-reverse DRR form is an
inferred reconstruction assumption: the original gives generic
two-substrate Michaelis--Menten forms and their Table 2 capacities/constants, not
this complete equation. Alternative DRR kinetics — for example sequential
(ordered or random) bisubstrate mechanisms, ping-pong forms, or a
thermodynamically constrained reversible rate law with a different
denominator structure — are an **untested structural assumption** of this
reconstruction: none was implemented or scored, so their effect on the
pterin split, TH flux and every downstream target is unknown. Agreement
reported here is agreement conditional on this DRR form; it does not show
that the original computation used it, and a different admissible DRR form
could in principle move the pterin targets and any target sensitive to
$B_4$. This uncertainty is structural, not parametric, and is not captured
by the ±10% parameter perturbations reported later.

The remaining fluxes are

$$
\begin{aligned}
J_{\mathrm{in}}&=400s(T_{\mathrm{blood}},64),&
J_{\mathrm{AADC}}&=10000s(L,130),\\
J_{\mathrm{MAT}}&=7082s(C,3)-40V,&
J_{\mathrm{DAT}}&=8000\,d\,s(E,K_{\mathrm{DAT}}),\\
J_{\mathrm{rel}}&=\mathrm{fire}\,V,&
J_{\mathrm{cat}}&=30s(E,3),\\
J_{\mathrm{rem}}&=400E,&
J_{\mathrm{exch}}&=6T-0.6P,
\end{aligned}
$$

where $d$ is DAT capacity relative to wild type and normally
$K_{\mathrm{DAT}}=0.2$ µM. First-order losses are $10C$, $3.45H$, $0.2T$
and $0.2P$ µM h$^{-1}$ for cytosolic dopamine, HVA, tyrosine and pool
tyrosine. The coefficient `fire` has units h$^{-1}$ and is the fractional
release rate of the modelled vesicular pool, not a firing frequency in Hz.
Converting spikes to this forcing would require release probability,
available-pool and terminal-recruitment mappings not supplied in the paper.

## Differential equations

$$
\begin{aligned}
\dot B_2&=J_{\mathrm{TH}}-J_{\mathrm{DRR}},&
\dot B_4&=J_{\mathrm{DRR}}-J_{\mathrm{TH}},\\
\dot T&=J_{\mathrm{in}}-J_{\mathrm{TH}}-J_{\mathrm{exch}}-0.2T,&
\dot L&=J_{\mathrm{TH}}-J_{\mathrm{AADC}},\\
\dot C&=J_{\mathrm{AADC}}-J_{\mathrm{MAT}}+J_{\mathrm{DAT}}-10C,&
\dot V&=J_{\mathrm{MAT}}-J_{\mathrm{rel}},\\
\dot E&=J_{\mathrm{rel}}-J_{\mathrm{DAT}}-J_{\mathrm{cat}}-J_{\mathrm{rem}},&
\dot H&=10C+J_{\mathrm{cat}}-3.45H,\\
\dot P&=J_{\mathrm{exch}}-0.2P.&&
\end{aligned}
$$

Thus $B_2+B_4$ is conserved exactly. At equilibrium,
$P=6T/(0.6+0.2)=7.5T$ and
$V=7082s(C,3)/(40+\mathrm{fire})$ under reference parameters. These
identities are useful checks, but agreement with quantities forced by them
tests internal consistency rather than independent replication.

## Parameters and provenance

Table 1 lists all 39 register inputs. They are not a homogeneous set of
measurements: three are reported assay values, six were selected from
ranges, seven are target-calibrated, ten are model choices (including
starred capacities whose estimation procedure is unknown), and the rest are
author inferences or normalizations, phenomenological fits, proxies,
assumptions, a model reference, or the two later cofactor inputs. Species
and preparations are mixed, including human recombinant enzymes, rat uptake
measurements and liver assays. Transfer to one effective terminal is an
assumption inherited from the original model. Full source locators and
conflicts are preserved in `neurogenesis/data/parameters.tsv` and
`manuscript/PARAMETER_PROVENANCE.md`.

| Parameter | Value | Unit | Evidence class | Source locator |
|---|---:|---|---|---|
| `aadc_k` | 130 | µM | reported assay value | Table 2 AADC |
| `aadc_v` | 10000 | µM/h | model choice | Table 2 AADC |
| `dat_k` | 0.2 | µM | selected from range | Table 2 DAT and Results D |
| `dat_v` | 8000 | µM/h | model choice | Table 2 DAT and Results B |
| `drr_k2` | 100 | µM | selected from range | Table 2 DRR |
| `drr_kred` | 75 | µM | selected from range | Table 2 DRR |
| `drr_f` | 200 | µM/h | model choice | Table 2 DRR |
| `drr_k4` | 10 | µM | selected from range | Table 2 DRR |
| `drr_kox` | 75 | µM | selected from range | Table 2 DRR |
| `drr_b` | 80 | µM/h | model choice | Table 2 DRR |
| `mat_k` | 3 | µM | selected from range | Table 2 MAT |
| `mat_v` | 7082 | µM/h | target calibrated | Methods storage and Table 2 |
| `leak` | 40 | 1/h | target calibrated | Methods storage and Table 2 |
| `th_kt` | 46 | µM | reported assay value | Table 2 TH |
| `th_k4` | 60 | µM | model choice | Table 2 TH |
| `th_v` | 125 | µM/h | model choice | Table 2 TH |
| `th_ki_c` | 110 | µM | reported assay value | Table 2 TH |
| `th_ki_t` | 160 | µM | author inference | Methods TH and Table 2 |
| `tyrin_k` | 64 | µM | secondary report of measurement | Methods tyrosine and Table 2 |
| `tyrin_v` | 400 | µM/h | target calibrated | Methods tyrosine and Table 2 |
| `pool_in` | 6 | 1/h | target calibrated | Table 2 and Methods tyrosine |
| `pool_out` | 0.6 | 1/h | target calibrated | Table 2 and Methods tyrosine |
| `loss_t` | 0.2 | 1/h | model choice | Table 2 catabolism |
| `loss_c` | 10 | 1/h | target calibrated | Methods metabolism and Table 2 |
| `cat_v` | 30 | µM/h | model choice | Table 2 catabolism |
| `cat_k` | 3 | µM | rounded assay proxy | Table 2 catabolism |
| `loss_h` | 3.45 | 1/h | author inference | Methods metabolism and Table 2 |
| `loss_p` | 0.2 | 1/h | model choice | Table 2 catabolism |
| `remove` | 400 | 1/h | target calibrated | Methods removal and Table 2 |
| `blood` | 97 | µM | model choice | Methods tyrosine |
| `fire` | 1 | 1/h | model assumption | Methods storage |
| `sub_gain` | 0.56 | 1 | author normalization | Methods TH equation |
| `auto_amp` | 4.5 | 1 | phenomenological fit | Methods TH equation |
| `auto_weight` | 8 | 1 | author normalization | Methods TH equation |
| `auto_ref` | 0.002024 | µM | model reference | Methods TH equation |
| `auto_power` | 4 | 1 | phenomenological fit | Methods TH equation |
| `auto_floor` | 0.5 | 1 | phenomenological fit | Methods TH equation |
| `nadph` | 330 | µM | later model input | Yao and Kim 2025 section 4.1 after Eq 14 |
| `nadp` | 26 | µM | later model input | Yao and Kim 2025 section 4.1 after Eq 14 |

: All 39 model inputs. “Model choice” includes starred capacities with no located estimation procedure. `nadph` and `nadp` are later inputs from Yao and Kim (2025), not Best et al. (2009). {#tbl:parameters}


# Computational methods

## Implementation and solvers

The archived reference implementation is Python/NumPy/SciPy
(`neurogenesis/model.py`). Equilibria use SciPy BDF integration
(rtol $10^{-9}$, atol $10^{-12}$ µM) in blocks of up to 144 h, stopping
when the maximum absolute derivative is below $10^{-8}$ µM h$^{-1}$.
Pulse transients use Radau integration (rtol $10^{-10}$, atol
$10^{-13}$ µM), with each pulse integrated as a separate segment so a step
cannot cross the forcing discontinuity. Genotype conditions scale DAT
capacity by 1.5, 1.0, 0.5 or 0. The model directory in the analyses reported
here is byte-identical to archived v0.3.0; variants are wrappers outside
that directory.

The archived suite contains 42 tests. They cover bookkeeping, protocols,
solver behaviour and a guard against overwriting a historical result. They
establish regression protection and internal consistency of this
implementation, not agreement with unavailable original code or biological
validity. A separately transcribed algebraic equilibrium calculation
reproduced the four genotype stores, whereas an in-package reduced solver
agrees at DAT fractions 1.5, 1.0 and 0.5 but fails at DAT 0 because its
root bracket does not change sign. It also hard-codes the pterin total and
is therefore only a nominal-point cross-check.

## Target inventory, exposure and tolerances

We inventoried 52 printed model outputs or model-arithmetic statements from
the text, Figure 1 labels and figure legends. Experimental literature
values and unlabelled raster curves were excluded; Figure 7 peaks were
scored separately. Each target was classified before scoring as:

- **calibrated**: used by the original authors or this project to choose an
  input;
- **structural**: algebraically forced by other printed equations/values;
- **held out, previously exposed**: not fitted in the expanded analysis,
  but the reconstructed outcome (or a close predecessor of it) had already
  been computed and seen in earlier project phases before the protocol
  freeze (21 targets);
- **held out, archived but unseen**: printed values and archived material
  existed in the repository, but the analyst had not computed or inspected
  the reconstructed outcomes before the freeze (four meal targets,
  A31–A34);
- **held out, genuinely unexposed**: neither computed nor inspected in any
  form before the freeze (two Figure 11 targets, A48–A49). Figure 7 panel-D
  peaks are analogous for the figure analysis: readings were frozen before
  any panel-D simulation.

The protocol and inventory were committed before the expanded experiments
ran. Nevertheless, this was not a blind prediction exercise. Most steady
states, fluxes, half-lives, seed sensitivity and Figure 7 panels B/C had
been examined in earlier work, and the Figure 7 image had been viewed.
Panel D model outputs and two Figure 11 targets had not been computed.
Only the genuinely unexposed class (2 of 52 targets; 2 of the 27 in the
headline count) supports a prediction-like reading, and it split one pass,
one fail. The archived-but-unseen meal targets are stronger evidence than
the previously exposed set but share one protocol and forcing assumptions,
so their four passes are not four independent confirmations.
Three amendments were committed before the affected results: two corrected
the Figure 7 digitizer after preserved validation failures, and one replaced
an Octave solver that failed at the initial time. Amendments to measurement
or solver do not erase the exposure history.

Tolerances were fixed by printed precision and wording. Unqualified numbers
had to round to the printed value (half a unit in the last digit).
Approximate prose values allowed 10% relative deviation; multiplicative or
temporal phrases allowed 25%; stated orderings had to match exactly.
Figure 7 peaks allowed 5% plus half a pixel. These are heterogeneous
decision rules, not a common measurement-error model, so pass counts must
not be converted into an accuracy percentage.

## Protocol mappings

Several printed outputs require operational choices. Table 2 lists the
complete Figure 7 stimulation and meal-window parameters as implemented;
"without substrate inhibition" fixed the substrate factor at its wild-type
steady-state value. Alpha-methyltyrosine was represented by setting TH
capacity to zero. A bolus was a tenfold extracellular-dopamine jump, with
half-life measured on excess over baseline. For Figure 11, `fire` increased
from 1 to 3 h$^{-1}$; the "immediately triples" target was scored 60 s
after the step, and "decline over nine hours" was prespecified as the time
to complete 90% of the vesicular-store decline. These mappings are
reconstruction assumptions and are part of what is being tested.

| Protocol | Parameter | Value as implemented |
|---|---|---|
| Figure 7, all panels | Genotypes (DAT capacity $d$) | TG 1.5 (12000 µM/h), WT 1.0 (8000), HET 0.5 (4000), KO 0 (0) |
| Figure 7 panel D | $K_m$ convention | Primary: $K_m$=1.6 µM throughout, including pre-pulse equilibrium; secondary (switch at pulse onset) reported only in repository |
| Figure 7, all panels | Baseline `fire` before/after pulse | 1 h$^{-1}$; equilibrium recomputed per panel/genotype |
| Figure 7 panel B | Pulse `fire` | 900 h$^{-1}$ for 0.3 s |
| Figure 7 panel C | Pulse `fire` | 90 h$^{-1}$ for 0.3 s |
| Figure 7 panel D | Pulse `fire`; DAT $K_m$ | 900 h$^{-1}$ for 0.3 s; $K_m$ = 1.6 µM (8× the 0.2 µM of panels B/C), `dat_v` unchanged in the prespecified protocol |
| Figure 7, all panels | Pulse integration | Pulse as separate Radau segment (rtol $10^{-10}$, atol $10^{-13}$ µM); recovery 40 s (250 s for KO) |
| Figure 7, all panels | Observable / tolerance | Absolute extracellular-DA apex (excess over baseline secondary); pass = within 5% of digitized apex + 0.5 pixel |
| Figure 7 fitted factor | Release amplitude $s$ | Multiplies pulse `fire` (effective 503.0 h$^{-1}$ in B/D, 50.3 h$^{-1}$ in C, width unchanged); fitted exactly to WT panel-B apex, $s=0.558939$; other 11 peaks unfitted |
| Meal (Figure 3 targets A31–A34) | Blood-tyrosine windows, repeated for 2 days | 00–07 h at 0.25× (24.25 µM), 07–10 h at 1.75× (169.75 µM), 10–12 h at 0.25×, 12–15 h at 1.75×, 15–18 h at 0.25×, 18–21 h at 3.25× (315.25 µM), 21–24 h at 0.25× (multipliers on `blood` = 97 µM; 24 h cycle, weighted mean multiplier exactly 1) |
| Meal | Scoring window / variants | Day 2 only ($t\ge24$ h), grid extrema (100 s spacing); TH-flux minimum–maximum; A31/A32 with substrate factor fixed at WT value 0.313613, A33/A34 with substrate inhibition active; autoreceptors on in both |
| Figure 11 (A48/A49) | Forcing step | `fire` 1 → 3 h$^{-1}$ applied at WT equilibrium (scoring starts at the step, no baseline segment); A48 scored 60 s after step; A49 = time to 90% of vesicular-store decline |

: Complete Figure 7 stimulation and meal-window protocol parameters
(`experiments/phase12/common.py`, `experiments/phase12/fig7.py`,
`neurogenesis/protocols.py`). `fire` is a fractional release rate
(h$^{-1}$), not a spike frequency; no spike-to-release mapping is supplied
by the original paper. {#tbl:protocols}

## Figure 7 digitization and hypothesis tests

Panel B/C apexes used archived readings. Panel D readings were extracted
before any panel-D simulation, after the digitizer was validated against
B/C. Two frozen digitizer rules failed validation and are preserved; the
amended rule agreed with archived B/C apexes within the prespecified
1.5-pixel criterion, with one panel-B genotype exactly at that boundary.
This validates two digitizations against each other, not against ground
truth. Primary peaks are absolute apexes; excess over baseline is secondary.

One release-amplitude factor $s$ was fitted exactly to the wild-type
panel-B peak and scored on the other 11 peaks. Four alternative
one-parameter explanations—pulse width, read-out gain, extracellular
volume and DAT affinity—were each fitted to the same single peak. A
hypothesis was disfavoured if it violated any stated genotype ordering or
had root-mean-square log error more than twice the best; support additionally
required at least nine of 11 peaks within tolerance. Timing ratios compared
digitized rise and half-decay intervals with simulated seconds under a
frozen decision rule.

## Cross-implementation, ablations and sensitivity

Yao and Kim's MATLAB rate functions [@yaokimcode2025] were extracted with recorded hashes and
their BSD-3-Clause licence, then run in GNU Octave 8.4.0. Tyrosine and
tetrahydrobiopterin were clamped at 126 and 319 µM in both implementations
so that the four shared dopamine states could be compared at DAT capacities
1.5, 1, 0.5 and 0, with autoreceptors on and off. This tests shared rate
laws at selected equilibria, not the full nine-state dynamics.

Structural variants removed or altered one mechanism at a time and were
scored against the 51 quantitative targets (the qualitative target was
excluded, explaining the denominator) and eight Figure 7 B/C peaks including
the fitted wild-type B peak. Diagnostic power perturbed each of 39
parameters by ±10% and counted losses of previously passing targets. A
log--log Jacobian assessed local sensitivity at the reference point; rank
depends on row selection, scaling and singular-value threshold and is not a
proof of global structural identifiability.

# Results

## Printed-target replication

Overall, 45 of 52 targets passed and seven failed (Table 3, Figure 2).
All six calibrated targets passed, as expected. Fourteen of 19 structural
targets were consistent; five exposed inconsistencies or approximations in
the printed record. Among targets that were neither calibrated nor
structural, 25 of 27 passed. Twenty of 21 previously exposed held-out
targets passed, all four archived-but-unseen meal targets passed, and one
of two unexposed Figure 11 targets passed.

| Classification | Pass | Fail | Total |
|---|---:|---:|---:|
| Calibrated | 6 | 0 | 6 |
| Structural | 14 | 5 | 19 |
| Held out, previously exposed | 20 | 1 | 21 |
| Held out, archived but not seen | 4 | 0 | 4 |
| Held out, unexposed | 1 | 1 | 2 |
| **All scored targets** | **45** | **7** | **52** |

: Target outcomes by evidentiary classification. One autoreceptor target is
both calibrated and structural and is counted once, as calibrated. {#tbl:targets}

The 25 passes include the two pterin concentrations, whose calibration
overlap through the borrowed cofactors and inferred pterin total is unknown;
23 passes lack that specific caveat. Targets are correlated. The knockout
store appears at two rounding levels, bolus targets share a protocol and
include their ratio, and meal endpoints share forcing assumptions. As a
secondary sensitivity count—not a replacement for the frozen score—removing
the qualitative target (A52), one duplicate knockout store (A47, keeping
A36), the derived bolus ratio (A43) and one member of the conserved pterin
pair (A02, keeping A01) gives 21 passes among 23 quantitative targets.
These deduplicated counts are prose sensitivity counts, not outputs of the
frozen scoring code. A stricter count that also removes one member of the
tyrosine-percentage partition (A21, keeping A19/A20; A19+A20+A21 = 100% in
both printed and reconstructed values) and counts each meal range as one
unit (A31+A32 and A33+A34) gives
18 of 20. The 25/27 headline and both deduplicated counts (21/23 and
18/20) inherit every qualification above: they are conditional on the
borrowed NADPH/NADP inputs, the inferred 360 µM pterin total and the
inferred DRR form; they mix previously exposed (20/21), archived-but-unseen
(4/4) and genuinely unexposed (1/2) targets; their tolerances are
heterogeneous rounding/approximation/phrase rules, not a common error
model; and deduplication removes named duplicates but cannot remove shared
protocols, shared forcing assumptions or other correlations. Neither count
is an accuracy estimate, a probability that the model is correct, or a
count of independent validations, and none should be quoted without these
qualifications.

![Deviation from each printed quantitative target. Colour denotes evidentiary classification; crosses are failures under heterogeneous prespecified tolerances. The qualitative target A52 is omitted, so 51 targets are plotted. Structural failures primarily test consistency of the printed record. Targets are correlated and must not be read as 51 independent validations.](figures/fig1_printed_targets.png){#fig:targets}

Dynamic outputs were among the stronger agreements. Extracellular dopamine
half-life after TH block was 159.565 min against 160 min for wild type and
36.946 min against 37 min without DAT. Excess half-life after a tenfold
bolus was 0.067045 s against 0.067 s for wild type and 6.09712 s against
approximately 6 s without DAT. Meal-driven TH ranges were
23.4568--28.0199 µM h$^{-1}$ with the substrate factor fixed (printed
23.5--28) and 26.7198--28.0307 µM h$^{-1}$ with substrate inhibition active
(printed 27--28). Sixty seconds after the Figure 11 forcing step,
extracellular dopamine was 3.04683 times baseline, consistent with
"immediately triples" under the stated operationalization.

The four genotype vesicular stores were 98.907, 80.966, 59.289 and
11.434 µM against printed 98.9, 81, 59 and 11.4 µM. The maximum absolute
relative deviation across only these four values was 0.489365%. The wild-type
value is classified as calibrated; 81 and 59 have two significant figures,
whereas 98.9 and 11.4 have three. Thus all four round correctly, but the
percentage is bounded by printed precision and is not overall model
accuracy.

Two non-structural targets failed. The reconstructed fraction of tyrosine
input used for dopamine synthesis was 11.3278%, outside the 10% tolerance
around "about 10%"; Best et al.'s own Figure 1 labels imply
27.3/241 = 11.3278%, so this is best read as a printed approximation rather
than a reconstruction discrepancy. The Figure 11 decline reached 90%
completion at 4.7612 h, failing the prespecified interpretation of
9 h ±25%. Secondary descriptors were 95% completion at 6.2437 h, 99% at
9.776 h and 98.6% completion by 9 h. Those values make the prose compatible
with "essentially complete within about nine hours", but they do not rescue
the frozen primary criterion or establish replication of the full time
course.


## Figure 7 amplitudes and timing

Under the printed protocol, panel B/C peaks were far above the digitized
printed peaks. Fitting one release-amplitude factor to wild-type panel B
gave $s=0.558939$. Six of seven unfitted B/C peaks then passed: panel B
deviations were +0.7% (DAT-overexpressing), +0.1% (heterozygous) and
−2.3% (knockout); panel C deviations were +0.9% (wild type), +1.3%
(overexpressing), +0.4% (heterozygous) and +55.6% (knockout). The fitted
wild-type B peak is not evidence for itself. In contrast, all four panel-D
peaks, whose readings were frozen before simulation, failed under the same
factor, at −47.5%, −50.0%, −52.6% and −41.3%, and the stated genotype
ordering was wrong. Overall only six of 11 unfitted peaks passed. The
prespecified claim that one global factor reproduces Figure 7 therefore
failed (Figure 3).

![Figure 7 peak amplitudes. Grey bars are digitized printed peaks, orange bars use the printed protocol, and blue bars apply one release-amplitude factor fitted only to wild-type panel B; the hatched wild-type B bar is the fitted point and is not evidence for the factor. All other blue bars are unfitted. Panel D (shaded) was unexposed before its readings were frozen, and the prespecified fitted-factor prediction fails there. The large black-edged diamonds in panel D are a post hoc exploratory variant (DAT Vmax multiplied by eight at Km 1.6 µM, printed amplitude), selected after seeing the panel-D discrepancy; they are hypothesis-generating only, are not a prespecified test, and must not be read as a successful replication of panel D.](figures/fig2_fig7_crossvalidation.png){#fig:fig7}

Leave-one-in fits reinforce the split. Non-knockout B/C fits clustered at
$s\approx0.554$--0.559, panel-C knockout required 0.244, and panel D
required roughly 0.99--1.19. The coefficient of variation across nine
non-knockout fits was 38% using the sample standard deviation, failing the
prespecified <5% stability criterion. Under the printed amplitude, panel D
absolute errors were 3.79%, 9.65%, 15.81% and 0.78%; two of four passed the
peak tolerance, but the stated ordering still failed. Thus B/C and D are
not jointly explained by the tested release convention.

All five one-parameter hypotheses were disfavoured (Figure 4, top).
Release amplitude passed 6/11 peaks with RMS log error 0.419 and correct
B/C but wrong D ordering. Pulse width passed 2/11 (RMS 0.476), read-out
gain 3/11 (0.447), extracellular volume 2/11 (0.640), and DAT affinity
1/11 (0.616); each violated at least one ordering. Combinations of
mechanisms and panel-specific conventions remain possible and were not
excluded.

Timing was also unresolved under its frozen rule (Figure 4, bottom). All
12 rise-time ratios, 9.2--13.5 axis units per model second, and the three
well-resolved knockout half-decay ratios, 9.90--10.01, are compatible with
an axis increment of 0.1 s. Non-knockout decay ratios differed by panel.
The geometric mean decay ratio was 8.88 and only four of 12 ratios lay
within ±30% of that mean, so the 0.1 s hypothesis was not supported under
the prespecified rule; the seconds hypothesis was rejected. Digitization
resolution was coarse for several non-knockout decays, so the axis units are
not definitively established.

![Top: five one-parameter explanations fitted only on wild-type panel B and scored on 11 unfitted peaks; all were disfavoured because each violated a stated ordering. Bottom: digitized timing intervals divided by simulated seconds for the fitted-amplitude model. Compatibility of rise and knockout decay with 0.1 s units did not satisfy the frozen timing criterion.](figures/fig3_hypotheses_timing.png){#fig:hypotheses}

### Exploratory panel-D observation

After seeing the panel-D discrepancy, we tested whether DAT maximum velocity
might have been multiplied by eight when $K_m$ increased eightfold to
1.6 µM, holding $V_{\max}/K_m$ fixed. At the printed amplitude, absolute
peak errors became 0.52%, 0.37%, 0.04% and 0.78%, and panel-D ordering was
restored. This is explicitly post hoc and hypothesis-generating. It is
incompatible with applying the B/C amplitude factor jointly, and non-knockout
panel-D decay ratios remained about 11.7--18 rather than 10. It should be
treated as a question for the original authors—whether $V_{\max}$ was
rescaled with $K_m$—not as confirmation or successful prespecified
replication.

## Specification inconsistencies

Several disagreements are forced by printed arithmetic and should not be
counted as reconstruction failures (Table 4). They range from exact
contradictions to approximations, likely unit misprints and unexplained
choices. We do not infer misconduct, and not every item is necessarily an
error in the original computation.

| Issue | Printed statement | Derivation and interpretation |
|---|---|---|
| Substrate factor | Overall term equals one at equilibrium | $0.56/(1+T/160)\le0.56$ for $T\ge0$ and is about 0.313 at the nominal state. The printed formula, also used by Yao and Kim, reproduces printed outputs; the prose normalization is inconsistent. |
| Basal extracellular DA | DAT-null value rises tenfold | Printed vesicular store 11.4 µM implies about 13.74×; direct reconstruction gives 13.78×. This is a basal steady-state ratio, not a Figure 7 peak ratio. |
| Tyrosine influx | 244 µM h$^{-1}$ | $400\cdot97/(64+97)=240.9938$ µM h$^{-1}$; Figure 1 labels 241. |
| Tyrosine pool | Approximately 10× cytosolic tyrosine | Equilibrium ratio is $6/(0.6+0.2)=7.5$; 10 omits pool loss. |
| HVA half-life | Approximately 15 h gives $k=3.45$ h$^{-1}$ | $\ln2/3.45=0.2009$ h = 12.1 min. A unit misprint is likely, subject to source confirmation. |
| First-order units | `fire` and pool exchange printed in µM h$^{-1}$ | Dimensional analysis requires h$^{-1}$. |
| $K_{\mathrm{TH,BH4}}$ | Model value 60 µM; literature column 13 µM | 60 passes six Figure 1 rounding targets; 13 passes two. The printed choice is better supported by outputs and is not a proven error. |
| Approximations | About 10%, +50%, 81 to 11 µM | Figure labels imply 11.33%; printed store implies about +44.9% extracellular DA; 11.4 rounds to 11. These are approximations/rounding, not all contradictions. |
| Yao and Kim pool | Tyrosine 126 µM, pool 910.61 µM | Their stated relation gives $7.5\times126=945$ µM. Equation, condition and source require confirmation before calling this an inconsistency. |

: Specification audit. Exact contradictions, approximations, unit
misprints and unexplained choices are distinguished. {#tbl:inconsistencies}

## Cross-implementation comparison

With tyrosine and tetrahydrobiopterin clamped, the four shared dopamine
states from Yao and Kim's extracted MATLAB rate functions in Octave and
from Neurogenesis agreed to a maximum relative difference of
$1.1\times10^{-12}$ across DAT capacities and autoreceptor settings
(Figure 5). This is strong evidence that the two codebases implement the
same shared TH, AADC, vesicular transport/leak, DAT, catabolism and feedback
laws at those equilibria, including the printed substrate factor. It is not
independent biological validation and does not test the pterin, tyrosine,
pool or HVA dynamics.

Yao and Kim state that their reduced wild-type vesicular store is 99.9% of
their full-model value. Recomputed from the unrounded committed outputs
(`results/phase-1.2/ed/d2_reduced_vs_full.csv`), their reduced value
80.9585650780887 µM divided by our full-model value 80.96621304812626 µM is
99.99055412159016%, outside the prespecified 99.9% ±0.05 percentage-point
band (99.85–99.95%) by 0.041 percentage points, so that criterion failed;
this is not an artefact of rounding the ratio. Their unpublished full-model
value may differ slightly; the cause is unresolved. Their reduced genotype
stores (unrounded) were 98.7938247819064, 80.9585650780887,
59.4204687365699 and 11.5134952195629 µM. Using the original printed precision,
two fall outside rounding intervals, whereas the full reconstruction rounds
to all four. Under these assumptions, the printed stores therefore carry
information about retained tyrosine/pterin dynamics and favour the full
structure as a description of what was computed, without proving the
original authors' exact implementation.

![Left: printed genotype stores with rounding intervals, full reconstruction and Yao and Kim's reduced model. Right: maximum relative differences for shared rate laws with tyrosine and tetrahydrobiopterin clamped. The right panel does not test all nine states.](figures/fig5_yaokim_crossimplementation.png){#fig:yaokim}

## Ablations, diagnostic power and identifiability

The reference passed 44 of 51 quantitative targets and seven of eight
Figure 7 B/C peaks including the fitted peak. Removing autoreceptors
reduced these counts to 36 and two. Setting the substrate factor to one, as
the prose normalization would suggest, reduced them to 14 and zero; using
$K_{\mathrm{TH,BH4}}=13$ gave 21 and seven; setting both cofactors to
50 µM gave 23 and five; linear DAT gave 33 and one. Removing product
inhibition lost only two reference passes (42/51, 7/8), and removing
extracellular catabolism gave 41/51 and 7/8 (Figure 6). Gross losses and
occasional gains must be distinguished: for example, substrate factor one
gains the prose-normalization target while losing 31 other reference passes.

The no-tyrosine-pool variant failed to compute because archived seed
initialization divides by zero when pool rates are zero. That is a known
software limitation preserved in the archive; no biological or structural
outcome is inferred from it.

![Structural ablation outcomes. Rows are one-mechanism variants; columns are 51 quantitative printed targets plus eight Figure 7 B/C peaks at the previously fitted amplitude, without refitting. The qualitative target is excluded. The no-pool variant failed to compute and is omitted from the matrix but disclosed in the text.](figures/fig4_ablation_matrix.png){#fig:ablation}

At ±10% perturbations, five parameters caused no loss of a previously
passing target: product-inhibition constant $K_{i,C}$, DRR
$K_{\mathrm{DRR,BH4}}$, extracellular catabolism capacity and affinity, and
HVA loss ($k_{\mathrm{HVA}}$ = `loss_h` = 3.45 h$^{-1}$). This precise
statement does not mean those parameters move no output, are globally
irrelevant, or are structurally non-identifiable. For HVA loss in
particular the correct interpretation is narrow: HVA is a terminal sink in
this system — no other state's equation depends on $H$ — and no scored
target is an HVA concentration or half-life target that a ±10% change in
$k_{\mathrm{HVA}}$ could move across its tolerance (the printed HVA
half-life statement is a structural target that already fails by orders of
magnitude; see Table 4). The equilibrium HVA concentration itself scales
inversely with $k_{\mathrm{HVA}}$, so the parameter is strongly determined
by any HVA measurement and completely undetermined by this target
inventory. "No target lost at ±10%" therefore reports an absence of
constraining evidence in the printed outputs, not evidence that the HVA
parameter value is correct, irrelevant, or non-identifiable in principle.
The same caution applies differently to the other four: extracellular
catabolism capacity/affinity move their flux target with elasticity near
one but that target's rounding tolerance is coarse (±25% relative), while
$K_{\mathrm{DRR,BH4}}$ and $K_{i,C}$ are genuinely weak locally because the
relevant concentrations sit far from those constants.
Product inhibition is nevertheless weakly constrained by the printed
inventory. Cofactor perturbations of ±10% lost only the two pterin targets,
while the much larger 50/50 µM ablation disrupted many outputs; dependence
is therefore weak for genotype stores over some ranges but strong for the
pterin split and under large cofactor changes.

The log--log Jacobian had numerical rank 25 of 39 at a relative singular-value
threshold of $10^{-3}$. A conservative row selection excluding structural,
duplicate and calibrated rows gave rank 22 of 39, corresponding to 17 local
null directions under that criterion. Rank changed with threshold (17 at
$10^{-2}$ and 23 at $10^{-4}$ for the conservative selection), and duplicate
or conserved quantities remain in the rows. Matching printed outputs thus
does not uniquely determine regulatory parameters, and reconstructed values
must not be read as the original authors' internal values or measured
biological constants.

## Whole-tissue comparison and correction

An earlier project interpretation compared the model's per-terminal store
with whole-tissue dopamine in DAT-overexpressing mice and claimed a sign
disagreement; a later version claimed the direction was not contradicted.
Both readings are withdrawn. The DAT-overexpressing line was described by Salahpour et al. (2008)
[@salahpour2008], but the relevant neuron-loss and tissue measurements are
from Masoud et al. (2015) [@masoud2015], not the sources originally cited
for those quantities. They reported
striatal tissue dopamine at 0.67× wild type, evoked release at 0.28×, and
release under DAT blockade at 0.54×, alongside four somatic cell-loss
measures: TH-positive substantia nigra pars compacta −36%, TH-positive
ventral tegmental area −28%, NeuN substantia nigra −32% and NeuN ventral
tegmental area −30%.

Dividing by each surviving fraction gives tissue dopamine per terminal of
1.05×, 0.93×, 0.99× and 0.96× wild type, compared with a modelled store of
1.222×. Because terminal density was not directly measured and somatic
survival is only a proxy, the tissue comparison is directionally unresolved
or untested. Release under DAT blockade becomes 0.75--0.84× under every
normalization, opposite in direction to the modelled store, but evoked
release also depends on release probability and available pool and is not a
direct store measurement (Figure 7). Masoud et al. inferred per-cell
accumulation; they did not directly measure per-terminal store. No claim of
biological agreement is made.

![Masoud et al. whole-tissue ratios divided by four reported surviving-cell fractions. This assumes terminal number tracks somatic survival, which was not measured. The dashed line is the modelled per-terminal store ratio; release is not a direct store observable.](figures/fig6_ng013_correction.png){#fig:ng013}

# Discussion

The central result is neither complete replication nor wholesale failure.
A broad inventory of steady-state, flux, genotype and dynamic printed
outputs is recoverable from the printed equations once two cofactor inputs
and the pterin total are supplied. That recovery is meaningful because the
inventory includes unfitted half-lives, meal responses and genotype stores,
and because shared equations agree numerically with a separately written
implementation. It is nevertheless conditional and non-blind. Calibration,
structural forcing, target correlation and prior exposure limit how much
independent evidence the pass count carries.

Figure 7 draws the boundary. Panels B and C, apart from the knockout in C,
are jointly consistent with one release-amplitude convention, but that
convention fails the previously unsimulated panel D and its ordering.
Pulse-width, read-out-gain, volume and DAT-affinity explanations each fail
other constraints. The exploratory DAT-capacity rescaling is a precise
question for the original authors, not a resolution. Timing evidence is
similarly mixed: rise and knockout decay are compatible with 0.1 s axis
units, but the frozen criterion fails because non-knockout decays are
panel-dependent. A defensible replication article should preserve that
negative result rather than fit panel-specific parameters until it disappears.

The specification audit explains some apparent failures without attributing
them to the reconstruction. In particular, the basal DAT-null extracellular
ratio near 13.8 is forced by printed values, despite the printed tenfold
statement. Conversely, the substrate-factor prose cannot be implemented
literally without destroying most target agreement; the printed formula is
the computationally supported reading. These findings are useful to future
modellers because they identify which parts of the record should be followed,
questioned or clarified.

Related work changes the novelty claim. BioModels contains an earlier
non-curated encoding, and Yao and Kim published a reduced model and code.
The contribution here is the full nine-state reconstruction, a scored
inventory with evidentiary classifications, discrepancy and hypothesis
tests, cross-implementation comparison, and diagnostic-power analysis.
Editors and reviewers may still judge that contribution insufficiently
distinct; that judgement cannot be settled by the authors.

Finally, matching printed outputs does not identify the underlying biology.
Several parameters are calibrated, phenomenological or undocumented; five
cause no loss of a passing target at ±10% (for differing reasons; see Results); and the Jacobian
analysis leaves many local null directions. The model remains a
single-terminal, normalized-volume system. Whole-tissue measurements cannot
test it without measured terminal density and an aggregation model. No
disease, treatment or clinical implication follows from this replication.

# Scientific limitations

1. **Partial and conditional replication.** Figure 7 and one Figure 11
   operationalization failed; NADPH/NADP and pterin total are reconstructed
   inputs; original code and initial conditions are unavailable.
2. **Prior exposure and correlation.** Of the 27 headline targets, 21 were
   previously exposed, four were archived but unseen (one shared meal
   protocol), and only two were genuinely unexposed (one pass, one fail).
   Duplicates, shared protocols and conserved quantities mean the 25/27
   and 18/20 counts are not independent validations or blind predictions.
3. **Heterogeneous tolerances.** Rounding, approximate-prose and phrase
   tolerances encode editorial judgements about printed precision, not a
   unified statistical error model.
4. **Digitization uncertainty.** Figure 7 readings depend on raster
   resolution and two measurement amendments. Validation was against a prior
   digitization, not ground truth; panel-D apexes require human checking.
5. **Protocol mappings.** Meal windows, TH block, bolus definition,
   fire-to-frequency mapping and Figure 11 timing are assumptions.
6. **Inferred equations and parameters.** The DRR form is inferred;
   alternative DRR kinetics are an untested structural assumption whose
   effect is unknown and is not captured by parameter perturbations. Both
   pterin concentrations are conditioned on the inferred conserved total
   and borrowed cofactors. Many parameters are calibrated, selected,
   phenomenological or undocumented; HVA loss is unconstrained by this
   target inventory (no HVA target), which is not evidence about its value.
7. **Local identifiability only.** Ablations and Jacobian ranks depend on
   target selection, perturbation size, scaling and threshold.
8. **Cross-implementation scope.** Yao and Kim comparison clamps two states
   and tests shared equilibria, not full dynamics or biology. Their
   reduced/full ratio discrepancy remains unresolved.
9. **No biological validation.** Tissue comparisons are confounded by cell
   loss and unmeasured terminal density. No held-out biological dataset
   validates the model.
10. **Software limitations.** The auxiliary reduced solver fails at DAT 0;
    seed initialization fails for zero pool rates. Archived tests do not
    test every later analysis, and one ablation was not rerun in the earlier
    clean-clone check.
11. **AI-assisted conduct.** AI systems contributed substantially to code,
    analysis and drafting, and also performed reviews. Those reviews are not
    independent human peer review. Human verification items remain pending.

# Reproducibility and software availability

Archived Neurogenesis v0.3.0 is available under BSD-3-Clause at
doi:10.5281/zenodo.25034987, frozen commit
`1c408d1ef1946eabc504dac14c61b57fe4ff955b` [@loganneurogenesis2026]. That DOI
archives v0.3.0 only; it does not archive the later target inventory or
analyses in this article. The repository is
<https://github.com/noganslogan/Neurogenesis>. A separate archived
supplementary analysis release should be considered only after owner and
editorial review.

From the repository root, the archived tests and equilibrium check are:

```sh
python -m unittest discover -s tests -v
python -m experiments.phase03.reconstruction_check
python -m experiments.phase03.independent_equilibrium
```

The expanded analyses use module invocation from the repository root:

```sh
python -m experiments.phase12.digitize_fig7
python -m experiments.phase12.ea_targets
python -m experiments.phase12.ea_summary
python -m experiments.phase12.ea_inconsistencies
python -m experiments.phase12.ea_a49_secondary
python -m experiments.phase12.fig7
python -m experiments.phase12.x1_fig7d_exploratory
python -m experiments.phase12.ed_yaokim
python -m experiments.phase12.ee_ablation
python -m experiments.phase12.ee_rank_conservative
python -m experiments.phase12.ng013_correction
python -m experiments.phase12.make_figures
python manuscript/figures/make_phase13_figures.py
```

These commands write to their documented result directories; reviewers
should use a fresh clone or copy if they wish to preserve committed outputs.
Dependencies are open source. The core pins are in
`requirements-phase01-lock.txt`; digitization and analytic checks additionally
use PyMuPDF and SymPy, and the Yao and Kim comparison uses GNU Octave.
Exact environments, manifests, logs and hashes are preserved with the
outputs. A reported clean-clone rerun reproduced several Phase 1.2 CSVs
byte-identically, but it did not rerun the ablation and its logs were not
committed; the present manuscript package therefore records fresh execution
status separately rather than upgrading that assertion.

No third-party figure is reproduced. Best et al. is CC BY 2.0; Yao and Kim's
article is CC BY and their extracted rate functions retain BSD-3-Clause
attribution. Figure 7A underlying panel material whose permission was not
established is not used.

# Author contributions

Noah Logan originated Neurogenesis, developed its research questions and
hypotheses, established its scientific objectives, directed its
investigations, and made decisions regarding research progression and
publication. AI tools contributed substantially to implementation, including
most coding, detailed experimental design, mathematical and numerical
analysis, literature work, debugging and writing. Muse performed the
separate computational release audit and manuscript preparation; Claude/Opus
performed adversarial review and the expanded replication analyses. AI tools
are not authors. This statement does not claim that Noah Logan personally
executed or checked every result; pending owner-verification items are listed
in the accompanying checklist.

# AI assistance disclosure

This is human-directed, substantially AI-assisted research. ChatGPT and
Claude contributed to the original implementation, including most coding,
detailed experimental design, mathematical and numerical analysis,
literature work, debugging and documentation. Claude Opus 5.5 performed an
adversarial review and expanded analyses. Muse (Merlin) performed a separate
computational audit and assisted with manuscript reconstruction. Exact tool
versions for every historical contribution are not all recoverable and are
not invented here. AI-assisted review is not independent human peer review,
and no qualified human peer review has yet taken place. Whether this scope
of assistance is eligible at the target journal is not determinable from the
published guidelines located for this draft and requires editorial
clarification before submission.

# Conflicts of interest and funding

**Pending author confirmation.** No conflict-of-interest or funding
declaration is made in this human-review draft until Noah Logan confirms the
correct statement. This section must be completed before submission.

# Acknowledgements

We thank Best, Nijhout and Reed for publishing the model equations and
outputs that made this reconstruction possible, and Yao and Kim for making
reduced-model code available. The original authors have not yet been
contacted about the unresolved questions in this draft; no endorsement is
implied.

# Appendix: scored target inventory

Printed and reconstructed values are transcribed from `results/phase-1.2/ea/targets_scored.csv`. Rules are T1 rounding, T2 approximate (10%), T3 phrase (25%) and Q qualitative ordering. Status records calibration, structural forcing and exposure; it is part of the result, not metadata to ignore.

| ID | Printed | Reconstructed | Rule | Result | Classification |
|---|---:|---:|---|---|---|
| A01 | 41 | 40.8552 | T1 | PASS | HELD-OUT (exposed); CALIBRATION-OVERLAP (unknown, via cofactors/pterin total) |
| A02 | 319 | 319.145 | T1 | PASS | HELD-OUT (exposed); CALIBRATION-OVERLAP (unknown, via cofactors/pterin total) |
| A03 | 126 | 125.703 | T1 | PASS | HELD-OUT (exposed) |
| A04 | 0.36 | 0.355861 | T1 | PASS | HELD-OUT (exposed) |
| A05 | 2.65 | 2.64695 | T1 | PASS | CALIBRATED (Best chose MAT Vmax for cytosolic DA 2–3 µM) |
| A06 | 81 | 80.9662 | T1 | PASS | CALIBRATED (leak chosen for 97% storage) |
| A07 | 0.002 | 0.00202368 | T1 | PASS | CALIBRATED (autoreceptor reference normalised to WT extracellular DA) |
| A08 | 27.3 | 27.2992 | T1 | PASS | HELD-OUT (exposed) |
| A09 | 27.3 | 27.2992 | T1 | PASS | STRUCTURAL (= TH at steady state) |
| A10 | 27.3 | 27.2992 | T1 | PASS | STRUCTURAL (= TH at steady state) |
| A11 | 241 | 240.994 | T1 | PASS | STRUCTURAL (400*97/(64+97)) |
| A12 | 244 | 240.994 | T1 | FAIL | STRUCTURAL |
| A13 | 81 | 80.9662 | T1 | PASS | STRUCTURAL (= release = fire*vda at steady state) |
| A14 | 81 | 80.9662 | T1 | PASS | STRUCTURAL (given vda) |
| A15 | 80.1 | 80.1365 | T1 | PASS | HELD-OUT (exposed) |
| A16 | 26.5 | 26.4695 | T1 | PASS | STRUCTURAL (given cda) |
| A17 | 0.81 | 0.809474 | T1 | PASS | STRUCTURAL (given eda) |
| A18 | 0.02 | 0.0202232 | T1 | PASS | STRUCTURAL (given eda) |
| A19 | 10 | 11.3278 | T2 | FAIL | HELD-OUT (exposed) |
| A20 | 80 | 78.2402 | T2 | PASS | HELD-OUT (exposed) |
| A21 | 10 | 10.432 | T2 | PASS | HELD-OUT (exposed) |
| A22 | 10 | 7.5 | T2 | FAIL | STRUCTURAL (k1/(k-1+k_pool)) |
| A23 | 97 | 96.8343 | T2 | PASS | CALIBRATED |
| A24 | 1 | 1.00028 | T2 | PASS | CALIBRATED/STRUCTURAL (reference normalisation) |
| A25 | 1 | 0.313613 | T2 | FAIL | STRUCTURAL |
| A26 | 0.5 | 0.5 | T1 | PASS | STRUCTURAL |
| A27 | 5 | 5 | T1 | PASS | STRUCTURAL |
| A28 | 240 | 240.994 | T2 | PASS | STRUCTURAL |
| A29 | 24.2 | 24.25 | T1 | PASS | STRUCTURAL |
| A30 | 97 | 97 | T1 | PASS | STRUCTURAL |
| A31 | 23.5 | 23.4568 | T1 | PASS | HELD-OUT (archived, not seen by reviewer) |
| A32 | 28 | 28.0199 | T1 | PASS | HELD-OUT (archived, not seen by reviewer) |
| A33 | 27 | 26.7198 | T1 | PASS | HELD-OUT (archived, not seen by reviewer) |
| A34 | 28 | 28.0307 | T1 | PASS | HELD-OUT (archived, not seen by reviewer) |
| A35 | 10 | 13.7837 | T3 | FAIL | STRUCTURAL given printed vda 11.4 (see I2) |
| A36 | 11 | 11.4339 | T1 | PASS | HELD-OUT (exposed) |
| A37 | 50 | 45.6164 | T2 | PASS | HELD-OUT (exposed) |
| A38 | 27 | 26.7735 | T1 | PASS | HELD-OUT (exposed) |
| A39 | 160 | 159.565 | T1 | PASS | HELD-OUT (exposed) |
| A40 | 37 | 36.9464 | T1 | PASS | HELD-OUT (exposed) |
| A41 | 0.067 | 0.0670447 | T1 | PASS | HELD-OUT (exposed) |
| A42 | 6 | 6.09712 | T2 | PASS | HELD-OUT (exposed) |
| A43 | 90 | 90.9411 | T3 | PASS | HELD-OUT (exposed) |
| A44 | 98.9 | 98.9069 | T1 | PASS | HELD-OUT (exposed) |
| A45 | 81 | 80.9662 | T1 | PASS | CALIBRATED |
| A46 | 59 | 59.2887 | T1 | PASS | HELD-OUT (exposed) |
| A47 | 11.4 | 11.4339 | T1 | PASS | HELD-OUT (exposed) |
| A48 | 3 | 3.04683 | T3 | PASS | HELD-OUT (unexposed) |
| A49 | 9 | 4.7612 | T3 | FAIL | HELD-OUT (unexposed) |
| A50 | 40 | 40 | T2 | PASS | STRUCTURAL |
| A51 | 15 | 0.200912 | T2 | FAIL | STRUCTURAL |
| A52 | Q | True | Q | PASS | HELD-OUT (exposed) |

: All 52 scored targets. A52 is qualitative. A36 and A47 duplicate the knockout store at different rounding; A43 is the ratio of A42 to A41; A01 and A02 sum to the inferred pterin total. {#tbl:appendix-targets}

# References
