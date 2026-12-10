"""Phase 0.6 Experiment A: structural audit of the reference model against the benchmark.

Resting-state and linear-time-scale properties of the unchanged reference model and of the
frozen single-component lesions, plus checks of two exact structural identities. No stimulation
protocol of the benchmark is integrated here: the numbers below are properties of the model at
rest and of its linearization, computed before the protocol is frozen so that the protocol can
state which calibration targets each arm can reach and which time scales separate persistent
parameters from slow state recovery.

    python -m experiments.phase06.audit [OUTDIR]     default results/phase-0.6/audit

Units: uM and hours (the model's native units). Eigenvalues are in 1/h.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from experiments.phase06.arms import lesion_params, single_component_grid
from neurogenesis.model import BASE, CDA, EDA, VDA, derivative, equilibrium, fluxes

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/phase-0.6/audit'
REFERENCE = equilibrium()
V_REF = float(REFERENCE[VDA])


def jacobian(y, p):
    """Central-difference Jacobian of the reference derivative at y, per hour."""
    y = np.asarray(y, float)
    n = len(y)
    jac = np.zeros((n, n))
    for i in range(n):
        step = 1e-6 * max(abs(y[i]), 1e-3)
        up, dn = y.copy(), y.copy()
        up[i] += step
        dn[i] -= step
        jac[:, i] = (np.asarray(derivative(0., up, p)) - np.asarray(derivative(0., dn, p))) / (2 * step)
    return jac


def timescales(y, p):
    """Eigenvalues (1/h) of the linearization and the relaxation times of the nonzero modes (h).

    The two pterin states share a conservation law (bh2 + bh4 constant), so one eigenvalue is
    zero within round-off; it is reported and excluded from the relaxation times.
    """
    w = np.linalg.eigvals(jacobian(y, p))
    order = np.argsort(np.abs(w.real))
    w = w[order]
    zero = np.abs(w.real) < 1e-6
    nonzero = w[~zero]
    taus = np.sort(-1. / nonzero.real)[::-1]
    return w, taus, int(zero.sum())


def vesicle_loading(y, p):
    """For each nonzero mode, slowest first: (relaxation time in h, |eigenvector component on the
    vesicular store| relative to the largest component). A mode with a small loading hardly
    moves the store, so the store's own recovery after a parameter step is set by the modes
    with large loading."""
    values, vectors = np.linalg.eig(jacobian(y, p))
    rows = []
    for k, lam in enumerate(values):
        if abs(lam.real) < 1e-6:
            continue
        v = np.abs(vectors[:, k])
        rows.append((-1. / lam.real, float(v[VDA] / v.max())))
    return sorted(rows, reverse=True)


def resting(label, lesion):
    p = lesion_params(lesion)
    y = equilibrium(p)
    j = fluxes(y, p)
    _, taus, nzero = timescales(y, p)
    return dict(label=label, lesion=json.dumps(lesion, sort_keys=True),
                residual=float(np.max(np.abs(derivative(0., y, p)))),
                vda=float(y[VDA]), store_ratio=float(y[VDA] / V_REF), cda=float(y[CDA]),
                eda=float(y[EDA]), th_flux=j['TH'], release=j['release'], mat_gross=p.mat_v * y[CDA] / (p.mat_k + y[CDA]),
                dat_flux=j['DAT'], auto=p.auto_amp / (1 + p.auto_weight * (y[EDA] / p.auto_ref) ** p.auto_power) + p.auto_floor,
                zero_modes=nzero, tau_slowest_h=float(taus[0]), tau_second_h=float(taus[1]),
                tau_fastest_h=float(taus[-1]), n_modes=len(taus))


def frozen_store_decay_error(v0, fire_per_hour, hours):
    """Exactness of dV/dt = -fire V when loading and leak are removed.

    With mat_v = 0 and leak = 0 the loading flux MAT vanishes identically, so the whole
    nine-state system gives dV/dt = -fire V whatever the other states do. The pool fraction
    released in `hours` is then 1 - exp(-fire hours) for every initial store.
    """
    p = BASE._replace(mat_v=0., leak=0., fire=fire_per_hour)
    y0 = np.array(REFERENCE, float)
    y0[VDA] = v0
    sol = solve_ivp(derivative, (0., hours), y0, args=(p,), method='LSODA', rtol=1e-11, atol=1e-13)
    return float(sol.y[VDA, -1] / v0 - np.exp(-fire_per_hour * hours))


WINDOW_S = 5.                                   # the benchmark's stimulation duration, seconds


def window_fraction(v_scale, m, window_s=WINDOW_S):
    """Pool fraction released in one window at constant drive from a store scaled by v_scale.

    Nine reference states start at the reference equilibrium except the vesicular store, which is
    multiplied by v_scale, so the window isolates how the pool fraction G / V depends on the
    store at the start. fire = m x the printed baseline. Returns (F, closed form 1 - exp(-k T),
    leading-order bound on the relative deviation, M_max T / (2 V0)) with M_max the printed
    loading capacity per second.
    """
    hours = window_s / 3600.
    p = BASE._replace(fire=m * BASE.fire)
    y0 = np.array(REFERENCE, float)
    y0[VDA] *= v_scale

    def rhs(t, z):
        return np.r_[derivative(t, z[:9], p), p.fire * z[VDA]]

    sol = solve_ivp(rhs, (0., hours), np.r_[y0, 0.], method='LSODA', rtol=1e-11, atol=1e-13)
    v0 = y0[VDA]
    f = float(sol.y[9, -1] / v0)
    closed = 1. - np.exp(-p.fire * hours)
    return f, float(closed), float(abs(f / closed - 1.)), float(p.mat_v * hours / (2. * v0))


def main(out=OUT):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = [resting(label, lesion) for label, lesion in single_component_grid()]
    cols = list(rows[0])
    with (out / 'resting_states.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'{"label":14s} {"store":>7s} {"cda":>7s} {"eda":>10s} {"TH flux":>8s} {"auto":>6s} {"tau_slow/h":>10s} {"residual":>9s}')
    for r in rows:
        print(f'{r["label"]:14s} {r["store_ratio"]:7.4f} {r["cda"]:7.4f} {r["eda"]:10.3e} {r["th_flux"]:8.3f} '
              f'{r["auto"]:6.3f} {r["tau_slowest_h"]:10.3f} {r["residual"]:9.1e}')
    errors = {f'v0={v0:g},fire={fire:g}/h': frozen_store_decay_error(v0, fire, 5. / 3600.)
              for v0 in (10., 81., 250.) for fire in (50., 200.)}
    print('frozen-refill store decay minus exp(-fire t), 5 s window:')
    for k, v in errors.items():
        print(f'  {k:22s} {v:+.3e}')
    w, taus, nzero = timescales(REFERENCE, BASE)
    window = []
    print('five-second window from a scaled store: pool fraction F against its closed form 1 - exp(-k T)')
    print(f'{"store":>6s} {"m":>5s} {"F":>9s} {"closed":>9s} {"|F/closed-1|":>13s} {"bound M T/(2V0)":>16s}')
    for v_scale in (0.4, 0.7, 1.0, 1.3):
        for m in (10., 50., 200.):
            f, closed, dev, bound = window_fraction(v_scale, m)
            window.append(dict(store_scale=v_scale, m=m, F=f, closed=closed, relative_deviation=dev, bound=bound))
            print(f'{v_scale:6.2f} {m:5.0f} {f:9.5f} {closed:9.5f} {dev:13.4f} {bound:16.4f}')
    loading = vesicle_loading(REFERENCE, BASE)
    print('reference modes: relaxation time (h) and relative loading on the vesicular store:')
    for tau, load in loading:
        print(f'  tau {tau:10.4g} h   loading {load:6.3f}')
    summary = dict(reference_store_uM=V_REF, window_dependence=window, reference_modes_tau_h_and_store_loading=[[t, l] for t, l in loading], reference_eigenvalues_per_h=[[float(z.real), float(z.imag)] for z in w],
                   reference_relaxation_times_h=[float(t) for t in taus], zero_modes=nzero,
                   frozen_store_decay_errors=errors,
                   max_equilibrium_residual=max(r['residual'] for r in rows))
    (out / 'audit.json').write_text(json.dumps(summary, indent=1) + '\n', encoding='utf-8')
    print('reference relaxation times (h):', ', '.join(f'{t:.4g}' for t in taus))
    print('wrote', out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else OUT)
