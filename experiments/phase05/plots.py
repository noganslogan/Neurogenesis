"""Figure for the Phase 0.5 Stage A report: onset ratio against retention.

    python -m experiments.phase05.plots --run results/phase-0.5

Reads the frozen metrics.csv. Marker shape carries identity in addition to colour.
Palette validated with the dataviz validator (light surface): all checks pass, with
the contrast warning met by direct labels and by metrics.csv as the table view.
"""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

INK, MUTED, GRID = '#191919', '#666666', '#efefef'
SERIES = [  # (label, arm, colour, marker)
    ('Reference structure', 'REF', '#257de0', 'o'),
    ('E1, A_max 5', 'E1_A5_tau60_rho1', '#f47230', 's'),
    ('E1, A_max 20', 'E1_A20_tau60_rho1', '#00b894', '^'),
]
DAT = ('Reference, DAT-only (d 0.75)', '#f2a600', 'D')
PHI = [(1., 'chronic_phi1_d1'), (.75, 'chronic_phi0.75_d1'), (.5, 'chronic_phi0.5_d1'),
       (.25, 'chronic_phi0.25_d1'), (.1, 'chronic_phi0.1_d1')]
PANELS = [('S1_k3', 'Sustained 3x drive, EDA excess'), ('S2', 'Pulse train, peak excess')]
ROWS = [('R1800', 'Retention at 30 min', .80), ('R3600', 'Retention at 60 min', .50)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', default='results/phase-0.5')
    run = Path(ap.parse_args().run)
    with open(run / 'metrics.csv') as f:
        rows = {(r['sid'], r['arm'], r['schedule']): r for r in csv.DictReader(f)}

    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': GRID, 'text.color': INK,
                         'axes.labelcolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED})
    fig, axes = plt.subplots(2, 2, figsize=(9, 7.2), sharex=True)
    for j, (schedule, panel_title) in enumerate(PANELS):
        for i, (key, ylabel, ymax_sig) in enumerate(ROWS):
            ax = axes[i][j]
            ax.axvspan(.80, 1.4, ymin=0, ymax=1, color='#f2f2f2', zorder=0)
            ax.fill_between([.80, 1.4], 0, ymax_sig, color='#d9e8fb', zorder=1, linewidth=0)
            ax.axhline(1, color=GRID, lw=1, zorder=1)
            for label, arm, colour, marker in SERIES:
                pts = [(float(rows[(s, arm, schedule)]['O']), float(rows[(s, arm, schedule)][key]), phi)
                       for phi, s in PHI]
                ax.plot([p[0] for p in pts], [p[1] for p in pts], color=colour, lw=2, zorder=3,
                        solid_capstyle='round')
                ax.plot([p[0] for p in pts], [p[1] for p in pts], ls='none', marker=marker, ms=7,
                        color=colour, mec='white', mew=1.5, zorder=4, label=label)
                if arm == 'REF':
                    # Onset ratio is nearly identical across arms at a given phi, so one
                    # label strip along the top avoids collisions with the markers.
                    for x, y, phi in pts[1:]:
                        ax.text(x, 1.205, f'φ {phi:g}', ha='center', va='top', fontsize=8, color=MUTED)
            d = rows[('chronic_phi1_d0.75', 'REF', schedule)]
            ax.plot(float(d['O']), float(d[key]), ls='none', marker=DAT[2], ms=8, color=DAT[1],
                    mec='white', mew=1.5, zorder=5, label=DAT[0])
            ax.plot(1, 1, ls='none', marker='o', ms=7, mfc='white', mec=MUTED, mew=1.5, zorder=5)
            ax.set_xlim(.35, 1.3)
            ax.set_ylim(.3 if key == 'R3600' else .45, 1.22)
            for spine in ('top', 'right'):
                ax.spines[spine].set_visible(False)
            ax.set_ylabel(ylabel)
            if i == 0:
                ax.set_title(panel_title, fontsize=10, color=INK, loc='left')
            if i == 1:
                ax.set_xlabel('Onset ratio (1 = reference)')
            ax.text(1.29, ymax_sig - .02, 'signature region', ha='right', va='top', fontsize=8,
                    color='#1757ac')
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=4, frameon=False, fontsize=9,
               bbox_to_anchor=(.5, .015))
    fig.suptitle('Onset ratio against retention under chronic TH-capacity caps', x=.07, y=.985,
                 ha='left', fontsize=12, color=INK)
    fig.text(.07, .945, 'Hollow circle: reference system. φ is the TH capacity fraction; it is not an iron '
             'level. Frozen readout, with thresholds that are analyst conventions.',
             fontsize=8, color=MUTED, ha='left')
    fig.text(.07, .075, 'Post-hoc: the extracellular readout departs from store-based retention by up to about 0.12 '
             '(posthoc.log). A property of these equations, not biological evidence.',
             fontsize=8, color=MUTED, ha='left')
    fig.tight_layout(rect=(0, .1, 1, .93))
    out = run / 'onset_vs_retention.png'
    fig.savefig(out, dpi=170, facecolor='white')
    print(out)


if __name__ == '__main__':
    main()
