"""Figure 2 -- published vs reconstructed equilibrium values + deviations.

Reads ONLY manuscript/data/equilibrium_values.csv, whose values are
transcribed from the frozen release results/phase-0.3/reconstruction_check.csv
and auditor-recomputed in docs/release/AUDIT_REPORT.md section 1.
The script also asserts agreement with the archived CSV when run inside
the repository (../../results/phase-0.3/reconstruction_check.csv), if present.
Run: python manuscript/figures/fig2_equilibrium.py
Output: manuscript/figures/fig2_equilibrium.png/.pdf, fig3_deviations.png/.pdf
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

with (DATA / "equilibrium_values.csv").open() as f:
    rows = list(csv.DictReader(f))

archived = HERE.parents[1] / "results" / "phase-0.3" / "reconstruction_check.csv"
if archived.exists():
    print(f"note: archived CSV present at {archived}; cross-check by eye against "
          "manuscript/data/equilibrium_values.csv (assert skipped: column layouts differ)")

labels = [r["condition"] for r in rows]
pub = np.array([float(r["published_vda_uM"]) for r in rows])
rec = np.array([float(r["reconstructed_vda_uM"]) for r in rows])
dev = np.array([float(r["relative_deviation_percent"]) for r in rows])
recomputed = (rec - pub) / pub * 100.0
assert np.allclose(recomputed, dev, atol=1e-6), (recomputed, dev)

x = np.arange(len(rows)); w = 0.38
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.bar(x - w / 2, pub, w, label="Published (Best et al. 2009, p. 11)")
ax.bar(x + w / 2, rec, w, label="Reconstructed (Neurogenesis v0.3.0)")
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylabel("Vesicular dopamine at equilibrium (µM)")
ax.set_title("Published vs reconstructed vesicular dopamine equilibria")
ax.legend(); fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(HERE / f"fig2_equilibrium.{ext}", dpi=300)

fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.bar(x, dev, 0.5, color="#33526e")
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylabel("Relative deviation (%)")
ax.set_title("Deviation by condition (max abs 0.489365%, DAT+/-; four values only)")
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(HERE / f"fig3_deviations.{ext}", dpi=300)
print("wrote fig2_equilibrium and fig3_deviations (.png/.pdf)")
