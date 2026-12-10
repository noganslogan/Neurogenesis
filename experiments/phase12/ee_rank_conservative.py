"""E-E addendum: conservative identifiability rank excluding targets that merely echo parameters
or printed-equation constants (A24-A28, A51) and duplicate rows (A09, A10, A12, A13, A14, A45 duplicate others).
Reads the Jacobian saved by ee_ablation. Run from repository root: python -m experiments.phase12.ee_rank_conservative
"""
import json
import numpy as np
from experiments.phase12.common import OUT, manifest

def main():
    out = OUT / "ee"
    manifest(out, "ee_rank_conservative")
    ids = json.load(open(out / "ee_summary.json"))["_diagnostic"]["target_ids"]
    J = np.loadtxt(out / "jacobian_loglog.csv", delimiter=",")
    drop = {"A24", "A25", "A26", "A27", "A28", "A51", "A09", "A10", "A12", "A13", "A14", "A45"}
    keep = [i for i, t in enumerate(ids) if t not in drop]
    sv = np.linalg.svd(J[keep], compute_uv=False)
    for tol in (1e-2, 1e-3, 1e-4):
        print("rows %d, rank at rel tol %g: %d (null directions %d of 39)" % (len(keep), tol, int(np.sum(sv > tol * sv[0])), 39 - int(np.sum(sv > tol * sv[0]))))
    res = {"rows": len(keep), "rank_rel_1e-3": int(np.sum(sv > 1e-3 * sv[0])), "excluded": sorted(drop)}
    (out / "rank_conservative.json").write_text(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
