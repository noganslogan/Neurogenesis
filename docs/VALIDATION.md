# Independent validation preparation

## Dataset registry

| Study | Preparation and method | Outputs and access | Role and limitations |
|---|---|---|---|
| West et al. (2024) | Female and male C57BL/6J mice, 8–10 weeks, and Sprague–Dawley rats, 350–400 g. Rostral and caudal coronal striatal slices. Five subregions including dlCPu, vmCPu and three NAc subdivisions. Carbon-fiber FSCV, single pulses. | Baseline evoked peak in µM, fitted uptake capacity in nM/s, and peak by stimulus level. Dryad and Zenodo open data. Mouse version 1 workbook downloaded and checked. | Independent of 2009 calibration. Mouse dlCPu is the primary exploratory kinetic comparison. Rat workbook is a candidate for cross-species transfer, with fresh validation definitions required. Slices share animals. This deposit's mouse workbook supplies summary endpoints and no calibrated time series. |
| Salinas et al. (2023) | Mouse dorsolateral/dorsal striatum, slice FSCV and simultaneous dLight, plus in vivo fiber photometry under other protocols. | Calibrated FSCV peaks in µM, dLight as ΔF/F or normalized signal, duration and timing summaries. Paper and source-data workbook advertised. Raw data are available on request. The source workbook retrieval returned a server error in this session. | Independent candidate for time course and observation-model comparisons using control/saline records and identified stimulation. dLight fluorescence requires a separate sensor mapping. DAT inhibitor comparisons involve both biology and measurement method. |
| Chen & Rice (2001) | Acute male Hartley guinea pig striatal and substantia nigra slices, carbon-fiber fast-scan voltammetry after a single 1 ms electrical pulse. | Time of peak and half-decay from stimulus onset (ms), normalized exemplar curves and published SEMs in Figure 3. Open full text, underlying individual traces were not retrieved. | Striatal observations are a potential external timing benchmark, with species and ex vivo limitations. Somatodendritic SNc geometry and release differ from the terminal model. Prefer raw striatal voltage/calibration and exact protocol mapping before full dynamic scoring. |

[West article](https://doi.org/10.1111/ejn.16495) · [Dryad data](https://doi.org/10.5061/dryad.sf7m0cgcn) · [Zenodo mirror](https://zenodo.org/records/10630239) · [Salinas article and data statement](https://doi.org/10.1038/s41467-023-41581-3) · [Chen and Rice article](https://doi.org/10.1523/JNEUROSCI.21-19-07841.2001)

Jones (1998), Sotnikova (2005), Salahpour (2008) and Justice (1988) contributed to model construction, interpretation or comparisons. Use them only for reproduction and source discrepancy work. Yao and Kim (2025) is a later mathematical implementation and a source of reconstruction inputs.

## Executed West comparison

Compare the WT reference's frozen DAT capacity, 8000 µM/h ÷ 3600 = 2.222222 µM/s, to the source's fitted DAT capacity after converting nM/s to µM/s. Each workbook baseline placement is repeated across the stimulation-response rows. The reader verifies repeated baseline pairs agree, retains one per animal × slice × sex × subregion, treats nonnumeric or nonpositive Vmax as missing, and averages available slices within each animal and subregion. Compare sex-stratified animal means to the same fixed reference. All five regions are summarized. The primary readout is dlCPu, chosen for its dorsal striatal terminal context. This is a retrospective pilot and can be rerun without tuning either model capacity or a measurement scale.

Source methods specify a 4 ms, approximately 696.1 µA electrical pulse for baseline stimulation, with Km fixed to 160 nM in Demon. The term baseline in the workbook means a stable **evoked** measurement, not ambient dopamine. The mirrored v1 README and workbook label stimulation in mA, whereas final paper Methods and Table 1 use command voltage and measured µA and provide a different interstimulus description. This comparison does not use the intensity column to infer fire. Perfect capacity agreement would leave terminal geometry, release and sensor kinetics untested.

- Female dlCPu, n = 6, median 3.5616 µM/s and MAE 1.3604 µM/s.
- Male dlCPu, n = 6, median 2.1779 µM/s and MAE 0.4776 µM/s.
- No animals or groups were used to refine the reference.

![Frozen model capacity and independent mouse uptake estimates](../results/phase-0.1/validation/west2024_uptake.png)

Workbook source is Zenodo mirror version 1, file Mouse_Data.xlsx. The archive reports MD5 13ed7b31da872a32a799f677ccff4cfd. The downloaded copy has SHA-256 738bd335fbb03e03ad33d753d4560353e23ec38bfdd6ae00439bb783127a6580. [Executable comparison](../neurogenesis/validation.py) · [Workbook](../evidence/validation/West2024-Mouse_Data.xlsx) · [Per-animal results](../results/phase-0.1/validation/animal_predictions.csv)
