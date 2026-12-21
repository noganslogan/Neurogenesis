"""Post hoc, exploratory analyses written AFTER the frozen scoring was read (score.log).

They change no verdict. One-parameter compatibility checks at the anchored host fractions:
what multiplier on NET capacity, DAT capacity or tonic release would bring the model to the
observed resting concentration, and what does that multiplier do to the other transmitter and
to the tissue content. A fitted multiplier is an existence statement about this structure, not
an estimate of a biological quantity.

    python -m experiments.phase011.posthoc results/phase-0.11/raw OUT.csv
"""
import csv
import glob
import json
import math
import sys

from scipy.optimize import brentq

from experiments.phase011 import engine

OBS = {"DA": 2.38, "NE": 1.59}  # PAN95 conscious rat mPFC, nM


def state(kind, D, N, p):
    cfg = engine.base_config(kind)
    cfg["da_fraction"], cfg["ne_fraction"] = D, N
    m = engine.make(kind, cfg, p)
    y = m.equilibrium()
    da, ne = engine.contents(m, y)
    return 1000 * y[11], 1000 * y[8], da, ne


def solve(kind, D, N, key, target_nM, idx, lo=1e-3, hi=30.0):
    f = lambda lg: math.log(state(kind, D, N, {key: math.exp(lg)})[idx] / target_nM)
    a, b = math.log(lo), math.log(hi)
    fa, fb = f(a), f(b)
    if fa * fb > 0:
        return None
    return math.exp(brentq(f, a, b, xtol=1e-9))


def main(raw, out):
    rows = []
    for fn in sorted(glob.glob(f"{raw}/e1_*-PFC.json")):
        d = json.load(open(fn))
        D, N = d["D"], d["N"]
        for key, label in (("net", "NET capacity"), ("dat", "DAT capacity"), ("d_fire", "DA tonic release (d_fire)"), ("fire", "NE tonic release (fire)")):
            for tgt in ("DA", "NE"):
                if key == "d_fire" and tgt == "NE" or key == "fire" and tgt == "DA":
                    continue  # release of the other transmitter does not move this target meaningfully
                idx = 0 if tgt == "DA" else 1
                m = solve("PFC", D, N, key, OBS[tgt], idx)
                row = dict(source_id=d["source_id"], D=D, N=N, parameter=label, matches=tgt + f" {OBS[tgt]} nM", multiplier=m)
                if m is not None:
                    eda, ene, cda, cne = state("PFC", D, N, {key: m})
                    row.update(eDA_nM=eda, eNE_nM=ene, content_DA_over_target=cda / d["target_da"], content_NE_over_target=cne / d["target_ne"])
                rows.append(row)
    keys = sorted({k for r in rows for k in r})
    with open(out, "w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        mult = "none in [1e-3, 30]" if r["multiplier"] is None else f"{r['multiplier']:.4g}"
        extra = "" if r["multiplier"] is None else f" -> eDA {r['eDA_nM']:.3f} eNE {r['eNE_nM']:.3f} nM; content DA {r['content_DA_over_target']:.2f}x NE {r['content_NE_over_target']:.2f}x of target"
        print(f"{r['source_id']:16s} {r['parameter']:26s} to match {r['matches']:12s}: x{mult}{extra}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
