"""Phase 0.6 figures: published values and frozen bands against each modelled mechanism.

Every figure is drawn from the scorer outputs (and, for the labelled post hoc figures, from the post hoc tables) and
is written next to a CSV of the plotted numbers (the table view). Nothing here integrates the model, selects a
verdict or changes a claim. Selections made for legibility (which arm stands for a class in a line plot) are figure
conventions, written on the figure, and are not the frozen decision rules.

    python -m experiments.phase06.figures --run results/phase-0.6/run \
        --posthoc results/phase-0.6/posthoc --out results/phase-0.6/figures

Style: light surface, thin marks, recessive hairline grid, ink for all text, one fixed colour per mechanism class
(validated with the dataviz skill's palette validator: adjacent-pair colour-vision separation passes; the contrast
warning is met with direct labels and the CSV table of each figure). Green and red are not used for MET and NOT MET.
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt                                        # noqa: E402
from matplotlib.lines import Line2D                                    # noqa: E402

from experiments.phase06 import provenance as PV                       # noqa: E402
from experiments.phase06 import reference_data as rd                   # noqa: E402
from experiments.phase06 import score as S                             # noqa: E402

INK, INK2, GRID, AXIS, SURFACE = '#191919', '#666666', '#e7e7e7', '#c2c2c2', '#ffffff'
BAND = '#eef0f2'
CLASS_COLOR = {'C1': '#257de0', 'C2': '#f47230', 'C3': '#00b894', 'C4': '#f2a600', 'C5': '#ee7fac'}
CLASS_LABEL = {'C1': 'C1 DAT capacity', 'C2': 'C2 synthesis', 'C3': 'C3 vesicular loading',
               'C4': 'C4 exocytotic extension', 'C5': 'C5 combinations'}
CLASSES = tuple(CLASS_COLOR)
COND_NAME = {'C': 'Control', 'I': 'Iron deficient (DFOM)', 'R': 'Iron replete (DFOM, then FAC)'}
PRIMARY = (1.0, 120.0)
# arms that stand for a class in line plots: a figure convention, not a frozen rule
LINE_ARMS = (('control', 'Unchanged reference', INK, 'o'), ('datx0.5', 'C1 DAT x0.5', CLASS_COLOR['C1'], 's'),
             ('th@P', 'C2 TH at P target', CLASS_COLOR['C2'], '^'), ('vmat@P', 'C3 VMAT at P target', CLASS_COLOR['C3'], 'D'),
             ('xd_s1800_p3600', 'C4 pore + availability', CLASS_COLOR['C4'], 'v'),
             ('vmat@P+xd', 'C5 VMAT + pore + availability', CLASS_COLOR['C5'], 'P'))


def style():
    plt.rcParams.update({
        'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
        'axes.edgecolor': AXIS, 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': INK2, 'ytick.color': INK2,
        'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.axisbelow': True,
        'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 8.5, 'axes.titlesize': 9.5,
        'axes.titleweight': 'regular', 'axes.titlelocation': 'left', 'legend.frameon': False,
        'lines.linewidth': 1.6, 'figure.dpi': 100, 'savefig.dpi': 200, 'font.family': 'DejaVu Sans'})


def write_table(path, rows):
    rows = list(rows)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def fnum(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return math.nan
    return v


def load(run):
    run = Path(run)
    arms = [r for r in S.read_csv(run / 'arms.csv') if (float(r['bath']), float(r['period'])) == PRIMARY]
    claims = [r for r in S.read_csv(run / 'claims.csv') if (float(r['bath']), float(r['period'])) == PRIMARY]
    cells, _ = S.read_cells(run)
    return dict(arms=arms, claims=claims, cells=cells, drive=json.loads((run / 'drive_selection.json').read_text()),
                verdict=json.loads((run / 'verdict.json').read_text()), scen=S.read_csv(run / 'scenarios.csv'),
                rescue=S.read_csv(run / 'rescue.csv'))


def label_end(ax, x, y, text, dx=0.0, dy=0.0, ha='left', color=None):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords='offset points', ha=ha, va='center', fontsize=7.5,
                color=color or INK)


def save(fig, out, name, rows, note=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f'{name}.png', bbox_inches='tight')
    plt.close(fig)
    write_table(out / f'{name}.csv', rows)
    return name


# ------------------------------------------------------------------------------------ figure 1: endpoint values and bands

PUBLISHED_ROW = {'K4': 'D10', 'K5': 'D11', 'K9': 'D14', 'K10': 'D12', 'K6c': None, 'K7': None}
PANELS = (('K4', 'E1  control F4/F1 (K4)'), ('K5', 'E2  iron-deficient F4/F1 (K5)'),
          ('K7', 'E3  iron-deficient V4-/V1- (K7)'), ('K9', 'E4  F4 iron replete / F4 control (K9)'),
          ('K10', 'E4  iron-replete F4/F1 (K10)'), ('K6c', 'V4-/V1- of I over that of C (K6c)'))


def fig_endpoints(d, out):
    style()
    fam = {r['arm']: r['family'] for r in d['arms']}
    pub = {r['id']: r for r in rd.derived('SEM')}
    rows = []
    fig, axes = plt.subplots(2, 3, figsize=(10.4, 6.6), sharey=True)
    fig.subplots_adjust(top=0.9, bottom=0.15, left=0.13, right=0.985, hspace=0.38, wspace=0.1)
    ypos = {c: i for i, c in enumerate(CLASSES)}
    for ax, (claim, title) in zip(axes.flat, PANELS):
        vals = [(r['arm'], fam.get(r['arm']), fnum(r['value']), r['status'], fnum(r['band_lo']), fnum(r['band_hi']))
                for r in d['claims'] if r['claim'] == claim and r['arm'] in fam]
        lo, hi = [(v[4], v[5]) for v in vals][0]
        xs = [v[2] for v in vals if math.isfinite(v[2])]
        pad = 0.08 * (max(xs + [hi if math.isfinite(hi) else max(xs)]) - min(xs + [lo]))
        x0, x1 = min(xs + [lo]) - pad, max(xs + [hi if math.isfinite(hi) else max(xs)]) + pad
        ax.axvspan(lo, hi if math.isfinite(hi) else x1 + 10, color=BAND, zorder=0, lw=0)
        ax.set_xlim(x0, x1)
        row_id = PUBLISHED_ROW.get(claim)
        if row_id:
            ax.axvline(pub[row_id]['value'], color=INK, lw=1.0, zorder=1)
            ax.annotate('published', (pub[row_id]['value'], -0.5), xytext=(3, 0), textcoords='offset points',
                        fontsize=7.5, color=INK, va='center')
        for arm, cl, v, st, _, _ in vals:
            if cl not in ypos or not math.isfinite(v):
                continue
            ax.plot([v], [ypos[cl]], marker='o', ms=6.5, mfc=CLASS_COLOR[cl], mec=SURFACE, mew=1.5, ls='none', zorder=3)
            rows.append(dict(claim=claim, family=cl, arm=arm, value=v, status=st, band_lo=lo, band_hi=hi))
        ax.set_yticks(range(len(CLASSES)))
        ax.set_yticklabels([CLASS_LABEL[c] for c in CLASSES])
        ax.set_ylim(len(CLASSES) - 0.4, -0.7)
        ax.set_title(title)
        ax.grid(axis='y', visible=False)
    for ax in axes.flat[:3]:
        ax.set_xlabel('')
    fig.suptitle('Frozen claim values of every arm against the published value and the frozen band (primary cell)',
                 x=0.01, y=0.975, ha='left', fontsize=10.5)
    fig.text(0.01, 0.012, 'Each dot is one arm at its calibrated drive. Grey band: frozen claim band (closed interval, lenient '
             'reading of the printed plus/minus). Black line: published ratio.\nK7 and K6c have no published point value '
             '(direction only). K4, K5, K9 and K10 are fitted for arms with a pore state (C4 and C5 with pore):\n'
             'agreement there is by construction. Benchmark agreement or disagreement only, not biological validation.',
             fontsize=7.3, color=INK2, ha='left', va='bottom')
    return save(fig, out, 'fig1_endpoints_vs_bands', rows)


# ------------------------------------------------------------------------------------ figure 2: per-stimulation fraction

def fig_fraction(d, out):
    style()
    meas = rd.load()
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 5.1), sharey=True)
    fig.subplots_adjust(top=0.86, bottom=0.36, left=0.07, right=0.985, wspace=0.08)
    arm_row = {r['arm']: r for r in d['arms']}
    rows = []
    for ax, cond in zip(axes, ('C', 'I', 'R')):
        for k, (aid, label, color, marker) in enumerate(LINE_ARMS):
            drive = d['drive'][aid]
            cond_key = cond
            if cond == 'R':
                cond_key = (arm_row[aid].get('r_star') or 'R0.5') if aid != 'control' else 'C'
            summ = d['cells'][(aid, PRIMARY[0], PRIMARY[1])]['obs'][drive].get(cond_key)
            if summ is None or (aid == 'control' and cond != 'C'):
                continue
            xs = [n + (k - 2.5) * 0.045 for n in (1, 2, 3, 4)]
            ax.plot(xs, summ['F'], color=color, marker=marker, ms=5.5, mfc=color, mec=SURFACE, mew=1.2)
            for n, f in zip((1, 2, 3, 4), summ['F']):
                rows.append(dict(condition=cond, arm=aid, drive_multiplier=drive, stimulation=n, model_fraction=f,
                                 kind='pool fraction G/V' if aid != 'control' and summ.get('Ebar') is None or aid == 'control'
                                 else 'per-event fraction'))
        for n in (1, 4):
            v, pm = rd.val(meas, rd.FRAC[(cond, n)]) / 100., rd.err(meas, rd.FRAC[(cond, n)], 'SEM') / 100.
            ax.errorbar([n], [v], yerr=[pm], fmt='o', ms=7, mfc=SURFACE, mec=INK, mew=1.6, ecolor=INK, elinewidth=1.4,
                        capsize=3, zorder=5)
            rows.append(dict(condition=cond, arm='published', drive_multiplier='', stimulation=n, model_fraction=v,
                             kind=f'printed percent / 100, plus/minus {pm:.2f}'))
        ax.set_title(COND_NAME[cond])
        ax.set_xticks([1, 2, 3, 4])
        ax.set_xlabel('Stimulation')
        ax.set_xlim(0.6, 4.4)
        ax.set_ylim(0.2, 1.0)
    axes[0].annotate('unchanged reference and C1 to C3 arms overlap', (2.5, 0.345), ha='center', va='top', fontsize=7.5,
                     color=INK2)
    axes[0].set_ylabel('Fraction of release')
    handles = [Line2D([], [], color=c, marker=m, ms=5.5, mfc=c, mec=SURFACE, ls='-', label=l) for _, l, c, m in LINE_ARMS]
    handles.append(Line2D([], [], color=INK, marker='o', ms=7, mfc=SURFACE, mec=INK, mew=1.6, ls='none',
                          label='Published (printed values, stimulations 1 and 4 only)'))
    fig.legend(handles=handles, loc='lower center', ncol=4, bbox_to_anchor=(0.5, 0.115), fontsize=7.8)
    fig.suptitle('Fraction of release at each stimulation: published values and one arm per mechanism class',
                 x=0.01, y=0.975, ha='left', fontsize=10.5)
    fig.text(0.01, 0.012, 'Unchanged reference and C1 to C3 arms plot the pool fraction G/V at their calibrated drive (mapping F, '
             'a pool quantity, not the paper\'s per-vesicle ratio of means); C4 and C5 plot the per-event fraction.\n'
             'Published values for stimulations 2 and 3 are plotted in the source only and were not read. Arms are drawn side by '
             'side at each stimulation for legibility.\nIron-replete lines use each arm\'s fitted restoration r*. Class representatives '
             'are a figure convention; the frozen decision rules rank all arms (docs/PHASE_0_6.md).',
             fontsize=7.3, color=INK2, ha='left', va='bottom')
    return save(fig, out, 'fig2_fraction_of_release', rows)


# ------------------------------------------------------------------------------------ figure 3: scorecard

SCORE_CLAIMS = ('K1', 'K1A', 'K2', 'K3', 'K4', 'K5', 'K6', 'K6c', 'K7', 'K7R', 'K8', 'K9', 'K10', 'K11', 'K11A', 'K12', 'K13')


def fig_scorecard(d, out):
    style()
    reps = [r for r in d['arms'] if r['representative'] == 'True' or r['mode'] == 'control']
    reps = [r for r in reps if r['status'] == 'OK']
    order = {c: i for i, c in enumerate(('REF0',) + CLASSES)}
    reps.sort(key=lambda r: (order[r['family']], -fnum(r.get('T')) if r.get('T') else 0))
    cl = {(r['arm'], r['claim']): r for r in d['claims']}
    n = len(SCORE_CLAIMS)
    fig, ax = plt.subplots(figsize=(8.4, 0.2 * len(reps) + 2.3))
    fig.subplots_adjust(top=0.9, bottom=0.115, left=0.2, right=0.985)
    rows = []
    for i, r in enumerate(reps):
        aid = r['arm']
        color = CLASS_COLOR.get(r['family'], INK)
        ax.plot([-0.75], [i], marker='s', ms=6.5, mfc=color, mec=SURFACE, mew=0.8, ls='none', clip_on=False)
        for j, c in enumerate(SCORE_CLAIMS):
            rec = cl.get((aid, c))
            if rec is None:
                continue
            counted = rec['counted'] == 'True'
            st = rec['status']
            size, alpha = (6.2, 1.0) if counted else (4.4, 0.55)
            if st == 'MET':
                ax.plot([j], [i], marker='o', ms=size, mfc=INK, mec=SURFACE, mew=1.0, ls='none', alpha=alpha)
            elif st == 'NOT MET':
                ax.plot([j], [i], marker='o', ms=size, mfc=SURFACE, mec=INK2, mew=1.1, ls='none', alpha=alpha)
            else:
                ax.text(j, i, '\u2013', ha='center', va='center', fontsize=8, color=INK2)
            rows.append(dict(arm=aid, family=r['family'], claim=c, status=st, counted=counted, value=rec['value'],
                             claim_class=rec['claim_class']))
        t, p = r.get('T') or '', r.get('P') or ''
        ax.text(n + 0.2, i, f"{t}" if t else '', ha='center', va='center', fontsize=7.4)
        ax.text(n + 1.3, i, f"{p}" if p else '', ha='center', va='center', fontsize=7.4)
    ax.set_xticks(range(n))
    ax.set_xticklabels(SCORE_CLAIMS, rotation=60, ha='left', fontsize=7.4)
    ax.xaxis.tick_top()
    ax.text(n + 0.2, -1.2, 'T', ha='center', fontsize=8)
    ax.text(n + 1.3, -1.2, 'P', ha='center', fontsize=8)
    ax.set_yticks(range(len(reps)))
    ax.set_yticklabels([r['arm'] for r in reps], fontsize=7.4, color=INK)
    ax.tick_params(axis='y', length=0, pad=2)
    ax.set_xlim(-1.0, n + 1.9)
    ax.set_ylim(len(reps) - 0.4, -0.9)
    ax.grid(axis='y', visible=False)
    for sp in ('left', 'bottom'):
        ax.spines[sp].set_visible(False)
    handles = [Line2D([], [], marker='o', ms=6.2, mfc=INK, mec=SURFACE, ls='none', label='MET'),
               Line2D([], [], marker='o', ms=6.2, mfc=SURFACE, mec=INK2, mew=1.1, ls='none', label='NOT MET'),
               Line2D([], [], marker='o', ms=4.4, mfc=INK, mec=SURFACE, ls='none', alpha=0.55,
                      label='smaller mark: not counted for this arm'),
               Line2D([], [], marker='$\u2013$', ms=6, color=INK2, ls='none', label='not evaluable or not representable')]
    fig.legend(handles=handles, loc='lower center', ncol=4, fontsize=7.3, bbox_to_anchor=(0.55, 0.045))
    fig.suptitle('Claim status of every non-grid arm and the best severity of each grid family (primary cell)',
                 x=0.01, y=0.985, ha='left', fontsize=10.5)
    fig.text(0.01, 0.006, 'T = claims MET among those counted for the arm, P = fitted parameters. Colour square: class (blue C1, orange C2, '
             'teal C3, amber C4, pink C5, ink = unchanged reference).\nFitted claims are FIT or DERIVED in the frozen table; only HELD '
             'claims enter the held-out score. Not independent biological validation.',
             fontsize=7.0, color=INK2, ha='left', va='bottom')
    return save(fig, out, 'fig3_claim_scorecard', rows)


# ------------------------------------------------------------------------------------ figure 4: store, transmission, signatures

LABEL_A = {  # arm -> (text, dx, dy, ha) in points, left panel
    'dat@A': ('C1 DAT at A target', 7, -8, 'left'),
    'th@P': ('C2 TH at P target', -7, 9, 'right'),
    'xd_s1800_p3600': ('C4 pore + availability', -8, -5, 'right'),
    'xa_k0.25': ('C4 availability arms (xa)', 8, 0, 'left'),
    'xc_p900_a4': ('C4 availability arms (xc)', 8, 4, 'left'),
}
LABEL_B = {  # arm -> (text, dx, dy, ha), right panel
    'dat@A': ('C1 DAT at A target', 3, 13, 'left'),
    'leakx4': ('C3 leak x4', -3, 13, 'right'),
    'xb_s300': ('C4 pore only', 6, -13, 'left'),
    'xd_s1800_p3600': ('C4 pore + availability', -10, 13, 'center'),
    'dat0.5+vmat@P+xd': ('C5 DAT x0.5 + VMAT + pore + availability', -3, -13, 'center'),
}


def fig_signatures(d, out, posthoc):
    style()
    watch = S.read_csv(Path(posthoc) / 'watch.csv')
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 5.0))
    fig.subplots_adjust(top=0.87, bottom=0.27, left=0.062, right=0.99, wspace=0.17)
    a, b = axes
    rows = []
    a.plot([0.3, 4.5], [0.3, 4.5], color=AXIS, lw=1.0, zorder=1)
    a.annotate('diagonal: release proportional to store', (0.36, 1.12), fontsize=7.3, color=INK2, ha='left', va='center')
    a.annotate('pore arms (C4, C5):\nstore at or above control,\nrelease below', (1.12, 0.60), xytext=(1.02, 0.86),
               fontsize=7.3, color=INK2, ha='left', va='center',
               arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.9, shrinkA=2, shrinkB=4))
    lo5, hi5 = S.bands('SEM')['K5']
    b.axhspan(lo5, hi5, color=BAND, zorder=0, lw=0)
    b.axvline(1.05, color=AXIS, lw=1.0, ls=(0, (4, 3)), zorder=1)
    for r in watch:
        cl = r['family']
        x, y = fnum(r['V_pre4_ratio']), fnum(r['G4_ratio'])
        k, f = fnum(r['K6c_ratio']), fnum(r['F41_I'])
        a.plot([x], [y], marker='o', ms=6.5, mfc=CLASS_COLOR[cl], mec=SURFACE, mew=1.5, ls='none', zorder=3)
        b.plot([k], [f], marker='o', ms=6.5, mfc=CLASS_COLOR[cl], mec=SURFACE, mew=1.5, ls='none', zorder=3)
        rows.append(dict(arm=r['arm'], family=cl, V_pre4_ratio=x, G4_ratio=y, K6c_ratio=k, F41_I=f,
                         store_up_release_down=r['store_up_release_down']))
        if r['arm'] in LABEL_A:
            t, dx, dy, ha = LABEL_A[r['arm']]
            label_end(a, x, y, t, dx, dy, ha=ha)
        if r['arm'] in LABEL_B:
            t, dx, dy, ha = LABEL_B[r['arm']]
            label_end(b, k, f, t, dx, dy, ha=ha)
    a.set_xscale('log')
    a.set_yscale('log')
    a.set_xlim(0.34, 1.9)
    a.set_ylim(0.32, 4.2)
    a.set_xticks([0.4, 0.6, 0.8, 1.0, 1.4])
    a.set_xticklabels(['0.4', '0.6', '0.8', '1.0', '1.4'])
    a.set_yticks([0.4, 0.6, 1.0, 2.0, 3.0])
    a.set_yticklabels(['0.4', '0.6', '1.0', '2.0', '3.0'])
    a.minorticks_off()
    a.set_xlabel('Store at the onset of stimulation 4, iron deficient / control')
    a.set_ylabel('Evoked release in stimulation 4, iron deficient / control')
    a.set_title('Store and transmission')
    b.set_xlim(0.64, 1.32)
    b.set_ylim(0.64, 1.07)
    b.set_xlabel('Fractional store at stimulation 4 (V4-/V1-), iron deficient / control (K6c)')
    b.set_ylabel('F4/F1 of the iron-deficient group')
    b.set_title('Signature plane')
    b.annotate('K6c band starts at 1.05', (1.05, 0.655), xytext=(4, 0), textcoords='offset points', fontsize=7.2, color=INK2,
               va='bottom')
    b.annotate(f'K5 band {lo5:.2f} to {hi5:.2f}', (1.31, hi5), xytext=(0, 3), textcoords='offset points', fontsize=7.2,
               color=INK2, ha='right')
    b.annotate('faster fractional store loss\nthan control (DAT type)', (0.655, 0.935), fontsize=7.4, color=INK2, va='center')
    b.annotate('slower fractional store loss\n(lower loading or synthesis)', (1.31, 0.935), fontsize=7.4, color=INK2, va='center',
               ha='right')
    handles = [Line2D([], [], marker='o', ms=6.5, mfc=CLASS_COLOR[c], mec=SURFACE, ls='none', label=CLASS_LABEL[c])
               for c in CLASSES]
    fig.legend(handles=handles, loc='lower center', ncol=5, bbox_to_anchor=(0.5, 0.115), fontsize=7.8)
    fig.suptitle('Iron-deficient group against control at stimulation 4, every arm at its calibrated drive (primary cell)',
                 x=0.01, y=0.975, ha='left', fontsize=10.5)
    fig.text(0.01, 0.012,
             'Left: the diagonal is release proportional to the store (the reference structure). C4 and C5 arms that carry the pore state fall below it.\n'
             'Right: the extension arms are fitted to F4/F1 (K5), so their vertical position is by construction; their K6c position is not fitted.\n'
             'Each point is one arm. Post hoc arrangement of the frozen outputs; no verdict changes. Arm values are in the CSV table view.',
             fontsize=7.2, color=INK2, ha='left', va='bottom')
    return save(fig, out, 'fig4_store_transmission_signatures', rows)


# ------------------------------------------------------------------------------------ figure 5: restoration scenarios

RESTORATION_ARMS = (('xd_s1800_p3600', 'C4 pore + availability', CLASS_COLOR['C4'], 'v'),
                    ('xb_s300', 'C4 pore only', CLASS_COLOR['C4'], 's'),
                    ('vmat@P+xd', 'C5 VMAT + pore + availability', CLASS_COLOR['C5'], 'P'))


def fig_restoration(d, out):
    style()
    scen = d['scen']
    sem = {r['id']: r for r in rd.derived('SEM')}
    band = S.bands('SEM')
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 6.4), sharey='row')
    fig.subplots_adjust(top=0.9, bottom=0.2, left=0.075, right=0.985, hspace=0.36, wspace=0.07)
    rows = []
    ticks = {'D6': [0.25, 0.5, 1, 2, 4, 8, 24], 'D6b': [2, 6, 12, 24, 48, 96]}
    spread = {}
    for kind in ticks:
        worst = 0.0
        for field in ('F4_over_control', 'F41'):
            at = {}
            for r in scen:
                if r['kind'] == kind and r['status'] == 'ok' and r['arm'] in {a[0] for a in RESTORATION_ARMS}:
                    at.setdefault(r['param'], []).append(fnum(r[field]))
            worst = max([worst] + [max(v) - min(v) for v in at.values() if len(v) == len(RESTORATION_ARMS)])
        spread[kind] = worst
    for col, (kind, xlabel) in enumerate((('D6', 'Hours at control parameters before the schedule (state lag)'),
                                        ('D6b', 'Time constant of parameter recovery over 24 h, hours (parameter lag)'))):
        for rowi, (field, ylabel, claim, pub) in enumerate((('F4_over_control', 'F4 iron replete / F4 control (K9)', 'K9', 'D14'),
                                                           ('F41', 'F4/F1 of the iron-replete group (K10)', 'K10', 'D12'))):
            ax = axes[rowi, col]
            lo, hi = band[claim]
            ax.axhspan(lo, hi, color=BAND, zorder=0, lw=0)
            for aid, label, color, marker in RESTORATION_ARMS:
                pts = sorted(((fnum(r['param']), fnum(r[field])) for r in scen if r['arm'] == aid and r['kind'] == kind
                              and r['status'] == 'ok'))
                if not pts:
                    continue
                ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, marker=marker, ms=6, mfc=color,
                        mec=SURFACE, mew=1.3)
                rows += [dict(kind=kind, arm=aid, parameter=x, quantity=field, value=y) for x, y in pts]
            v = sem[pub]['value']
            ax.axhline(v, color=INK, lw=1.0, zorder=1)
            ax.annotate(f'published {v:.2f}', (ticks[kind][0] * 0.93, v), xytext=(2, 5), textcoords='offset points', fontsize=7.4,
                        color=INK)
            ax.annotate(f'{claim} band {lo:.2f} to {hi:.2f}', (ticks[kind][0] * 0.93, lo), xytext=(2, 3), textcoords='offset points',
                        fontsize=7.2, color=INK2, ha='left')
            ax.set_xscale('log')
            ax.set_xticks(ticks[kind])
            ax.set_xticklabels([str(t) for t in ticks[kind]])
            ax.minorticks_off()
            ax.set_xlim(ticks[kind][0] * 0.9, ticks[kind][-1] * 1.1)
            ax.set_xlabel(xlabel if rowi == 1 else '')
            if col == 0:
                ax.set_ylabel(ylabel)
            ax.set_title('State lag (D6)' if kind == 'D6' else 'Parameter lag (D6b)')
            if rowi == 0:
                ax.annotate('the three arms coincide (largest difference %.2g)' % spread[kind],
                            (0.98, 0.94), xycoords='axes fraction', fontsize=7.2, color=INK2, ha='right', va='top')
    handles = [Line2D([], [], color=c, marker=m, ms=6, mfc=c, mec=SURFACE, label=l) for _, l, c, m in RESTORATION_ARMS]
    handles.append(Line2D([], [], color=INK, lw=1.0, label='published value (printed fractions)'))
    fig.legend(handles=handles, loc='lower center', ncol=4, bbox_to_anchor=(0.5, 0.075), fontsize=7.8)
    fig.suptitle('Iron-replete group in the extension arms: relaxation of states (D6) against recovery of parameters (D6b)',
                 x=0.01, y=0.975, ha='left', fontsize=10.5)
    fig.text(0.01, 0.012,
             'D6: parameters are at control values at time zero and the states relax from the iron-deficient equilibrium for the hours shown. '
             'D6b: the parameters recover with a first-order lag\nover the 24 h repletion and the schedule runs at the values reached. '
             'The model has no recovery time of its own, so the lags are scenarios, not estimates; they say nothing about damage or permanence.\n'
             'Grey bands are the frozen K9 and K10 bands. The published restoration of F4 is incomplete (0.30 of the gap between iron deficient and control, D18).',
             fontsize=7.2, color=INK2, ha='left', va='bottom')
    return save(fig, out, 'fig5_restoration_state_vs_parameter_lag', rows)


# ------------------------------------------------------------------------------------ figure 6: interval dependence (post hoc)

def fig_interval(d, out, posthoc):
    style()
    isi = [r for r in S.read_csv(Path(posthoc) / 'isi.csv') if r['status'] == 'ok']

    def series(arm, cond, field):
        pts = sorted((fnum(r['period']), fnum(r[field])) for r in isi if r['arm'] == arm and r['cond'] == cond)
        return [p for p in pts if math.isfinite(p[1])]

    fig, axes = plt.subplots(1, 3, figsize=(11.2, 4.3))
    fig.subplots_adjust(top=0.84, bottom=0.27, left=0.058, right=0.985, wspace=0.27)
    rows = []
    tau_s_style = (('xd_s300_p3600', 'tau_s 300 s', '-'), ('xd_s1800_p3600', 'tau_s 1800 s', '--'))
    ramp = {'900': '#9ecae1', '3600': '#4292c6', '14400': '#08519c'}
    for ax, cond, pub, title in ((axes[0], 'C', 1.5536, 'F4/F1, control'), (axes[1], 'I', 0.7213, 'F4/F1, iron deficient')):
        for aid, label, ls in tau_s_style:
            pts = series(aid, cond, 'F41')
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=INK, ls=ls, marker='o', ms=5, mfc=INK, mec=SURFACE, mew=1.2)
            label_end(ax, pts[-1][0], pts[-1][1], label, 5, 0)
            rows += [dict(panel=title, arm=aid, interval_s=x, value=y) for x, y in pts]
        ax.axhline(1.0, color=AXIS, lw=1.0)
        ax.plot([120], [pub], marker='D', ms=7.5, mfc=SURFACE, mec=INK, mew=1.6, ls='none', zorder=5)
        ax.annotate('published, 120 s', (120, pub), xytext=(9, 9 if cond == 'C' else -13), textcoords='offset points', fontsize=7.4,
                    color=INK)
        ax.set_title(title)
        ax.set_ylabel('F4/F1')
    ax = axes[2]
    for tp in ('900', '3600', '14400'):
        aid = f'xd_s1800_p{tp}'
        pts = series(aid, 'C', 'E41')
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=ramp[tp], marker='o', ms=5, mfc=ramp[tp], mec=SURFACE, mew=1.2)
        label_end(ax, pts[-1][0], pts[-1][1], f'tau_p {int(tp)} s', 5, 0)
        rows += [dict(panel='E4/E1 (control; equal in iron deficient)', arm=aid, interval_s=x, value=y) for x, y in pts]
    ax.set_yscale('log')
    ax.set_title('E4/E1, events per vesicle (control = iron deficient)')
    ax.set_ylabel('E4/E1')
    for ax in axes:
        ax.set_xscale('log')
        ax.set_xticks([30, 60, 120, 240, 480, 960])
        ax.set_xticklabels(['30', '60', '120', '240', '480', '960'])
        ax.set_xlim(25, 2300)
        ax.minorticks_off()
        ax.set_xlabel('Onset-to-onset interval, s')
    fig.suptitle('Interval dependence of the fitted extension (post hoc, calibrated at 120 s only)',
                 x=0.01, y=0.975, ha='left', fontsize=10.5)
    fig.text(0.01, 0.012,
             'The pore state sets how F4/F1 changes with the interval (tau_s) and the availability state how E4/E1 does (tau_p); each quantity depends on one time constant only.\n'
             'Pore rate and onset fraction were fitted at 120 s, so other intervals are predictions of the extension and are untested: the source read reports no other interval.\n'
             'E4/E1 is equal in control and iron deficient in these arms (the lesion acts on the pore only; largest difference 3e-10). Calibrated drive 640. No verdict changes.',
             fontsize=7.2, color=INK2, ha='left', va='bottom')
    return save(fig, out, 'fig6_interval_dependence_posthoc', rows)


SOURCES = ('experiments/phase06/figures.py', 'experiments/phase06/provenance.py', 'experiments/phase06/score.py',
           'experiments/phase06/reference_data.py', 'experiments/phase06/protocol_constants.py')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--posthoc', default=None)
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    used = list(sys.argv[1:] if argv is None else argv)
    d = load(args.run)
    made = [fig_endpoints(d, args.out), fig_fraction(d, args.out), fig_scorecard(d, args.out)]
    inputs = [p for p in sorted(Path(args.run).glob('*')) if p.is_file()]
    if args.posthoc:
        made += [fig_signatures(d, args.out, args.posthoc), fig_restoration(d, args.out),
                 fig_interval(d, args.out, args.posthoc)]
        inputs += [p for p in sorted(Path(args.posthoc).glob('*.csv'))]
    outputs = [Path(args.out) / f'{name}{ext}' for name in made for ext in ('.png', '.csv')]
    PV.write_manifest(Path(args.out) / 'figures_manifest.json', 'experiments.phase06.figures', used, SOURCES, inputs, outputs,
                      extra=dict(figures=made, random_seeds='none; deterministic', label='figures draw frozen outputs; '
                                 'post hoc figures draw the post hoc tables and change no verdict'))
    print('figures written to', args.out, made)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
