"""Score prior-aware external challenges, without fitting."""

import numpy as np
from .common import Model, REGIONS, archive, folder, save


def score(r):
    p, s = r["pfc"], r["striatum"]
    close = lambda x: abs(x - 1) <= 0.05
    return dict(
        B1=min(p["net"]) > 1.05 and close(s["net"][0]),
        B2=s["dat"][0] > 1.05,
        B3=p["dbh"][0] > 1.05,
        B4=p["alpha_high"] < 0.95 and p["alpha_off"] > 1.05,
        B5=s["d2_off"] > 1.05,
        B6=s["dopa"][0] > 1,
        B7=min(p["lc"] + s["lc"][1:]) > 1.05
        and close(s["lc"][0])
        and all(map(close, p["recovery"])),
        B8=abs(s["wt_nm"] - 6.95) <= 1.02
        and 1.411806 <= s["het_e"] <= 2.098986
        and 0.4 <= s["het_release"] <= 0.6,
        B9=p["lc10"][1] > p["lc"][1] > 1,
    )


def main():
    out = folder()
    data = {}
    for region in REGIONS:
        m = Model(region)
        x = m.equilibrium()
        r = data[region] = {"wt_nm": x[11] * 1000}
        traces = {}
        for label, par in [
            ("net", dict(net_i=1)),
            ("dat", dict(dat_i=1)),
            ("dbh", dict(dbh=20)),
            ("dopa", dict(dopa=10)),
            ("lc", {}),
            ("lc10", {}),
        ]:
            drive = {"lc": 5, "lc10": 10}.get(label, 1)
            a = traces[label] = m.changed(**par).simulate(
                [(1200, 1, drive, 24), (1200, 1, 1, 24)], initial=x
            )
            r[label] = [
                np.trapezoid(a[k][:25], a.seconds[:25]) / 1200 / a[k][0]
                for k in ("eda", "ene")
            ]
            if label == "lc":
                r["recovery"] = [a[k][-1] / a[k][0] for k in ("eda", "ene")]
        for label, par, idx in [
            ("alpha_high", dict(alpha=4), 8),
            ("alpha_off", dict(alpha=0), 8),
            ("d2_off", dict(d2=0, d_auto=0), 17),
            ("het_release", dict(dat=9 / 16), 17),
        ]:
            arm = m.changed(**par)
            y = arm.equilibrium() if label == "het_release" else x
            a = traces[label] = arm.simulate([(0.3, 25, 25, 6)], initial=y)
            r[label] = a.rates[0, idx] / m.evaluate(x, (25, 25))[1][idx]
            if label == "het_release":
                r["het_e"] = y[11] / x[11]
        archive(out / region, traces)
    save(out / "observations.json", data)
    save(out / "scores.json", score(data))
    print(data, score(data))


if __name__ == "__main__":
    main()
