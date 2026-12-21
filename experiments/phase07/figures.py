"""Phase 0.7 figures: published bands against each arm, and the post hoc sustained-release predictions.

Every figure is drawn from the scorer and post hoc outputs and written next to a CSV of the plotted numbers (the
table view). Nothing here integrates the model, selects a verdict or changes a claim. Selections made for legibility
(colour per arm family, which arms are drawn) are figure conventions written on the figure, not frozen rules.

    python -m experiments.phase07.figures --run results/phase-0.7/run --posthoc results/phase-0.7/posthoc \
        --out results/phase-0.7/figures

Style as the Phase 0.6 figures: light surface, thin marks, recessive hairline grid, ink for all text, one fixed
colour per arm family (the Phase 0.6 palette, whose adjacent-pair colour-vision separation was validated with the
dataviz skill's validator; the contrast warning is met by direct labels and by the CSV table of each figure).
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                        # noqa: E402

from experiments.phase07 import constants as K                         # noqa: E402

INK, INK2, GRID, AXIS, SURFACE, BAND = '#191919', '#666666', '#e7e7e7', '#c2c2c2', '#ffffff', '#e9eef5'
FAMILY = {'dat': ('#257de0', 'DAT only'), 'D2': ('#f47230', 'DAT + autoreceptor loss'), 'comp': ('#00b894', 'DAT + store held (TH solved)'),
          'TH': ('#f2a600', 'DAT + TH protein'), 'split': (INK2, 'post hoc evoked-factor split')}
OFF1 = {'datJ_D2a': 13, 'datID70_comp': -1, 'datJ_comp': -9}
OFF2 = {'datID70_comp': 6, 'datJ_D2a': -7}
MARK = {'datJ': 'o', 'datJ_D2a': 's', 'datJ_D2b': 'D', 'datJ_TH41': '^', 'datJ_comp': 'P', 'datID70': 'o', 'datID70_D2a': 's',
        'datID70_D2b': 'D', 'datID70_comp': 'P', 'datID80': 'o', 'datID80_D2a': 's', 'datID50': 'v', 'datK': 'o', 'datK_D2a': 's'}


def family(aid):
    if aid.endswith('comp'):
        return 'comp'
    if 'D2' in aid:
        return 'D2'
    if 'TH' in aid:
        return 'TH'
    return 'dat'


def style():
    plt.rcParams.update({
        'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE, 'axes.edgecolor': AXIS,
        'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.grid': True,
        'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.axisbelow': True, 'axes.spines.top': False, 'axes.spines.right': False,
        'font.size': 8.5, 'axes.titlesize': 9.5, 'axes.titleweight': 'regular', 'axes.titlelocation': 'left',
        'legend.frameon': False, 'lines.linewidth': 1.6, 'figure.dpi': 100, 'savefig.dpi': 200, 'font.family': 'DejaVu Sans'})


def write_table(path, rows):
    rows = list(rows)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def primary(rows):
    return {(r['arm'], r['claim']): float(r['value']) for r in rows if r['primary'] == 'True'}


def fig1(vals, out):
    """The heterozygote plane: evoked release against basal extracellular dopamine."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    j1, j2 = K.CLAIMS['J1'], K.CLAIMS['J2']
    ax.axvspan(j2['lo'], j2['hi'], color=BAND, zorder=0)
    ax.axhspan(j1['lo'], j1['hi'], color=BAND, zorder=0)
    ax.add_patch(plt.Rectangle((j2['lo'], j1['lo']), j2['hi'] - j2['lo'], j1['hi'] - j1['lo'], fill=False, ec=INK, lw=1.0, zorder=2))
    ax.annotate('measured band (J2 x J1)', (j2['hi'], j1['hi']), xytext=(4, 4), textcoords='offset points', fontsize=8, color=INK)
    xs = [0.3, 1.5]
    kt = 0.565
    ax.plot(xs, [x / kt for x in xs], ls='--', color=INK2, lw=1.0, zorder=1)
    ax.text(1.48, 0.92, 'dashed line: extracellular = evoked / 0.565 (the clearance ratio);\nevery arm that keeps release proportional to the store lies on it',
            fontsize=7.5, color=INK2, ha='right', va='bottom')
    ax.errorbar([0.5625], [12.2 / 6.95], yerr=[[0.0], [0.0]], fmt='none')
    ax.plot([0.5625], [12.2 / 6.95], marker='*', ms=12, color=INK, zorder=4)
    ax.annotate('printed values (star): extracellular 1.755 +- 0.172;\nevoked release 0.56 by words only', (0.5625, 12.2 / 6.95), xytext=(10, -38), textcoords='offset points', fontsize=7.5)
    rows = [dict(item='measured', evoked_ratio=0.5625, extracellular_ratio=12.2 / 6.95)]
    for a in K.J_ARMS:
        g, e = vals[(a, 'J2')], vals[(a, 'J1')]
        col = FAMILY[family(a)][0]
        ax.plot([g], [e], marker=MARK[a], ms=7, color=col, zorder=5, mec=INK, mew=0.5)
        ax.annotate(a, (g, e), xytext=(6, -3), textcoords='offset points', fontsize=7.5, color=INK)
        rows.append(dict(item=a, evoked_ratio=g, extracellular_ratio=e))
    for a in ('datJ_D2a', 'datJ_comp'):
        g, e = vals[(a, 'J2')], vals[(a, 'J1')]
        g2 = 0.5625
        ax.annotate('', (g2, e), (g, e), arrowprops=dict(arrowstyle='->', color=INK2, lw=0.9, ls=':'))
        ax.plot([g2], [e], marker='o', ms=6, mfc='none', mec=INK2, zorder=5)
        rows.append(dict(item=a + ' with evoked factor (post hoc)', evoked_ratio=g2, extracellular_ratio=e))
    ax.set_xlim(0.3, 1.5)
    ax.set_ylim(0.8, 2.6)
    ax.set_xlabel('evoked release per pulse, arm over control')
    ax.set_ylabel('basal extracellular dopamine, arm over control')
    ax.set_title('DAT heterozygote: no arm of the reference structure reaches the measured band')
    ax.text(0.31, 0.83, 'hollow circles: evoked part of release multiplied by a factor fitted to J2 (post hoc, exploratory)', fontsize=7, color=INK2)
    fig.tight_layout()
    fig.savefig(out / 'fig1_heterozygote_plane.png')
    plt.close(fig)
    write_table(out / 'fig1_heterozygote_plane.csv', rows)


def fig2(vals, post, out):
    """The rat plane: tissue dopamine against extracellular dopamine."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    r1, r2 = K.CLAIMS['R1'], K.CLAIMS['R2']
    ax.axvspan(r2['lo'], r2['hi'], color=BAND, zorder=0)
    ax.axhspan(r1['lo'], r1['hi'], color=BAND, zorder=0)
    ax.add_patch(plt.Rectangle((r2['lo'], r1['lo']), r2['hi'] - r2['lo'], r1['hi'] - r1['lo'], fill=False, ec=INK, lw=1.0, zorder=2))
    ax.annotate('measured band (R2 x R1)', (r2['lo'], r1['hi']), xytext=(4, 4), textcoords='offset points', fontsize=8)
    rows = []
    sweep = [r for r in post if r['lesion'] == 'rat 0.70']
    ax.plot([float(r['TISSUE']) for r in sweep], [float(r['E']) for r in sweep], color=FAMILY['D2'][0], lw=1.0, zorder=3)
    for r in sweep:
        if float(r['auto_multiplier']) in (2.0, 3.0):
            ax.annotate(f"x{float(r['auto_multiplier']):g}", (float(r['TISSUE']), float(r['E'])), xytext=(-16, 8), textcoords='offset points', fontsize=7.5, color=INK2)
        rows.append(dict(item='autoreceptor sweep (rat 0.70)', auto_multiplier=r['auto_multiplier'], tissue_ratio=r['TISSUE'], extracellular_ratio=r['E']))
    for a, spec in K.ARMS.items():
        if spec['prep'] != 'R':
            continue
        t, e = vals[(a, 'R2')], vals[(a, 'R1')]
        col = FAMILY[family(a)][0]
        ax.plot([t], [e], marker=MARK[a], ms=7, color=col, zorder=5, mec=INK, mew=0.5)
        off = {'datID70_comp': (8, 7), 'datID70': (-50, 2)}.get(a, (6, -3))
        ax.annotate(a, (t, e), xytext=off, textcoords='offset points', fontsize=7.5)
        rows.append(dict(item=a, tissue_ratio=t, extracellular_ratio=e))
    ax.set_xlim(0.65, 1.55)
    ax.set_ylim(1.0, 2.2)
    ax.text(0.66, 1.02, 'orange line: autoreceptor half-point multiplied by 1 to 3.3 (x2 and x3 marked)', fontsize=7, color=INK2)
    ax.set_xlabel('tissue dopamine, arm over control')
    ax.set_ylabel('extracellular dopamine, arm over control')
    ax.set_title('Rat: DAT-only meets the lower edge; the D2 sweep leaves the tissue band')
    fig.tight_layout()
    fig.savefig(out / 'fig2_rat_plane.png')
    plt.close(fig)
    write_table(out / 'fig2_rat_plane.csv', rows)


def fig3(trains, k4, out):
    """Post hoc: release over repeated stimulation, as a ratio to the control at the same pulse or window."""
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.9), gridspec_kw=dict(width_ratios=[1.25, 1]))
    rows = []
    arms = ('datJ', 'datJ_comp', 'datJ_D2a', 'datID70', 'datID70_comp', 'datID70_D2a')
    for a in arms:
        pts = sorted(((int(r['pulse']), float(r['G_ratio'])) for r in trains if r['arm'] == a))
        axs[0].plot([p for p, _ in pts], [g for _, g in pts], color=FAMILY[family(a)][0], marker=MARK[a], ms=4.5, lw=1.2, ls='-' if a.startswith('datJ') else '--')
        axs[0].annotate(a, pts[-1], xytext=(4, OFF1.get(a, 0)), textcoords='offset points', fontsize=7)
        rows += [dict(panel='1 Hz train', arm=a, pulse=p, G_ratio=g) for p, g in pts]
        pts4 = sorted(((int(r['stimulation']), float(r['G_ratio'])) for r in k4 if r['arm'] == a))
        axs[1].plot([p for p, _ in pts4], [g for _, g in pts4], color=FAMILY[family(a)][0], marker=MARK[a], ms=4.5, lw=1.2, ls='-' if a.startswith('datJ') else '--')
        axs[1].annotate(a, pts4[-1], xytext=(4, OFF2.get(a, 0)), textcoords='offset points', fontsize=7)
        rows += [dict(panel='5 s windows', arm=a, stimulation=p, G_ratio=g) for p, g in pts4]
    for ax in axs:
        ax.axhline(1.0, color=INK2, lw=0.8)
        ax.set_ylabel('evoked release, arm over control at the same pulse')
    axs[0].set_xscale('log')
    axs[0].set_xlabel('pulse number of a 1 Hz train of 300 pulses (0.3 s each)')
    axs[1].set_xlabel('K+ window (5 s, 120 s apart, m = 320)')
    axs[1].set_xticks([1, 2, 3, 4])
    axs[1].set_xlim(0.8, 5.6)
    axs[0].set_xlim(0.9, 700)
    axs[0].set_title('Post hoc: sustained release at the measured lesions')
    fig.tight_layout()
    fig.savefig(out / 'fig3_sustained_release_posthoc.png')
    plt.close(fig)
    write_table(out / 'fig3_sustained_release_posthoc.csv', rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--posthoc', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    style()
    with open(Path(args.run) / 'claims.csv', newline='') as f:
        vals = primary(list(csv.DictReader(f)))
    ph = Path(args.posthoc)
    with open(ph / 'posthoc6_autobound_added.csv', newline='') as f:
        auto = list(csv.DictReader(f))
    with open(ph / 'posthoc1_trains.csv', newline='') as f:
        trains = list(csv.DictReader(f))
    with open(ph / 'posthoc2_kplus4.csv', newline='') as f:
        k4 = list(csv.DictReader(f))
    fig1(vals, out)
    fig2(vals, auto, out)
    fig3(trains, k4, out)
    manifest = dict(command=' '.join([sys.executable, '-m', 'experiments.phase07.figures'] + sys.argv[1:]),
                    outputs={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('fig*')) if p.name != 'figures_manifest.json'},
                    note='figures read the committed scorer and post hoc outputs; nothing is integrated or selected here')
    (out / 'figures_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print('figures written to', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
