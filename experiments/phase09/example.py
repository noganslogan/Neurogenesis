"""Run from repo root with python -m experiments.phase09.example."""

from neurogenesis_ca import CoupledCatecholamineModel
from .common import SUSTAIN


def main():
    m = CoupledCatecholamineModel(region="pfc")
    baseline = m.equilibrium()
    print("Exploratory, not calibrated. Sampled DA peaks (nM)")
    for label, model, initial in [
        ("control", m, baseline),
        ("acute", m.changed(net=0.5), baseline),
        ("reequilibrated", m.changed(net=0.5), None),
    ]:
        a = model.simulate(protocol=SUSTAIN, initial=initial)
        print(
            label,
            max(a["eda"]) * 1000,
            "budget max (umol/L tissue)",
            max(abs(a.balance)),
        )


if __name__ == "__main__":
    main()
