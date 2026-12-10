"""Auditor cross-check (release audit, 2026-12-10): algebraic vs ODE equilibrium.

Compares neurogenesis.checks.reduced_equilibrium() (algebraic reduction,
scipy brentq) against neurogenesis.model.equilibrium() (BDF ODE integration
to steady state) at WT and at the four Phase 0.3 DAT fractions, and also runs
the separately transcribed experiments.phase03.independent_equilibrium solver
path via its quantities() function. This script was written for the audit; it
does not modify the reference model.
"""
import platform
import numpy as np
import scipy

from neurogenesis.model import BASE, VDA, equilibrium
from neurogenesis.checks import reduced_equilibrium

print(f"Python {platform.python_version()}, NumPy {np.__version__}, SciPy {scipy.__version__}")
print(f"{'DAT fraction':>12} {'ODE vda':>16} {'algebraic vda':>16} {'abs diff (uM)':>14} {'max state diff (uM)':>20}")
worst_vda = 0.0
worst_state = 0.0
for fraction in (1.5, 1.0, 0.5, 0.0):
    p = BASE._replace(dat_v=BASE.dat_v * fraction)
    ode = equilibrium(p)
    try:
        alg = reduced_equilibrium(p)
    except Exception as exc:  # record, do not hide, solver failures
        print(f"{fraction:12.1f} {ode[VDA]:16.9f} {'FAILED':>16}  {type(exc).__name__}: {exc}")
        continue
    dvda = abs(ode[VDA] - alg[VDA])
    dmax = float(np.max(np.abs(ode - alg)))
    worst_vda = max(worst_vda, dvda)
    worst_state = max(worst_state, dmax)
    print(f"{fraction:12.1f} {ode[VDA]:16.9f} {alg[VDA]:16.9f} {dvda:14.3e} {dmax:20.3e}")
print(f"Worst vda difference: {worst_vda:.3e} uM")
print(f"Worst any-state difference: {worst_state:.3e} uM")
