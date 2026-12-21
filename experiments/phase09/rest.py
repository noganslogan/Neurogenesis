"""Descriptive only. No criterion or refit, added after frozen scores."""
import csv
from .common import Model
from neurogenesis_ca.central import DATA


def main():
    m = Model("pfc")
    x = m.equilibrium()
    y = x.copy()
    with (DATA / "posthoc_rest.tsv").open() as fp:
        for row in csv.DictReader(fp, delimiter="\t"):
            idx = m.names.index(row["transmitter"])
            y[idx] = float(row["nM"]) / 1000
            print(row["transmitter"], "predicted nM, reported nM, ratio",
                  x[idx] * 1000, y[idx] * 1000, x[idx] / y[idx])
    _, j = m.evaluate(y)
    print("fixed resting release, clearance/source at reported concentrations",
          (j[9] + j[18] + j[21] + j[22]) / (j[7] + j[17]), (j[10] + j[12] + j[19]) / j[8])


if __name__ == "__main__":
    main()
