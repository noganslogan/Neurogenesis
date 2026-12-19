"""Post hoc source attribution and observation-grid resolution checks."""

import numpy as np
from .common import Model, REGIONS, folder, archive, save, SUSTAIN
from .analysis import metrics


class Split(Model):
    def __init__(self, reg, fraction, p):
        super().__init__(reg, p)
        self.fraction = fraction

    def evaluate(self, y, drive=(1.0, 1.0)):
        dy, j = super().evaluate(y, drive)
        q = (1 - self.fraction) * j[9]
        dy[3] -= q / self.N
        dy[7] += q / self.N
        j[11] += q
        return dy, j


def source(j, fraction):
    """Steady mixing with D AADC labeled and N AADC unlabeled. No isotope effect."""
    d, n, u, v, r, c = j[14], j[1], j[18], fraction * j[9], j[17], j[7]
    return np.linalg.solve([[d + u, 0, -u], [0, n + v, -v], [-r, -c, r + c]], [d, 0, 0])


def main():
    out = folder()
    for reg in REGIONS:
        for k in ["wt", "net"]:
            m = Model(reg, dict(net=0.5 if k == "net" else 1))
            a = m.simulate([(3, 25, 25, 600)], method="Radau", rtol=1e-10, atol=1e-13)
            print(
                reg,
                k,
                "dense onset max",
                max(a["eda"]),
                "s",
                a.seconds[np.argmax(a["eda"])],
            )
            archive(out / (reg + "_" + k), {k: a})
        results = {}
        for f in [0, 0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 1]:
            traces = {}
            rows = {}
            for k, p in [
                ("wt", {}),
                ("low", dict(th=20, d_th_v=62.5)),
                ("slow", dict(dbh=20)),
                ("slow_low", dict(th=20, d_th_v=62.5, dbh=20)),
            ]:
                m = Split(reg, f, p)
                x = m.equilibrium()
                a = traces[k] = m.simulate(SUSTAIN, initial=x)
                rows[k] = dict(source=source(a.rates[0], f), **metrics(m, a))
            archive(out / (reg + str(f)), traces)
            results[f] = rows
            print(
                reg,
                f,
                "D-origin fraction in NE",
                round(rows["wt"]["source"][1], 5),
                "late NE ratio after TH cut, default and slow DBH",
                round(rows["low"]["late_n"] / rows["wt"]["late_n"], 5),
                round(rows["slow_low"]["late_n"] / rows["slow"]["late_n"], 5),
            )
        save(out / (reg + ".json"), results)


if __name__ == "__main__":
    main()
