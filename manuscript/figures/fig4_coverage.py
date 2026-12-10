"""Figure 4 -- replication coverage by output.

Reads manuscript/data/coverage.csv (transcribed from
manuscript/REPLICATION_COVERAGE.md, itself sourced from the frozen
release phase reports). Status is categorical; no numerical data.
Run: python manuscript/figures/fig4_coverage.py
Output: manuscript/figures/fig4_coverage.png/.pdf
"""
import csv
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

with (DATA / "coverage.csv").open() as f:
    rows = list(csv.DictReader(f))
counts = Counter(r["status"] for r in rows)
order = ["Replicated", "Qualitative", "Unresolved", "Withdrawn", "Not achieved"]
vals = [counts.get(k, 0) for k in order]

fig, ax = plt.subplots(figsize=(7.2, 3.8))
ax.barh(order[::-1], vals[::-1], color="#33526e")
ax.set_xlabel("Number of attempted outputs (grouped as in REPLICATION_COVERAGE.md)")
ax.set_title("Replication coverage: one quantitative success, the rest qualified")
for i, v in enumerate(vals[::-1]):
    ax.text(v + 0.05, i, str(v), va="center")
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(HERE / f"fig4_coverage.{ext}", dpi=300)
print("wrote fig4_coverage.png/.pdf")
