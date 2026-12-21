"""Figure for the Phase 0.11 report: anchored predictions against observed resting means.

Reads only the scored files. Static image, light surface; palette slots 1 and 2 of the
reference palette (validated), observations and the DA reference in neutral ink.

    python -m experiments.phase011.figure results/phase-0.11 OUT.png
"""
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from experiments.phase011.series import SERIES  # noqa: E402

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
ROWS = [("PAN95-DA", "rat mPFC, DA\nPan and Lai 1995"), ("ENG06-DA", "Wistar mPFC, DA\nEngleman 2006"),
        ("PAN95-NE", "rat mPFC, NE\nPan and Lai 1995"), ("J98-DA", "mouse striatum, DA, WT\nJones 1998"),
        ("SAM96-DA", "Wistar striatum, DA\nSam and Justice 1996")]


def main(folder, out):
    folder = Path(folder)
    per = list(csv.DictReader((folder / "scores/per_source.csv").open()))
    e0 = json.loads((folder / "raw/e0_defaults.json").read_text())["defaults"]
    ref = json.loads((folder / "raw/manifest.json").read_text())["reference_eda_nM"]
    content = {}
    for f in (folder / "raw").glob("e1_*.json"):
        d = json.loads(f.read_text())
        content[d["source_id"]] = (d["target_da"], d["target_ne"])
    infeasible = sorted(f.stem[3:] for f in (folder / "raw").glob("e1_*.json") if not json.loads(f.read_text())["feasible"])

    fig, ax = plt.subplots(figsize=(10.4, 7.4), dpi=200)
    fig.patch.set_facecolor("white")
    n = len(ROWS)
    verd = {r["series"]: r for r in csv.DictReader((folder / "scores/series_verdicts.csv").open())}

    def fmt(v):
        return f"{v:.2f}" if v < 3 else (f"{v:.1f}" if v < 100 else f"{v:.0f}")

    labels = []
    for i, (name, label) in enumerate(ROWS):
        y = n - 1 - i
        s = SERIES[name]
        bound = abs(math.log2(ref / s["obs"])) if s["analyte"] == "DA" else max(abs(math.log2(ref / SERIES["PAN95-DA"]["obs"])), abs(math.log2(ref / SERIES["ENG06-DA"]["obs"])))
        lo, hi = s["obs"] * 2 ** -bound, s["obs"] * 2 ** bound
        ax.fill_betweenx([y - 0.46, y + 0.46], lo, hi, color="#ececec", lw=0, zorder=1)
        ax.plot([max(s["obs"] - s["err"], 1e-3), s["obs"] + s["err"]], [y + 0.40, y + 0.40], color=INK, lw=1.4, zorder=3, solid_capstyle="butt")
        ax.plot([s["obs"]], [y + 0.40], marker="D", ms=7, color=INK, zorder=4, ls="none")
        if s["analyte"] == "DA":
            ax.plot([ref], [y + 0.40], marker="D", ms=8, mfc="white", mec=INK, mew=1.4, zorder=4, ls="none")
        unanch = e0[s["kind"]]["eda_nM" if s["analyte"] == "DA" else "ene_nM"]
        ax.plot([unanch], [y - 0.38], marker="s", ms=7, color=ORANGE, zorder=5, ls="none", mec="white", mew=1.2)
        ax.text(unanch, y - 0.38, f"{unanch:.2g}  ", ha="right", va="center", fontsize=8.5, color=INK)
        mine = sorted([r for r in per if r["series"] == name and r["predicted"] != ""], key=lambda r: float(r["predicted"]))
        offs = [0.0] if len(mine) == 1 else [-0.24 + 0.50 * k / (len(mine) - 1) for k in range(len(mine))]
        for r, dy in zip(mine, offs):
            p = float(r["predicted"])
            ax.plot([p], [y + dy], marker="o", ms=8, color=BLUE, zorder=5, ls="none", mec="white", mew=1.2)
            da, ne = content[r["source_id"]]
            txt = da if s["analyte"] == "DA" else ne
            left = name == "SAM96-DA"  # the label would sit under the reference diamond
            ax.text(p, y + dy, (f"{fmt(txt)}  " if left else f"  {fmt(txt)}"), ha=("right" if left else "left"), va="center", fontsize=8.5, color=INK)
        v = verd[name]
        tag = "descriptive only" if v["verdict"] == "descriptive only" else f"parity {v['parity_met']} of {v['eligible_sources']}: {v['verdict']}"
        labels.append(label + "\n" + tag)
    ax.set_xscale("log")
    ax.set_xlim(0.03, 14)
    ax.set_ylim(-0.62, n - 0.40)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels[::-1], fontsize=9, color=INK, linespacing=1.35)
    ax.set_xticks([0.03, 0.1, 0.3, 1, 3, 10])
    ax.set_xticklabels(["0.03", "0.1", "0.3", "1", "3", "10"], fontsize=9, color=MUTED)
    ax.set_xlabel("Resting extracellular concentration, nM (log scale)", fontsize=9.5, color=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#c8c8c8")
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", colors=MUTED, length=3)

    fig.text(0.012, 0.965, "Tissue anchoring lifts striatal resting DA to the DA reference's level; prefrontal DA depends on the tissue value used",
             fontsize=11.5, color=INK, weight="bold", ha="left", va="top")
    fig.text(0.012, 0.925, "One blue circle per sourced tissue-content value. A comparison of a model with measurements, not a validation.",
             fontsize=8.8, color=MUTED, ha="left", va="top")
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [Line2D([], [], marker="D", color=INK, ls="-", ms=7, label="observed mean, line = printed ±"),
               Patch(color="#ececec", label="parity band: no worse than the DA reference's own error"),
               Line2D([], [], marker="D", mfc="white", mec=INK, mew=1.4, ls="none", ms=8, label=f"DA reference, native ({ref:.2f} nM)"),
               Line2D([], [], marker="s", color=ORANGE, ls="none", ms=7, mec="white", label="coupled model, default host fractions (value shown)"),
               Line2D([], [], marker="o", color=BLUE, ls="none", ms=8, mec="white", label="coupled model anchored to sourced tissue content (label = nmol/g used)")]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.012, 0.045), ncol=2, frameon=False, fontsize=8.8, labelcolor=INK, columnspacing=1.8)
    note = ("Not plotted: " + ", ".join(infeasible) + " (tissue DA about 75 nmol/g; the host fraction reaches the 0.75 volume bound, so no prediction exists).") if infeasible else ""
    fig.text(0.012, 0.012, note, fontsize=8.2, color=MUTED, ha="left", va="bottom")
    fig.subplots_adjust(left=0.235, right=0.975, top=0.875, bottom=0.215)
    fig.savefig(out, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
