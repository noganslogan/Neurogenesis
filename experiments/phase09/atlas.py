"""Execute isolated perturbations before combinations, then score separately."""

from scipy.optimize import brentq
from .common import Model, REGIONS, folder, save, archive
from .analysis import batch

OFF = dict(corelease=0, cross=0, dn=0)
SCHEDULES = {
    "single": [(0.3, 900, 900, 30), (60, 1, 1, 30)],
    "short": [(0.1, 90, 90, 4), (0.9, 1, 1, 4)] * 10,
    "spaced": ([(10, 30, 30, 10), (120, 1, 1, 12)] * 3) + [(900, 1, 1, 15)],
    "variable": [
        (20, u, v, 10) for u, v in [(2, 5), (10, 5), (30, 30), (5, 10), (5, 2), (1, 1)]
    ],
    "d_only": [(120, 25, 1, 60), (600, 1, 1, 20)],
    "n_only": [(120, 1, 25, 60), (600, 1, 1, 20)],
}


def isolated(p):
    result = {
        "wt": {},
        "th_half": dict(th=p["th"] / 2, d_th_v=p["d_th_v"] / 2),
        "th_mild": dict(th=p["th"] * 0.85, d_th_v=p["d_th_v"] * 0.85),
        "vm_mild": dict(vm=p["vm"] * 0.85, d_mat_v=p["d_mat_v"] * 0.85),
        "dbh_low": dict(dbh=p["dbh"] * 0.1),
        "act_off": dict(activation=0),
        "lags": dict(tau_n=20, tau_d=20),
        "no_core": dict(corelease=0),
        "no_cross": dict(cross=0),
        "uncoupled": OFF,
        "dat_ne": dict(dn=1),
        "synth_alpha": dict(n_auto=1),
        "no_d2": dict(d2=0, d_auto=0),
        "no_alpha": dict(alpha=0),
        "het": dict(dat=9 / 16),
        "iron_proxy": dict(dat=0.7),
        "dat_compete": dict(dat_i=1),
        "net_compete": dict(net_i=1),
    }
    for k in (
        "th bh regen aadc tyr d_th_v d_drr_f d_aadc_v d_blood dbh copper asc local "
        "net dat alpha d2 d_auto acid vm d_mat_v fire d_fire corelease"
    ).split():
        result[k] = {k: p[k] * 0.5}
    for k in "tau_n tau_d tau_th leak d_leak kx kn d_dat_k".split():
        result[k] = {k: p[k] * 2}
    return result


def combinations(m):
    x = m.equilibrium()
    _, j = m.evaluate(x)
    iso = isolated(m.p)
    result = {
        "turnover": dict(
            d_mat_v=m.dp.mat_v * 2, d_leak=m.dp.leak + j[15] / (m.D * x[17])
        ),
        "mild": iso["vm_mild"] | iso["th_mild"],
        "dbh_no_core": iso["dbh_low"] | iso["no_core"],
        "dat_offroutes": iso["dat"] | OFF,
        "th_dat": iso["d_th_v"] | iso["dat"],
        "het_offroutes": iso["het"] | OFF,
        "iron_offroutes": iso["iron_proxy"] | OFF,
        "th_offroutes": iso["d_th_v"] | OFF,
        "th_dat_offroutes": iso["d_th_v"] | iso["dat"] | OFF,
    }
    roots = {}
    for name, base, key, bounds in [
        ("restore", iso["dbh_low"], "dat", (0.01, 100)),
        ("compensate", iso["dat"], "d_fire", (0.001, 20)),
    ]:
        path = roots[name] = []

        def residual(z):
            v = m.changed(**base, **{key: z}).equilibrium()[11] / x[11] - 1
            path.append((z, v))
            return v

        if residual(bounds[0]) * residual(bounds[1]) <= 0:
            result[name] = base | {key: brentq(residual, *bounds)}
    return result, roots


def main():
    out = folder()
    for reg in REGIONS:
        m = Model(reg)
        singles = isolated(m.p)
        jobs = [(k, reg, p, False) for k, p in singles.items()]
        jobs.extend(
            ("acute_" + k, reg, singles[k], True)
            for k in [
                "th_half",
                "dat",
                "net",
                "dbh_low",
                "iron_proxy",
                "dat_compete",
                "net_compete",
            ]
        )
        batch(out, reg, jobs, "single")
        x = m.equilibrium()
        archive(
            out / (reg + "_protocols"),
            {k: m.simulate(v, initial=x) for k, v in SCHEDULES.items()},
        )
    for reg in REGIONS:
        pairs, roots = combinations(Model(reg))
        save(out / (reg + "_roots.json"), roots)
        batch(out, reg, [(k, reg, p, False) for k, p in pairs.items()], "combined")


if __name__ == "__main__":
    main()
