"""Local, interaction and joint-scenario sensitivity of the frozen reference."""
import csv
from itertools import product

from matplotlib import pyplot as plt
import numpy as np
from scipy.stats import qmc

from .model import BASE, CDA, EDA, VDA, PARAMETERS, equilibrium, fluxes, integrate
from .protocols import SEC, decay, pulse
from .reproduce import ROOT, write_csv

INPUTS = ("evidence/assay_scenarios.tsv",)
PACKAGES = ()
PAIRS = (
    ("dat_v", "dat_k"), ("dat_v", "remove"), ("fire", "dat_v"),
    ("mat_v", "leak"), ("th_v", "sub_gain"), ("th_kt", "th_k4"),
    ("nadph", "drr_kred"), ("nadp", "drr_kox"), ("nadph", "nadp"),
    ("auto_ref", "auto_weight"), ("auto_amp", "auto_floor"), ("blood", "tyrin_k"),
)
METRICS = ("eda_uM", "cda_uM", "vda_uM", "th_uM_per_h", "dat_uM_per_h",
           "bolus_half_excess_s", "pulse_peak_excess_uM", "vesicle_recovery_half_h")
PROTOCOL = {
    "local_log_steps": [0.05, 0.1], "pair_log_step": 0.1, "pairs": PAIRS,
    "joint_latin_hypercube_seed": 1739, "joint_count": 96, "joint_log_half_width": 0.1,
    "ranges": "Hypothetical deterministic design; assay endpoints evaluated separately",
    "pulse": "300 ms absolute 900/h, recovery 2 s, maximum excess above own equilibrium",
    "clearance": "Fig 6 tenfold EDA bolus, half of excess above own equilibrium",
    "recovery": "3x own tonic firing for 1 h, then restore; first half-recovery of vesicular deficit within 24 h",
    "settings": "Reference BDF rtol=1e-9, atol=1e-12 uM throughout",
}


def outcomes(p):
    y = equilibrium(p)
    rates = fluxes(y, p)
    _, half = decay(y, p, bolus=True)
    _, response = pulse(y, p, 900, seconds=0.3, recovery=2)
    depleted = integrate(y, 1, p._replace(fire=3*p.fire)).y[:, -1]
    midpoint = (depleted[VDA] + y[VDA]) / 2

    def half_recovered(t, state, *_):
        return state[VDA] - midpoint

    half_recovered.terminal = True
    half_recovered.direction = 1
    recovery = integrate(depleted, 24, p, events=half_recovered)
    values = np.array([y[EDA], y[CDA], y[VDA], rates["TH"], rates["DAT"],
                       half[0]*SEC, response[EDA].max()-y[EDA], recovery.t_events[0][0]])
    if np.any(~np.isfinite(values)) or np.any(values <= 0):
        raise ValueError(f"Log sensitivity requires finite positive outcomes: {values}")
    return values


def shifted(steps):
    return BASE._replace(**{key: getattr(BASE, key)*np.exp(step) for key, step in steps.items()})


def run(out):
    names = BASE._fields
    base = outcomes(BASE)
    write_csv(out/"baseline.csv", ["metric", "value"], zip(METRICS, base))
    local_rows, local_matrices = [], []
    for step in PROTOCOL["local_log_steps"]:
        matrix = []
        for name in names:
            low, high = [outcomes(shifted({name: side*step})) for side in (-1, 1)]
            elasticity = (np.log(high) - np.log(low))/(2*step)
            matrix.append(elasticity)
            local_rows.extend(zip([name]*len(base), [step]*len(base), METRICS, low, high, elasticity))
        local_matrices.append(np.array(matrix).T)
    write_csv(out/"local.csv", ["parameter", "log_step", "metric", "low_result", "high_result",
                              "log_elasticity"], local_rows)
    jac = local_matrices[0]
    u, singular, vt = np.linalg.svd(jac, full_matrices=False)
    write_csv(out/"singular_values.csv", ["component", "singular_value"],
              enumerate(singular, 1))
    write_csv(out/"singular_parameter_vectors.csv", ["component", *names],
              [(i, *v) for i,v in enumerate(vt, 1)])
    write_csv(out/"singular_metric_vectors.csv", ["component", *METRICS],
              [(i, *v) for i,v in enumerate(u.T, 1)])
    write_csv(out/"step_check.csv", ["metric", "max_difference_between_elasticities"],
              zip(METRICS, np.max(np.abs(jac-local_matrices[1]), axis=1)))

    interactions, corners = [], []
    step = PROTOCOL["pair_log_step"]
    for a, b in PAIRS:
        cross = np.zeros_like(base)
        for sa, sb in product((-1, 1), repeat=2):
            observed = outcomes(shifted({a: sa*step, b: sb*step}))
            cross += sa*sb*np.log(observed)
            corners.append((a, b, sa*step, sb*step, *observed))
        interactions.extend(zip([a]*len(base), [b]*len(base), METRICS, cross/(4*step**2)))
    write_csv(out/"interaction_corners.csv", ["parameter_1", "parameter_2", "step_1", "step_2", *METRICS], corners)
    write_csv(out/"interactions.csv", ["parameter_1", "parameter_2", "metric", "mixed_log_derivative"],
              interactions)

    design = qmc.LatinHypercube(len(names), seed=PROTOCOL["joint_latin_hypercube_seed"])
    offsets = PROTOCOL["joint_log_half_width"]*(2*design.random(PROTOCOL["joint_count"])-1)
    values = np.array([outcomes(shifted(dict(zip(names, offset)))) for offset in offsets])
    write_csv(out/"joint_design.csv", ["sample", *names, *METRICS],
              [(i, *np.exp(offset), *v) for i,(offset,v) in enumerate(zip(offsets, values), 1)])
    write_csv(out/"joint_summary.csv", ["metric", "minimum", "q05", "median", "q95", "maximum"],
              [(name, *quantiles) for name,quantiles in zip(METRICS, np.quantile(values, [0,.05,.5,.95,1], axis=0).T)])
    with (ROOT/"evidence/assay_scenarios.tsv").open() as handle:
        assay = list(csv.DictReader(handle, delimiter="\t"))
    endpoints = []
    for record in assay:
        key = record["parameter"]
        for limit in ("low", "high"):
            value = float(record[limit])
            endpoints.append((key, limit, value, record["evidence_class"],
                              *outcomes(BASE._replace(**{key: value}))))
    write_csv(out/"assay_endpoints.csv", ["parameter", "endpoint", "value", "evidence_class", *METRICS], endpoints)

    fig, ax = plt.subplots(figsize=(15, 4.7))
    limit = np.abs(jac).max()
    graph = ax.imshow(jac, aspect="auto", cmap="RdBu_r", vmin=-limit, vmax=limit)
    ax.set_xticks(range(len(names)), names, rotation=65, ha="right")
    ax.set_yticks(range(len(METRICS)), METRICS)
    ax.set_title("Local sensitivity across 39 reference parameters and inputs")
    fig.colorbar(graph, ax=ax, label="Log elasticity")
    fig.tight_layout()
    fig.savefig(out/"local_sensitivity.png", dpi=160)
    plt.close(fig)
