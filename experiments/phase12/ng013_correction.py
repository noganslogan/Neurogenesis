"""NG-013 correction (NG-013-C1): per-terminal normalisation of Masoud et al. 2015 DAT-tg
measurements under each reported cell-loss measure, versus the unchanged reference model.
Arithmetic only; literature numbers are as read from Masoud et al. 2015 (PMC4505366) and
REQUIRE human verification against the article.
Run from repository root:  python -m experiments.phase12.ng013_correction
"""
from experiments.phase12.common import BASE, OUT, VDA, EDA, equilibrium, manifest, write_csv

LOSS = {"TH+ SNc 36%": 0.36, "TH+ VTA 28%": 0.28, "NeuN SNc 32%": 0.32, "NeuN VTA 30%": 0.30}
OBS = {"striatal tissue DA (0.67x)": 0.67, "evoked release, DAT blocked (0.54x)": 0.54,
       "evoked release, no blocker (0.28x)": 0.28}


def main():
    out = OUT / "ng013"
    manifest(out, "ng013_correction")
    wt = equilibrium()
    tg = equilibrium(BASE._replace(dat_v=BASE.dat_v * 1.5))
    model_store = tg[VDA] / wt[VDA]
    rows = []
    for oname, o in OBS.items():
        for lname, f in LOSS.items():
            per = o / (1 - f)
            direction = "above WT" if per > 1 else "below WT"
            rows.append((oname, lname, o, 1 - f, per, model_store, direction,
                         "same direction as model (>1)" if per > 1 else "OPPOSITE direction to model (>1)"))
            print("%-38s %-14s per-terminal %.3f (%s); model store %.3f" % (oname, lname, per, direction, model_store))
    write_csv(out / "per_terminal_normalisation.csv",
              ["observable", "cell_loss_measure", "whole_tissue_ratio", "surviving_fraction", "per_terminal_ratio",
               "model_store_ratio_TG_over_WT", "observed_direction", "comparison"], rows)
    print("model extracellular eda TG/WT %.3f vs Salahpour 2008 ~0.60" % (tg[EDA] / wt[EDA]))


if __name__ == "__main__":
    main()
