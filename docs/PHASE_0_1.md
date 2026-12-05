# Phase 0.1 scientific verification report

The nine-state reference implementation, 39 parameter and input records, original evidence tables and historical numerical outputs remain in the tagged Phase 0 snapshot. Phase 0.1 independently reran the Python reproduction and the archived SBML audit, exercised the 12 original tests and added four tests for the new experiments. GitHub Actions run 47533281488 successfully executed the expanded suite. [Baseline tag](https://github.com/noganslogan/Neurogenesis/releases/tag/phase-0-reference) · [CI run](https://github.com/noganslogan/Neurogenesis/actions/runs/47533281488) · [Actual logs](../results/phase-0.1/verification/)

## Reproduction results

All seven Figure 1 concentrations still round to their printed values. The WT TH-block half-time is 159.565 min versus 160 min and the WT tenfold bolus half-excess clearance time is 0.067045 s versus 0.067 s. KO TH block gives 36.95 min and KO bolus clearance 6.097 s. These are reproduction targets. Figure 4's forcing magnitude is unknown. The two prior illustrative scenarios produce RMSE 16.034 µM (90/h) and 0.155 µM (900/h) against the digitized **model** curve. The closer trace leaves the original input unknown. [Fresh rerun and metrics](../results/phase-0.1/reproduction/)

### Figure 7B and 7C

The Best et al. caption specifies 300 ms at 900/h for B and 90/h for C, using the printed DAT capacity multipliers at fixed Km = 0.2 µM. Initial conditions here are the genotype-specific equilibria. The 150 ms scenario changes only the duration. Heights below are absolute simulated EDA peaks in µM. Raster readings use the archived model curves and retain height resolution in the CSV. [Original Figure 7 and Methods](../evidence/Best2009.pdf) · [Fresh peaks and traces](../results/phase-0.1/discrepancy/)

| Panel | Genotype | Digitized | 300 ms | 150 ms | 150 ms error |
|---|---|---:|---:|---:|---:|
| B | TG | 3.153 | 6.149 | 3.200 | +1.5% |
| B | WT | 2.736 | 5.178 | 2.690 | −1.7% |
| B | HET | 2.139 | 3.935 | 2.039 | −4.7% |
| B | KO | 0.500 | 0.839 | 0.445 | −11.1% |
| C | TG | 0.1205 | 0.2863 | 0.1963 | +62.9% |
| C | WT | 0.1385 | 0.3051 | 0.1926 | +39.0% |
| C | HET | 0.1508 | 0.3001 | 0.1733 | +14.9% |
| C | KO | 0.0475 | 0.1110 | 0.0699 | +46.9% |

The 300 ms B WT peak is 89.2% high. The tight Radau/BDF peak difference in the frozen solver audit is 3.78 × 10⁻⁸ µM. In C the digitized order among intact DAT genotypes is HET > WT > TG. The 300 ms implementation gives WT > HET > TG, and 150 ms gives TG > WT > HET. Subtracting each model's own EDA baseline leaves the intact-case discrepancy, although it materially affects the KO C comparison because KO starts at 0.0279 µM. The peak duration and baseline convention jointly affect amplitude. The primary recordings in A cannot establish the model drive coefficient or its effective duration. Panel A combines Jones et al. 1998 and a rescaled Salahpour et al. 2008 DAT-tg trace. Salahpour Fig. 4B reports single-pulse slice FSCV sampled every 16 ms. A physical stimulus pulse, an FSCV sampling interval, and a rectangular increase in the model's release coefficient represent different quantities. [Jones et al.](https://doi.org/10.1073/pnas.95.7.4029) · [Salahpour et al.](https://doi.org/10.1073/pnas.0707646105)

**Axis diagnostic.** The archived KO subplots give onset-to-apex intervals of about 3.9–4.1 labeled units and half-excess decay intervals of about 59.7–61.3 units. The corresponding simulated decay intervals are 6.07–6.09 s. The apparent approximately tenfold horizontal mismatch is consistent with a plot-scale or label discrepancy. It does not establish a conversion for every panel or explain the ordinate discrepancy. The rise estimate uses only seven or eight raster columns. No source code or author-confirmed 150 ms duration was recovered. Preserve 300 ms as the caption reconstruction and retain 150 ms as an exploratory scenario. [Time-probe code](../tools/fig7_time_probe.py) · [Raster coordinates and ratios](../results/phase-0.1/discrepancy/fig7_ko_time_probe.csv)

### DAT knockout equilibrium

The model WT EDA is 0.002024 µM and the case with DAT capacity set to zero equilibrates at 0.027894 µM, a 13.7837-fold ratio. This is 37.8% above the approximate tenfold model statement in Best Results C. The paper separately reports about fivefold in DAT-null mice, citing in vivo striatal extracellular measurements from the source studies. A lifelong knockout involves adaptations beyond setting one rate parameter to zero. HET gives 1.456-fold versus the paper's approximate 1.5-fold model result.

At KO equilibrium, release is 11.4339 µM/h, with 11.1576 µM/h removal and 0.2764 µM/h extracellular catabolism. The tenfold target anchored to this WT baseline is 0.020237 µM, where the existing KO sinks total only about 8.30 µM/h. The KO vesicular store itself matches the paper's 11.4 µM at published precision. Immediately after deleting DAT from WT equilibrium, extracellular EDA increases at 80.14 µM/h due to the lost reuptake. The comparison exposes a flux-balance mismatch and separates the initial response from the new equilibrium. No removal rate was selected to make the ratio ten. [Balance table](../results/phase-0.1/discrepancy/genotype_balance.csv) · [Best et al.](https://doi.org/10.1186/1742-4682-6-21) · [Jones et al.](https://doi.org/10.1073/pnas.95.7.4029)

### Archived SBML and cofactors

BioModels MODEL1502230000 revision 2 has an archived SBML Level 2 export whose VMAT expression is the product of two saturations. The XML calls Two_substrates with arguments VmaxVMAT, cda, vda, KmVMAT and koutVMAT. Written with the Python variable names it is **mat_v × cda/(mat_k + cda) × vda/(koutVMAT + vda)**. The printed Python reference instead evaluates **mat_v × cda/(mat_k + cda) − leak × vda**. In the deposit, koutVMAT is used as a concentration in the denominator. In the publication, leak has units h⁻¹. At the matched reference-state numbers, the two results are **2221.915 vs 80.966 native rate numbers**. At twice that state the deposit stays positive (3624.938) while the printed net transport changes sign (−1956.939). A conversion factor cannot reconcile the functional forms. TH, DRR, AADC, DAT and extracellular catabolism matched to rounding in the controlled expression probe with matched state and cofactor numbers. The native archive run uses its own initial values, including zero NADPH and NADP. L-DOPA starts at 0.36, a numerical value shared with the paper figure. The deposit declares µmol and mL, giving native µmol/mL = 1000 µM. It declares hours via 3600 seconds. The matching-number probe compares algebra on shared numbers and does not convert the deposit into a physiological unit standard. The Phase 0.1 libSBML audit reports 46 warnings and no errors in its diagnostic list. Both executions, the matched-number probe and consistency diagnostics are archived. [SBML](../evidence/MODEL1502230000_url.xml) · [CVODE audit](../results/phase-0.1/sbml/)

The 2009 article specifies the DRR reaction and affinity values, but original fixed NADPH and NADP concentrations remain unknown. The 2025 full-model restatement supplies 330 and 26 µM explicitly. The accompanying MATLAB repository at commit 2885611315350deec0484f2197adb47796f2aaa5 implements the later reduction and cannot identify the original Figure 7 protocol or cofactor inputs. Experimentally determined cofactor concentrations for the model compartment also remain unavailable. A pterin equilibrium and TH rate constrain the **net** DRR rate, not both chemostats: one equation contains the forward minus reverse terms. Archive zeros imply zero modeled DRR even if pterin substrate is present. For the reference, ±20% NADP in the historical numerical audit moves BH2 from about 37.16 to 44.36 µM while EDA varies by about 6.2 × 10⁻⁷ µM. [Yao and Kim §4.1](https://doi.org/10.1371/journal.pcbi.1013508) · [MATLAB archive](https://github.com/rubyshkim/YaoKim_DA/tree/2885611315350deec0484f2197adb47796f2aaa5) · [Cofactor probes](../results/numerics.csv)

### Compartment volume and observation scale

Best Methods explicitly equates vesicular and non-vesicular cytosolic volumes, although it mentions an approximate vesicular fraction of ¼–⅓ of the terminal without a usable reference. The local extracellular space is an effective well-mixed compartment. Its absolute volume and ratio to cytosol are unreported. The SBML assigns numerical size 1 to each compartment. Neither a native mL declaration nor a tissue extracellular volume fraction identifies the sensor's effective sampling volume for one terminal.

The volume analysis takes cytosol as the unit volume and uses donor-volume flux conventions: MAT loading and cytosolic loss use cytosol, leak and release use vesicles, and DAT, extracellular catabolism and removal use extracellular space. HVA uses the cytosolic reference normalization for the lumped pool. Each transfer is entered into the recipient rate as amount per hour divided by recipient volume. At equal ratios this reduces to the reference and the weighted amount balance passes an off-equilibrium test. Under this convention changing vesicular volume by 0.5× or 2× changes its modeled concentration from 80.97 µM to 161.93 µM or 40.48 µM, with the same WT vesicular amount, 96.83% intracellular store fraction and 5.178 µM peak. Changing extracellular volume by 0.5× or 2× yields WT B peaks of 7.936 and 3.445 µM, and changes the KO/WT basal EDA ratio from 13.78 to 18.50 or 9.96. These are volume-normalization sensitivity examples with a declared capacity basis. The effective extracellular ratio cannot be inferred from the closeness of one peak or fold change. [Scenario outputs](../results/phase-0.1/discrepancy/volume_scenarios.csv) · [Best Methods](../evidence/Best2009.pdf) · [Extracellular diffusion context](https://doi.org/10.1152/physrev.00027.2007)

## Sensitivity and uncertainty

Central log elasticities are computed for all 39 positive entries at steps 0.05 and 0.10 on a log scale. An elasticity of 1 means roughly 1% change in the outcome per 1% parameter change near baseline. The step-to-step maximum difference is 0.00247 across the outcomes. The 300 ms drive is absolute (900/h) so changing tonic fire changes the baseline, depletion history and tonic recovery. The recovery metric is the time for half the vesicular deficit to recover after one hour at 3× tonic fire. See [nominal outputs and design](../results/phase-0.1/sensitivity/).

| Output | Selected largest signed elasticities |
|---|---|
| Extracellular dopamine | MAT capacity +0.50, DAT capacity −0.50, feedback reference +0.49, DAT Km +0.49 |
| Cytosolic dopamine | MAT capacity −0.95, DAT capacity +0.94, DAT Km −0.93, tonic fire −0.92 |
| Vesicular dopamine | tonic fire −0.51, DAT capacity +0.50, MAT capacity +0.50, DAT Km −0.49 |
| Synthesis | feedback reference +0.91, MAT capacity −0.90, DAT capacity +0.89, DAT Km −0.88 |
| Reuptake | DAT capacity +0.51, DAT Km −0.50, MAT capacity +0.50 |
| Bolus half-excess clearance | DAT capacity −1.03, DAT Km +0.95 |
| WT stimulation peak excess | tonic fire −0.57, MAT capacity +0.55, feedback reference +0.54, vesicular leak −0.53 |
| Vesicular half-recovery | MAT capacity +1.91, leak −1.85, feedback reference −0.93, cytosolic loss −0.91 |

The combined design uses 96 fixed-seed Latin hypercube draws in a log box of ±0.10, and 12 mechanistically selected two-parameter interaction grids. The q05–q95 design percentiles are 0.05935–0.07589 s for clearance, 4.596–5.815 µM for peak excess and 0.402–0.748 h for vesicular half-recovery. These percentiles characterize the design, without inference to biological populations. The largest sampled mixed log derivative for synthesis is DAT capacity × DAT Km (−0.532), and for recovery it is MAT capacity × leak (−0.453). The selected pairs do not rule out larger interactions elsewhere.

The 8-by-39 matrix has at least 31 local null directions for these summary measurements. Singular values range from 4.879 to 0.000592 and are sensitive to metric selection and finite-difference error. The smallest mode should not be treated as evidence of practical identifiability. TH capacity and substrate gain occur as an exact product. Fixed NADPH and its DRR affinity occur through the same saturation ratio, as do NADP and its affinity. The feedback function constrains auto_weight divided by auto_ref raised to auto_power when the power is fixed. Near basal EDA ≪ DAT Km, capacity and Km enter uptake mainly as their ratio. HVA elimination is downstream of all eight selected metrics. Better experimental design requires distinct observables and perturbations that resolve these combinations.

Run endpoints from evidence separately. Royo et al. recombinant human TH Table I reports 46 ± 1 µM for tyrosine and 13 ± 2 µM for BH4. The latter conflicts with the model's 60 µM, so the assay span is an alternative scenario rather than a centered error bar. The wider DAT Km and blood tyrosine ranges are published, heterogeneous cross-preparation spans. No joint distributions, correlations or confidence bounds can be established for the 39 inputs. [Assay table](../evidence/assay_scenarios.tsv) · [Royo et al. Table I](https://doi.org/10.1002/prot.20293)

## Independent validation preparation

[Dataset inventory and validation protocol](VALIDATION.md) records the independent study designs, permissions and accessibility. In the West et al. mouse pilot, the unchanged model capacity is 2.222 µM/s versus animal-level median estimates of 3.562 (female) and 2.178 (male) in dlCPu, six animals per sex. Median observed-minus-reference errors are +1.339 and −0.044 µM/s and MAEs are 1.360 and 0.478 µM/s. The comparison uses deposited fitted uptake summaries, with Km fixed at 0.160 µM in the source study versus 0.2 µM in the reference model. It is an unfitted external check of scale and heterogeneity. An absolute terminal-to-electrode mapping, controlled release drive and calibrated raw trajectories are needed to score dynamic predictions. [West et al. paper](https://doi.org/10.1111/ejn.16495) · [Results and plot](../results/phase-0.1/validation/)

## Scientific limits to carry forward

- Original 2009 MATLAB, numerical traces, complete initial vector, cofactor concentrations and Figure 7 plotting convention remain unresolved.
- The parameter evidence spans species and preparations. Many capacities and removal rates have no empirical uncertainty bounds. Exact biological terminal volumes and spatial sampling remain unknown.
- The modeled DAT removal intervention and lifelong experimental knockout represent different states. Calibrated targets from Best's own source studies are excluded from independent validation.
- Figure readings are raster estimates. Separate the unresolved pulse timing, absolute/excess convention, and observation scale. Keep Figure 7C ordering and the native SBML structural discrepancy visible.
- The pilot is limited to an uptake summary using a different estimation model. No held-out full-transient or multi-observable biological validation has been established. Clinical applicability is outside scope.

## Execution notes

The first volume scenario run stopped at a residual of 1.32 × 10⁻⁸ µM/h after one 144-hour segment. The revised driver repeats the reference equilibration schedule up to five segments and retains the original 10⁻⁸ residual threshold. An initial optional SBML invocation could not resolve the installed Python shared library. The successful audit used the same package versions with the active interpreter's library directory on the dynamic loader path.
