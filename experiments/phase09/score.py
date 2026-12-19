import json
import sys
import numpy as np
from .common import REGIONS, folder, save


def score(rows, initial, regional):
    def ratio(k, q, base="wt"):
        return rows[k][q] / rows[base][q]

    def late(k):
        return np.array([ratio(k, q) for q in ("late_d", "late_n")])

    def rest(k):
        return np.array([ratio(k, q) for q in ("ed", "en")])

    values = {}

    def add(n, ok, *v):
        values["H" + str(n)] = {"met": bool(ok), "values": list(v)}

    r = rest("act_off")
    a = late("act_off")
    add(1, max(abs(r - 1)) <= 0.05 and max(abs(a - 1)) >= 0.2, r, a)
    r = rest("dbh_low")
    add(2, r[0] >= 1.1 and r[1] <= 0.9, r)
    a, b, c = late("th_mild"), late("vm_mild"), late("mild")
    interaction = a + b - c - 1
    add(
        3,
        any((abs(a - 1) <= 0.15) & (abs(b - 1) <= 0.15) & (interaction >= 0.05)),
        a,
        b,
        c,
        interaction,
    )
    z = ratio("dbh_no_core", "ed", "no_core")
    add(4, abs(r[0] - 1) >= 0.1 and abs(z - 1) <= 0.5 * abs(r[0] - 1), r[0], z)
    q = ratio("net", "peak_d")
    add(5, abs(q - 1) >= 0.2, q)
    a = late("th_half")
    add(6, abs(a[0] - a[1]) >= 0.1, a)
    d = rows["lags"]["coord"] - rows["wt"]["coord"]
    add(7, abs(d) >= 0.2, d)
    d = max(abs(initial["turnover"] - initial["wt"]))
    v = ratio("turnover", "late_d")
    add(8, d <= 1e-6 and abs(v - 1) >= 0.1, d, v)
    if "restore" in rows:
        r = rest("restore")
        add(9, abs(r[0] - 1) <= 0.01 and abs(r[1] - 1) >= 0.2, r)
    else:
        add(9, False, "unbracketed")
    add(10, abs(regional[0] - regional[1]) >= 0.2, regional)
    if "compensate" in rows:
        r = rest("compensate")
        d = ratio("compensate", "late_d")
        add(11, abs(r[0] - 1) <= 0.01 and abs(r[1] - 1) <= 0.05 and d <= 0.8, r, d)
    else:
        add(11, False, "unbracketed")
    a, b = ratio("dat", "late_d"), ratio("dat_offroutes", "late_d", "uncoupled")
    add(12, abs(a - b) >= 0.1, a, b)
    return values


def load(path, reg):
    r = {}
    for part in ["single", "combined"]:
        r.update(json.loads((path / f"{reg}_{part}.json").read_text()))
    if any("error" in v for v in r.values()):
        raise ValueError("numerical failure, review before scoring")
    return r


def main():
    out = folder()
    path = out.parent / sys.argv[2]
    data = {reg: load(path, reg) for reg in REGIONS}
    regional = [r["net"]["peak_d"] / r["wt"]["peak_d"] for r in data.values()]
    for reg, r in data.items():
        initial = {}
        for file in path.glob(reg + "_*.npz"):
            with np.load(file) as f:
                for k in ("turnover", "wt"):
                    if k in f:
                        initial[k] = f[k][0, 3:25]
        v = score(r, initial, regional)
        save(out / (reg + ".json"), v)
        for k, row in v.items():
            print(reg, k, row["met"], row["values"])


if __name__ == "__main__":
    main()
