"""Generate executable inputs and explicit evidence gaps. Run from repo root."""

import csv
from pathlib import Path
from neurogenesis.model import PARAMETERS

ROOT = Path("evidence/phase09")
rows = []


def add(
    key,
    value,
    unit,
    meaning,
    source="design",
    status="assumed",
    bounds="unknown",
    basis="Unidentified. Round scale for mechanism tests only.",
):
    rows.append([key, value, unit, meaning, source, status, bounds, basis])


for r in PARAMETERS:
    add(
        "d_" + r["id"],
        r["value"],
        r["unit"],
        r["id"] + " in Best fluxes (regional DAT V replaced)",
        "Q14 " + r["source_locator"],
        "inherited " + r["kind"],
        "see source or unknown",
        r["evidence_and_conflicts"],
    )
add(
    "ecs",
    0.21,
    "fraction",
    "extracellular volume",
    "Q4",
    "transferred",
    "0.18–0.24 slice",
    "fraction as reported",
)
add(
    "kn",
    0.0395,
    "uM",
    "NET NE half saturation",
    "Q1",
    "transferred",
    "39.5 ±7.5 nM assay",
    "divide by 1000",
)
add(
    "kx",
    0.06,
    "uM",
    "NET DA apparent half saturation",
    "Q2",
    "proxy",
    "unknown",
    "60 nM /1000 mixed uptake",
)
add(
    "str_slope",
    16,
    "1/s",
    "WT DAT scale",
    "phase07 M01 10.1073/pnas.95.7.4029 Fig 1 inset",
    "proxy",
    "unknown",
    "mouse striatal slice FCV, slope assumed DAT, multiplied by 3600",
)
for key, v, u, meaning in [
    ("instant", 0, "switch", "use instantaneous DA sensing in TH"),
    ("density_d", 1, "ratio", "DA volume multiplier at fixed carrier capacity"),
    ("density_n", 1, "ratio", "NE volume multiplier at fixed carrier capacity"),
    ("ves", 0.05, "ratio", "vesicular volume per cytosol"),
    ("tyr", 100, "uM", "supplied tyrosine"),
    ("kt", 100, "uM", "tyrosine carrier Km"),
    ("supply", 120, "uM/h", "carrier ceiling"),
    ("tloss", 0.5, "1/h", "tyrosine efflux"),
    ("th", 40, "uM/h", "NE TH ceiling"),
    ("kty", 100, "uM", "TH Tyr half point"),
    ("kb", 20, "uM", "TH pterin half point"),
    ("bh", 40, "uM", "total NE pterin"),
    ("regen", 1, "1/h", "reduction of oxidized pterin"),
    ("aadc", 20, "1/h", "low substrate AADC"),
    ("vm", 2000, "uM/h", "shared vesicular loading ceiling"),
    ("km", 2, "uM", "VMAT half point"),
    ("leak", 10, "1/h", "passive return from vesicles"),
    ("dbh", 200, "1/h", "effective vesicular conversion"),
    ("loss", 10, "1/h", "cytosolic metabolism"),
    ("out", 2, "1/h", "metabolite export"),
    ("clear", 100, "1/h", "NE escape and disposal"),
    ("fire", 1, "1/h", "tonic NE fractional release"),
    ("ka", 0.005, "uM", "alpha2 response scale"),
    ("alpha", 1, "ratio", "alpha2 inhibitory gain"),
    ("d2", 0.25, "ratio", "additional D2 release gain"),
    ("tau_n", 2, "s", "alpha2 response"),
    ("tau_d", 2, "s", "D2 response"),
    ("tau_th", 60, "s", "activation lag"),
    ("activation", 0.5, "ratio", "extra TH gain at maximal drive"),
    ("net", 1, "ratio", "NET capacity fraction"),
    ("dat", 1, "ratio", "DAT capacity fraction"),
    ("net_i", 0, "ratio", "competitive NET inhibitor I/Ki"),
    ("dat_i", 0, "ratio", "competitive DAT inhibitor I/Ki"),
    ("cross", 1, "ratio", "NET access to DA"),
    ("corelease", 1, "ratio", "relative release of NE-terminal DA"),
    ("copper", 1, "ratio", "DBH copper competence"),
    ("asc", 1, "ratio", "ascorbate competence"),
    ("local", 1, "ratio", "fractional active DBH localization"),
    ("acid", 1, "ratio", "VMAT proton gradient competence"),
    ("dopa", 0, "uM/h", "external L-DOPA per cytosol"),
    ("d_auto", 1, "ratio", "D2 synthesis feedback interpolation"),
    ("n_auto", 0, "ratio", "optional NE synthesis inhibition gain"),
    ("dn", 0, "ratio", "experimental DAT access to NE"),
    ("kdn", 0.4, "uM", "experimental DAT NE half point"),
]:
    add(key, v, u, meaning)
with (ROOT / "parameters.tsv").open("w") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(
        "name value unit meaning locator class biological_range rationale".split()
    )
    w.writerows(rows)
