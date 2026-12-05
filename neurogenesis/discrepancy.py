"""Numerical probes of competing explanations for the 2009 reproduction gaps."""
import csv

from matplotlib import pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

from .model import BASE, CDA, EDA, HVA, VDA, derivative, equilibrium, fluxes, seed
from .protocols import GENOTYPES, SEC, pulse
from .reproduce import ROOT, write_csv

INPUTS = ("evidence/figure_readings.csv", "evidence/Best2009.pdf",
          "evidence/MODEL1502230000_url.xml")
PACKAGES = ()
PROTOCOL = {
    "fig7_pulse_width_ms": [300, 150],
    "fig7_drive_per_hour": {"B": 900, "C": 90},
    "fig7_recovery_seconds": 12,
    "model_solver": "BDF rtol 1e-9 atol 1e-12 uM, reference protocol sampling",
    "volume_ratios": [[1, 1], [0.5, 1], [2, 1], [1, 0.5], [1, 2]],
    "volume_basis": "Vcytosol=1, vary Vvesicle,Vextracellular; observe own-compartment concentration",
}


def volume_derivative(t, y, p, vesicle, extra):
    """Hypothetical donor-based amount fluxes with explicit volume conversion."""
    rates = np.asarray(derivative(t, y, p))
    j = fluxes(y, p)
    mat_forward = p.mat_v * y[CDA] / (p.mat_k + y[CDA])
    leak = p.leak * y[VDA]
    rates[CDA] = j["AADC"] - mat_forward + vesicle * leak + extra * j["DAT"] - j["cda_loss"]
    rates[VDA] = mat_forward / vesicle - leak - j["release"]
    rates[EDA] = vesicle * j["release"] / extra - j["DAT"] - j["CATAB"] - j["removal"]
    rates[HVA] = j["cda_loss"] + extra * j["CATAB"] - j["hva_loss"]
    return rates


def volume_solve(y, hours, p, vesicle, extra):
    solution = solve_ivp(volume_derivative, (0, hours), y, args=(p, vesicle, extra),
                         method="BDF", rtol=1e-9, atol=1e-12)
    if not solution.success or solution.y.min() < -1e-10:
        raise RuntimeError("Volume scenario integration failed")
    return solution.y


def volume_equilibrium(p, vesicle, extra):
    y = seed(p)
    for _ in range(5):
        y = volume_solve(y, 144, p, vesicle, extra)[:, -1]
        residual = np.max(np.abs(volume_derivative(0, y, p, vesicle, extra)))
        if residual < 1e-8:
            return y, residual
    raise RuntimeError(f"Volume scenario did not equilibrate: {residual:g}")


def run(out):
    with (ROOT / "evidence/figure_readings.csv").open() as handle:
        references = {r["series"]: (float(r["read_value"]), float(r["y_units_per_pixel"]))
                      for r in csv.DictReader(handle) if r["series"].startswith(("7B_", "7C_"))}
    rows, traces = [], []
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for panel, drive, ax in zip(("B", "C"), (900, 90), axes):
        for i, (genotype, fraction) in enumerate(GENOTYPES.items()):
            p = BASE._replace(dat_v=BASE.dat_v * fraction)
            y = equilibrium(p)
            target, pixel = references[f"7{panel}_{genotype}"]
            for duration, style in [(0.3, "-"), (0.15, "--")]:
                t, states = pulse(y, p, drive, seconds=duration, recovery=12)
                peak = states[EDA].max()
                rows.append((panel, genotype, duration * 1000, drive, y[EDA], peak,
                             peak-y[EDA], target, pixel, peak-target, 100*(peak/target-1)))
                traces.extend(zip([panel]*len(t), [genotype]*len(t), [duration]*len(t),
                                  t*SEC, states[EDA]))
                ax.plot(t*SEC, states[EDA], style, color=f"C{i}", label=f"{genotype}, {duration*1000:g} ms")
            # Peak-height reference projected onto genotype-colored horizontal guides.
            ax.axhline(target, color=f"C{i}", alpha=0.32, lw=1)
        ax.set(title=f"Figure 7{panel} • {drive}/h", xlabel="Simulated time from onset (s)",
               ylabel="Extracellular DA (µM)", xlim=(0, 0.8))
    axes[1].legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(out / "fig7_pulse_width.png", dpi=160)
    plt.close(fig)
    write_csv(out/"fig7_peaks.csv", ["panel", "genotype", "duration_ms", "fire_per_h", "baseline_uM",
              "peak_uM", "peak_excess_uM", "paper_apex_uM", "paper_uM_per_px", "difference_uM",
              "difference_pct"], rows)
    write_csv(out/"fig7_traces.csv", ["panel", "genotype", "duration_s", "time_s", "eda_uM"], traces)

    gen = []
    wt = equilibrium()
    for name, fraction in GENOTYPES.items():
        p = BASE._replace(dat_v=BASE.dat_v*fraction)
        y = equilibrium(p)
        j = fluxes(y, p)
        gen.append((name, fraction, y[EDA], y[EDA]/wt[EDA], y[VDA], j["TH"], j["release"],
                    j["DAT"], j["CATAB"], j["removal"], derivative(0, wt, p)[EDA]))
    write_csv(out/"genotype_balance.csv", ["genotype", "DAT_fraction", "eda_uM", "eda_over_WT",
              "vda_uM", "th_uM_h", "release_uM_h", "dat_uM_h", "catab_uM_h", "removal_uM_h",
              "acute_eda_slope_from_WT_uM_h"], gen)

    volumes = []
    for vesicle, extra in PROTOCOL["volume_ratios"]:
        for name in ("WT", "KO"):
            p = BASE._replace(dat_v=BASE.dat_v*GENOTYPES[name])
            y, residual = volume_equilibrium(p, vesicle, extra)
            response = volume_solve(y, 0.3/SEC, p._replace(fire=900), vesicle, extra)
            volumes.append((vesicle, extra, name, y[CDA], y[VDA], y[EDA], response[EDA].max(),
                            vesicle*y[VDA]/(vesicle*y[VDA]+y[CDA]), residual))
    write_csv(out/"volume_scenarios.csv", ["Vv_over_Vc", "Ve_over_Vc", "genotype", "cda_uM",
              "vda_uM", "eda_uM", "fig7b_peak_uM", "vesicular_fraction_of_intracellular_amount",
              "equilibrium_residual_uM_h"], volumes)
