"""Phase 0.11 design-time diagnostics. Run BEFORE the protocol freeze; uses no tissue
measurement and no extracellular measurement, only the unchanged engines and the
observed extracellular means already recorded in the repository (for yardstick
arithmetic). Output is kept in results/phase-0.11/design_time.log.

    python -m experiments.phase011.design_time
"""
import math
import platform

import numpy as np
import scipy

from neurogenesis import model as best
from neurogenesis_ca import CentralDAModel, CoupledCatecholamineModel, REGIONS

# Extracellular series already in the repository (evidence/phase09/posthoc_rest.tsv and
# evidence/phase07/measurements.tsv M04; Engleman and Sam and Justice means as recorded in
# evidence/phase010/registry.csv and docs/PHASE_0_10.md). Used only for yardstick arithmetic.
SERIES = {"PAN95-DA": 2.38, "PAN95-NE": 1.59, "ENG06-DA": 4.80, "J98-DA": 6.95, "SAM96-DA": 6.50}


def tissue_contents(m, y):
    """Amount per litre tissue (umol/L tissue). Host fraction x concentration per host."""
    da = m.D * (y[16] + y[17]) + m.N * (y[3] + y[4]) + m.E * y[11]
    ne = m.N * (y[5] + y[6]) + m.E * y[8]
    return da, ne


def main():
    print("python", platform.python_version(), "numpy", np.__version__, "scipy", scipy.__version__)
    ref = best.equilibrium()[best.EDA] * 1000
    print(f"\n[1] DA reference native resting eDA = {ref:.6f} nM")
    for k, o in SERIES.items():
        print(f"    {k:9s} observed {o:5.2f} nM  log2(reference/observed) = {math.log2(ref / o):+.4f}")
    bne = max(abs(math.log2(ref / SERIES["PAN95-DA"])), abs(math.log2(ref / SERIES["ENG06-DA"])))
    print(f"    NE parity bound = largest |log2| among PFC DA series = {bne:.4f} (factor {2 ** bne:.3f})")

    print("\n[2] Default-geometry arms: resting concentrations and implied tissue content")
    for name, cls, reg in (("coupled PFC", CoupledCatecholamineModel, "pfc"),
                           ("DA-only PFC", CentralDAModel, "pfc"),
                           ("coupled STR", CoupledCatecholamineModel, "striatum"),
                           ("DA-only STR", CentralDAModel, "striatum")):
        m = cls(reg)
        y = m.equilibrium()
        da, ne = tissue_contents(m, y)
        print(f"    {name:12s} D={m.D:.4f} N={m.N:.6f} E={m.E}  eDA={1e3 * y[11]:.4f} nM eNE={1e3 * y[8]:.4f} nM"
              f"  tissue DA={da:.5f} NE={ne:.5f} umol/L  max|rhs|={max(abs(m.rhs(0, y))):.2e}")

    print("\n[3] DA-only striatal arm: eDA against host fraction D (all else default)")
    for D in (0.005, 0.01, 0.02, 0.05, 0.10, 0.1875, 0.20):
        cfg = dict(REGIONS["striatum"])
        cfg["da_fraction"] = D
        m = CentralDAModel(cfg)
        y = m.equilibrium()
        da, _ = tissue_contents(m, y)
        print(f"    D={D:.4f}  D/E={D / m.E:.4f}  eDA={1e3 * y[11]:9.4f} nM  tissue DA={da:.4f} umol/L")

    print("\n[4] Tissue carrier capacities do not depend on D or N")
    base = CentralDAModel("striatum")
    cfg = dict(REGIONS["striatum"])
    cfg["da_fraction"] = 0.05
    other = CentralDAModel(cfg)
    print(f"    dat capacity (tissue units) default {base.dat!r} vs D=0.05 {other.dat!r}; equal: {base.dat == other.dat}")
    print(f"    DAT low-concentration rate constant: reference {best.BASE.dat_v / best.BASE.dat_k / 3600:.4f} per s; "
          f"striatal arm {base.dat / base.E / best.BASE.dat_k / 3600:.4f} per s")


if __name__ == "__main__":
    main()
