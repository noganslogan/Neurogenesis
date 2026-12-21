"""Frozen scorer for Phase 0.11 (PROTOCOL.md sections 7 and 8 and Erratum 2).

    python -m experiments.phase011.score RAW_DIR OUT_DIR

Reads only committed raw output. It applies the parity rule, the claims C1 to C6 and the
decision table exactly as written. OUT_DIR must not exist.
"""
import csv
import json
import math
import sys
from pathlib import Path

from experiments.phase011.series import SERIES, INVERSE_D, INVERSE_N, bounds, log2_ratio

THREE = math.log2(3.0)
TEN = math.log2(10.0)
MIN_ELIGIBLE = 3
INV_LO, INV_HI = INVERSE_D[0] / 2, INVERSE_D[1] * 2


def load(raw):
    raw = Path(raw)
    e0 = json.loads((raw / "e0_defaults.json").read_text())
    manifest = json.loads((raw / "manifest.json").read_text())
    e1 = {}
    for f in sorted(raw.glob("e1_*.json")):
        d = json.loads(f.read_text())
        e1[d["source_id"]] = d
    return manifest, e0, e1


def eligible(e1_rec):
    g = e1_rec.get("gates", {})
    return bool(e1_rec.get("feasible")) and bool(g.get("all_pass"))


def series_for(rec):
    """Series a source informs: matching region kind and tissue species (Erratum 2 item 1)."""
    return [n for n, s in SERIES.items() if s["kind"] == rec["kind"] and s["tissue_species"] == rec["species"]]


def predicted(rec, name):
    return rec.get("eda_nM") if SERIES[name]["analyte"] == "DA" else rec.get("ene_nM")


def verdict(flags):
    if len(flags) < MIN_ELIGIBLE:
        return "indeterminate"
    if all(flags):
        return "met uniformly"
    if not any(flags):
        return "not met"
    return "conditional"


def main(raw, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    manifest, e0, e1 = load(raw)
    ref = manifest["reference_eda_nM"]
    bnd = bounds(ref)
    default = e0["defaults"]

    # ---- per source and series
    rows = []
    for sid, rec in e1.items():
        ok = eligible(rec)
        for name in series_for(rec):
            s = SERIES[name]
            p = predicted(rec, name) if ok else None
            unanch = default[rec["kind"]]["eda_nM" if s["analyte"] == "DA" else "ene_nM"]
            row = dict(source_id=sid, series=name, scored=s["scored"], eligible=ok, observed=s["obs"], unanchored=unanch,
                       predicted=p, bound=bnd[name])
            row["abs_log2_unanchored"] = abs(log2_ratio(unanch, s["obs"]))
            if p is not None:
                row["log2_pred_over_obs"] = log2_ratio(p, s["obs"])
                row["abs_log2_anchored"] = abs(row["log2_pred_over_obs"])
                row["parity_met"] = row["abs_log2_anchored"] <= bnd[name]
                row["within_printed_pm"] = abs(p - s["obs"]) <= s["err"]
                row["improvement_abs_log2"] = row["abs_log2_unanchored"] - row["abs_log2_anchored"]
                row["ratio_to_unanchored"] = p / unanch
            rows.append(row)
    keys = sorted({k for r in rows for k in r})
    with (out / "per_source.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # ---- series verdicts (scored series only get a verdict)
    verdicts = []
    for name, s in SERIES.items():
        rs = [r for r in rows if r["series"] == name and r["eligible"]]
        flags = [bool(r["parity_met"]) for r in rs]
        v = verdict(flags) if s["scored"] else "descriptive only"
        verdicts.append(dict(series=name, scored=s["scored"], eligible_sources=len(rs), parity_met=sum(flags), verdict=v,
                             bound_abs_log2=bnd[name]))
    with (out / "series_verdicts.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(verdicts[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(verdicts)

    # ---- E0 scale audit rows (default implied content against each sourced value)
    e0rows = []
    for sid, rec in e1.items():
        d = default[rec["kind"]]
        r = dict(source_id=sid, kind=rec["kind"], species=rec["species"], sourced_da=rec["target_da"], default_da=d["content_da"],
                 log2_default_over_sourced_da=log2_ratio(d["content_da"], rec["target_da"]))
        if rec["kind"] == "PFC":
            r.update(sourced_ne=rec["target_ne"], default_ne=d["content_ne"],
                     log2_default_over_sourced_ne=log2_ratio(d["content_ne"], rec["target_ne"]))
        e0rows.append(r)
    keys = sorted({k for r in e0rows for k in r})
    with (out / "e0_scale_audit.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(e0rows)

    # ---- claims
    str_src = [r for r in e0rows if r["kind"] == "STR"]
    pfc_src = [r for r in e0rows if r["kind"] == "PFC"]
    claims = []

    def add(cid, text, result, detail):
        claims.append(dict(claim=cid, text=text, result=result, detail=detail))

    if str_src:
        add("C1", "default striatal DA content at least 10x below every sourced value",
            "met" if all(-r["log2_default_over_sourced_da"] >= TEN for r in str_src) else "not met",
            "; ".join(f"{r['source_id']}: sourced/default={2 ** -r['log2_default_over_sourced_da']:.1f}" for r in str_src))
    else:
        add("C1", "default striatal DA content at least 10x below every sourced value", "indeterminate", "no striatal source")
    st_rows = [r for r in rows if r["kind"] == "STR"] if False else []
    st_pred = [(sid, rec) for sid, rec in e1.items() if rec["kind"] == "STR" and eligible(rec)]
    if st_pred:
        rise = {sid: rec["eda_nM"] / default["STR"]["eda_nM"] for sid, rec in st_pred}
        j98 = [r for r in rows if r["series"] == "J98-DA" and r["eligible"]]
        ok = all(v >= 10 for v in rise.values()) and any(r["parity_met"] for r in j98)
        add("C2", "striatum: anchored DA at least 10x the unanchored and J98 parity met for at least one mouse source",
            "met" if ok else "not met",
            "rise " + "; ".join(f"{k}={v:.1f}x" for k, v in rise.items()) + f"; J98 parity {sum(bool(r['parity_met']) for r in j98)}/{len(j98)}")
    else:
        add("C2", "striatum anchored DA", "indeterminate", "no eligible striatal source")
    if pfc_src:
        add("C3-DA", "PFC default DA content within 3x of every sourced value",
            "met" if all(abs(r["log2_default_over_sourced_da"]) <= THREE for r in pfc_src) else "not met",
            "; ".join(f"{r['source_id']}: {2 ** r['log2_default_over_sourced_da']:.2f}" for r in pfc_src))
        add("C3-NE", "PFC default NE content within 3x of every sourced value",
            "met" if all(abs(r["log2_default_over_sourced_ne"]) <= THREE for r in pfc_src) else "not met",
            "; ".join(f"{r['source_id']}: {2 ** r['log2_default_over_sourced_ne']:.2f}" for r in pfc_src))
    pf = [(sid, rec) for sid, rec in e1.items() if rec["kind"] == "PFC" and eligible(rec)]
    if pf:
        ch = {sid: (abs(math.log2(rec["eda_nM"] / default["PFC"]["eda_nM"])), abs(math.log2(rec["ene_nM"] / default["PFC"]["ene_nM"]))) for sid, rec in pf}
        add("C4", "PFC anchored eDA and eNE within 2x of the unanchored for every source",
            "met" if all(max(v) < 1.0 for v in ch.values()) else "not met",
            "; ".join(f"{k}: |log2| DA {v[0]:.2f} NE {v[1]:.2f}" for k, v in ch.items()))
        for name in ("PAN95-DA", "ENG06-DA", "PAN95-NE"):
            rs = [r for r in rows if r["series"] == name and r["eligible"]]
            add(f"C5-{name}", f"PFC parity on {name}", next(v["verdict"] for v in verdicts if v["series"] == name),
                f"{sum(bool(r['parity_met']) for r in rs)}/{len(rs)} eligible sources meet |log2| <= {bnd[name]:.4f}")
        dd = {sid: rec["D"] for sid, rec in pf}
        add("C6", "PFC D from tissue DA within a factor 2 of the Phase 0.10 range 0.234 to 0.313",
            "met" if all(INV_LO <= v <= INV_HI for v in dd.values()) else "not met",
            "; ".join(f"{k}: D={v:.4f} N={e1[k]['N']:.4f}" for k, v in dd.items()) + f"; N reference {INVERSE_N[0]} to {INVERSE_N[1]} (information only)")
    with (out / "claims.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=["claim", "text", "result", "detail"], lineterminator="\n")
        w.writeheader()
        w.writerows(claims)

    # ---- decision table per region (Erratum 2 items 3 and 4)
    decisions = []
    for kind in ("PFC", "STR"):
        srcs = [(sid, rec) for sid, rec in e1.items() if rec["kind"] == kind and eligible(rec)]
        if len(srcs) < MIN_ELIGIBLE:
            decisions.append(dict(region=kind, eligible_sources=len(srcs), A="indeterminate", B="indeterminate", note="fewer than 3 eligible sources"))
            continue
        a_i, a_ii, b_i, b_ii, parity_any = [], [], [], [], []
        for sid, rec in srcs:
            d = default[kind]
            below_da = log2_ratio(d["content_da"], rec["target_da"]) < -THREE
            within_da = abs(log2_ratio(d["content_da"], rec["target_da"])) <= THREE
            if kind == "PFC":
                below_ne = log2_ratio(d["content_ne"], rec["target_ne"]) < -THREE
                within_ne = abs(log2_ratio(d["content_ne"], rec["target_ne"])) <= THREE
                prim = "PAN95-DA"
                a_i.append(below_da and below_ne)
                b_i.append(within_da and within_ne)
                scored = [n for n in ("PAN95-DA", "PAN95-NE", "ENG06-DA")]
                nmet = sum(bool(next(r for r in rows if r["source_id"] == sid and r["series"] == n).get("parity_met")) for n in scored)
                b_ii.append(nmet <= 1)
                parity_any.append(nmet >= 1)
            else:
                prim = "J98-DA" if rec["species"] == "mouse" else "SAM96-DA"
                a_i.append(below_da)
                b_i.append(within_da)
                r = next(r for r in rows if r["source_id"] == sid and r["series"] == prim)
                b_ii.append(not r["parity_met"])
                parity_any.append(bool(r["parity_met"]) if SERIES[prim]["scored"] else False)
            r = next(r for r in rows if r["source_id"] == sid and r["series"] == prim)
            a_ii.append(r["improvement_abs_log2"] >= 2.0)
        n = len(srcs)
        frac = lambda xs: sum(xs) / n
        A = frac([x and y for x, y in zip(a_i, a_ii)]) >= 0.75 and any(parity_any)
        B = frac([x and y for x, y in zip(b_i, b_ii)]) >= 0.75
        decisions.append(dict(region=kind, eligible_sources=n, A="supported" if A else "not supported",
                              B="supported" if B else "not supported",
                              A_i=f"{sum(a_i)}/{n}", A_ii=f"{sum(a_ii)}/{n}", A_iii=any(parity_any),
                              B_i=f"{sum(b_i)}/{n}", B_ii=f"{sum(b_ii)}/{n}"))
    keys = sorted({k for r in decisions for k in r})
    with (out / "decision.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(decisions)

    # ---- E2 summaries
    e2 = []
    for fname, label in (("e2_grid.json", "grid"), ("e2_envelope.json", "envelope")):
        path = Path(raw) / fname
        if not path.exists():
            continue
        rs = json.loads(path.read_text())
        for sid in sorted({r["source_id"] for r in rs}):
            mine = [r for r in rs if r["source_id"] == sid]
            for name in series_for(e1[sid]):
                s = SERIES[name]
                met, infeasible, errors = [], 0, 0
                for r in mine:
                    if "error" in r:
                        errors += 1
                        met.append(False)
                        continue
                    p = r["eda_nM"] if s["analyte"] == "DA" else r["ene_nM"]
                    if not r["feasible"] or p is None:
                        infeasible += 1
                        met.append(False)
                        continue
                    met.append(abs(log2_ratio(p, s["obs"])) <= bnd[name])
                e2.append(dict(analysis=label, source_id=sid, series=name, cells=len(mine), parity_met=sum(met),
                               infeasible=infeasible, errors=errors,
                               verdict="uniform" if all(met) else ("lost" if not any(met) else "conditional")))
    if e2:
        with (out / "e2_summary.csv").open("w", newline="") as fp:
            w = csv.DictWriter(fp, fieldnames=list(e2[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(e2)
    print("series verdicts:", [(v["series"], v["verdict"]) for v in verdicts])
    print("claims:", [(c["claim"], c["result"]) for c in claims])
    print("decisions:", [(d["region"], d.get("A"), d.get("B")) for d in decisions])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
