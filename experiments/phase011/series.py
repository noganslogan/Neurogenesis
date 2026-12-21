"""Extracellular series scored in Phase 0.11, copied from PROTOCOL.md section 7.

Values are the no-net-flux means already recorded in the repository (Phase 0.9 posthoc_rest.tsv,
Phase 0.7 measurements.tsv M04, Phase 0.10 registry) and are not changed here. They are
observations to be compared with predictions; nothing in this module feeds a solve.
"""
import math

# name: model kind, analyte, observed mean (nM), printed +/- (nM), species of eligible tissue sources, scored
SERIES = {
    "PAN95-DA": dict(kind="PFC", analyte="DA", obs=2.38, err=0.70, tissue_species="rat", scored=True),
    "PAN95-NE": dict(kind="PFC", analyte="NE", obs=1.59, err=0.37, tissue_species="rat", scored=True),
    "ENG06-DA": dict(kind="PFC", analyte="DA", obs=4.80, err=0.40, tissue_species="rat", scored=True),
    "J98-DA": dict(kind="STR", analyte="DA", obs=6.95, err=0.51, tissue_species="mouse", scored=True),
    "SAM96-DA": dict(kind="STR", analyte="DA", obs=6.50, err=0.11, tissue_species="rat", scored=False),
}

# Phase 0.10 extracellular inverse for the PAN95 pair (docs/PHASE_0_10.md section 3): D and N ranges
INVERSE_D = (0.234, 0.313)
INVERSE_N = (0.0238, 0.1189)


def log2_ratio(pred, obs):
    return math.log2(pred / obs)


def bounds(reference_nM):
    """Parity bound per series: |log2(reference / observed)| for DA series. PAN95-NE has no
    DA-reference counterpart and takes the largest bound among DA series in its region class."""
    out = {}
    for name, s in SERIES.items():
        if s["analyte"] == "DA":
            out[name] = abs(log2_ratio(reference_nM, s["obs"]))
    out["PAN95-NE"] = max(out["PAN95-DA"], out["ENG06-DA"])
    return out
