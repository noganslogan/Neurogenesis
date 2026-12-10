"""E-E: structural ablation, single-parameter diagnostic power and local identifiability.
Run from repository root:  python -m experiments.phase12.ee_ablation
"""
import json

import numpy as np

from experiments.phase12.common import BASE, EDA, GENO, OUT, Feedback, derivative, manifest, peak_metrics, pulse_trace, write_csv
from experiments.phase12.ea_targets import TARGETS, compute, score
from neurogenesis.model import equilibrium

S_EB = 0.5589387850940006  # frozen from E-B (results/phase-1.2/fig7/fig7_summary.json)
READ = {("B", "TG"): 3.1527777777777777, ("B", "WT"): 2.736111111111111, ("B", "HET"): 2.138888888888889,
        ("B", "KO"): 0.5, ("C", "TG"): 0.12049180327868853, ("C", "WT"): 0.13852459016393442,
        ("C", "HET"): 0.15081967213114753, ("C", "KO"): 0.047540983606557376}
PX = {"B": 0.013888888888888888, "C": 0.000819672131147541}
SCORED = [t for t in TARGETS if t["rule"] != "Q"]

VARIANTS = {
    "reference": (BASE, Feedback()),
    "a_no_autoreceptors": (BASE, Feedback(autoreceptors=False)),
    "b_no_product_inhibition": (BASE, Feedback(th_ki_c=110e6)),
    "c_substrate_factor_fixed_WT": (BASE, Feedback(fixed_substrate_factor=0.31361271323331436)),
    "d_substrate_factor_1_prose": (BASE, Feedback(fixed_substrate_factor=1.0)),
    "e_K_TH_bh4_13": (BASE._replace(th_k4=13.0), Feedback()),
    "f_NADPH_NADP_50_50": (BASE._replace(nadph=50.0, nadp=50.0), Feedback()),
    "g_no_extracellular_catabolism": (BASE._replace(cat_v=0.0), Feedback()),
    "h_linear_DAT_same_slope": (BASE._replace(dat_k=1e6, dat_v=BASE.dat_v / BASE.dat_k * 1e6), Feedback()),
    "i_no_tyrosine_pool": (BASE._replace(pool_in=0.0, pool_out=0.0, loss_p=0.0), Feedback()),
}


def fig7_scores(p, fb):
    res = {}
    for (panel, g), r in READ.items():
        fire = 900.0 if panel == "B" else 90.0
        pp = p._replace(dat_v=p.dat_v * GENO[g])
        y0 = equilibrium(pp, fb)
        t, y = pulse_trace(pp, y0, S_EB * fire, 0.3, 250 if g == "KO" else 40,
                           deriv=lambda tt, yy, q: derivative(tt, yy, q, fb))
        m = peak_metrics(t, y[EDA], y0[EDA])
        res[(panel, g)] = (m["apex"], abs(m["apex"] - r) <= 0.05 * r + 0.5 * PX[panel])
    return res


def target_pass(v):
    return {t["id"]: score(t["rule"], t["printed"], v[t["id"]])[0] for t in SCORED}


def main():
    out = OUT / "ee"
    manifest(out, "ee_ablation", {"s_EB": S_EB})
    # ---- ablation matrix
    rows, summary = [], {}
    ref_pass = None
    for name, (p, fb) in VARIANTS.items():
        try:
            v = compute(p, fb)
            tp = target_pass(v)
        except Exception as exc:  # preserve failures
            print(name, "COMPUTE FAILED", exc)
            summary[name] = dict(error=str(exc))
            continue
        f7 = fig7_scores(p, fb)
        if name == "reference":
            ref_pass = tp
        lost = [k for k in tp if ref_pass[k] and not tp[k]]
        summary[name] = dict(targets_pass=sum(tp.values()), targets_n=len(tp), lost_vs_reference=lost,
                             fig7_BC_pass=sum(x[1] for x in f7.values()))
        for t in SCORED:
            rows.append((name, t["id"], t["quantity"], t["printed"], v[t["id"]], "PASS" if tp[t["id"]] else "FAIL"))
        for k, (pk, ok) in f7.items():
            rows.append((name, f"F7{k[0]}_{k[1]}", "Fig 7 abs peak with frozen s", READ[k], pk, "PASS" if ok else "FAIL"))
        print("%-32s targets %d/%d  Fig7 B/C %d/8  lost: %s" % (name, summary[name]["targets_pass"], len(tp),
                                                                 summary[name]["fig7_BC_pass"], ",".join(lost)))
    write_csv(out / "ablation_matrix.csv", ["variant", "target", "quantity", "printed", "model", "result"], rows)

    # ---- single-parameter diagnostic power (x0.9, x1.1)
    drows = []
    for name in BASE._fields:
        for m in (0.9, 1.1):
            p = BASE._replace(**{name: getattr(BASE, name) * m})
            try:
                tp = target_pass(compute(p))
                lost = [k for k in tp if ref_pass[k] and not tp[k]]
            except Exception as exc:
                lost = ["COMPUTE_FAILED:" + str(exc)[:40]]
            drows.append((name, m, len(lost), ";".join(lost)))
        print("param %-10s lost x0.9: %2d  x1.1: %2d" % (name, drows[-2][2], drows[-1][2]))
    write_csv(out / "diagnostic_power.csv", ["parameter", "multiplier", "n_targets_lost", "targets_lost"], drows)
    insensitive = sorted({r[0] for r in drows} - {r[0] for r in drows if r[2] > 0})

    # ---- local identifiability (log-log Jacobian over continuous, parameter-dependent targets)
    v0 = compute()
    ids = [t["id"] for t in SCORED if isinstance(v0[t["id"]], float) and v0[t["id"]] > 0]
    h = 1e-3
    J = []
    for name in BASE._fields:
        x0 = getattr(BASE, name)
        vp = compute(BASE._replace(**{name: x0 * np.exp(h)}))
        vm = compute(BASE._replace(**{name: x0 * np.exp(-h)}))
        J.append([(np.log(vp[i]) - np.log(vm[i])) / (2 * h) for i in ids])
    J = np.array(J).T  # targets x params
    keep = [i for i, row in enumerate(J) if np.any(np.abs(row) > 1e-9)]
    Jk = J[keep]
    sv = np.linalg.svd(Jk, compute_uv=False)
    rank = int(np.sum(sv > 1e-3 * sv[0]))
    np.savetxt(out / "jacobian_loglog.csv", Jk, delimiter=",", header=",".join(BASE._fields))
    write_csv(out / "singular_values.csv", ["index", "singular_value", "relative"],
              [(i, s, s / sv[0]) for i, s in enumerate(sv)])
    summary["_diagnostic"] = dict(params_insensitive_all_targets_pm10pct=insensitive,
                                  n_insensitive=len(insensitive),
                                  jacobian_rows_parameter_dependent=len(keep), jacobian_cols=len(BASE._fields),
                                  numerical_rank_rel_1e3=rank, null_directions=len(BASE._fields) - rank,
                                  target_ids=[ids[i] for i in keep])
    (out / "ee_summary.json").write_text(json.dumps(summary, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    print(json.dumps(summary["_diagnostic"], indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    main()
