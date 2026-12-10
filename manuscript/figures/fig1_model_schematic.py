"""Figure 1 -- nine-state model schematic.

Draws the nine states exactly as listed in the frozen release
(neurogenesis/data/states.tsv, transcribed to manuscript/data/model_states.csv)
and the flux connections exactly as in neurogenesis/model.py::derivative()
and docs/MODEL.md. No states or fluxes are invented.
Run: python manuscript/figures/fig1_model_schematic.py
Output: manuscript/figures/fig1_model_schematic.png/.pdf
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

with (DATA / "model_states.csv").open() as f:
    states = list(csv.DictReader(f))
assert len(states) == 9, states

# (x, y) layout per state id -- layout only, not data
pos = {
    "bh2": (0.9, 3.4), "bh4": (2.9, 3.4),
    "tyr": (0.9, 2.2), "ldopa": (2.9, 2.2), "tyrpool": (0.9, 0.9),
    "cda": (4.9, 2.2), "vda": (7.0, 2.2),
    "eda": (7.0, 0.9), "hva": (4.9, 0.9),
}
# edges (from, to, label) transcribed from derivative() in model.py
edges = [
    ("bh4", "bh2", "TH"), ("bh2", "bh4", "DRR"),
    ("tyr", "ldopa", "TH"), ("ldopa", "cda", "AADC"),
    ("cda", "vda", "MAT - leak"), ("vda", "eda", "release"),
    ("eda", "cda", "DAT"), ("eda", "hva", "CATAB"),
    ("cda", "hva", "cytosolic loss"), ("tyr", "tyrpool", "exchange"),
]

fig, ax = plt.subplots(figsize=(9, 5.2))
ax.set_xlim(0, 8.6); ax.set_ylim(0.3, 4.1); ax.axis("off")
for s in states:
    x, y = pos[s["state_id"]]
    ax.add_patch(FancyBboxPatch((x - 0.75, y - 0.28), 1.5, 0.56,
                                boxstyle="round,pad=0.04", fc="#eef2f7", ec="#33526e"))
    ax.text(x, y + 0.07, s["state_id"], ha="center", va="center", fontsize=10, weight="bold")
    ax.text(x, y - 0.14, s["name"], ha="center", va="center", fontsize=6.5, color="#444444")
for a, b, label in edges:
    xa, ya = pos[a]; xb, yb = pos[b]
    # The bh4<->bh2 pair shares one line; offset the two directions and
    # their labels vertically so both remain legible (layout fix, 2026-12-10).
    dy = {"TH": 0.07, "DRR": -0.07}.get(label, 0.0) if {a, b} == {"bh2", "bh4"} else 0.0
    ax.add_patch(FancyArrowPatch((xa, ya + dy), (xb, yb + dy), arrowstyle="->",
                                 mutation_scale=11, shrinkA=26, shrinkB=26,
                                 color="#33526e", lw=1.0))
    ax.text((xa + xb) / 2, (ya + yb) / 2 + dy + (0.15 if dy >= 0 else -0.17),
            label, ha="center", fontsize=6.5, color="#33526e")
ax.set_title("Nine-state dopamine terminal model (Best, Nijhout & Reed 2009), "
             "as reconstructed in Neurogenesis v0.3.0", fontsize=10)
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(HERE / f"fig1_model_schematic.{ext}", dpi=300)
print("wrote fig1_model_schematic.png/.pdf")
