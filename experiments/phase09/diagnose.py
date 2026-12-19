"""Post-score residual checks. No parameter updates."""

import numpy as np
from .common import Model, REGIONS, folder, archive


def main():
    out = folder()
    for reg in REGIONS:
        m = Model(reg)
        x = m.equilibrium("Radau")
        _, j = m.evaluate(x)
        print(
            reg,
            "eD nM",
            1000 * x[11],
            "release D, cross, uptake DAT, NET, cat, escape",
            j[[17, 7, 18, 9, 21, 22]],
            "D2 occupancy term",
            m.p["d2"] * x[20] / m.dp.auto_ref,
        )
        print("VDA, VNE, N ves DA fraction", x[17], x[6], x[4] / (x[4] + x[6]))
        if reg == "striatum":
            y = x.copy()
            y[11] = 0.00695
            _, k = m.evaluate(y)
            print(
                "tissue flux needed at target",
                sum(k[[18, 9, 21, 22]]),
                "multiple of intact source",
                sum(k[[18, 9, 21, 22]]) / sum(j[[17, 7]]),
            )
        traces = {}
        for label, arm, u in [("dbh", m.changed(dbh=20), 1), ("lc", m, 5)]:
            a = traces[label] = arm.simulate(
                [(1200, 1, u, 240), (1200, 1, 1, 240)],
                initial=x,
                method="Radau",
                rtol=1e-10,
                atol=1e-13,
            )
            print(
                label,
                "ratios mean, recovery",
                [
                    (
                        np.trapezoid(a[q][:241], a.seconds[:241]) / 1200 / a[q][0],
                        a[q][-1] / a[q][0],
                    )
                    for q in ["eda", "ene", "vne_n", "vda_n", "dbh", "rel_cross"]
                ],
                "budget",
                max(abs(a.balance)),
            )
            for i in [0, 1, 12, 240, 480]:
                print(i, a.seconds[i], a.rates[i, [4, 7, 8, 9, 10, 17, 18]])
        for key, a in traces.items():
            archive(out / (reg + key), {key: a})


if __name__ == "__main__":
    main()
