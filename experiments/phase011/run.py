"""Raw Phase 0.11 runs (PROTOCOL.md section 6): E0, E1 and E2. Run score.py separately,
after this output is committed.

    python -m experiments.phase011.run OUT_DIR [--sources PATH]

Sources are read from evidence/phase011/measurements.tsv unless --sources is given (tests
use a synthetic table). OUT_DIR must not exist.
"""
import csv
import hashlib
import json
import math
import platform
import subprocess
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy

from experiments.phase011 import engine
from experiments.phase011.series import SERIES

ROOT = Path(__file__).resolve().parents[2]
MEASUREMENTS = ROOT / "evidence/phase011/measurements.tsv"
SEED = 190926
KEYS19 = "th regen dbh vm leak alpha tau_n kn kx net dat d_th_v d_mat_v d_leak d2 d_dat_k activation density_d density_n".split()
KEYS17 = KEYS19[:17]


def clean(o):
    """JSON-safe: numpy to python, NaN and inf to None, drop model objects."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if k != "model"}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def load_sources(path):
    """Group measurement rows into one source record per (source_id, query) in table order.

    A row carries one analyte of one accepted source; values are converted to umol/L tissue."""
    with Path(path).open(encoding="utf-8") as fp:
        rows = list(csv.DictReader(fp, delimiter="\t"))
    sources = {}
    for r in rows:
        key = r["source_id"]
        s = sources.setdefault(key, dict(source_id=key, query=r["query"], species=r["species"], strain=r["strain"],
                                         region=r["region"], flags=[], contents={}))
        value, flags = engine.to_umol_per_litre(float(r["mean"]), r["unit"], r["analyte"], r.get("salt") or None)
        s["contents"][r["analyte"]] = value
        s["flags"] += [f"{r['analyte']}: {f}" for f in flags] + ([r["flags"]] if r.get("flags") else [])
    return list(sources.values())


def kind_of(source):
    return "PFC" if source["query"] == "Q-PFC" else "STR"


def default_state(kind):
    m = engine.make(kind, engine.base_config(kind))
    y = m.equilibrium()
    da, ne = engine.contents(m, y)
    return dict(eda_nM=1000 * y[11], ene_nM=1000 * y[8] if kind == "PFC" else None, content_da=da, content_ne=ne)


def gates(res):
    """Numerical gates G1, G2, G4, G5 for one primary solution (PROTOCOL.md section 8)."""
    if not res.get("feasible"):
        return dict(G1=None, G2=None, G4=None, G5=None, all_pass=False, note="infeasible")
    m, y = res["model"], res["state"]
    g = dict(G1=bool(res["rhs_max"] < 1e-8), G2=bool(max(res["rel_err_da"], res["rel_err_ne"]) < 1e-6))
    try:
        y2 = m.equilibrium(method="Radau")
        rel = max(abs(y2[11] / y[11] - 1), abs(y2[8] / y[8] - 1) if res["kind"] == "PFC" else 0.0)
        g["G4"], g["radau_rel"] = bool(rel < 1e-6), float(rel)
    except Exception as e:  # keep visible
        g["G4"], g["radau_rel"], g["G4_error"] = False, None, str(e)[:120]
    try:
        tr = m.simulate([(60, 1.0, 1.0, 6)], initial=y)
        g["balance"] = float(np.max(np.abs(tr.balance)))
        g["G5"] = bool(g["balance"] <= 1e-7)
    except Exception as e:
        g["G5"], g["balance"], g["G5_error"] = False, None, str(e)[:120]
    g["all_pass"] = all(g[k] for k in ("G1", "G2", "G4", "G5"))
    return g


def e1(source):
    """Primary anchoring for one source at the primary configuration."""
    kind = kind_of(source)
    c = source["contents"]
    res = engine.anchor(kind, c["DA"], c.get("NE"))
    res["kind"] = kind
    out = dict(source_id=source["source_id"], kind=kind, species=source["species"], strain=source["strain"],
               region=source["region"], flags=source["flags"], target_da=c["DA"], target_ne=c.get("NE"))
    out.update({k: v for k, v in res.items() if k not in ("model", "state")})
    out["gates"] = gates(res)
    if res.get("feasible"):
        m, y = res["model"], res["state"]
        out["ledger_at_rest"] = engine.ledger(m, y)
        out["state"] = y
        # ledger with the observed extracellular concentrations of each series of this kind
        obs = {}
        for name, s in SERIES.items():
            if s["kind"] != kind:
                continue
            z = y.copy()
            z[11] = SERIES[name]["obs"] / 1000.0 if s["analyte"] == "DA" else z[11]
            if kind == "PFC" and s["analyte"] == "NE":
                z[8] = s["obs"] / 1000.0
            obs[name] = engine.ledger(m, z)
        out["ledger_at_observed"] = obs
    return out


def job_grid(job):
    source, key = job
    from experiments.phase010.run import design
    kind = kind_of(source)
    cfg, fraction, p = design("pfc", key)
    updates = dict(dat_share=cfg["dat_share"])
    c = source["contents"]
    try:
        r = engine.anchor(kind, c["DA"], c.get("NE"), p=p, fraction=fraction, region_updates=updates)
        return dict(source_id=source["source_id"], key=list(key), D=r["D"], N=r["N"], feasible=r["feasible"], reason=r["reason"],
                    eda_nM=r.get("eda_nM"), ene_nM=r.get("ene_nM"))
    except Exception:
        return dict(source_id=source["source_id"], key=list(key), error=traceback.format_exc()[-400:])


def draws():
    rng = np.random.default_rng(SEED)
    z = rng.uniform(-math.log(2), math.log(2), (48, len(KEYS19)))
    return z[:, : len(KEYS17)]


def job_env(job):
    source, i, z = job
    kind = kind_of(source)
    from neurogenesis_ca import CoupledCatecholamineModel
    base = CoupledCatecholamineModel("pfc").p
    p = {k: base[k] * math.exp(v) for k, v in zip(KEYS17, z)}
    c = source["contents"]
    try:
        r = engine.anchor(kind, c["DA"], c.get("NE"), p=p)
        return dict(source_id=source["source_id"], draw=i, D=r["D"], N=r["N"], feasible=r["feasible"], reason=r["reason"],
                    eda_nM=r.get("eda_nM"), ene_nM=r.get("ene_nM"))
    except Exception:
        return dict(source_id=source["source_id"], draw=i, error=traceback.format_exc()[-400:])


def main(out, sources_path=MEASUREMENTS, workers=4, do_e2=True):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    print("python", platform.python_version(), "numpy", np.__version__, "scipy", scipy.__version__, sys.argv)
    sources = load_sources(sources_path)
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    except Exception:
        commit = ""
    meta = dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, commit=commit, seed=SEED,
                sources_sha256=hashlib.sha256(Path(sources_path).read_bytes()).hexdigest(), n_sources=len(sources),
                argv=sys.argv, reference_eda_nM=engine.reference_eda_nM())
    (out / "manifest.json").write_text(json.dumps(clean(meta), indent=2) + "\n")

    defaults = {k: default_state(k) for k in ("PFC", "STR")}
    (out / "e0_defaults.json").write_text(json.dumps(clean(dict(
        defaults=defaults,
        per_source=[dict(source_id=s["source_id"], kind=kind_of(s), contents=s["contents"]) for s in sources])), indent=2) + "\n")
    print("E0 defaults", {k: (round(v["eda_nM"], 4), round(v["content_da"], 4)) for k, v in defaults.items()})

    for s in sources:
        r = e1(s)
        (out / f"e1_{s['source_id']}.json").write_text(json.dumps(clean(r), indent=2) + "\n")
        print("E1", s["source_id"], r["kind"], "feasible", r["feasible"], "D", round(r["D"], 5), "N", round(r["N"], 5),
              "eDA", r.get("eda_nM"), "eNE", r.get("ene_nM"), "gates", r["gates"]["all_pass"], flush=True)

    if do_e2:
        from experiments.phase010.run import grid
        pfc = [s for s in sources if kind_of(s) == "PFC"]
        jobs = [(s, k) for s in pfc for k in grid()]
        with ProcessPoolExecutor(workers) as pool:
            rows = list(pool.map(job_grid, jobs, chunksize=4))
        (out / "e2_grid.json").write_text(json.dumps(clean(rows), indent=2) + "\n")
        print("E2 grid", len(rows), "errors", sum("error" in r for r in rows), "feasible", sum(bool(r.get("feasible")) for r in rows), flush=True)
        z = draws()
        jobs = [(s, i, z[i]) for s in sources for i in range(len(z))]
        with ProcessPoolExecutor(workers) as pool:
            rows = list(pool.map(job_env, jobs, chunksize=4))
        (out / "e2_envelope.json").write_text(json.dumps(clean(rows), indent=2) + "\n")
        print("E2 envelope", len(rows), "errors", sum("error" in r for r in rows), "feasible", sum(bool(r.get("feasible")) for r in rows), flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    path = MEASUREMENTS
    if "--sources" in args:
        i = args.index("--sources")
        path = Path(args[i + 1])
        args = args[:i] + args[i + 2:]
    main(Path(args[0]), path)
