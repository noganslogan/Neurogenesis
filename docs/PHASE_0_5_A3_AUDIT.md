# The DAT lead is an early recycling loss plus a late synthesis shortfall, and its synthesis sign conflicts with knockout reports

10 December 2026. Read-only audit of archived data, written before the [Stage A3 protocol](../experiments/phase05a3/PROTOCOL.md) was frozen. No model was integrated and no frozen Phase 0.5 prediction was re-scored. Everything here is a property of the Best (2009) equations in one adult terminal under hypothetical drive schedules, read from files already in the repository and from the separately authored `phase-0.5b-1` branch at e693cb0. Literature items are search-summary level and unaudited (§8). Nothing here is evidence about iron, ADHD, treatment or any person, and comparison with human imaging is outside the project scope (§7).

## The page

- **Already known here.** The direction of the lead, less DAT giving lower late release, is registered as NG-008, NG-009 and NG-H2D on `main`. The atlas branch computed the DAT-only column with separate code: pulse-1000 release at DAT 75% is 0.6335 of wild type in both codebases, identical to the printed four digits.
- **Two phases, not one.** On the 3600-pulse train the DAT-only system (d = 0.75) loses more of what it releases in pulses 11 to 100 (unrecovered fraction ×1.30 and ×1.27; pool 0.67 of reference by pulse 100). At the late floor that fraction is only ×1.09, and the release deficit is **82% a synthesis shortfall** (AADC ×0.674) and 18% loss fraction. The earlier statement "it's recycling, not synthesis" was incomplete (§3).
- **The shortfall runs through feedback.** Across the atlas's DAT grid the resting TH-flux ratio equals the autoreceptor-factor ratio within 0.006. Which regulator carries the shortfall during a train is not known from archived data.
- **A sign conflict.** The model *lowers* synthesis when DAT falls (×0.79 at d = 0.75, ×0.51 at 0.25). Knockout studies are reported, at search-summary level, to show *doubled* synthesis with autoreceptor function lost. The model's autoreceptor curve is phenomenological, and its source note says "Ref 63 reports much smaller disinhibition".
- **Two clocks.** The DAT-only fade starts at pulse 220 (R < 0.9) and 351 (R < 0.8), meaning minutes. TH-only fades start at pulse 1664 to 1966 for φ ≤ 0.5, about 28 to 33 minutes. TH φ = 0.75 never crosses 0.9.
- **What looks new to this repository** is the two-phase split, the feedback link and the timing contrast. None of these is a literature-novelty claim.

## 1. Inputs and what was not run

| Input | Locator | SHA-256, first 16 |
|---|---|---|
| Stage A per-pulse records, reference arm | `results/phase-0.5/s2_pulses.npz` | 50592368831d1102 |
| Stage A chronic equilibria | `results/phase-0.5/systems.csv` | 19c0fc7d17bc200e |
| Atlas equilibria and interaction tables | `git show origin/phase-0.5b-1:results/phase-0.5B-1/factorial_equilibria.csv`, `interaction_analysis.csv`, commit e693cb0515079f3fbb73955215d83c91c34a2e49 | git objects |
| Audit log | `results/phase-0.5A3/audit_archive.log` | 7134d894ca076f73 |

Command: `python -I experiments/phase05a3/audit_archive.py > results/phase-0.5A3/audit_archive.log`. Python 3.13.18 and numpy 2.3.5 here, against the repository's 3.12 pin. The 12 new tests in `tests/test_phase05a3_audit.py` pin every number quoted below, and the whole suite passed (66 tests, none skipped; `results/phase-0.5A3/suite_before_freeze.log`). These are numerical-verification claims about committed files. They are not validation.

Conventions. States are concentrations in the model's normalized common volume with equal compartment weights, so a change in concentration equals a change in amount and every flux is in µM-equivalent per 1 s cycle. Gross release is the integral of the release flux. Disposal is D = AADC − external = the integral of `cda_loss + CATAB + removal`, using the accumulator definition in `experiments/phase05/engine.py`. The unrecovered fraction is ε = D / gross, so **gross = D / ε exactly**, and D = AADC when the floor is steady.

## 2. Findings from the archive

### 2.1 Integrity and cross-code agreement

Balance error is at most 1.63e-13 and every state minimum is positive across the eight chronic systems read. Stage A and the atlas agree on the DAT-only pulse-1000 gross ratio (0.6335 in both) and on the resting TH flux (21.599 µM/h, which is 0.7912 of 27.299). The late window (pulses 3301 to 3600) is steady for the systems analysed in §2.2 (|external|/AADC is 0.0002 for the reference, below 0.0001 for DAT-only, 0.0036 for TH φ = 0.5), but not for severe TH caps (0.022 at φ = 0.25, 0.10 at φ = 0.1), so the supply/loss split is not read for those.

### 2.2 Early loss, then a supply-limited floor

DAT-only (d = 0.75) divided by reference, by window of the 1 s train. The resting pool ratio is 0.867.

| Pulses | Release | Disposal D | AADC | ε ratio | Pool at window end |
|---|---:|---:|---:|---:|---:|
| 1–10 | 0.872 | 0.956 | 0.802 | 1.096 | 0.854 |
| 11–30 | 0.895 | 1.160 | 0.834 | 1.296 | 0.764 |
| 31–100 | 0.917 | 1.167 | 0.911 | 1.273 | 0.669 |
| 101–300 | 0.806 | 0.768 | 0.991 | 0.953 | 0.607 |
| 301–900 | 0.662 | 0.639 | 0.931 | 0.966 | 0.624 |
| 901–1800 | 0.620 | 0.665 | 0.663 | 1.072 | 0.604 |
| 1801–3600 | 0.617 | 0.672 | 0.674 | 1.088 | 0.609 |

Recapture of released dopamine in pulses 11 to 30 is 76.8% for DAT-only, 90.4% for the reference and 96.1% for TH φ = 0.5. The DAT-only pool therefore falls from 0.867 at rest to 0.669 by pulse 100 and 0.607 by pulse 300 through excess loss. After pulse 300 the unrecovered fraction is within 10% of the reference and the pool ratio holds near 0.61. At the floor D = AADC, so release = D/ε: the release ratio 0.618 is 0.673 (supply) over 1.089 (loss fraction), which is 82% supply and 18% loss on a log basis. AADC is close to the reference in windows 101 to 900 (0.93 to 0.99) and falls to about 0.67 only from pulse 901. In per-cycle terms the reference's AADC roughly doubles between windows 301–900 and 901–1800 (0.0041 to 0.0080 µM per cycle) while the DAT-only system's rises less (0.0038 to 0.0053). The archive shows that difference but not its cause.

A TH-only cap has no early excess loss. At φ = 0.5 the floor ratio is 0.711, entirely supply (AADC ×0.632), and its unrecovered fraction is *lower* than the reference (1.99% against 2.23%), which offsets part of the deficit.

### 2.3 The synthesis route inside the model

Atlas equilibria with TH intact, ratios to wild type:

| DAT | Store | Extracellular DA (nM) | Cytosolic DA (µM) | TH flux | Autoreceptor factor |
|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.610 | 4.858 | 1.202 | 0.513 | 0.517 |
| 0.50 | 0.732 | 2.947 | 1.568 | 0.619 | 0.622 |
| 0.75 | 0.870 | 2.342 | 2.064 | 0.791 | 0.793 |
| 1.00 | 1 | 2.024 | 2.647 | 1 | 1 |
| 1.25 | 1.118 | 1.811 | 3.301 | 1.237 | 1.234 |
| 1.50 | 1.222 | 1.651 | 4.019 | 1.497 | 1.491 |

TH flux follows the autoreceptor factor to within 0.006 at every DAT level. Cytosolic dopamine falls with DAT, which would *raise* TH by relieving product inhibition. The autoreceptor term outweighs it. A DAT cut therefore builds its resting store loss mainly through the autoreceptor curve, which `parameters.tsv` classes as `phenomenological_fit` (`auto_amp` 4.5, `auto_power` 4, `auto_floor` 0.5) or `author_normalization` (`auto_weight` 8), with the note that Ref 63 reports much smaller disinhibition. The DAT lesion thus acts through the least constrained part of the model. The same coupling makes DAT *gain* raise synthesis (×1.24 at 1.25, ×1.50 at 1.5), which is related to the store-sign problem recorded as NG-011 and retracted into NG-013. During the train, the split between autoreceptor, product-inhibition and substrate or cofactor effects is not in the archive. The reference code has switches for the first two (`Feedback.autoreceptors`, `Feedback.th_ki_c`), so isolating them needs no new equation.

### 2.4 Two routes, two clocks

Retention R_n = (g_n/g_1) of the system divided by the same ratio for the reference, gross-release based so that it is not amplitude-confounded (NG-015). First-release ratio g_1 is 0.870 for DAT-only and 0.924, 0.828, 0.682, 0.498 for TH φ = 0.75, 0.5, 0.25, 0.1.

| System | R₃₀ | R₁₀₀ | R₃₀₀ | R₉₀₀ | R₁₈₀₀ | R₃₆₀₀ | First n, R < 0.9 | First n, R < 0.8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DAT-only d = 0.75 | 1.049 | 1.033 | 0.830 | 0.736 | 0.706 | 0.711 | **220** | **351** |
| TH φ = 0.75 | 1.057 | 1.074 | 1.061 | 1.032 | 0.966 | 0.947 | none | none |
| TH φ = 0.5 | 1.143 | 1.185 | 1.150 | 1.086 | 0.917 | 0.859 | 1966 | none |
| TH φ = 0.25 | 1.316 | 1.402 | 1.317 | 1.206 | 0.858 | 0.695 | 1664 | 2050 |
| TH φ = 0.1 | 1.642 | 1.792 | 1.594 | 1.449 | 0.876 | 0.525 | 1755 | 1965 |

At 1 Hz, pulse 220 is 3.7 minutes and pulse 1966 is 32.8 minutes. TH caps retain *better* than the reference until about pulse 1000. At φ = 0.5, the cap that keeps first release at 0.83 of reference, the fade is late (R < 0.9 at pulse 1966) and mild (R₃₆₀₀ = 0.86). The DAT-only fade is earlier and stronger. Against the draft's "dwindling by 15 to 30 minutes, a fraction by about 60": the TH route has the clock but not the size at preserved onset, and the DAT route has the 30-minute size (R₁₈₀₀ 0.71) on a faster clock. Neither reaches the 60-minute size (R₃₆₀₀ ≤ 0.5 under the analyst's SIG convention) with first release at or above 0.8.

### 2.5 The DAT-over-TH sensitivity ratio depends on time

Secant exponent k in gross_n(system)/gross_n(reference) = (capacity)^k at a 25% cut:

| Pulse n | 30 | 100 | 300 | 1000 | 1800 | 3600 |
|---|---:|---:|---:|---:|---:|---:|
| DAT | 0.321 | 0.374 | 1.133 | 1.587 | 1.698 | 1.671 |
| TH | 0.082 | 0.025 | 0.069 | 0.186 | 0.394 | 0.462 |
| DAT/TH | 3.9 | 14.7 | 16.4 | 8.5 | 4.3 | 3.6 |

The ratio never inverts, but it is not a constant "about 8". It peaks near pulse 300 and falls to 3.6 once synthesis limits the floor.

### 2.6 Combined lesions

At the floor TH φ = 0.5 with DAT d = 0.75 gives 0.454 of the reference, against a product of the single-lesion ratios of 0.440 (0.711 × 0.618), which is 3.1% higher. This is consistent with the atlas finding no selective DAT × TH amplification (its P4 and P8 unsupported).

## 3. Corrections to earlier statements

1. *"It's recycling, not synthesis"* (previous message). True for pulses 11 to 100, where the DAT-only system's loss fraction is elevated. False for the floor, where the deficit is 82% supply. The cumulative figures I quoted (recaptured 96.9% against 95.3%, synthesis about 1.3% of release in both) are shares of release and do not identify which term sets the floor.
2. *The "unrecovered fraction ×1.5 against release ×0.68" hint.* The cumulative fraction is dominated by the early windows. At the floor the fraction ratio is 1.09. The apparent leverage law is retracted.
3. *"Late output is about 8.5 times more sensitive to DAT than TH."* This holds at pulse 1000. It is 14 to 16 near pulses 100 to 300 and 3.6 at the floor (§2.5).
4. *NG-008* ("sustained output is set by reuptake recycling, not synthesis, on train timescales") was derived on 1000-pulse trains, which are still draining. It is not edited. At the floor of a 3600-pulse train release is supply-limited for both lesion types. Stage A3 tests that boundary.

## 4. What is already known, and what appears new

**Already in this repository.** NG-008, NG-009 (acute reuptake reduction raises early peaks and lowers late output; capacity scaling and competitive Km raising give different cumulative release, 549.6 against 786.4 µM-equivalent at nominal b = 0.5), NG-H2D (matched resting state and initial flux conceal divergence during a train). On the atlas branch: NG-015 (matched resting extracellular dopamine with a tenfold late-release difference under combined TH/DAT reduction), P4 and P8 unsupported, and a TH-only screen that fails (lowest eligible 15-minute store 92.85% of wild type).

**In the literature, search-summary level** (`results/phase-0.5A3/literature_searches.md`). Knockout mice: tissue dopamine down 90 to 96%, basal extracellular dopamine about 5×, evoked release per pulse down about 75%, clearance up to about 300× slower, synthesis doubled with TH protein down about 90%, autoreceptor functions lost. A 10% knockdown: slower clearance, higher extracellular dopamine, higher DOPAC/dopamine and HVA/dopamine. Rat heterozygotes: clearance time 1.3, 10 and 50 s for wild type, heterozygote and knockout (metric and amplitude matching unknown). Nomifensine in rat striatum does not behave as a pure Km increase. My searches found no measurement of release decline across a sustained train in a DAT-reduced preparation, which is weak evidence of a gap.

**Appears new to this repository**, not claimed new to the field: the early-loss / supply-limited-floor split; the TH-flux-equals-autoreceptor link at rest and the resulting synthesis sign; the 220 against 1700 to 1970 timing contrast; the time-dependent sensitivity ratio.

## 5. The model against reported DAT-reduction phenotypes

Model values are the atlas equilibria with feedback intact (§2.3). Reported values are from search summaries (rodent, unaudited). Whole-tissue ratios do not test this single-terminal model without terminal-density normalization (NG-013), so the store row is a direction check only.

| Quantity | Reported | Model, d = 0.25 / 0.5 / 0.75 | Reading |
|---|---|---|---|
| Tissue or store dopamine | knockout −90 to 96% | store ×0.61 / 0.73 / 0.87 | direction matches; knockout is not d = 0.25 |
| Basal extracellular dopamine | knockout ~5×; knockdown higher | ×2.40 / 1.46 / 1.16 | direction matches |
| Evoked release per pulse | knockout −75% | first-pulse ×0.61 / 0.73 / 0.87 | direction matches |
| Clearance | knockout up to ~300× slower; rat heterozygote 1.3 to 10 s | not computed here | Stage A3 claim C10 |
| **Synthesis** | **knockout ~2×** | **TH flux ×0.51 / 0.62 / 0.79** | **sign conflicts** |
| TH protein | knockout about −90% | not a state; `th_v` fixed | not representable |
| Autoreceptor function | lost in knockout (1999 title only) | intact by construction | structural gap |
| Turnover | knockdown DOPAC/DA and HVA/DA higher | extracellular loss ×2.40 / 1.46 / 1.16 | direction plausible, observable differs |

The sign conflict is the most important line. It could mean the model's feedback is a poor description of a DAT-deficient terminal, or that a partial reduction behaves differently from a knockout, or that the knockout's synthesis rise is a downstream adaptation outside the model. The audit cannot tell which. The protocol makes the feedback switch and a synthesis-compensation arm first-class conditions, so the lead is never tested only in the one configuration where it depends on the conflicting term.

## 6. Iron context for the draft hypothesis, search-summary level

Rats made iron-deficient after weaning: DAT density down about 30% in caudate-putamen and 20% in accumbens, synaptosomal uptake down, K⁺-stimulated release unchanged, extracellular dopamine higher and attributed to reduced DAT function. For early or perinatal deficiency the retrieved evidence is mixed: one chronic perinatal study found DAT and monoamines not different in adulthood despite behavioral impairment, and early iron treatment did not normalize all measures. So a DAT-lowering route from iron is supported for post-weaning deficiency in rats at this level of evidence and unresolved for the developmental window. d = 0.75 matches that post-weaning magnitude, but radioligand density is not uptake capacity (`dat_v`), so the mapping stays unfrozen. This neither supports nor refutes the draft in any person.

## 7. Scope boundary

AGENTS.md states that clinical applicability remains outside project scope. The plan's step "does it match ADHD at all" is a clinical-applicability comparison, so it was not run. For context only, one search summary reports a 2012 meta-analysis of nine imaging studies (N = 169 and 173) with striatal DAT density about 14% higher overall, large heterogeneity, density lower in drug-naive and higher in previously medicated patients, and a published letter disputing the medication coding. That is not a repository claim and no prediction uses it. The premise that human findings simply show higher DAT is, at this level, contested. Bringing this comparison inside the project would need an explicit scope amendment to AGENTS.md and the charter by the owner, which has not been made. Stimulant-like blocks are modelled in the protocol only as acute reductions of DAT capacity or competitive Km changes of gross release, and the result is a model property, not a statement about any drug. Amphetamine's reverse transport and vesicular actions are absent from the model.

## 8. Limits

- The three primary pages that would upgrade the key literature items could not be fetched (hosts unreachable from this session), so every literature row is search-summary level.
- The DAT lesion was singled out post hoc from an 11-system grid. The atlas numbers and my own traces were read before the protocol was written, so cells covered here cannot serve as blind tests (the protocol lists them).
- The archive holds the reference arm only. The decomposition is exact accounting. It identifies where the deficit sits, not what causes it.
- One pulse definition (0.3 s at 900× baseline) and one drive scale are used, with no sourced mapping to stimulation or firing.
- Python 3.13.18 was used against the 3.12 pin.

## 9. Reproduction

```
python -I experiments/phase05a3/audit_archive.py > results/phase-0.5A3/audit_archive.log
python -m unittest discover -s tests -v
```

The atlas branch must be fetched as `origin/phase-0.5b-1`. Without it the three atlas-dependent tests skip and the audit script stops at its section 5, after the sections that use only committed files.
