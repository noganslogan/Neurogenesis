# Human atlases as anatomical context

Neither atlas entered an ensemble, established terminal abundance or supplied a quantitative test of CA-R0. The imaging atlas compares separate cohorts. The gene atlas samples different people postmortem. Human cortical parcels cannot be directly matched to rat medial PFC or mouse striatum.

## Reproduction

Run from this directory with Python 3.12, NumPy and curl. A full retrieval reads about 1.7 GB. Temporary files are processed one archive at a time.

```sh
python atlas.py --fetch
python summarize.py
```

For offline verification with the original compact cache in `raw/`, omit `--fetch`. Alternatively use `--mirror /path/to/files` for a local directory of full originals named in [sources.csv](sources.csv). SHA-256 checks precede parsing and also protect derived subsets. On changes, review the new data version before updating hashes. [run.log](run.log) records the cached verification and aggregation.

## Human neocortical receptor maps

[Hansen et al. 2022, Nature Neuroscience](https://doi.org/10.1038/s41593-022-01186-3), Table 1, references 58–68 and [Supplementary Table 3](https://github.com/netneurolab/hansen_receptors/blob/f8b41da92a733f99368c1f39d4959731aa1316c1/manuscript/Table_S3.xlsx) establish tracer, estimators and contributing studies. We checked the scale100 matrix at that commit, five contributing maps, the study manuscript, supplement, assembly code and rights. Original scans and fits were unavailable in these files. [Derived cortical summaries](hansen_summary.csv) report file-scale values across 100 Schaefer parcels. Scalar normalization of the underlying maps beyond the published estimator is unverified. Do not compare their absolute sizes across tracers.

| Map | Acquisition and studies | Median across parcels | Range |
|---|---|---:|---:|
| D1 | [11C]SCH23390 PET, BPnd, cerebellar reference, 13 controls, Kaller et al. (2017), Eur J Nucl Med Mol Imaging 44, 1025–1032 | 13.764 | 7.105 to 20.358 |
| D2 | [11C]FLB457 PET, cerebellar BPnd, 37 and 55 controls, Smith and Sandiego cohorts (PMIDs 29090626, 25564239, 31269510, 25651194, 28944773) | −0.316 | −1.652 to 3.571 |
| DAT | [123I]FP-CIT **SPECT**, occipital SUVR, 174 controls, PPMI and Dukart et al. (2018), Sci Rep 8, 4074 | 27.035 | 21.312 to 36.330 |
| NET | [11C]MRB PET, occipital BPnd, 77 controls, Ding et al. (2010), Synapse 64, 30–38 and PMIDs 24121204, 31636373, 29590401 | 0.0182 | −0.144 to 0.182 |

D2 combines separate within-map population z scores weighted 37/92 and 55/92. The four reconstructed columns agree with zero-based columns 8, 9, 10 and 16 of the finite 100 × 19 matrix. D2 has 61 negative standardized estimates. NET has 32 negative entries before any added standardization. Tracer binding and reference-region estimates depend on processing, nonspecific binding and available sites. They cannot determine DA or NE levels, DAT share, carrier turnover, or receptor feedback gains. The defensible use is spatial context for future human imaging comparisons with explicit observation models.

The [repository](https://github.com/netneurolab/hansen_receptors) specifies [CC BY-NC-SA 4.0](HANSEN_LICENSE.md). The parcel summaries transform those maps and retain these terms. Upstream scan restrictions remain separate.

## Allen Human Brain Atlas

Allen Institute for Brain Science (2013 normalized release), [Allen Human Brain Atlas](https://human.brain-map.org/), [download page](https://human.brain-map.org/static/download). See Hawrylycz et al. [2012 atlas paper](https://doi.org/10.1038/nature11405) and [2015 six-brain analysis](https://doi.org/10.1038/nn.4171). The 2012 paper alone does not describe the later full six-brain release. The [Microarray Survey, October 2013 v7](https://community.brain-map.org/uploads/short-url/mpmbDOwBph4LT4usJeGuh6bFqZV.pdf) and [Microarray Data Normalization, March 2013 v1](https://community.brain-map.org/uploads/short-url/hXUNwk2TjBfdK47fLmlOYcihKgl.pdf) document the custom Agilent microarrays and cross-brain normalization.

The six normalized archives comprise [3,702 tissue samples](allen_inventory.csv). We selected 438 by exact anatomical acronym. Areas include superior and middle frontal gyrus banks, head, body and tail of caudate, putamen, nucleus accumbens, substantia nigra pars compacta, ventral tegmental area and locus ceruleus. Hemispheres are pooled within donor when available. We retained all 73 probes for TH, DBH, SLC6A2, SLC6A3, SLC18A2, MAOA, MAOB and COMT using the downloaded annotation. The archive Readme defines the binary PACall detection flag using both two-sided P < 0.01 and a background test exceeding 2.6 background standard deviations. [Probe-level summaries](allen_by_probe.csv) preserve medians on the distributed log2 scale and counts with flags. [Regional summaries](allen_region_probe.csv) take the unweighted median of donor medians separately for each probe, once with all samples and once with detected samples only. Empty fields mean no detected signal. These descriptive summaries do not count repeated samples as independent subjects.

* In locus ceruleus, two SLC6A2 probes passed in all 13 samples from four donors, with separate donor-median signals of 13.747 and 8.116.
* In putamen, three SLC6A3 probes passed in 0/62 samples, while probe 1051520 passed in 60/62. In substantia nigra pars compacta all six passed in 28/28 samples.

Probe dependence, local cell composition and somatic transcription versus projecting axons limit interpretation. The maps can guide which regions to assay for transcript presence. They supply no binding-site density, conversion fraction, vesicle content, transporter rate or extracellular concentration. Derived summaries remain subject to the [Allen Institute Terms of Use](https://alleninstitute.org/legal/terms-of-use) and [Citation Policy](https://alleninstitute.org/legal/citation-policy) for research and noncommercial use.
