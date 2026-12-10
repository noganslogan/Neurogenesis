"""POST HOC figure for the Phase 0.5 Stage A3 report, section 4.1. Not a scored cell. Changes no verdict.

    python -m experiments.phase05a3.posthoc_plot

Draws retention R_n = [g_n/g_1](S) / [g_n/g_1](WT) against pulse number on a log axis, in two panels.
Panel A, systems with a larger first pulse: DAT gain d = 1.25 and 1.5 from the stored arrays, and the TH-capacity
gain matched to the d = 1.5 first release (post hoc prediction PA1), which is re-integrated here for 400 pulses
with the same code and settings as `posthoc_runs.run_pa1` and checked against the value recorded in
`results/phase-0.5A3/posthoc/predictions_runs.csv`. Panel B, systems with a smaller first pulse: the DAT lesions
d = 0.75 and 0.5 and the TH systems matched to them on first release (the C4 comparison), from the stored arrays.

Colour is route (DAT blue, TH orange); line style repeats it (DAT solid, TH dashed) and every curve is named at
its end, so identity is never colour alone. The orange sits below 3:1 against the white surface, so the visible
labels and the stored arrays (`tables.log`, table T1 and T1b) serve as the table view. The two-hue palette was
checked with the dataviz validator (light surface): all checks pass, with that single contrast warning.
"""
import csv
import json
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np

from experiments.phase05a3 import engine as E
from experiments.phase05a3.posthoc_runs import PA1_PULSES, retention_from_gross, short_train
from experiments.phase05a3.posthoc_tables import OUT, RUN, Arrays, extremum, retention

INK, MUTED, GRID, WASH = '#191919', '#666666', '#e6e6e6', '#f2f2f2'
DAT, TH = '#257de0', '#f47230'
N_MAX = 3600


def n0_9(r):
    """First n >= 11 with R_n < 0.9 (1-based), or None."""
    below = np.flatnonzero(r[10:] < 0.9)
    return int(below[0]) + 11 if below.size else None


def th_gain_curve(a):
    """The PA1 system: TH gain matched on first release to d = 1.5, 400 pulses."""
    g1_wt = float(a.metrics['V0/d1']['g1'])
    target = float(a.metrics['V0/d1.5']['O'])
    phi = E.match_phi(target, g1_wt, lo=1., hi=4.)
    res = short_train(E.Spec('PH/thgain', phi=phi, pulses=PA1_PULSES))
    return phi, retention_from_gross(res['cols']['gross'], a.col('V0/d1', 'gross')[:PA1_PULSES])


def check_against_pa1(r):
    """The curve must reproduce the value that POSTHOC.md's PA1 recorded (min 0.8313 at n = 79)."""
    with open(OUT / 'predictions_runs.csv', newline='') as fh:
        row = next(x for x in csv.DictReader(fh) if x['id'] == 'PA1')
    m = re.search(r'min R=([0-9.]+) at n=(\d+)', row['value'])
    lo, n_lo = extremum(r, 'min')
    assert abs(lo - float(m.group(1))) < 5e-5 and n_lo == int(m.group(2)), (lo, n_lo, row['value'])
    return lo, n_lo


def style(ax, ylim, title):
    ax.set_xscale('log')
    ax.set_xlim(1, N_MAX)
    ax.set_ylim(*ylim)
    ax.set_title(title, loc='left', fontsize=10, color=INK, pad=8)
    ax.set_xlabel('Pulse number n (log scale)')
    ax.yaxis.grid(True, color=GRID, lw=1, zorder=0)
    ax.set_axisbelow(True)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    ax.set_xticks([1, 10, 100, 1000, 3600])
    ax.set_xticklabels(['1', '10', '100', '1000', '3600'])
    ax.tick_params(length=3)


HALO = [pe.withStroke(linewidth=3, foreground='white')]


def end_label(ax, x, y, text, dx=6, dy=0):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords='offset points', va='center', ha='left',
                fontsize=8, color=INK, annotation_clip=False)


def dot(ax, x, y, colour, size=8):
    ax.plot([x], [y], ls='none', marker='o', ms=size, color=colour, mec='white', mew=1.5, zorder=6,
            clip_on=False)


def note_row(ax, xa, ya, colour, text):
    """A coloured dot in axes coordinates with its note beside it in the text colour."""
    ax.plot([xa], [ya], ls='none', marker='o', ms=7, color=colour, mec='white', mew=1.2, zorder=7,
            transform=ax.transAxes, clip_on=False)
    ax.text(xa + 0.025, ya, text, transform=ax.transAxes, fontsize=8, color=INK, va='center', ha='left', zorder=7)


def main():
    a = Arrays()
    wt = 'V0/d1'
    n = np.arange(1, N_MAX + 1)
    phi, r_th = th_gain_curve(a)
    lo_th, n_lo_th = check_against_pa1(r_th)
    r15, r125 = retention(a, 'V0/d1.5', wt), retention(a, 'V0/d1.25', wt)
    lo15, n_lo15 = extremum(r15, 'min')
    with open(RUN / 'roots.json') as fh:
        phi_star = {d: v['phi'] for d, v in json.load(fh)['phi_star'].items()}

    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#cfcfcf', 'text.color': INK, 'axes.labelcolor': MUTED,
                         'xtick.color': MUTED, 'ytick.color': MUTED, 'font.family': 'DejaVu Sans'})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 5.7))
    fig.subplots_adjust(left=0.06, right=0.90, top=0.80, bottom=0.215, wspace=0.30)

    # ------------------------------------------------------------------ panel A: gain
    style(ax1, (0.64, 1.44), 'A. Larger first pulse (gain)')
    ax1.set_ylabel('Retention R_n against the wild type (wild type = 1)')
    ax1.axhspan(0.64, 0.98, color=WASH, zorder=1, lw=0)
    ax1.axhline(1.0, color='#bdbdbd', lw=1, zorder=2)
    ax1.axvline(300, color='#bdbdbd', lw=1, zorder=2)
    ax1.text(280, 1.425, 'scored cell, n = 300', fontsize=8, color=MUTED, va='top', ha='right')
    ax1.text(1.25, 0.972, 'C2 floor 0.98', fontsize=8, color=MUTED, va='top', ha='left')
    ax1.plot(n[:PA1_PULSES], r_th, color=TH, lw=2, ls=(0, (5, 2.5)), zorder=4, solid_capstyle='round')
    ax1.plot(n, r125, color=DAT, lw=2, zorder=3, solid_capstyle='round')
    ax1.plot(n, r15, color=DAT, lw=2, zorder=3, solid_capstyle='round')
    end_label(ax1, N_MAX, r15[-1], 'DAT d = 1.5')
    end_label(ax1, N_MAX, r125[-1], 'DAT d = 1.25')
    end_label(ax1, PA1_PULSES, r_th[-1], 'TH gain', dx=7)
    dot(ax1, 300, float(r15[299]), DAT)
    dot(ax1, 300, float(r125[299]), DAT)
    dot(ax1, n_lo15, lo15, DAT, size=7)
    dot(ax1, n_lo_th, lo_th, TH, size=7)
    note_row(ax1, 0.035, 0.205, TH, f'TH gain φ = {phi:.2f}: min {lo_th:.3f} at n = {n_lo_th}')
    note_row(ax1, 0.035, 0.140, DAT, f'DAT d = 1.5: min {lo15:.3f} at n = {n_lo15}')
    note_row(ax1, 0.035, 0.075, DAT, f'at n = 300: d = 1.5 {r15[299]:.3f}, d = 1.25 {r125[299]:.3f}')

    # ------------------------------------------------------------------ panel B: loss, DAT against matched TH
    style(ax2, (0.38, 1.36), 'B. Smaller first pulse (loss), TH matched on first release')
    ax2.axhline(1.0, color='#bdbdbd', lw=1, zorder=2)
    ax2.axhline(0.9, color='#bdbdbd', lw=1, zorder=2)
    ax2.text(1.25, 0.905, '0.9, the n₀.₉ threshold', fontsize=8, color=MUTED, va='bottom')
    series = [('V0/d0.75', DAT, '-'), ('V0/thstar_d0.75', TH, (0, (5, 2.5))),
              ('V0/d0.5', DAT, '-'), ('V0/thstar_d0.5', TH, (0, (5, 2.5)))]
    ends = {}
    for jid, colour, ls in series:
        r = retention(a, jid, wt)
        ax2.plot(n, r, color=colour, lw=2, ls=ls, zorder=3 if colour == DAT else 4, solid_capstyle='round')
        ends[jid] = r
        c = n0_9(r)
        if c is not None:
            dot(ax2, c, float(r[c - 1]), colour)
            place = {'V0/thstar_d0.75': ((0, 11), 'center', 'bottom'), 'V0/thstar_d0.5': ((-8, -4), 'right', 'top')}.get(
                jid, ((0, -12), 'center', 'top'))
            t = ax2.annotate(str(c), (c, float(r[c - 1])), xytext=place[0], textcoords='offset points',
                             ha=place[1], va=place[2], fontsize=8.5, color=INK)
            t.set_path_effects(HALO)
    for jid, text, dy in (('V0/thstar_d0.75', f'TH φ = {phi_star["0.75"]:.3f}', 0), ('V0/thstar_d0.5', f'TH φ = {phi_star["0.5"]:.3f}', 3),
                          ('V0/d0.75', 'DAT d = 0.75', -3), ('V0/d0.5', 'DAT d = 0.5', 0)):
        end_label(ax2, N_MAX, float(ends[jid][-1]), text, dy=dy)
    ax2.plot([0.03], [0.065], ls='none', marker='o', ms=7, color='#7a7a7a', mec='white', mew=1.2, zorder=7,
             transform=ax2.transAxes, clip_on=False)
    ax2.text(0.055, 0.065, 'first n ≥ 11 with R_n < 0.9, labelled with its n', transform=ax2.transAxes, fontsize=8,
             color=INK, va='center', ha='left')

    # legend (identity by line style and colour; the curves are also named at their ends)
    handles = [plt.Line2D([], [], color=DAT, lw=2, ls='-', label='DAT-capacity change (solid)'),
               plt.Line2D([], [], color=TH, lw=2, ls=(0, (5, 2.5)), label='TH-capacity change (dashed), matched to a DAT system on first release')]
    fig.legend(handles=handles, loc='upper left', bbox_to_anchor=(0.06, 0.905), ncol=2, frameon=False, fontsize=8.5,
               handlelength=2.6, columnspacing=2.0)

    fig.text(0.06, 0.955, 'Retention of gross release per pulse against the wild type, 3600-pulse train at 1 Hz '
             '(Best 2009 equations, one terminal)', fontsize=11, color=INK, va='center', ha='left')
    fig.text(0.06, 0.07, 'Post hoc figure for Stage A3. Not a scored cell; no verdict depends on it. Model-internal: no biological data, '
             'no iron, no clinical comparison.\n'
             'R_n = [g_n/g_1](S) / [g_n/g_1](WT), g_n = gross release of pulse n. The DAT curves and all of panel B come from the stored run arrays;\n'
             'the TH gain curve in A is re-integrated for 400 pulses and reproduces the value recorded for prediction PA1.',
             fontsize=8, color=MUTED, va='center', ha='left', linespacing=1.5)
    out = OUT / 'retention_vs_pulse.png'
    fig.savefig(out, dpi=200, facecolor='white')
    print(f'wrote {out}')
    print(f'TH gain phi* = {phi:.6f}; min R = {lo_th:.4f} at n = {n_lo_th} (matches PA1)')
    print(f'DAT d = 1.5 min R = {lo15:.4f} at n = {n_lo15}; R300 = {r15[299]:.4f}; d = 1.25 R300 = {r125[299]:.4f}')
    for jid, r in ends.items():
        print(f'{jid:18s} n09 = {n0_9(r)}  R3600 = {r[-1]:.4f}')


if __name__ == '__main__':
    main()
