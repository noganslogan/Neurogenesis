# Cortical fluorescence and LC activity

Use both studies as physiological context. No concentration, per-pulse release, carrier capacity, fractional drive or tracer fate can be estimated directly from these readouts. Neither dataset was used in model fitting or validation.

## Replay

From this directory, use Python with requests, h5py, NumPy, SciPy and pandas.

```sh
python acquire.py
python analyze.py
# Optional repeat of live anonymous access checks
python acquire.py --probe-dryad
```

The [manifest](manifest.csv) pins 127 inputs by URL and SHA256. Acquisition skips existing files and checks all hashes, including cached Dryad metadata. It refuses changed bytes. The Dryad dataset hash covers selected fields serialized by acquire.py to exclude changing statistics and contact details. Raw downloads are excluded from the distributed package. Analysis refreshes summary CSVs. The [acquisition log](acquisition.log) records verification of the downloaded cache and the [analysis log](analysis.log) records the actual calculations. The versioned archive listings and both article DOIs are checked during analysis.

## Wang and Ortega study

[Dryad v5](https://doi.org/10.5061/dryad.h44j0zpwk) contains 22,190,228,360 bytes across two imaging ZIPs, a photostimulation ZIP and a README, with [file digests](metadata/dryad_files.json) and [CC0 1.0 metadata](metadata/dryad.json). The [first landing page](first_access.log) showed a sign-in requirement. A [repeat probe](probe.log) returned HTTP 403 for all four anonymous file requests and the DOI landing page. No ZIP was acquired. [Wang, Ortega et al., Science Advances 2025](https://doi.org/10.1126/sciadv.adr9916) link both Dryad and [the laboratory repository](https://github.com/Kwan-Lab/wangortega2025/tree/fb32cb92c32e9845500528441636a15e60ca3374) in Data and materials availability. We examined the latter's example MATLAB files. Archive equivalence is unknown. No general license was found for the companion arrays. The article carries CC BY-NC 4.0.

In the matching pennies experiment, two-photon imaging in head-fixed adult C57BL/6J mice covered medial M2 (Fig. 1). The publication reports 38 sessions in 4 mice for GRABNE2h and 47 sessions in 5 other mice for GRABACh3.0. It describes 28 × 28 grid regions, each 8 × 8 pixels. Five spread-out examples per channel were inspected from NE/921/0328 and ACh/910/1204, using indices 1, 196, 392, 588 and 784. The `cellf` arrays are raw ROI fluorescence. The masks include 64 pixels each. No finite neuropil series was present.

[Optical results](optical.csv) give 143,539 frames per NE example and 106,235 per ACh example. For NE001 the raw median was 482.328 arbitrary units and the median fractional ΔF/F was 0.12244. ACh001 yielded 271.516 and 0.17051, respectively. Following the imaging methods, use F divided by the centered two-minute running 10th percentile minus one. We used 3,605 samples per full window at a nominal 30.03 Hz. We assume contiguous frames, exclude incomplete windows and make no event alignment claim. The two sessions represent different animals. A sliding baseline removes tonic information. The values cannot rank the two transmitters by amount or establish clearance without an observation model for sensor response, motion, cross-reactivity and sampling.

## Su study

[Su et al., DANDI 001950 v0.260928.2230](https://doi.org/10.48324/dandi.001950/0.260928.2230) and [Su et al., Nature 2026](https://doi.org/10.1038/s41586-026-11026-0) carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived summaries below were calculated for this audit. The metadata link the peer-reviewed paper as well as a preprint. Fig. 4 and Extended Data Fig. 14 distinguish LC single-neuron activity from GCaMP signals in downstream fibers.

Of 385 assets, 163 have the behavior+ecephys suffix. We analyzed all 106 such sessions from subjects with the ZS prefix to keep a consistent table format, plus a single behavior+fib NWB for a different animal. This selection is descriptive. The 231 [unit records](units.csv) in four male Dbh-Cre-KI/wt mice passed the opto_tagged_midbar, default_qc, if_real_unit and single-unit decoder-label filters. Repeated recording of a neuron cannot be excluded. One record had 5,266 spikes despite a whole-recording firing rate field of zero. The event calculations count timestamps directly.

For laser-off CSplus trials with both windows inside trial bounds, compare spike counts at [−0.5, 0) and [0, 0.5) s relative to go cue, divided by 0.5 s and averaged over included trials per unit. Take medians over units within session, sessions within mouse, then [four mice](mice.csv). The resulting rates were **1.8407 and 4.2954 Hz**. Median paired change computed before aggregation was +2.4262 Hz. This broader window can include choice movement. The paper's 300 ms response analysis concerns a larger cohort. These summaries only inform possible timing of an external input.

In male mouse 749472, the [left PL axon recording](photometry.csv) had 41,149 samples with median spacing 0.049986 s. Green and isosbestic channels each contained 400 nonfinite values. The supplied tri-exponential motion-corrected green trace was fully finite with median 0.004783 a.u. It was not recorded alongside the four ZS subjects' spikes. Neither calcium nor spike frequency establishes vesicular release, synaptic recovery or extracellular NE.

An optional `python deposit.py /path/to/authorized/files` checks all original Dryad v5 files against published lengths and SHA-256 digests and lists ZIP member counts without extracting them. Add `--fetch` for anonymous retrieval where available, or `--file MP_STIM.zip` for a single file. The two imaging files each exceed 10 GB. This path has not been verified against full ZIPs because of the sign-in restriction. It never treats companion examples as equivalent to the deposits.
