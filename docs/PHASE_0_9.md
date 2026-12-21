# Technical report • NE-R1 and exploratory CA-R0
19 December 2026 · isolated branch research/central-catecholamines-r1

**Disposition. Numerical verification passed within the tested domain. Biological calibration and independent quantitative validation remain blocked.** Keep the extension separate. Do not transfer its magnitudes to human tissue, ADHD, development or drug response.

[PI briefing](PHASE_0_9_EXECUTIVE_SUMMARY.md) · [Audit](PHASE_0_9_AUDIT.md) · [Mathematics](PHASE_0_9_SPEC.md) · [Gates](PHASE_0_9_GATES.md) · [Freeze](../experiments/phase09/PROTOCOL.md) · [Commands](../experiments/phase09/README.md) · [Raw results](../results/phase-0.9) · [Human review](PHASE_0_9_HUMAN.md)

## A–D. Reconstruction boundary and evidence

Started at 1c8b41f2e2a3c26d6d8ad532a7575d16e7ba5b56. [Full commit and tree ledger](../evidence/phase09/checkpoints.tsv). References in neurogenesis and neurogenesis_ne unchanged. Goldstein's cardiac reconstruction remains unsuccessful on its frozen joint target. No myocardial parameter entered the new model. The 0.5B-1 branch was read separately. It and the starting branch reuse discovery numbers NG-014 to NG-016 with different meanings. Reconcile by branch and commit before any integration. Preserve both sets of records.

The new [central implementation](../neurogenesis_ca/central.py) has 12 states including extracellular dopamine. [Coupling](../neurogenesis_ca/coupled.py) adds ten, with the shared extracellular DA coordinate counted once. Best's intracellular flux function supplies the DA chemistry. Only the selected gross fluxes enter the new balance. Linear precursor and DBH limits, a single shared vesicular loading ceiling in N, delayed release control and a phenomenological activation state are explicit choices. No fitted phosphosite or reserve-pool mechanism. The extracellular loss functions lump multiple processes. Model geometry uses a common tissue amount basis, distinct host volumes and a lumen reporting transform. Carrier occupancy is shared by construction. Read the [complete derivatives and regional algebra](PHASE_0_9_SPEC.md) with the [87 parameter rows](../evidence/phase09/parameters.tsv), [source locators](../evidence/phase09/sources.tsv), [regional inputs](../evidence/phase09/regions.json) and [regional limitations](../evidence/phase09/regional_provenance.tsv).

Functional partitioning is heavily constrained by design. Mouse frontal and caudate uptake at one DA concentration set the relative scale. An assumed split, mouse striatal clearance slope and rat cortical Michaelis proxies supply the remaining normalization. The two proxies are from different assays and even disagree in affinity order with cloned transporter data. Volume fractions for the terminals are unknown. The 90-fold NE contrast concerns M1 and striatum, with uncertain transfer to PFC. This configuration deliberately exposes cross-study incompatibility. No species has all these measurements in a matched preparation. The striatal share implies little direct NET-mediated DA uptake and conflicts with a literal interpretation of the published NET deletion effect.

## E. External challenges

The [nine targets](../evidence/phase09/targets.tsv) and joint criteria were committed at 7e7916b541958536e5942a1cf79a3181b4d836e6 before running the [benchmark](../results/phase-0.9/benchmark/observations.json). No fitting. Literature directions were known and some informed structure. These tests compare mechanisms across preparations with different observables. Neither an inhibitor ratio of one nor an enzyme multiplier maps to an administered dose.

| Test | Simulated divided by control unless stated | Frozen result |
|---|---|---|
| B1 NET competition | PFC DA 1.665, NE 1.836, striatal DA 1.001. PFC responses smaller than the reported roughly threefold | Met direction |
| B2 DAT competition | Striatal DA 1.936 | Met direction |
| B3 DBH inhibition | PFC DA 1.030, below 1.05 and far below the reported change | Failed |
| B4 α2 gain and removal | Initial NE release 0.814 and 1.082, considerably weaker than slice overflow effects | Met direction |
| B5 D2 removal | Initial DA release 1.013, acute model versus genetic perturbation | Failed |
| B6 L-DOPA input | Striatal DA 1.006, very small positive change | Met direction |
| B7 NE-only drive | PFC DA 1.036, NE 3.717. At recovery NE 0.938. Caudate DA 1.000, NE 3.768 | Failed |
| B8 WT and DAT heterozygote proxy | WT 0.108 nM versus 6.95 ±0.51 nM, ratio 1.746 versus 1.755, evoked 0.989 versus roughly 0.5 | Failed |
| B9 increasing drive | NE 3.717 and 5.849 versus 1.49 and 1.66. Frequency mapping assumed | Met ordering only |

The [failure diagnostics](../results/phase-0.9/diagnose.log) confirm that increased vesicular DA partly offsets the DBH rate cut. Co-release starts too small to reproduce the observed DA rise. Weak D2 inhibition follows from the low resting concentration. At the striatal DA target, predicted clearance is 62 times baseline supply at fixed NE. This is a mismatch in source/clearance scale. The data do not uniquely assign it to a rate or volume. The striking agreement of the heterozygote ratio would conceal both failures if reported alone.

A [post hoc comparison](../evidence/phase09/posthoc_rest.tsv) with conscious rat mPFC zero-net-flux microdialysis ([Pan & Lai](https://doi.org/10.1002/syn.890210112)) also misses in absolute terms. Simulated DA 0.331 and NE 0.412 nM are 14% and 26% of the respective 2.38 and 1.59 nM means. At those concentrations and unchanged release, clearance/supply is 6.84 and 3.63. Neither recalibration nor a new test threshold was applied. No matched independent vesicular content, turnover or calibrated repeated-release recordings were scored. Q9 and Q16 constrain mechanisms or identify future comparisons only.

Sensor exclusion matters. [López et al.](https://doi.org/10.1038/s41593-026-02379-w) found strong striatal NE sensor transients despite sparse NE innervation. A fluorescence observation model would need two ligand affinities, concentration-dependent occupancy, response kinetics, expression and region-specific interference controls. Uncalibrated fluorescence, pooled catechol voltammetry and slow dialysate means are incompatible with identifying individual gross release pulses.

## F. Identifiability

[Local elasticities](../results/phase-0.9/analysis/sensitivity.json) from 38 perturbations span two independent directions for extracellular rest, four including both stores and ten including dynamic summaries out of 19 tested inputs. The smallest of ten returned singular values was 0.141 versus a maximum of 3.295. At least nine local input directions remain unobserved even before adding omitted mechanisms. DBH competence factors have an exact product ambiguity. The linear AADC pool can also change its concentration while passing identical steady flux. Without a matched observation model, error law or fitted objective there is no justified likelihood profile.

Using 48 paired design draws per region, the PFC 5th–95th percentiles were 0.115–0.934 nM DA and 0.127–1.411 nM NE. The striatal DA range was 0.031–0.382 nM. PFC late D release ranged from 0.88 to 4.99 µmol/L tissue/h. Its strongest marginal rank association was D volume (0.865). Late NE correlated with N volume (0.669), VMAT capacity (0.565) and leak (−0.367). Small samples and correlations among inputs can distort rankings. These are design envelopes, never confidence or population intervals. Measure terminal abundance, effective volumes and functional uptake before trying to identify synthesis defects.

## G. Prospective results

Primary PFC except H10. A ratio of one denotes the matched control. Late release averages gross output during 600–900 s, DA terminal only for D. [PFC scores](../results/phase-0.9/scores/pfc.json) · [secondary striatum](../results/phase-0.9/scores/striatum.json). “Unsupported” refers to a specified contrast and threshold, without rejecting broader biological possibilities.

| Local ID | Evidence against the frozen criterion | Decision |
|---|---|---|
| H1 | Activity gain off, identical resting extracellular levels. Late D 0.846 and N 1.001, less than 20% change | Unsupported |
| H2 | DBH at 10%, basal DA 1.039 and NE 0.977. Opposite signs, neither reaches 10% | Unsupported |
| H3 | TH and VMAT at 85%, combined late D 0.943, N 0.865. Excess deficits −0.13 and −0.01 percentage points | Unsupported |
| H4 | Co-release removal nearly erases DA shift, but intact +3.9% misses 10% | Unsupported |
| H5 | Half NET, sampled DA peak 1.539 with D parameters fixed | Met |
| H6 | Half shared TH, late D 0.715 versus N 0.990 | Met |
| H7 | Tenfold receptor lags, coordination change −0.029 log units versus 0.2 required | Unsupported |
| H8 | Matched turnover pair within 2.42×10⁻¹³, late D 1.002 | Unsupported |
| H9 | DA restoration with DAT ×1.577, NE 0.972, short of a 20% residual | Unsupported |
| H10 | Half NET peak ratio 1.539 versus 1.001 in striatum | Met |
| H11 | Half DAT and D firing coefficient ×0.9295 restore both levels, late D 0.919 | Unsupported |
| H12 | Half DAT late D 0.892 coupled versus 0.595 uncoupled | Met |

The secondary striatal H8 and H11 contrasts passed at 1.114 and 0.565. H11 used a release coefficient of 0.4984 and first response 0.5045. The manipulation directly suppresses onset. H11 cannot establish selective waning. The two controls did not recover both stores to within 5% by 1,800 s after stimulation. Longer recovery remains censored. [Single and combination records](../results/phase-0.9/atlas) include 136 arms and twelve extra schedule traces. An acute DA-terminal deficit and an equilibrated lesion are different interventions. Neither represents a developmental history.

## H. Attribution and previous results

![Late release and source partition](../results/phase-0.9/contrasts.png)

**NET capture versus recycling.** During the PFC drive, cumulative D release, DAT return and NET DA capture were 1.193, 0.189 and 1.006 µmol/L tissue. With both cross routes disabled they were 1.520, 1.205 and zero. These are gross fluxes, so individual molecules can be counted repeatedly. Late D was already 1.842 with coupling versus 5.530 without. Half DAT lowered them to 1.644 and 3.289 respectively. The smaller fractional effect reflects the already low DAT contribution. Removing co-release alone gave 0.899, preventing NET DA uptake gave 0.595, and directing captured DA straight to disposal gave 0.901. H12 primarily depends on clearance allocation. The corresponding striatal ratios 0.888 and 0.890 scarcely differ. The result does not show protection by NE.

**A source ambiguity.** During PFC stimulation, N-terminal AADC contributed 0.0388 µmol/L tissue compared with 1.006 captured via NET. DBH converted 0.723 and NE release totaled 3.096, drawing on stores and recycling. Under shared TH reduction the AADC input fell to 0.0218 and NET DA uptake to 0.719. Late NE reached 99.0% of control, yet fell to 77.0% if incoming DA went straight to disposal. The paired D result in that alternative was 70.6%, so H6 loses its ten-point separation. An alternative saturating DBH law multiplied linear flux by 0.8/(0.4+V) with V in host-equivalent µM, changing the NE ratio to 1.065. This sign is structure-dependent.

For the [post hoc fate continuum](../experiments/phase09/fate.py), fraction f reaches the mixing pool, the remainder goes to product. At rest label only D-terminal AADC synthesis and assume perfect mixing and no isotope effect. With d,n the respective AADC inputs, u DAT return, v=f times NET DA uptake, r D release and c co-release, the labeled fractions obey (d+u)D*=d+uE*, (n+v)N*=vE*, (r+c)E*=rD*+cN*. At steady state the label fraction in NE equals N* because formation has a single source. The fully mixed PFC assumption implies **86% of NE from D-origin synthesis**. This very high dependency is a warning about the provisional construction. At f=0.05 the fraction is 23% and half-TH late NE 0.837. At f=0 the labeled fraction is zero and the release ratio is 0.770. No tracer data established any of these fractions.

**Robustness.** In the first twelve paired stress draws, effects in the baseline direction met H5, H6 and H12 magnitudes in 11, 11 and 10 cases. One H6 contrast reversed. A 5 ms post hoc grid over the first 3 s gave peaks at 0.945 and 1.30 s in PFC, ratio 1.577, and 0.30 s in striatum, ratio 1.001. The frozen sample grid underestimated peaks. Setting cortical DAT share to 0.45 and striatal share to 0.76 yielded 1.375 and 1.269, dropping the regional gap below H10. Half NET raised PFC resting NE but reduced striatal NE to 0.784. Diverting captured DA to breakdown changed the latter to 1.097 and equalizing N volume to 1.115. Treat the reversal as assumption-sensitive. [All ablations](../results/phase-0.9/attribute.log) and [fate sweep](../results/phase-0.9/fate.log).

**Earlier hypotheses.** The equilibrated half-TH onset penalty persists (D onset 0.702 PFC, 0.892 striatum), whereas an acute cut keeps onset intact. A 30% DAT capacity reduction leaves D onset at 0.977 and 0.994 and late D at 0.934 and 0.943. That is modest additional loss. Half D-only TH plus half DAT leaves PFC late D at 0.635, versus 0.484 with routes disabled. These are different schedules from Phase 0.5B-1. They neither reproduce the tenfold matched pair nor disprove it. The 0.2 turnover effect is region-dependent here. No test of the exact pulse-904 crossing was attempted. The Phase 0.6 facilitation limitation remains. The 0.7 tonic/evoked conflict survives. Disabling the D2 term lowers equilibrated PFC D onset to 0.301 because the Best synthesis multiplier exceeds unity at low DA and the intervention removes that enhancement. This is a structural confound in interpreting an antagonist. None of these results changes an earlier frozen verdict. DDRI remains unvalidated.

### Independent falsifiers, in priority order

1. Obtain paired cortical measurements that separate dopamine captured by NET from dopamine converted to **releasable** NE. Use a source-specific tracer with verified source selectivity and chemical separation of label in DA, NE and metabolites. Estimate background, isotope dilution, uptake, vesicular enrichment and exocytotic contribution. Extracellular tracer alone cannot identify D-terminal origin. If substantial uptake occurs without label in released NE at adequate detection sensitivity, reject the fully mixed route. Freeze an observation model before using independent animals to test reduced synthesis.
2. Measure tonic and evoked gross output, recovery, DAT and NET substrate curves, extracellular volume and terminal counts in matched PFC and dorsal striatum. Quantify both transporters independently while varying the competing substrate. If matched-uptake models still cannot recover rest and evoked release together, test separate tonic and evoked stores against held-out time courses.
3. Cross measured DAT and NET perturbations with unchanged stimulus and quantify newly synthesized versus recycled transmitter. If DAT-dependent release loss stays invariant despite a verified shift in DA capture, reject the proposed H12 explanation for that preparation. Analyze preparations within animals and reserve entire animals for replication. No clinical translation.

[Human data and candidate upstream processes](PHASE_0_9_HUMAN.md) are a separate line of evidence. Entries NG-033 through NG-035 are computational only.

## I. Independent numerical checks and limitations

The numerical suite checks equilibrium residual <10⁻⁸ per hour, boundary signs, limiting behavior, reference trajectories, pterin conservation, inhibitor competition, tolerances, step caps and repeatability. LSODA and tight Radau agree within the specified numerical tolerances. Independent reconstruction from raw integrals across 148 atlas and schedule traces gives worst separate host or extracellular error 4.15×10⁻¹⁴ µmol/L tissue. Eight arms per region agree with Radau for late outputs and sampled DA peaks. Both solvers share the flux implementation. This is numerical cross-checking by the same research process, without independent external review.

[Baseline](../results/phase-0.9/baseline.log) 407/407 and [expanded suite](../results/phase-0.9/full_suite.log) 419/419 passed locally. [Clean replay](../results/phase-0.9/replay.log) at ceae55195ef176a083f15b514232813e18c6fcb3 reproduced 127/127 numerical JSON and NPZ files byte for byte. The earlier GitHub shallow checkout failed an existing history check, recorded in the gate log. [Integrity manifest](../manifests/phase09-sha256.txt). Files and commands are linked above. External scientific review and owner approval remain outstanding.
