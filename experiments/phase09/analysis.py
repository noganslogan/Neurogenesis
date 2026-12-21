"""Finite differences and design-envelope propagation. No parameter fitting."""

import traceback
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import spearmanr
from .common import Model, REGIONS, SUSTAIN, folder, archive, save, FLUX

KEYS = "th regen dbh vm leak alpha tau_n kn kx net dat d_th_v d_mat_v d_leak d2 d_dat_k activation density_d density_n".split()
OBS = "ed en vd vn peak_d peak_n late_d late_n end_d end_n".split()


def metrics(m, a):
    y = a.states
    j = a.cumulative

    def recovery(k):
        outside = np.flatnonzero(abs(y[59:, k] / y[0, k] - 1) > 0.05)
        i = outside[-1] + 1 if outside.size else 0
        return None if i >= len(y) - 59 else round(a.seconds[59 + i] - 900, 5)

    v = [
        y[0, 11],
        y[0, 8],
        y[0, 17],
        y[0, 6],
        max(y[:60, 11]),
        max(y[:60, 8]),
        (j[59, 17] - j[49, 17]) * 12,
        (j[59, 8] - j[49, 8]) * 12,
        y[-1, 17],
        y[-1, 6],
    ]
    return dict(zip(OBS, v)) | dict(
        on_d=a.rates[0, 17],
        on_n=a.rates[0, 8],
        rest_ratio=v[0] / v[1],
        coord=np.mean(np.log(y[1:31, 11] / y[1:31, 8] / (v[0] / v[1]))),
        recovery_d_s=recovery(17),
        recovery_n_s=recovery(6),
        delta_d=y[59, 11] - v[0],
        delta_n=y[59, 8] - v[1],
        budget=max(abs(a.balance)),
        minimum=y.min(),
        drive_totals=dict(zip(FLUX, j[59])),
    )


def execute(job):
    key, reg, p, acute = job
    try:
        m = Model(reg, p)
        x = Model(reg).equilibrium() if acute else m.equilibrium()
        a = m.simulate(SUSTAIN, initial=x)
        row = dict(
            parameters=p,
            acute=acute,
            residual=max(abs(m.rhs(0, x))) if not acute else None,
        )
        return key, row | metrics(m, a), a
    except Exception:
        return key, dict(parameters=p, error=traceback.format_exc()), None


def batch(out, reg, jobs, prefix):
    records = {}
    with ProcessPoolExecutor(4) as pool:
        traces = {}
        for key, row, trace in pool.map(execute, jobs):
            records[key] = row
            if trace is None:
                print(reg, key, row)
            else:
                traces[key] = trace
            if len(traces) == 6:
                archive(out / f"{reg}_{prefix}_{len(records)}", traces)
                traces = {}
        if traces:
            archive(out / f"{reg}_{prefix}_last", traces)
    save(out / f"{reg}_{prefix}.json", records)
    print(
        reg,
        prefix,
        len(records),
        "failed",
        sum("error" in r for r in records.values()),
        flush=True,
    )
    return records


def main():
    out = folder()
    rng = np.random.default_rng(190926)
    p = Model().p

    def inputs(z):
        return {k: p[k] * np.exp(v) for k, v in zip(KEYS, z)}

    mask = np.eye(len(KEYS)) * 0.01
    jobs = [
        (k + str(s), "pfc", inputs(s * m), False)
        for k, m in zip(KEYS, mask)
        for s in [-1, 1]
    ]
    local = batch(out, "pfc", jobs, "local")

    def obs(r):
        return np.array([r[k] for k in OBS])

    J = np.column_stack(
        [np.log(obs(local[k + "1"]) / obs(local[k + "-1"])) / 0.02 for k in KEYS]
    )
    sv = {}
    for n in (2, 4, len(OBS)):
        sigma = np.linalg.svd(J[:n], compute_uv=False)
        sv[n] = dict(s=sigma, rank=int(sum(sigma > sigma[0] * 1e-5)))
    save(out / "sensitivity.json", dict(inputs=KEYS, outputs=OBS, jacobian=J, svd=sv))
    print("SVD", sv)
    z = rng.uniform(-np.log(2), np.log(2), (48, len(KEYS)))
    for reg in REGIONS:
        r = batch(
            out,
            reg,
            [(str(i), reg, inputs(x), False) for i, x in enumerate(z)],
            "global",
        )
        ok = [i for i in range(len(z)) if "error" not in r[str(i)]]
        y = np.array([obs(r[str(i)]) for i in ok])
        s = spearmanr(z[ok], y).statistic
        save(
            out / f"{reg}_propagation.json",
            dict(
                inputs=KEYS,
                outputs=OBS,
                valid=ok,
                quantiles_05_50_95=np.quantile(y, [0.05, 0.5, 0.95], axis=0),
                spearman=s[: len(KEYS), len(KEYS) :],
            ),
        )
        print(reg, "max budget", max(r[str(i)]["budget"] for i in ok))


if __name__ == "__main__":
    main()
