"""Phase 1.2 figures from saved outputs only (no new simulation).
Run from repository root:  python -m experiments.phase12.make_figures
"""
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from experiments.phase12.common import OUT, manifest  # noqa: E402

BLUE, ORANGE, AQUA, VIOLET = "#257de0", "#f47230", "#00b894", "#6a4ce2"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True})
FIG = OUT / "figures"


def save(fig, name, caveat):
    fig.text(0.01, 0.005, caveat, fontsize=6.8, color=INK2, ha="left", va="bottom")
    fig.savefig(FIG / f"{name}.png", dpi=200)
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)


def cat(status):
    s = status.split(";")[0]
    for k in ("CALIBRATED", "STRUCTURAL", "HELD-OUT (unexposed)", "HELD-OUT"):
        if s.startswith(k):
            return k
    return "other"


def fig1():
    rows = [r for r in csv.DictReader(open(OUT / "ea/targets_scored.csv")) if r["rule"] != "Q"]
    rows = rows[::-1]
    fig, ax = plt.subplots(figsize=(6.6, 8.6))
    colors = {"CALIBRATED": INK2, "STRUCTURAL": VIOLET, "HELD-OUT": BLUE, "HELD-OUT (unexposed)": AQUA}
    for i, r in enumerate(rows):
        d = float(r["rel_dev_pct"])
        c = colors.get(cat(r["status"]), INK2)
        dd = max(min(d, 60), -60)
        ax.plot([0, dd], [i, i], color=c, lw=2, solid_capstyle="round")
        ax.plot(dd, i, "o" if r["result"] == "PASS" else "X", ms=6 if r["result"] == "PASS" else 8,
                color=c, markeredgecolor="white", markeredgewidth=0.8)
        if abs(d) > 60:
            ax.text(dd + (2 if d > 0 else -2), i, f"{d:+.0f}%", va="center", ha="left" if d > 0 else "right",
                    fontsize=6.5, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['id']} {r['quantity'][:44]}" for r in rows], fontsize=6.2)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlim(-75, 75)
    ax.set_xlabel("Deviation of reconstruction from printed value (%)  [clipped at ±60%]")
    ax.set_title("E-A: printed numerical targets in Best et al. 2009 (51 scored)", fontsize=9.5, loc="right")
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=c, lw=2, label=k) for k, c in colors.items()]
    h += [Line2D([], [], marker="o", ls="", color=INK, label="pass (frozen rule)"),
          Line2D([], [], marker="X", ls="", color=INK, ms=7, label="fail")]
    ax.legend(handles=h, fontsize=6.5, loc="lower right", frameon=False)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    save(fig, "fig1_printed_targets", "Frozen rules: T1 rounding, T2 ±10%, T3 ±25%.\nStructural failures test the original paper's internal consistency, not the reconstruction.")


def fig2():
    pk = list(csv.DictReader(open(OUT / "fig7/fig7_peaks_by_hypothesis.csv")))
    x1 = list(csv.DictReader(open(OUT / "exploratory/x1_fig7d.csv")))
    order = [(p, g) for p in "BCD" for g in ("TG", "WT", "HET", "KO")]
    get = lambda h, p, g: next(r for r in pk if r["hypothesis"] == h and r["panel"] == p and r["genotype"] == g)  # noqa
    fig, axes = plt.subplots(1, 3, figsize=(7.6, 3.6))
    for ax, p in zip(axes, "BCD"):
        gs = ("TG", "WT", "HET", "KO")
        x = np.arange(4)
        rd = [float(get("H0", p, g)["reading_uM"]) for g in gs]
        h0 = [float(get("H0", p, g)["model_abs_peak_uM"]) for g in gs]
        h1 = [float(get("H1", p, g)["model_abs_peak_uM"]) for g in gs]
        w = 0.24
        ax.bar(x - w, rd, w * 0.92, color=INK2, label="digitized Best Fig 7")
        ax.bar(x, h0, w * 0.92, color=ORANGE, label="printed protocol")
        ax.bar(x + w, h1, w * 0.92, color=BLUE, label="s = 0.559 (fit on WT-B)")
        if p == "D":
            xv = [float(r["model_abs_peak_uM"]) for r in x1 if r["vmax_multiplier"] == "8.0" and r["s"] == "1.0"]
            ax.plot(x + w * 2.1, xv, "D", color=AQUA, ms=5, label="exploratory: Vmax×8, printed amplitude")
        ax.set_xticks(x)
        ax.set_xticklabels(gs)
        tag = {"B": "B (fire 900/h, Km 0.2)", "C": "C (fire 90/h, Km 0.2)", "D": "D (fire 900/h, Km 1.6)\nheld-out, unexposed"}[p]
        ax.set_title(tag, fontsize=8.5, loc="left")
        ax.set_ylabel("Peak extracellular DA (µM)" if p == "B" else "")
    h1, l1 = axes[2].get_legend_handles_labels()
    fig.legend(h1, l1, fontsize=6.6, frameon=False, loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.05))
    fig.suptitle("E-B: one release-amplitude factor fits panels B and C but not panel D", fontsize=9.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.11, 1, 0.95))
    save(fig, "fig2_fig7_crossvalidation", "s fitted on the WT-B peak only. Panel D readings were frozen before any D "
         "simulation. The Vmax×8 marker is post hoc (exploratory), not a test.")


def fig3():
    s = json.load(open(OUT / "fig7/fig7_summary.json"))["hypotheses"]
    hs = [h for h in ("H1", "H2", "H3", "H4", "H5")]
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    y = np.arange(len(hs))[::-1]
    rms = [s[h]["rms_log"] for h in hs]
    ax.barh(y, rms, 0.55, color=[BLUE if h == "H1" else INK2 for h in hs])
    for yy, h, r in zip(y, hs, rms):
        o = s[h]["orderings"]
        txt = f"{s[h]['heldout_pass']}/11 peaks pass; orderings B{'✓' if o['B'] else '✗'} C{'✓' if o['C'] else '✗'} D{'✓' if o['D'] else '✗'}"
        ax.text(r + 0.01, yy, txt, va="center", fontsize=7, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{h} {s[h]['name']} = {s[h]['theta']:.3g}" for h in hs], fontsize=7.2)
    ax.set_xlabel("Held-out rms |log(model / reading)| (11 peaks; lower is better)")
    ax.set_xlim(0, 1.25)
    ax.set_title("E-C: one-parameter explanations for Fig 7 amplitudes (fit on WT-B)", fontsize=9, loc="right")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "fig3_hypothesis_discrimination", "Frozen rule: a hypothesis is disfavoured if it violates any stated "
         "ordering. All five are disfavoured; H1 is the only one fitting B and C.")


def fig4():
    rows = list(csv.DictReader(open(OUT / "ee/ablation_matrix.csv")))
    variants = list(dict.fromkeys(r["variant"] for r in rows))
    targets = list(dict.fromkeys(r["target"] for r in rows))
    M = np.zeros((len(variants), len(targets)))
    for r in rows:
        M[variants.index(r["variant"]), targets.index(r["target"])] = 1 if r["result"] == "PASS" else 0
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    from matplotlib.colors import ListedColormap
    ax.imshow(M, aspect="auto", cmap=ListedColormap(["#f3c7a9", "#9cc3ee"]), interpolation="nearest")
    ax.set_yticks(range(len(variants)))
    ax.set_yticklabels(variants, fontsize=6.5)
    ax.set_xticks(range(len(targets)))
    ax.set_xticklabels(targets, fontsize=4.6, rotation=90)
    ax.grid(False)
    ax.set_title("E-E: structural ablation vs every printed target and Fig 7 B/C peaks (blue = pass, orange = fail)",
                 fontsize=8.5, loc="left")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "fig4_ablation_matrix", "Fig 7 columns use the frozen s from E-B (not refitted). Variant i (no tyrosine "
         "pool) failed to compute (seed division by zero) and is omitted.")


def fig5():
    rows = [r for r in csv.DictReader(open(OUT / "fig7/fig7_timing.csv")) if r["model_variant"] == "s-scaled"]
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    lab = [f"{r['panel']}-{r['genotype']}" for r in rows]
    x = np.arange(len(rows))
    ax.scatter(x - 0.12, [float(r["rise_ratio"]) for r in rows], color=BLUE, s=22, label="rise (onset→apex)")
    ax.scatter(x + 0.12, [float(r["decay_ratio"]) for r in rows], color=ORANGE, marker="s", s=20, label="decay½ (apex→half)")
    ax.set_yscale("log")
    for v, t in ((1, "axis = seconds"), (10, "axis = 0.1 s")):
        ax.axhline(v, color=INK2, lw=0.8, ls="--")
        ax.text(len(rows) - 0.4, v * 1.08, t, fontsize=6.5, color=INK2, ha="right")
    ax.set_xticks(x)
    ax.set_xticklabels(lab, fontsize=6.5, rotation=45)
    ax.set_ylabel("Figure axis units ÷ model seconds")
    ax.set_ylim(0.6, 40)
    ax.legend(fontsize=6.5, frameon=False, loc="upper left")
    ax.set_title("E-F: Figure 7 time axis vs simulated seconds (s-scaled model)", fontsize=9, loc="left")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "fig5_timing", "Rise readings span 5–8 px; non-KO decay readings span 3–20 px (resolution ±0.5 px). "
         "KO decays span ~120 px.")


def fig6():
    rows = list(csv.DictReader(open(OUT / "ed/d2_reduced_vs_full.csv")))
    d1 = list(csv.DictReader(open(OUT / "ed/d1_reduced_cross_implementation.csv")))
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 2.8), gridspec_kw=dict(width_ratios=[1.2, 1]))
    s = [float(r["sdat"]) for r in rows]
    a.plot(s, [float(r["best_p11_vda"]) for r in rows], "s", color=INK, ms=7, label="Best 2009 p.11 (printed)")
    a.plot(s, [float(r["ng_full_vda"]) for r in rows], "o", color=BLUE, ms=5, label="Neurogenesis full model")
    a.plot(s, [float(r["yk_reduced_vda"]) for r in rows], "^", color=ORANGE, ms=5, label="Yao & Kim reduced (their code, Octave)")
    a.set_xlabel("DAT capacity (× WT)")
    a.set_ylabel("Vesicular DA at steady state (µM)")
    a.legend(fontsize=6.3, frameon=False)
    a.set_title("vda by genotype", fontsize=8.5, loc="left")
    lab = [f"{'auto' if r['autoreceptors']=='1' else 'no-auto'} {float(r['sdat']):g}" for r in d1]
    b.bar(range(len(d1)), [max(float(r["max_rel_diff"]), 1e-16) for r in d1], color=AQUA, width=0.6)
    b.set_yscale("log")
    b.axhline(1e-4, color=INK2, ls="--", lw=0.8)
    b.text(7.4, 1.4e-4, "acceptance 1e-4", fontsize=6.3, color=INK2, ha="right")
    b.set_xticks(range(len(d1)))
    b.set_xticklabels(lab, rotation=60, fontsize=6.2)
    b.set_ylabel("Max relative difference")
    b.set_title("Same equations, two codebases", fontsize=8.5, loc="left")
    fig.suptitle("E-D: cross-implementation with Yao & Kim (2025)", fontsize=9.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    save(fig, "fig6_yaokim_crossimplementation", "Right: Yao & Kim's rate functions (unmodified) vs Neurogenesis with tyr "
         "and bh4 clamped at 126 and 319 µM.")


def fig7():
    rows = list(csv.DictReader(open(OUT / "ng013/per_terminal_normalisation.csv")))
    obs = list(dict.fromkeys(r["observable"] for r in rows))
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    cols = [BLUE, ORANGE, AQUA, VIOLET]
    for j, o in enumerate(obs):
        sub = [r for r in rows if r["observable"] == o]
        for k, r in enumerate(sub):
            ax.scatter(float(r["per_terminal_ratio"]), j + (k - 1.5) * 0.12, color=cols[k], s=22,
                       label=r["cell_loss_measure"] if j == 0 else None)
    ax.axvline(1, color=INK, lw=0.8)
    ax.axvline(float(rows[0]["model_store_ratio_TG_over_WT"]), color=INK2, ls="--", lw=0.9)
    ax.text(float(rows[0]["model_store_ratio_TG_over_WT"]) + 0.01, len(obs) - 0.55, "model store 1.22×",
            fontsize=6.5, color=INK2)
    ax.set_yticks(range(len(obs)))
    ax.set_yticklabels(obs, fontsize=7)
    ax.set_xlabel("DAT-tg / WT, per terminal (whole-tissue ratio ÷ surviving fraction)")
    ax.legend(fontsize=6.3, frameon=False, loc="lower right")
    ax.set_title("NG-013-C1: Masoud 2015 measurements normalised by each reported cell-loss measure", fontsize=8.5, loc="left")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "fig7_ng013_correction", "Assumes terminal number tracks somatic survival (unmeasured). Literature values "
         "need human verification.")


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    manifest(FIG, "make_figures")
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7):
        f()
        print("wrote", f.__name__)


if __name__ == "__main__":
    main()
