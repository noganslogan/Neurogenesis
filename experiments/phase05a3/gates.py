"""Phase 0.5 Stage A3 verification gates (PROTOCOL.md, Numerical acceptance).

Passing a gate supports a numerical claim only: the code reproduces archived outputs, an
independent solver, or an algebraic identity. None of it says anything about biology.
Every function returns a record `dict(gate, name, passed, measured, tolerance, detail)`.
"""
import csv
import math
from pathlib import Path

import numpy as np

from experiments.phase05 import engine as A
from experiments.phase05a3 import engine as E
from neurogenesis.model import BASE, Feedback, derivative, equilibrium, fluxes

ARCHIVE_STAGE_A = Path('results/phase-0.5/s2_pulses.npz')
# The frozen gate names WT, d = 0.75 and TH phi = 0.5. TH phi = 0.75 and 0.25 are archived too and are
# checked as well (errata of 10 December 2026, second entry).
ARCHIVE_STAGE_A_KEYS = {E.WT: 'chronic_phi1_d1__REF', E.v0_dat(.75): 'chronic_phi1_d0.75__REF',
                        E.v0_th(.5): 'chronic_phi0.5_d1__REF', E.v0_th(.75): 'chronic_phi0.75_d1__REF',
                        E.v0_th(.25): 'chronic_phi0.25_d1__REF'}
ARCHIVE_BLOCK = {form: Path(f'results/phase-0.2C-2/pulses_control_{form}_0.6_b0.5.csv')
                 for form in E.BLOCK_FORMS}

# Gate 5. Atlas interaction table, th = 1 rows: pulse-1000 late release, DAT-only column and
# wild-type column. Source: origin/phase-0.5b-1 at e693cb0515079f3fbb73955215d83c91c34a2e49,
# results/phase-0.5B-1/interaction_analysis.csv (SHA-256 3472030480ce8d383d1523a4ee4fba33edfc29b1
# a0e13556230311fc85b72760). The protocol froze the ratios rounded to four decimals.
ATLAS_DAT_ONLY = {.25: 0.0804129037101, .5: 0.188720144148, .75: 0.345192590517,
                  1.25: 0.741447023047, 1.5: 0.916842294559}
ATLAS_WT = 0.544867498156
ATLAS_FROZEN = {.25: 0.1476, .5: 0.3464, .75: 0.6335, 1.25: 1.3608, 1.5: 1.6827}
ATLAS_TOL = 1e-4
# Resting store of the DAT-only systems, th = 1 rows of results/phase-0.5B-1/factorial_equilibria.csv at
# origin/phase-0.5b-1 e693cb0515079f3fbb73955215d83c91c34a2e49 (SHA-256 42aba3080e880c14...), column vda.
ATLAS_REST_VDA = {.25: 49.4233977589, .5: 59.2887253061, .75: 70.400654507, 1.: 80.9662130482,
                  1.25: 90.4949242142, 1.5: 98.906886008}
ATLAS_REST_TOL = 1e-8


def record(gate, name, passed, measured, tolerance, detail=''):
    return dict(gate=gate, name=name, passed=bool(passed), measured=measured,
                tolerance=tolerance, detail=detail)


def rel_error(a, b):
    """max |a - b| / |b| elementwise; 0 where both are exactly zero."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    diff = np.abs(a - b)
    scale = np.abs(b)
    with np.errstate(divide='ignore', invalid='ignore'):
        r = np.where(diff == 0, 0., diff / scale)
    return float(np.max(r))


def gate1_equilibrium():
    """Gate 1, part a: the V0 WT reproduces the reference equilibrium on all nine states."""
    y = equilibrium(E.variant_params('V0'))
    diff = float(np.max(np.abs(y - E.REFERENCE)))
    return record('1a', 'V0 WT equals the reference equilibrium (max abs, uM)', diff < 1e-6, diff, 1e-6)


def gate1_loop(pulses=50):
    """Gate 1, part b: the A3 train loop equals Stage A train() to 1e-12 relative."""
    worst, detail = 0., {}
    for jid in (E.WT, E.v0_dat(.75), E.v0_th(.5)):
        spec = E.spec_of(jid)
        p, q, y, _ = E.build(spec)
        ref, _ = A.train(y, 0., p, None, pulses=pulses)
        new, _, _, _ = E.run_train(y, q, pulses)
        err = max(rel_error(new[c], ref[c]) for c in E.TRAIN_COLS if c not in ('err', 'min_state'))
        detail[jid] = err
        worst = max(worst, err)
    return record('1b', f'A3 train loop equals Stage A train() over {pulses} pulses (max rel)',
                  worst <= 1e-12, worst, 1e-12, str(detail))


def gate1_archive(gross_by_jid):
    """Gate 1, part c: archived Stage A gross for WT, d = 0.75 and TH phi = 0.5 at every pulse."""
    z = np.load(ARCHIVE_STAGE_A)
    columns = [str(c) for c in z['columns']]
    gi = columns.index('gross')
    worst, detail = 0., {}
    for jid, key in ARCHIVE_STAGE_A_KEYS.items():
        if jid not in gross_by_jid:
            detail[jid] = 'missing'
            worst = math.inf
            continue
        err = rel_error(gross_by_jid[jid], z[key][:, gi])
        detail[jid] = err
        worst = max(worst, err)
    return record('1c', 'A3 V0 gross equals archived Stage A gross at every pulse (max rel)',
                  worst <= 1e-6, worst, 1e-6, str(detail))


def gate2_feedback_arms():
    """Gate 2: arms by parameters equal the code's Feedback switches in the derivative."""
    y0 = equilibrium(BASE)
    y1 = y0 * (1 + .1 * np.sin(np.arange(1, 10)))
    pairs = {'F1': Feedback(autoreceptors=False), 'F2': Feedback(th_ki_c=math.inf),
             'F3': Feedback(autoreceptors=False, th_ki_c=math.inf)}
    worst, detail = 0., {}
    for arm, feedback in pairs.items():
        p = E.variant_params(arm)
        for label, y in (('equilibrium', y0), ('perturbed', y1)):
            a = np.asarray(derivative(0, y, p))
            b = np.asarray(derivative(0, y, BASE, feedback))
            err = float(np.max(np.abs(a - b)))
            detail[f'{arm}/{label}'] = err
            worst = max(worst, err)
    return record('2', 'feedback arms by parameters equal Feedback switches (max abs derivative)',
                  worst <= 1e-9, worst, 1e-9, str(detail))


def gate3_autoreceptor_shapes():
    """Gate 3: auto(auto_ref) = 1 to 1e-12 and the resting TH flux within 2e-3 of the reference."""
    th_ref = fluxes(E.REFERENCE, BASE)['TH']
    worst_auto, worst_th, detail = 0., 0., {}
    for name in E.AUTO_SHAPE_VARIANTS:
        p = E.variant_params(name)
        a = float(abs(E.auto_factor(p, p.auto_ref) - 1.))
        y = equilibrium(p)
        t = float(abs(fluxes(y, p)['TH'] / th_ref - 1.))
        detail[name] = dict(auto_error=a, th_rel=t)
        worst_auto, worst_th = max(worst_auto, a), max(worst_th, t)
    passed = worst_auto <= 1e-12 and worst_th <= 2e-3
    return record('3', 'autoreceptor variants keep auto(auto_ref) = 1 and resting TH flux',
                  passed, dict(auto=worst_auto, th_rel=worst_th), dict(auto=1e-12, th_rel=2e-3),
                  str(detail))


def gate4_block_archive(pulses=10):
    """Gate 4: Phase 0.2C-2 low-turnover system at b = 0.5, first ten pulses, archived helpers."""
    from experiments.phase02c1.engine import params as turnover_params
    from experiments.phase02c2.trains import blocked
    worst, detail = 0., {}
    start = equilibrium()
    for form in E.BLOCK_FORMS:
        with ARCHIVE_BLOCK[form].open() as f:
            archived = np.array([float(r['gross']) for r in csv.DictReader(f)])[:pulses]
        q = blocked(turnover_params(.6), .5, form)
        cols, _, _, _ = E.run_train(start, q, pulses)
        err = float(np.max(np.abs(cols['gross'] - archived)))
        detail[form] = err
        worst = max(worst, err)
    return record('4', 'first ten pulses of the archived low-turnover b = 0.5 trains (max abs, uM-eq)',
                  worst <= 1e-5, worst, 1e-5, str(detail))


def gate5_atlas(gross_by_jid, source_ratios=None):
    """Gate 5: V0 DAT-only pulse-1000 gross ratios to WT against the atlas.

    Primary comparison (erratum of 10 December 2026, written before any model output):
    the full-precision atlas ratios dat_only / wt. The frozen four-decimal values are
    compared as well and reported, because a perfect match differs from them by up to
    1.2e-4 relative at d = 0.25. A disagreement is a discrepancy report and does not
    block scoring.
    """
    exact = {d: ATLAS_DAT_ONLY[d] / ATLAS_WT for d in ATLAS_DAT_ONLY}
    got, detail, worst_exact, worst_frozen = {}, {}, 0., 0.
    wt = gross_by_jid.get(E.WT)
    for d in exact:
        jid = E.v0_dat(d)
        if wt is None or jid not in gross_by_jid:
            detail[d] = 'missing'
            worst_exact = worst_frozen = math.inf
            continue
        got[d] = float(gross_by_jid[jid][999] / wt[999])
        e1, e2 = abs(got[d] / exact[d] - 1.), abs(got[d] / ATLAS_FROZEN[d] - 1.)
        detail[d] = dict(got=got[d], atlas=exact[d], rel_full=e1, frozen_4dp=ATLAS_FROZEN[d], rel_4dp=e2)
        worst_exact, worst_frozen = max(worst_exact, e1), max(worst_frozen, e2)
    return record('5', 'atlas cross-code agreement of pulse-1000 gross ratios (max rel)',
                  worst_exact <= ATLAS_TOL, dict(full_precision=worst_exact, frozen_4dp=worst_frozen),
                  ATLAS_TOL, str(detail))


def gate6_radau(lsoda, radau, indices=(1, 100, 300, 1000, 3600)):
    """Gate 6: Radau replays equal LSODA gross at n in {1, 100, 300, 1000, 3600} to 1e-5 relative."""
    worst, detail = 0., {}
    for jid, rid in (('V0/d1', 'R6/wt'), ('V0/d0.75', 'R6/d0.75')):
        if jid not in lsoda or rid not in radau:
            detail[jid] = 'missing'
            worst = math.inf
            continue
        a = np.array([lsoda[jid][n - 1] for n in indices])
        b = np.array([radau[rid][n - 1] for n in indices])
        detail[jid] = rel_error(b, a)
        worst = max(worst, detail[jid])
    return record('6', 'Radau replays equal LSODA gross at sampled pulses (max rel)',
                  worst <= 1e-5, worst, 1e-5, str(detail))


def gate7_roots(roots):
    """Gate 7: matched first-release ratios, c* resting TH flux and m* peak excess."""
    problems, measured = [], {}
    for d in E.MATCHED_D:
        r = roots['phi_star'].get(d)
        if r is None:
            problems.append(f'phi_star d={d:g} missing')
            continue
        measured[f'phi_star_d{d:g}'] = r['abs_diff']
        if r['abs_diff'] > E.MATCH_TOL_FIRST_RELEASE:
            problems.append(f'phi_star d={d:g} mismatch {r["abs_diff"]:.3g}')
        if not .05 + 1e-9 < r['phi'] < 1. - 1e-9:
            problems.append(f'phi_star d={d:g} = {r["phi"]:.6g} sits at a bracket end')
        if not r['target_ratio'] < 1. - 1e-6:
            problems.append(f'phi_star d={d:g}: the DAT partner does not lower first release (target {r["target_ratio"]:.6g})')
    c = roots['c_star']
    if c is None:
        problems.append('c_star missing')
    else:
        measured['c_star'] = c['abs_diff']
        if c['abs_diff'] > E.MATCH_TOL_TH_REST:
            problems.append(f'c_star mismatch {c["abs_diff"]:.3g}')
        if not 1. + 1e-9 < c['c'] < 5. - 1e-9:
            problems.append(f'c_star {c["c"]:.6g} sits at a bracket end')
    for jid in E.S0_SYSTEMS[1:]:
        m = roots['m_star'].get(jid)
        if m is None:
            problems.append(f'm_star {jid} missing')
            continue
        measured[f'm_star_{jid}'] = m['rel_mismatch']
        if m['rel_mismatch'] > E.MATCH_TOL_PEAK:
            problems.append(f'm_star {jid} mismatch {m["rel_mismatch"]:.3g}')
        if not .3 + 1e-9 < m['m'] < 3. - 1e-9:
            problems.append(f'm_star {jid} = {m["m"]:.6g} sits at a bracket end')
    return record('7', 'root finds meet their tolerances', not problems, measured,
                  dict(first_release=E.MATCH_TOL_FIRST_RELEASE, th_rest=E.MATCH_TOL_TH_REST,
                       peak=E.MATCH_TOL_PEAK), '; '.join(problems))


def gate1_systems(meta, gross, roots):
    """Gate 1, part d (erratum, 10 December 2026): the integrated systems are the intended ones.

    (i) The resting store of every V0 DAT-only system equals the atlas equilibrium table to 1e-8
    relative, which pins the DAT replacement. (ii) Each matched TH system sits strictly inside its
    bracket and its integrated first release equals that of its DAT partner to 5e-4, with the
    partner a real lesion. (iii) The compensated system's c is above 1 and restores the resting TH
    flux of WT to 1e-6. `meta` maps job id to the resting record, `gross` job id to the gross array.
    """
    problems, measured = [], {}
    worst = 0.
    for d, v in ATLAS_REST_VDA.items():
        m = meta.get(E.v0_dat(d))
        if m is None:
            problems.append(f'{E.v0_dat(d)} missing')
            worst = math.inf
            continue
        worst = max(worst, abs(float(m['rest_vda']) / v - 1.))
    measured['atlas_rest_store_rel'] = worst
    if not worst <= ATLAS_REST_TOL:
        problems.append(f'resting store differs from the atlas table by {worst:.3g} relative')
    wt = gross.get(E.WT)
    for d in E.MATCHED_D:
        jid, partner = E.v0_matched(d), E.v0_dat(d)
        if jid not in meta or jid not in gross or partner not in gross or wt is None:
            problems.append(f'{jid} or its partner missing')
            continue
        phi = float(meta[jid]['phi'])
        r_th, r_dat = gross[jid][0] / wt[0], gross[partner][0] / wt[0]
        measured[f'matched_d{d:g}'] = dict(phi=phi, first_release_th=float(r_th), first_release_dat=float(r_dat))
        if not .05 + 1e-9 < phi < 1. - 1e-9:
            problems.append(f'{jid}: phi {phi:.6g} at a bracket end')
        if not r_dat < 1. - 1e-6:
            problems.append(f'{partner}: first release ratio {r_dat:.6g} is not a lesion')
        if not abs(r_th - r_dat) <= E.MATCH_TOL_FIRST_RELEASE:
            problems.append(f'{jid}: first-release ratio {r_th:.6g} differs from {r_dat:.6g}')
    c = meta.get(E.comp_jid('star'))
    wt_meta = meta.get(E.WT)
    if c is None or wt_meta is None:
        problems.append('C/cstar or WT record missing')
    else:
        ratio = float(c['rest_th_flux']) / float(wt_meta['rest_th_flux'])
        measured['c_star'] = dict(c=float(c['c']), th_ratio=float(ratio))
        if not float(c['c']) > 1. + 1e-9:
            problems.append(f'c* = {float(c["c"]):.6g} is not above 1')
        if not abs(ratio - 1.) <= E.MATCH_TOL_TH_REST:
            problems.append(f'compensated resting TH flux ratio {ratio:.9g}')
    return record('1d', 'integrated systems are the intended ones', not problems, measured,
                  dict(atlas_rest_store=ATLAS_REST_TOL, first_release=E.MATCH_TOL_FIRST_RELEASE,
                       th_rest=E.MATCH_TOL_TH_REST), '; '.join(problems))
