"""E-B (cross-validation of one global release-amplitude factor), E-C (hypothesis
discrimination) and E-F (stimulation timing) for Best 2009 Figure 7 panels B, C, D.
Run from repository root:  python -m experiments.phase12.fig7
"""
import csv
import json

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from experiments.phase12.common import (BASE, EDA, CDA, HVA, GENO, OUT, PANELS, ROOT, SEC, derivative,
                                        equilibrium, fluxes, manifest, peak_metrics, pulse_trace, write_csv)

ORDER = ["TG", "WT", "HET", "KO"]


def readings():
    r = {}
    for row in csv.DictReader(open(ROOT / "evidence/figure_readings.csv")):
        s = row["series"]
        if s.startswith(("7B_", "7C_")):
            r[(s[1], s[3:])] = (float(row["read_value"]), float(row["y_units_per_pixel"]))
    dig = {(d["panel"], d["genotype"]): d for d in csv.DictReader(open(OUT / "digitize/fig7_digitized.csv"))}
    for g in ORDER:
        d = dig[("D", g)]
        r[("D", g)] = (float(d["apex_uM"]), float(d["uM_per_px"]))
    return r, dig


# ---------- H4: extracellular volume factor (wrapper derivative; archived model untouched)
def deriv_volume(t, y, p, ve):
    d = np.array(derivative(t, y, p))
    j = fluxes(y, p)
    d[EDA] += j["release"] * (1 / ve - 1)
    d[CDA] += j["DAT"] * (ve - 1)
    d[HVA] += j["CATAB"] * (ve - 1)
    return d


def eq_custom(f, p, y0):
    y = y0
    for _ in range(8):
        s = solve_ivp(f, (0, 144.), y, args=(p,), method="BDF", rtol=1e-9, atol=1e-12)
        y = s.y[:, -1]
        if np.max(np.abs(f(0, y, p))) < 1e-8:
            return y
    raise RuntimeError("custom equilibrium failed")


_EQ = {}


def model(panel, g, hyp="H0", theta=1.0, d_convention="primary"):
    F, km = PANELS[panel]["fire"], PANELS[panel]["km"]
    width, fire, gain, deriv = 0.3, F, 1.0, None
    if hyp == "H1":
        fire = theta * F
    elif hyp == "H2":
        width = theta * 0.3
    elif hyp == "H3":
        gain = theta
    elif hyp == "H5":
        km = theta * (8 if panel == "D" else 1)
    p = BASE._replace(dat_v=BASE.dat_v * GENO[g], dat_k=km)
    if hyp == "H4":
        deriv = lambda t, y, pp: deriv_volume(t, y, pp, theta)  # noqa: E731
    key = (panel, g, hyp, theta if hyp in ("H4", "H5") else None, d_convention)
    if key not in _EQ:
        if hyp == "H4":
            _EQ[key] = eq_custom(deriv, p, equilibrium(p))
        elif panel == "D" and d_convention == "secondary":
            _EQ[key] = equilibrium(p._replace(dat_k=0.2))
        else:
            _EQ[key] = equilibrium(p)
    y0 = _EQ[key]
    post = 250.0 if g == "KO" else 40.0
    t, y = pulse_trace(p, y0, fire, width, post, deriv=deriv)
    m = peak_metrics(t, y[EDA] * gain, y0[EDA] * gain)
    m["base"] = y0[EDA] * gain
    return m


def fit(hyp, lo, hi, target_reading):
    f = lambda th: model("B", "WT", hyp, th)["apex"] - target_reading  # noqa: E731
    grid = np.geomspace(lo, hi, 25)
    vals = [f(x) for x in grid]
    for a, b, fa, fb in zip(grid, grid[1:], vals, vals[1:]):
        if np.sign(fa) != np.sign(fb):
            return brentq(f, a, b, xtol=1e-10)
    return None


def orderings(pk):
    B = pk["B"]["TG"] > pk["B"]["WT"] > pk["B"]["HET"] > pk["B"]["KO"]
    C = pk["C"]["TG"] < pk["C"]["WT"] < pk["C"]["HET"] and pk["C"]["KO"] < min(pk["C"][g] for g in ("TG", "WT", "HET"))
    D = pk["D"]["WT"] > pk["D"]["TG"] and pk["D"]["WT"] > pk["D"]["HET"] and pk["D"]["KO"] < min(pk["D"][g] for g in ("TG", "WT", "HET"))
    return dict(B=B, C=C, D=D)


def main():
    out = OUT / "fig7"
    manifest(out, "fig7")
    R, dig = readings()
    heldout = [(p, g) for p in "BCD" for g in ORDER if (p, g) != ("B", "WT")]
    tol = {k: 0.05 * R[k][0] + 0.5 * R[k][1] for k in R}

    # ---------------- E-B and E-C
    ranges = {"H1": (0.05, 1.5), "H2": (0.05, 1.5), "H3": (0.05, 1.5), "H4": (0.3, 10.0), "H5": (0.005, 5.0)}
    names = {"H0": "printed protocol (no fit)", "H1": "release amplitude s", "H2": "pulse width w",
             "H3": "read-out gain g", "H4": "extracellular volume Ve", "H5": "DAT Km"}
    summary, peaks_rows, best_rms = {}, [], None
    for hyp in ["H0", "H1", "H2", "H3", "H4", "H5"]:
        theta = 1.0 if hyp == "H0" else fit(hyp, *ranges[hyp], R[("B", "WT")][0])
        if theta is None:
            summary[hyp] = dict(name=names[hyp], theta=None, note="no parameter value reproduces WT-B")
            print(hyp, "NO FIT")
            continue
        pk, ex = {}, {}
        for p in "BCD":
            pk[p], ex[p] = {}, {}
            for g in ORDER:
                m = model(p, g, hyp, theta)
                pk[p][g], ex[p][g] = m["apex"], m["excess"]
        passes, logs = 0, []
        for k in heldout:
            r = R[k][0]
            ok = abs(pk[k[0]][k[1]] - r) <= tol[k]
            passes += ok
            logs.append(np.log(pk[k[0]][k[1]] / r))
            peaks_rows.append((hyp, theta, k[0], k[1], r, tol[k], pk[k[0]][k[1]], ex[k[0]][k[1]],
                               100 * (pk[k[0]][k[1]] / r - 1), 100 * (ex[k[0]][k[1]] / r - 1), "PASS" if ok else "FAIL"))
        peaks_rows.append((hyp, theta, "B", "WT", R[("B", "WT")][0], tol[("B", "WT")], pk["B"]["WT"], ex["B"]["WT"],
                           100 * (pk["B"]["WT"] / R[("B", "WT")][0] - 1), "", "FITTED" if hyp != "H0" else
                           ("PASS" if abs(pk["B"]["WT"] - R[("B", "WT")][0]) <= tol[("B", "WT")] else "FAIL")))
        rms = float(np.sqrt(np.mean(np.square(logs))))
        summary[hyp] = dict(name=names[hyp], theta=theta, heldout_pass=int(passes), heldout_n=len(heldout),
                            rms_log=rms, orderings=orderings(pk))
        print(hyp, names[hyp], "theta=%.6f" % theta, "held-out pass %d/11" % passes, "rms_log %.4f" % rms,
              summary[hyp]["orderings"])
    fitted = {h: s for h, s in summary.items() if h != "H0" and s.get("theta") is not None}
    best = min(s["rms_log"] for s in fitted.values())
    for h, s in fitted.items():
        dis = (not all(s["orderings"].values())) or s["rms_log"] > 2 * best
        sup = (not dis) and s["heldout_pass"] >= 9
        s["verdict"] = "SUPPORTED (numerically sufficient)" if sup else ("DISFAVOURED" if dis else "NOT SUPPORTED")
    for h, s in summary.items():
        if s.get("theta") is None and h != "H0":
            s["verdict"] = "DISFAVOURED (cannot fit WT-B)"
    write_csv(out / "fig7_peaks_by_hypothesis.csv",
              ["hypothesis", "theta", "panel", "genotype", "reading_uM", "tolerance_uM", "model_abs_peak_uM",
               "model_excess_uM", "dev_abs_pct", "dev_excess_pct", "result"], peaks_rows)

    # E-B claim rule
    s1 = summary["H1"]
    eb_claim = s1["heldout_pass"] == 11 and all(s1["orderings"].values())
    # secondary D convention for H1
    dsec = {g: model("D", g, "H1", s1["theta"], "secondary")["apex"] for g in ORDER}
    # leave-one-in
    loi = []
    for k in R:
        p, g = k
        f = lambda th: model(p, g, "H1", th)["apex"] - R[k][0]  # noqa: E731
        try:
            th = brentq(f, 0.05, 2.0, xtol=1e-10)
        except ValueError:
            th = float("nan")
        loi.append((p, g, th))
        print("leave-one-in fit on", p, g, "s=%.5f" % th)
    nonko = np.array([th for p, g, th in loi if g != "KO"])
    cv = float(np.std(nonko, ddof=1) / np.mean(nonko))
    write_csv(out / "leave_one_in.csv", ["panel", "genotype", "s_fitted"], loi)

    # ---------------- E-F timing
    trow, dec_ratios = [], []
    for p in "BCD":
        for g in ORDER:
            d = dig[(p, g)]
            for label, hyp, th in (("printed", "H0", 1.0), ("s-scaled", "H1", s1["theta"])):
                m = model(p, g, hyp, th)
                rr = float(d["rise_axis_units"]) / m["t_peak"]
                dr = float(d["decay_half_axis_units"]) / m["decay_half"]
                trow.append((p, g, label, float(d["rise_axis_units"]), m["t_peak"], rr,
                             float(d["decay_half_axis_units"]), m["decay_half"], dr, float(d["axis_units_per_px"])))
                if label == "s-scaled":
                    dec_ratios.append(dr)
    k = float(np.exp(np.mean(np.log(dec_ratios))))
    within = lambda c: sum(abs(r / c - 1) <= 0.30 for r in dec_ratios)  # noqa: E731
    timing = dict(k_geometric_mean_decay=k, n_within_30pct_of_k=int(within(k)),
                  HT10=bool(10 / 1.3 <= k <= 13 and within(k) >= 10),
                  HT1=bool(1 / 1.3 <= k <= 1.3 and within(k) >= 10),
                  n_within_30pct_of_10=int(within(10.0)), n_within_30pct_of_1=int(within(1.0)))
    write_csv(out / "fig7_timing.csv", ["panel", "genotype", "model_variant", "axis_rise_units", "model_rise_s",
                                        "rise_ratio", "axis_decay_half_units", "model_decay_half_s",
                                        "decay_ratio", "axis_units_per_px"], trow)
    res = dict(hypotheses=summary, EB=dict(s=s1["theta"], heldout_pass=s1["heldout_pass"], orderings=s1["orderings"],
                                           claim_all_peaks_accepted=eb_claim, leave_one_in_cv_nonKO=cv,
                                           stability_criterion_cv_lt_5pct=cv < 0.05,
                                           D_secondary_convention_peaks=dsec),
               EF=timing)
    (out / "fig7_summary.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))
    for r_ in trow:
        print("timing %s %-3s %-8s rise %.2f/%.4fs=%.1f  decay %.2f/%.4fs=%.2f" % (r_[0], r_[1], r_[2], r_[3], r_[4], r_[5], r_[6], r_[7], r_[8]))


if __name__ == "__main__":
    main()
