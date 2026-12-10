"""Phase 0.6 post hoc analyses (labelled, separate files, never change a verdict).

Written after the frozen scoring had been read. Each analysis is one of the planned items of PROTOCOL.md
("Post hoc analyses planned"); the code reads the scorer outputs and calls the frozen engine unchanged. No
engine, catalog or scorer file is edited by it, so the hashes recorded in `run_manifest.json` still describe the
code that produced the raw files.

    python -m experiments.phase06.posthoc --run results/phase-0.6/run --out results/phase-0.6/posthoc

Analyses
    isi      interstimulus-interval dependence of F4/F1, E4/E1 and V4-/V1- with the extension parameters held at
             their 120 s calibration (a candidate distinguishing experiment)
    variants one-parameter-at-a-time sensitivity of the held-out claims to the 22 reference-parameter variants of
             Stage A3, with the drive multiplier re-calibrated on each variant's control (rule R2)
    lags     state lag D6 against parameter lag D6b, from scenarios.csv
    identifiability  T and the claim pattern over (tau_s, tau_p) for the pore sub-arms
"""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from neurogenesis.model import BASE, VDA, derivative, equilibrium

from experiments.phase05a3.engine import VARIANTS, variant_params
from experiments.phase06 import cells as X
from experiments.phase06 import protocol_constants as K
from experiments.phase06 import score as S
from experiments.phase06.arms import COMPONENTS
from experiments.phase06.catalog import build_arms, condition_lesion, control_arm
from experiments.phase06.engine import NumericalFailure, run_schedule

PERIODS_ISI = (30., 60., 120., 240., 480., 960.)
SENSITIVITY_CLAIMS = ('K4', 'K5', 'K6c', 'K7', 'K8', 'K12', 'K13')


def write_csv(path, rows, fields=None):
    rows = list(rows)
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def arm_lookup(bath=1.):
    return {a.aid: a for a in build_arms(bath) + [control_arm()]}


def apply_lesion(base, lesion):
    """Printed (or variant) Params with the lesion's multipliers applied."""
    return base._replace(**{COMPONENTS[k]: getattr(base, COMPONENTS[k]) * float(v) for k, v in lesion.items()})


def run_conditions(arm, bath, period, m, base, patterns, ext_conds):
    """{condition: summary or None} for patterns under a base parameter set and given extension conditions."""
    out = {}
    for name, pat in patterns.items():
        cond = ext_conds.get(name)
        if arm.ext is not None and cond is None:
            out[name] = None
            continue
        try:
            p = apply_lesion(base, condition_lesion(arm, bath, pat['r']))
            y0 = equilibrium(p)
            resid = float(np.max(np.abs(np.asarray(derivative(0., y0, p)))))
            res = run_schedule(y0, p, m, cond, cond.kappa if cond else 1., period)
            out[name] = X.summarize(res, y0[VDA], resid)
        except (NumericalFailure, RuntimeError, ValueError, FloatingPointError):
            out[name] = None
    return out


# ------------------------------------------------------------------------------------ interstimulus interval

def isi_table(arm_ids, mcal, rstar, periods=PERIODS_ISI, bath=1., primary_period=K.PERIOD_PRIMARY):
    """Observables over the onset-to-onset period; extension parameters stay at their primary-period calibration."""
    arms = arm_lookup(bath)
    rows = []
    for aid in arm_ids:
        arm = arms[aid]
        m = mcal[aid]
        patterns = X.main_patterns()
        patterns = {k: v for k, v in patterns.items() if k in ('C', 'I', rstar.get(aid, 'R0.5'))}
        conds, _ = X.resolve_ext(arm, m, primary_period, patterns) if arm.ext else ({k: None for k in patterns}, {})
        for period in periods:
            obs = run_conditions(arm, bath, period, m, BASE, patterns, conds)
            for name, s in obs.items():
                if s is None:
                    rows.append(dict(arm=aid, period=period, cond=name, status='failed'))
                    continue
                rows.append(dict(arm=aid, period=period, cond=name, status='ok', m=m, **S.observables(s)))
    return rows


# ------------------------------------------------------------------------------------ parameter variants

def variant_cell(arm, base, bath, period, m_grid, patterns):
    """A cell in the format of cells.run_cell for an arbitrary base parameter set (extension calibrated as usual)."""
    cell = dict(arm=arm.aid, bath=float(bath), period=float(period), status='ok', reason='', m_grid=list(m_grid),
                obs={}, calib={}, failures=[])
    for m in m_grid:
        key = f'{m:g}'
        if arm.ext is None:
            conds = {n: None for n in patterns}
            recs = {n: dict(status='ok') for n in patterns}
        else:
            conds, recs = X.resolve_ext(arm, m, period, patterns)
        cell['calib'][key] = recs
        cell['obs'][key] = run_conditions(arm, bath, period, m, base, patterns, conds)
    return cell


def variant_sensitivity(infos, arm_ids, bath=1., period=K.PERIOD_PRIMARY):
    """Held-out claims of selected arms in each of the 22 variants (plus the unchanged base)."""
    arms = arm_lookup(bath)
    band = S.bands('SEM')
    rows = []
    patterns = X.main_patterns()
    for vname in ('base',) + tuple(v[0] for v in VARIANTS):
        base = variant_params(vname) if vname != 'base' else BASE
        for aid in arm_ids:
            arm = arms[aid]
            info = infos[(aid, float(bath))]
            cell = variant_cell(arm, base, bath, period, K.M_GRID, patterns)
            mkey, _ = S.calibrate_drive(cell)
            if mkey is None:
                rows.append(dict(variant=vname, arm=aid, status='no drive'))
                continue
            sc = S.score_at(info, cell, mkey, band)
            row = dict(variant=vname, arm=aid, status='ok', m_cal=float(mkey), r_star=sc['rkey'])
            for c in SENSITIVITY_CLAIMS:
                row[c] = sc['claims'][c]['status']
                row[c + '_value'] = sc['claims'][c]['value']
            rows.append(row)
    return rows


# ------------------------------------------------------------------------------------ lags and identifiability

def lag_table(scenarios):
    """State lag D6 and parameter lag D6b side by side, by arm: the restoration-pattern claims."""
    keep = [r for r in scenarios if r['kind'] in ('D6', 'D6b')]
    return keep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--arms', nargs='*', default=None, help='arm ids for isi and variants (default: from verdict)')
    ap.add_argument('--skip', nargs='*', default=())
    args = ap.parse_args(argv)
    run, out = Path(args.run), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    verdict = json.loads((run / 'verdict.json').read_text())
    drive = json.loads((run / 'drive_selection.json').read_text())
    arms_rows = S.read_csv(run / 'arms.csv')
    prim = {r['arm']: r for r in arms_rows if float(r['bath']) == 1. and float(r['period']) == 120.}
    mcal = {a: float(r['m_cal']) for a, r in prim.items() if r.get('m_cal')}
    rstar = {a: r['r_star'] for a, r in prim.items() if r.get('r_star')}
    ids = args.arms or verdict['primary']['representatives']
    if 'isi' not in args.skip:
        write_csv(out / 'isi.csv', isi_table(ids, mcal, rstar))
    if 'variants' not in args.skip:
        write_csv(out / 'variants.csv', variant_sensitivity(S.read_systems(run), ids))
    print('post hoc written to', out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
