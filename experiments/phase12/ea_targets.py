"""E-A: score every printed numerical target in Best et al. 2009 (inventory: targets.tsv).
Run from repository root:  python -m experiments.phase12.ea_targets
"""
import csv
import math

import numpy as np
from scipy.integrate import solve_ivp

from experiments.phase12.common import (BASE, EDA, VDA, CDA, SEC, OUT, Feedback, derivative,
                                        eq, fluxes, manifest, params, write_csv)
from neurogenesis.model import TYR, POOL, equilibrium
from neurogenesis.protocols import decay, meals

TARGETS = list(csv.DictReader(open(__file__.replace("ea_targets.py", "targets.tsv")), delimiter="\t"))


def last_digit_half(s):
    if "." in s:
        return 0.5 * 10 ** (-len(s.split(".")[1]))
    return 0.5


def score(rule, printed, value):
    if rule == "Q":
        return bool(value), None
    pv = float(printed)
    rel = (value - pv) / pv
    if rule == "T1":
        return abs(value - pv) <= last_digit_half(printed) + 1e-12, rel
    if rule == "T2":
        return abs(rel) <= 0.10, rel
    if rule == "T3":
        return abs(rel) <= 0.25, rel
    raise ValueError(rule)


def bolus_half(y0, p, fb):
    y = y0.copy()
    y[EDA] *= 10
    half = 5.5 * y0[EDA]
    ev = lambda t, z, *_: z[EDA] - half  # noqa: E731
    ev.terminal = True
    s = solve_ivp(derivative, (0, 60 / SEC), y, args=(p, fb), method="BDF", rtol=1e-9, atol=1e-12, events=ev)
    return s.t_events[0][0] * SEC


def compute(p=BASE, fb=Feedback()):
    """All computable target quantities for a parameter set / feedback variant."""
    v = {}
    wt = equilibrium(p, fb)
    j = fluxes(wt, p, fb)
    v.update(A01=wt[0], A02=wt[1], A03=wt[TYR], A04=wt[3], A05=wt[CDA], A06=wt[VDA], A07=wt[EDA],
             A08=j["TH"], A09=j["DRR"], A10=j["AADC"], A11=j["TYRin"], A12=j["TYRin"],
             A13=j["MAT"], A14=j["release"], A15=j["DAT"], A16=j["cda_loss"], A17=j["removal"],
             A18=j["CATAB"])
    tin = j["TYRin"]
    v["A19"] = 100 * j["TH"] / tin
    v["A20"] = 100 * j["exchange"] / tin
    v["A21"] = 100 * j["tyr_loss"] / tin
    v["A22"] = wt[POOL] / wt[TYR]
    v["A23"] = 100 * wt[VDA] / (wt[VDA] + wt[CDA])
    v["A24"] = p.auto_amp / (1 + p.auto_weight * (wt[EDA] / p.auto_ref) ** p.auto_power) + p.auto_floor
    v["A25"] = (fb.fixed_substrate_factor if fb.fixed_substrate_factor is not None
                else p.sub_gain / (1 + wt[TYR] / p.th_ki_t))
    v["A26"] = p.auto_floor
    v["A27"] = p.auto_amp + p.auto_floor
    v["A28"] = p.tyrin_v * p.blood / (p.tyrin_k + p.blood)
    v["A29"] = 0.25 * 97
    v["A30"] = (3 * 1.75 + 3 * 1.75 + 3 * 3.25 + 15 * 0.25) / 24 * 97
    # Fig 3: meals, day 2
    sub0 = p.sub_gain / (1 + wt[TYR] / p.th_ki_t) if fb.fixed_substrate_factor is None else fb.fixed_substrate_factor
    for (lo, hi), fbx in (((("A31", "A32")), Feedback(autoreceptors=fb.autoreceptors, fixed_substrate_factor=sub0,
                                                       th_ki_c=fb.th_ki_c)),
                          ((("A33", "A34")), fb)):
        t, yy = meals(p, fbx)
        th = fluxes(yy, p, fbx)["TH"]
        sel = t >= 24
        v[lo], v[hi] = float(np.min(th[sel])), float(np.max(th[sel]))
    # genotypes
    g = {k: equilibrium(params(k, p.dat_k, p), fb) for k in ("TG", "HET", "KO")}
    v["A35"] = g["KO"][EDA] / wt[EDA]
    v["A36"] = g["KO"][VDA]
    v["A37"] = 100 * (g["HET"][EDA] / wt[EDA] - 1)
    v["A38"] = 100 * (1 - g["HET"][VDA] / wt[VDA])
    v["A44"], v["A45"], v["A46"], v["A47"] = g["TG"][VDA], wt[VDA], g["HET"][VDA], g["KO"][VDA]
    # alpha-MT (archived protocol function; V_TH = 0 so feedback variants do not enter the dynamics)
    _, ev = decay(wt, p)
    v["A39"] = ev[1] * 60
    pko = params("KO", p.dat_k, p)
    _, ev = decay(g["KO"], pko)
    v["A40"] = ev[1] * 60
    # bolus: eda x10, half-life of the excess (feedback-aware; identical to archived decay() for default feedback)
    v["A41"] = bolus_half(wt, p, fb)
    v["A42"] = bolus_half(g["KO"], pko, fb)
    v["A43"] = v["A42"] / v["A41"]
    # Fig 11: fire 1 -> 3 at t = 1 h
    p3 = p._replace(fire=3 * p.fire)
    new = equilibrium(p3, fb, initial=wt)
    s = solve_ivp(derivative, (0, 60), wt, args=(p3, fb), method="BDF", rtol=1e-9, atol=1e-12,
                  dense_output=True)
    v["A48"] = s.sol(60 / SEC)[EDA] / wt[EDA]
    tt = np.linspace(0, 60, 600001)
    vv = s.sol(tt)[VDA]
    frac = (wt[VDA] - vv) / (wt[VDA] - new[VDA])
    v["A49"] = tt[np.argmax(frac >= 0.9)] if (wt[VDA] - new[VDA]) > 0 else float("nan")
    v["A50"] = 2 * 4 / 0.2
    v["A51"] = math.log(2) / p.loss_h
    v["A52"] = j["cda_loss"] < j["TH"]
    return v


def main():
    out = OUT / "ea"
    manifest(out, "ea_targets")
    v = compute()
    rows, npass = [], 0
    for t in TARGETS:
        val = v.get(t["id"])
        ok, rel = score(t["rule"], t["printed"], val)
        npass += ok
        rows.append((t["id"], t["location"], t["printed"], t["quantity"], t["rule"],
                     val if not isinstance(val, (bool, np.bool_)) else bool(val),
                     "" if rel is None else 100 * rel, "PASS" if ok else "FAIL", t["status"]))
    write_csv(out / "targets_scored.csv",
              ["id", "location", "printed", "quantity", "rule", "model", "rel_dev_pct", "result", "status"], rows)
    for r in rows:
        print(f"{r[0]} {r[7]:4s} printed={r[2]:>6} model={r[5]!s:>24.12} dev%={r[6] if r[6]=='' else round(r[6],3)!s:>9}  [{r[8]}]")
    print(f"PASS {npass}/{len(rows)}")


if __name__ == "__main__":
    main()
