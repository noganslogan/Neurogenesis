"""Unfitted comparison to independent 2024 mouse-slice uptake summaries."""
from collections import defaultdict
from numbers import Real
import math

from matplotlib import pyplot as plt
import numpy as np

from .model import BASE
from .protocols import SEC
from .reproduce import ROOT, write_csv

SOURCE = "evidence/validation/West2024-Mouse_Data.xlsx"
INPUTS = (SOURCE, "requirements-validation.txt")
PACKAGES = ("openpyxl", "et_xmlfile")
PROTOCOL = {
    "dataset": "Dryad DOI 10.5061/dryad.sf7m0cgcn, Zenodo mirror 10630239, version 1",
    "readout": "Baseline Vmax (nM/s), fitted by source with DAT Km held at 0.160 uM",
    "sampling_unit": "Average valid slices within each animal and region; stratify by sex",
    "primary_region": "dlCPu", "other_regions": "descriptive only",
    "model_parameter": "Frozen dat_v converted to uM/s; no calibration or scale fitting",
    "endpoint": "Median observed-minus-reference and animal-level prediction MAE",
}


def read_slices(path):
    from openpyxl import load_workbook

    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book["Sheet1"].values
        columns = next(rows)
        index = [columns.index(name) for name in ("Animal", "Slice", "Sex", "Subregion",
                                                  "baseline uM", "Baseline Vmax (nM/s)")]
        slices = {}
        for row in rows:
            animal, section, sex, region, peak, vmax = [row[i] for i in index]
            if animal is None:
                continue
            key = (animal, section, sex, region)
            pair = (peak, vmax)
            if key in slices and slices[key] != pair:
                raise ValueError(f"Inconsistent repeated baseline in {key}")
            slices[key] = pair
        return slices
    finally:
        book.close()


def run(out):
    slices = read_slices(ROOT / SOURCE)
    animals = defaultdict(list)
    slice_rows = []
    for (animal, section, sex, region), (peak, vmax) in sorted(slices.items()):
        valid = isinstance(vmax, Real) and math.isfinite(vmax) and vmax > 0
        slice_rows.append((animal, section, sex, region, peak, vmax, int(valid)))
        if valid:
            animals[(sex, region, animal)].append(vmax/1000)
    write_csv(out/"observed_slices.csv", ["animal", "slice", "sex", "region", "evoked_peak_uM",
              "source_fitted_Vmax_nM_s", "used_for_uptake"], slice_rows)
    grouped = defaultdict(list)
    observations, summary = [], []
    predicted = BASE.dat_v / SEC
    for (sex, region, animal), v in sorted(animals.items()):
        mean = float(np.mean(v))
        grouped[(region, sex)].append(mean)
        observations.append((animal, sex, region, len(v), mean, predicted, mean-predicted))
    write_csv(out/"animal_predictions.csv", ["animal", "sex", "region", "n_slices",
              "observed_mean_uM_s", "reference_uM_s", "observed_minus_reference_uM_s"], observations)
    for (region, sex), v in sorted(grouped.items()):
        observed = np.asarray(v)
        error = observed-predicted
        summary.append((region, sex, len(v), predicted, np.median(v), np.median(error),
                        np.mean(np.abs(error)), observed.min(), observed.max()))
    write_csv(out/"comparison.csv", ["region", "sex", "n_animals", "reference_uM_s",
              "observed_median_uM_s", "median_signed_error_uM_s", "mae_uM_s",
              "observed_min_uM_s", "observed_max_uM_s"], summary)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    regions = ("dlCPu", "vmCPu", "core", "lshell", "mshell")
    for i, region in enumerate(regions):
        for sex, offset, color in [("Female", -.13, "C0"), ("Male", .13, "C1")]:
            v = sorted(grouped[(region, sex)])
            jitter = np.linspace(-.055, .055, len(v))
            ax.scatter(i+offset+jitter, v, color=color, alpha=.68, s=26,
                       label=sex if i == 0 else None)
            ax.plot(i+offset, np.median(v), "_", ms=14, color=color)
    ax.axhline(predicted, color="black", ls="--", lw=1, label="Frozen reference DAT capacity")
    ax.set_xticks(range(len(regions)), regions)
    ax.set(ylabel="DAT capacity (µM/s)", xlabel="Mouse striatal slice subregion",
           title="Independent uptake summaries • West et al. (2024)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out/"west2024_uptake.png", dpi=160)
    plt.close(fig)
