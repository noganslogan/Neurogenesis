"""Phase 0.11 tissue-content anchoring engine (PROTOCOL.md sections 4 and 6).

Amount basis. States are uM per their own host (cytosol, vesicular content expressed
per cytosol) or per ECS; amount per litre of tissue = host (or ECS) fraction x state.

    c_DA = D (y16 + y17) + N (y3 + y4) + E y11        [umol/L tissue]
    c_NE = N (y5 + y6) + E y8

The three partitions plus the lumped product pools make up the engine's own amount()
accounting. Tissue carrier capacities come from capacities(cfg), which does not depend
on D or N, so anchoring moves only the amount scale of the stores.

Nothing here reads a measurement; callers pass contents in umol/L tissue.
"""
import math

import numpy as np
from scipy.optimize import least_squares, root

from experiments.phase09.fate import Split
from neurogenesis import model as best
from neurogenesis_ca import CentralDAModel, CoupledCatecholamineModel, REGIONS
from neurogenesis_ca.central import FLUX

# Conventions fixed by PROTOCOL.md section 4.
RHO = 1.0  # g/mL, so nmol/g = umol/L
MW = {"DA": 153.18, "NE": 169.18}  # free base, g/mol
MW_SALT = {("DA", "hydrochloride"): 189.64, ("NE", "hydrochloride"): 205.64, ("NE", "bitartrate"): 319.26}
# printed unit -> (kind, factor). 'mass' units need the molecular weight; 'molar' units are nmol/g times factor.
UNITS = {
    "ng/g": ("mass", 1.0),       # nmol/g = value / MW
    "pg/mg": ("mass", 1.0),      # pg/mg = ng/g
    "ng/mg": ("mass", 1000.0),   # ng/mg = ug/g
    "ug/g": ("mass", 1000.0),
    "µg/g": ("mass", 1000.0),
    "μg/g": ("mass", 1000.0),
    "nmol/g": ("molar", 1.0),
    "pmol/mg": ("molar", 1.0),
    "nmol/mg": ("molar", 1000.0),
    "pmol/g": ("molar", 1e-3),
    "fmol/mg": ("molar", 1e-3),
}
VOLUME_BOUND_VES = None  # ves is read from the model parameters


def to_umol_per_litre(value, unit, analyte, salt=None):
    """Convert a printed per-gram wet-tissue value to umol per litre of tissue.

    Returns (value, flags). Free base is assumed when no salt is stated (flagged)."""
    if unit not in UNITS:
        raise ValueError(f"unit {unit!r} is not an accepted per-gram wet tissue unit")
    kind, factor = UNITS[unit]
    flags = []
    if kind == "mass":
        if salt:
            mw = MW_SALT[(analyte, salt)]
            flags.append(f"salt weight {salt}")
        else:
            mw = MW[analyte]
            flags.append("free-base weight assumed; salt unstated")
        nmol_per_g = value * factor / mw
    else:
        nmol_per_g = value * factor
    return nmol_per_g * RHO, flags


def contents(m, y):
    """Model tissue DA and NE in umol per litre of tissue."""
    da = m.D * (y[16] + y[17]) + m.N * (y[3] + y[4]) + m.E * y[11]
    ne = m.N * (y[5] + y[6]) + m.E * y[8]
    return da, ne


def make(kind, cfg, p=None, fraction=1.0):
    """kind 'PFC' (coupled) or 'STR' (DA-only arm). fraction < 1 uses the Phase 0.9 Split."""
    if kind == "PFC":
        if fraction != 1.0:
            return Split(cfg, fraction, p or {})
        return CoupledCatecholamineModel(cfg, p)
    if kind == "STR":
        return CentralDAModel(cfg, p)
    raise ValueError(kind)


def base_config(kind, updates=None):
    cfg = dict(REGIONS["pfc" if kind == "PFC" else "striatum"])
    cfg.update(updates or {})
    return cfg


def anchor(kind, c_da, c_ne=None, p=None, fraction=1.0, region_updates=None, start=(0.01, 0.01), method="LSODA"):
    """Solve the host fractions so model tissue contents equal c_da (and c_ne for PFC).

    Returns a dict. Infeasible and failed solves are returned with feasible=False and a
    reason; nothing is clipped or replaced."""
    two = kind == "PFC"
    if two and c_ne is None:
        raise ValueError("PFC anchoring needs both contents")
    base = base_config(kind, region_updates)
    out = dict(kind=kind, target_da=c_da, target_ne=c_ne, feasible=False, reason="", D=np.nan, N=np.nan)

    def build(D, N):
        cfg = dict(base, da_fraction=D)
        if two:
            cfg["ne_fraction"] = N
        return make(kind, cfg, p, fraction)

    def residual(x):
        D = math.exp(x[0])
        N = math.exp(x[1]) if two else base["ne_fraction"]
        try:
            m = build(D, N)
            y = m.equilibrium(method=method)
        except (ValueError, ArithmeticError, FloatingPointError):
            return np.full(2 if two else 1, 10.0)
        da, ne = contents(m, y)
        if da <= 0 or (two and ne <= 0):
            return np.full(2 if two else 1, 10.0)
        r = [math.log(da / c_da)]
        if two:
            r.append(math.log(ne / c_ne))
        return np.array(r)

    x0 = np.log(np.array(start[: 2 if two else 1], float))
    sol = root(residual, x0, method="hybr", tol=1e-12)
    x, solver = sol.x, "root hybr"
    if not sol.success or np.max(np.abs(residual(x))) > 1e-6:
        lo, hi = np.full(len(x0), -12.0), np.full(len(x0), math.log(0.75))
        ls = least_squares(residual, np.clip(x0, lo, hi), bounds=(lo, hi), xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=400)
        x, solver = ls.x, "least_squares fallback"
    D = math.exp(x[0])
    N = math.exp(x[1]) if two else base["ne_fraction"]
    out.update(D=D, N=N, solver=solver)
    try:
        m = build(D, N)
    except ValueError as e:
        out["reason"] = f"volume bound or domain: {e}"
        return out
    try:
        y = m.equilibrium(method=method)
    except (ValueError, ArithmeticError) as e:
        out["reason"] = f"equilibrium failed: {e}"
        return out
    da, ne = contents(m, y)
    res_rhs = float(np.max(np.abs(m.rhs(0, y))))
    rel_da = abs(da / c_da - 1)
    rel_ne = abs(ne / c_ne - 1) if two else 0.0
    out.update(model=m, state=y, content_da=da, content_ne=ne, rel_err_da=rel_da, rel_err_ne=rel_ne, rhs_max=res_rhs,
               eda_nM=1000 * y[11], ene_nM=1000 * y[8] if two else float("nan"))
    if res_rhs >= 1e-8:
        out["reason"] = "equilibrium residual not below 1e-8 per hour"
    elif max(rel_da, rel_ne) > 1e-6:
        out["reason"] = "content residual above 1e-6 relative"
    elif (m.D + m.N) * (1 + m.p["ves"]) + m.E > 1:
        out["reason"] = "volume bound violated"
    else:
        out["feasible"] = True
    return out


IDX = {n: i for i, n in enumerate(FLUX)}


def ledger(m, y):
    """Extracellular source and sink fluxes, umol per litre tissue per hour, at state y.

    DA source: release from D terminals plus co-release from N terminals. DA sinks: DAT,
    NET, extracellular metabolism, escape. NE source: release; sinks: NET, DAT and escape."""
    _, j = m.evaluate(y)
    j = np.asarray(j)
    g = lambda k: float(j[IDX[k]]) if j.size else 0.0
    da_src = g("rel_d") + g("rel_cross")
    da_sinks = dict(dat=g("dat_da"), net=g("net_da"), other=g("cat_d") + g("escape_d"))
    ne_src = g("rel_ne")
    ne_sinks = dict(net=g("net_ne"), dat=g("dat_ne"), other=g("escape_n"))
    return dict(da_source=da_src, da_sinks=da_sinks, ne_source=ne_src, ne_sinks=ne_sinks,
                da_ratio=sum(da_sinks.values()) / da_src if da_src else float("nan"),
                ne_ratio=sum(ne_sinks.values()) / ne_src if ne_src else float("nan"))


def reference_eda_nM():
    """Resting extracellular DA of the unchanged DA reference, nM (computed, not typed)."""
    return float(best.equilibrium()[best.EDA]) * 1000.0
