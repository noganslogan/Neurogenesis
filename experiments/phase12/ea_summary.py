"""E-A tally by frozen status category. Run from repository root: python -m experiments.phase12.ea_summary"""
import csv, json
from collections import Counter
from experiments.phase12.common import OUT, manifest

def cat(s):
    s0 = s.split(";")[0]
    if s0.startswith("CALIBRATED"): return "CALIBRATED"
    if s0.startswith("STRUCTURAL"): return "STRUCTURAL"
    if "unexposed" in s0: return "HELD-OUT (unexposed)"
    if "archived" in s0: return "HELD-OUT (archived, not seen)"
    return "HELD-OUT (exposed)"

def main():
    out = OUT / "ea"; manifest(out, "ea_summary")
    rows = list(csv.DictReader(open(out / "targets_scored.csv")))
    c = Counter((cat(r["status"]), r["result"]) for r in rows)
    supp = [r["id"] for r in rows if r["result"] == "PASS" and cat(r["status"]) not in ("CALIBRATED", "STRUCTURAL")]
    fails = {r["id"]: cat(r["status"]) for r in rows if r["result"] == "FAIL"}
    overlap = [r["id"] for r in rows if "CALIBRATION-OVERLAP" in r["status"]]
    res = dict(tally={f"{k[0]} | {k[1]}": v for k, v in sorted(c.items())}, supports_replication=supp,
               n_supports=len(supp), supports_without_unknown_overlap=[i for i in supp if i not in overlap],
               failures=fails)
    (out / "ea_summary.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
