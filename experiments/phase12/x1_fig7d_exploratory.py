"""EXPLORATORY (post hoc, NOT in the frozen protocol; written after seeing E-B/E-F results).
Hypothesis-generating only: panel D digitized peaks are narrower than any model D peak, and
do not take the B/C release scale. Probe one post-hoc idea: Best's Km=1.6 run kept the
linear uptake slope Vmax/Km fixed (Vmax x8). Results must not be cited as confirmatory.
Run from repository root:  python -m experiments.phase12.x1_fig7d_exploratory
"""
import csv
from experiments.phase12.common import BASE, EDA, GENO, OUT, equilibrium, manifest, peak_metrics, pulse_trace, write_csv

def main():
    out = OUT / "exploratory"
    manifest(out, "x1_fig7d_exploratory")
    dig = {(d["panel"], d["genotype"]): d for d in csv.DictReader(open(OUT / "digitize/fig7_digitized.csv"))}
    rows = []
    for vmul in (1.0, 8.0):
        for s in (1.0, 0.5589387850940006):
            for g in ("TG", "WT", "HET", "KO"):
                p = BASE._replace(dat_v=BASE.dat_v * GENO[g] * vmul, dat_k=1.6)
                y0 = equilibrium(p)
                t, y = pulse_trace(p, y0, 900 * s, 0.3, 250 if g == "KO" else 40)
                m = peak_metrics(t, y[EDA], y0[EDA])
                r = float(dig[("D", g)]["apex_uM"]); dh = float(dig[("D", g)]["decay_half_axis_units"])
                rows.append((vmul, s, g, r, m["apex"], 100 * (m["apex"] / r - 1), dh, m["decay_half"], dh / m["decay_half"]))
                print("Vmax x%g s=%.4f %-3s read %.3f model %.3f (%+.1f%%)  decay ratio %.2f" % (vmul, s, g, r, m["apex"], rows[-1][5], rows[-1][8]))
    write_csv(out / "x1_fig7d.csv", ["vmax_multiplier", "s", "genotype", "reading_uM", "model_abs_peak_uM", "dev_pct",
                                     "axis_decay_half_units", "model_decay_half_s", "decay_ratio"], rows)

if __name__ == "__main__":
    main()
