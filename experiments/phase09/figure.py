"""Render observed scenario contrasts directly from the archived scores."""

import json
import sys
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    path = Path(sys.argv[1])
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5))
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.25, top=0.74, wspace=0.33)
    ink = "#172e42"
    teal = "#006c69"
    orange = "#b3491b"
    fig.text(
        0.04,
        0.915,
        "How dopamine uptake changes the simulated response",
        color=ink,
        fontsize=19,
        weight="bold",
    )
    fig.text(
        0.04,
        0.847,
        "Prefrontal scenario   /   15 minutes of shared drive   /   Uncalibrated model",
        color=ink,
        fontsize=12,
    )
    data = json.loads((path / "attribute/pfc.json").read_text())
    ax = axes[0]
    ax.set_title(
        "A   Late dopamine release", loc="left", fontsize=13, weight="bold", color=ink
    )
    for i, (label, desc) in enumerate(
        [("wt", "Control"), ("dat", "Half DAT capacity")]
    ):
        vals = [data[k + "_" + label]["late_d"] for k in ["reference", "off"]]
        bars = ax.bar(
            np.arange(2) + (i - 0.5) * 0.36,
            vals,
            0.34,
            color=[teal, orange][i],
            label=desc,
        )
        ax.bar_label(bars, fmt="%.2f", padding=3, color=ink)
    ax.set_xticks([0, 1], ["Coupled", "Routes off"])
    ax.set_ylim(0, 6.6)
    ax.set_ylabel("µmol per litre of tissue per hour")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax = axes[1]
    ax.set_title(
        "B   Late NE release after halving TH",
        loc="left",
        fontsize=13,
        weight="bold",
        color=ink,
    )
    f = json.loads((path / "fate/pfc.json").read_text())
    for i, (low, wt, label) in enumerate(
        [("low", "wt", "Default DBH"), ("slow_low", "slow", "10% DBH")]
    ):
        ax.plot(
            [100 * float(k) for k in f],
            [100 * r[low]["late_n"] / r[wt]["late_n"] for r in f.values()],
            marker="o",
            ms=4,
            color=[teal, orange][i],
            lw=2,
            label=label,
        )
    ax.set_xlabel("Captured DA entering cytosolic pool (%)")
    ax.set_ylabel("Percent of matched control")
    ax.axhline(100, c="#8092a1", lw=0.9, ls="--")
    ax.set_ylim(70, 106)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e1e8eb")
        ax.set_axisbelow(True)
    fig.text(
        0.04,
        0.062,
        "Late release averages the last 5 minutes. Lines connect simulated values. The uptake fate on the right is unknown in tissue.",
        fontsize=10,
        color=ink,
    )
    fig.savefig(sys.argv[2], dpi=145)


if __name__ == "__main__":
    main()
