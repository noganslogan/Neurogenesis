"""Post hoc pathway tests. Never used for prospective scores."""

import json
import traceback
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .common import Model, REGIONS, SUSTAIN, folder, archive, save
from .analysis import metrics
from .atlas import OFF, combinations
from neurogenesis_ca import REGIONS as CFG


class Diversion(Model):
    """Keep NET competition and clearance, send captured DA to product immediately."""

    def evaluate(self, y, drive=(1.0, 1.0)):
        dy, j = super().evaluate(y, drive)
        dy[3] -= j[9] / self.N
        dy[7] += j[9] / self.N
        j[11] += j[9]
        return dy, j


class Saturable(Model):
    """Matched at V=0.4 cytosol-equivalent uM. Design sensitivity only."""

    def evaluate(self, y, drive=(1.0, 1.0)):
        dy, j = super().evaluate(y, drive)
        delta = j[4] * (0.8 / (0.4 + y[4]) - 1)
        dy[4] -= delta / self.N
        dy[6] += delta / self.N
        j[4] += delta
        return dy, j


def simulate(job):
    label, reg, cls, opts, strict = job
    try:
        m = cls(reg, opts)
        opt = dict(method="Radau", rtol=2e-10, atol=2e-13) if strict else {}
        y = m.equilibrium(method=opt.get("method", "LSODA"))
        a = m.simulate(SUSTAIN, initial=y, **opt)
        r = metrics(m, a)
        j = a.rates[0]
        r.update(
            region=reg,
            model=cls.__name__,
            parameters=opts,
            strict=strict,
            imported_fraction=j[9] / (j[9] + j[1]),
            residual=max(abs(m.rhs(0, y))),
        )
        # Host and extracellular live budgets over drive independently of total check.
        f = r["drive_totals"]
        end = a.states[59]
        r["D_error"] = m.D * sum((end - y)[16:18]) - (
            f["aadc_d"] + f["dat_da"] - f["rel_d"] - f["loss_d"]
        )
        r["N_error"] = m.N * sum((end - y)[3:7]) - (
            f["aadc_n"]
            + f["net_da"]
            + f["net_ne"]
            - f["rel_cross"]
            - f["rel_ne"]
            - f["loss_n"]
        )
        r["E_error"] = m.E * (r["delta_d"] + r["delta_n"]) - (
            f["rel_d"]
            + f["rel_cross"]
            + f["rel_ne"]
            - f["net_da"]
            - f["net_ne"]
            - f["dat_da"]
            - f["dat_ne"]
            - f["escape_d"]
            - f["escape_n"]
            - f["cat_d"]
        )
        return label, r, a
    except Exception:
        return label, dict(error=traceback.format_exc()), None


def main():
    out = folder()
    source = out.parent / "analysis"
    for reg in REGIONS:
        variants = {
            "reference": (Model, {}, reg),
            "dispose": (Diversion, {}, reg),
            "saturate": (Saturable, {}, reg),
            "no_core": (Model, dict(corelease=0), reg),
            "no_cross": (Model, dict(cross=0), reg),
            "off": (Model, OFF, reg),
            "affinity": (Model, dict(kx=0.02), reg),
            "density": (Model, dict(density_n=90 if reg == "striatum" else 0.5), reg),
            "partition": (
                Model,
                {},
                CFG[reg] | dict(dat_share=0.45 if reg == "pfc" else 0.76),
            ),
            "no_feedback": (Model, dict(alpha=0, d2=0, d_auto=0), reg),
        }
        tasks = []
        for name, (cls, par, config) in variants.items():
            for k, p in [
                ("wt", {}),
                ("dat", dict(dat=0.5)),
                ("net", dict(net=0.5)),
                ("th", dict(th=20, d_th_v=62.5)),
            ]:
                tasks.append(
                    (name + "_" + k, config, cls, par | p, name in ["reference", "off"])
                )
        pairs, _ = combinations(Model(reg))
        for k in ("turnover", "compensate"):
            tasks.append((k, reg, Model, pairs[k], True))
        if reg == "pfc":
            samples = json.loads((source / "pfc_global.json").read_text())
            for i in range(12):
                p = samples[str(i)]["parameters"]
                for label, more in [
                    ("dat", dict(dat=p["dat"] / 2)),
                    ("off", OFF),
                    ("off_dat", OFF | dict(dat=p["dat"] / 2)),
                    ("net", dict(net=p["net"] / 2)),
                    ("th", dict(th=p["th"] / 2, d_th_v=p["d_th_v"] / 2)),
                ]:
                    tasks.append((f"draw{i}_" + label, reg, Model, p | more, False))
        traces = {}
        rows = {}
        with ProcessPoolExecutor(4) as pool:
            for k, v, a in pool.map(simulate, tasks):
                rows[k] = v
                if a is None:
                    print(k, v)
                    continue
                traces[k] = a
                if len(traces) == 6:
                    archive(out / f"{reg}_{len(rows)}", traces)
                    traces = {}
        if traces:
            archive(out / (reg + "_last"), traces)
        save(out / (reg + ".json"), rows)
        print(reg, len(rows), "failures", sum("error" in v for v in rows.values()))
        print(
            "component budget max",
            max(
                abs(r[k])
                for r in rows.values()
                if "error" not in r
                for k in ("D_error", "N_error", "E_error")
            ),
        )
        for name in variants:
            w, d, n, h = [rows[name + "_" + k] for k in ("wt", "dat", "net", "th")]
            if any("error" in r for r in [w, d, n, h]):
                continue
            print(
                name,
                "base late D, half DAT ratio, half NET peak D ratio, half NET rest N ratio, half TH late D/N ratios",
                *(
                    round(x, 5)
                    for x in [
                        w["late_d"],
                        d["late_d"] / w["late_d"],
                        n["peak_d"] / w["peak_d"],
                        n["en"] / w["en"],
                        h["late_d"] / w["late_d"],
                        h["late_n"] / w["late_n"],
                    ]
                ),
            )
        if reg == "pfc":
            ratios = []
            for i in range(12):
                w = samples[str(i)]
                d, o, b, n, h = [
                    rows[f"draw{i}_" + k]
                    for k in ("dat", "off", "off_dat", "net", "th")
                ]
                if any("error" in r for r in [d, o, b, n, h]):
                    continue
                ratios.append(
                    [
                        n["peak_d"] / w["peak_d"] - 1,
                        h["late_n"] / w["late_n"] - h["late_d"] / w["late_d"],
                        d["late_d"] / w["late_d"] - b["late_d"] / o["late_d"],
                    ]
                )
            print(
                "paired H5,H6,H12 sign-specific counts",
                np.sum(np.array(ratios) >= [0.2, 0.1, 0.1], axis=0),
            )
            save(out / "paired.json", ratios)


if __name__ == "__main__":
    main()
