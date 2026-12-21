# Zenodo evidence and limits

Both Zenodo API calls and the related Dryad download returned HTTP 403 on retry. This is a failure to retrieve these files from this network. The metadata describe open data. See [the request log](deposit_attempts.csv) and [the hashes](fingerprints.json).

Run from the repository root with Python 3.12, the project dependencies and openpyxl 3.1.5.

```bash
python experiments/phase010/sources/zen/west.py
python experiments/phase010/sources/zen/acquire.py
```

The first command is offline. The second downloads missing metadata, article XML and the two reviewed figures to a local raw cache, verifies hashes or key metadata and regenerates the article tables. Append `--deposits` to retry original file retrieval separately. New files stay in the cache for review. HTTP failures are retained in deposit_attempts.csv. Neither script updates the archived spreadsheet or reference outputs.

## 10630239 · striatal DA

[West, Kuiper, Jones, DiMarco and Dawes](https://doi.org/10.5061/dryad.sf7m0cgcn) deposited these data under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). OpenAIRE links the exact Zenodo OAI identifier to that DOI, and DataCite identifies [Kuiper et al. 2024](https://doi.org/10.1111/ejn.16495) as the paper. The project's archived v1 Mouse_Data.xlsx matches the checksums in docs/VALIDATION.md. The current Dryad metadata report version 5. Equivalence across versions was not tested. The rat workbook was unavailable. The [PMC manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC11632670/) states text mining and fair use terms. No manuscript or image is distributed with these extractions.

Methods describe acute coronal slices, carbon-fiber fast-scan cyclic voltammetry and electrode calibration by background-current regression trained on more than 75 electrodes calibrated against 1 µM DA. Baseline denotes stable **evoked** DA under 4 ms, 696.1 µA pulses every five minutes. The intensity column in v1 says mA and differs from the final paper's nomenclature. We exclude intensity as a drive calibration. The analysis software fits Vmax with DAT Km fixed at 160 nM. Neither a raw clearance time series nor the tonic extracellular pool is identified by these fields.

The 3,600 rows collapse into 240 animal × slice × sex × region placements. Each has 15 identical baseline pairs. We excluded 35 paired NA values and averaged the 205 usable pairs within each animal and subregion before comparing sexes. All 60 animal-level Vmax summaries matched the previous Phase 0.1 analysis to within 10⁻¹² µM/s. These data have already been used. The comparison is descriptive.

| Mouse dlCPu, six animals each | Median peak, µM | Median Vmax, µM/s | Model / median Vmax | Median Vmax / 0.160 µM, s⁻¹ |
|---|---:|---:|---:|---:|
| Female | 1.659 | 3.562 | 0.898 | 22.26 |
| Male | 1.649 | 2.178 | 1.469 | 13.61 |

CA-R0 expresses DAT capacity per tissue volume per hour. Dividing by ECS fraction and 3,600 gives **3.20 µM/s** in the generic striatal model. Its Km is 0.200 µM, giving 16 s⁻¹. The kinetic scale is plausible for these dorsal slices. This cannot identify the cause of the low tonic striatal prediction. Sex, subregion, assay, assumed affinity and model geometry limit transfer. A tissue-wide or cortical correction factor would be unsupported. See [all animal means](west_animals.csv) and [all comparisons](west_summary.csv).

[Table 6](kuiper_table6.csv) reproduces printed release/uptake ratios and SEMs, with seconds inferred dimensionally. These are neither animal-level reanalyses nor measured recovery times. [Figure readings](kuiper_figures.csv) retain manual bar heights and pixel anchors for Figures 1–2a,b, with origin at the top left and linear interpolation on the y axis. A one-pixel shift corresponds to 0.014 µM and 0.027 µM/s for mouse peaks and Vmax, respectively, and 0.007 µM and 0.014 µM/s in rats. Bar-edge uncertainty can exceed one pixel. Slice weighting and final paper values need not reproduce the equal-animal v1 summaries. Figures are descriptive only.

## 20255735 · regional labeling and optical specificity

The [DataCite version](https://doi.org/10.5281/zenodo.20255735) points to the concept DOI [10.5281/zenodo.20255734](https://doi.org/10.5281/zenodo.20255734) cited by [López et al. 2026](https://doi.org/10.1038/s41593-026-02379-w). Both are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Six numerical summaries](lopez_summary.csv) are adapted from the published text and figure references. They do not establish independent inspection of the Zenodo spreadsheet.

Binarized confocal image stacks in Figure 1c,d yielded approximately 90 times as many NET-positive pixels in M1 as in dorsal striatum and approximately 500 times as many DA axon marker pixels in dorsal striatum as in M1. The 40 slices in each region came from eight mice. Pixel ratios do not identify axon counts, cytosolic volume fractions or carrier capacities. The original model already used the M1 contrast as a proxy in Q5. M1 differs from mPFC.

In acute slices, 20 stimuli at 20 Hz increased M1 GRABNE peak roughly fivefold versus a single stimulus. Disrupting DA release reduced striatal nLightG responses around 90%. LC lesion impaired M1 GRABDA by roughly 70% and mPFC GRABNE by about 50%. These controls support mixed-ligand observation models. Signal loss cannot identify a molar concentration, an exclusive transmitter source, or a DA-to-NE conversion fraction.
