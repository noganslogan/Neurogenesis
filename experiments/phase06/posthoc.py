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
    drive    a finer drive grid (2^(1/8) steps) for the reference arms: where K6 (control store) and K7 (iron-deficient
             store) hold together, the inspection of the K7 and K7R surprises
    watch    the discovery-watch tables (store against transmission, recycling against exocytosis signatures, synthesis
             compensation of a DAT lesion) from the stored per-stimulation arrays; nothing is integrated
"""
import argparse
import csv
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from neurogenesis.model import BASE, VDA, derivative, equilibrium

from experiments.phase05a3.engine import VARIANTS, variant_params
from experiments.phase06 import cells as X
from experiments.phase06 import protocol_constants as K
from experiments.phase06 import provenance as PV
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


@lru_cache(maxsize=None)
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


def variant_job(job):
    """Held-out claims of one arm in one parameter variant (the lesion multipliers stay as solved on the printed base)."""
    vname, aid, info, bath, period = job
    arm = arm_lookup(bath)[aid]
    base = variant_params(vname) if vname != 'base' else BASE
    cell = variant_cell(arm, base, bath, period, K.M_GRID, X.main_patterns())
    mkey, _ = S.calibrate_drive(cell)
    if mkey is None:
        return dict(variant=vname, arm=aid, status='no drive')
    sc = S.score_at(info, cell, mkey, S.bands('SEM'))
    row = dict(variant=vname, arm=aid, status='ok', m_cal=float(mkey), r_star=sc['rkey'])
    for c in SENSITIVITY_CLAIMS:
        row[c] = sc['claims'][c]['status']
        row[c + '_value'] = sc['claims'][c]['value']
    return row


def variant_sensitivity(infos, arm_ids, bath=1., period=K.PERIOD_PRIMARY, pool=None):
    """Held-out claims of selected arms in each of the 22 variants (plus the unchanged base)."""
    jobs = [(v, aid, infos[(aid, float(bath))], bath, period)
            for v in ('base',) + tuple(v[0] for v in VARIANTS) for aid in arm_ids]
    return list(pool.map(variant_job, jobs)) if pool is not None else [variant_job(j) for j in jobs]


def isi_job(job):
    aid, mcal, rstar = job
    return isi_table([aid], mcal, rstar)


# ------------------------------------------------------------------------------------ finer drive grid

M_FINE = tuple(round(20. * 2. ** (k / 8.), 4) for k in range(41))        # 20 ... 640 in steps of 2^(1/8)


def drive_job(job):
    """Control and iron-deficient store ratios of one reference arm over a drive grid finer than the frozen one."""
    aid, bath, period, ms = job
    arm = arm_lookup(bath)[aid]
    patterns = {k: v for k, v in X.main_patterns().items() if k in ('C', 'I')}
    band = S.bands('SEM')
    rows = []
    for m in ms:
        obs = run_conditions(arm, bath, period, m, BASE, patterns, {})
        c, i = obs['C'], obs['I']
        if c is None or i is None:
            rows.append(dict(arm=aid, m=m, status='failed'))
            continue
        vc, vi = S.v41(c), S.v41(i)
        k6, k7 = S.inside(vc, band['K6']), S.inside(vi, band['K7'])
        rows.append(dict(arm=aid, m=m, status='ok', V41_C=vc, V41_I=vi, K6c_ratio=vi / vc, K6=k6, K7=k7,
                         K6_and_K7=k6 and k7))
    return rows


def drive_summary(rows, target=0.805):
    """Per arm: the fine-grid drive range where K6 and K7 both hold, and K7 at the drive where the control sits at its target."""
    band = S.bands('SEM')
    by = {}
    for r in rows:
        if r['status'] == 'ok':
            by.setdefault(r['arm'], []).append(r)
    out = []
    for aid, rs in by.items():
        rs.sort(key=lambda r: r['m'])
        both = [r['m'] for r in rs if r['K6_and_K7']]
        m_star = vi_star = None
        for a, b in zip(rs, rs[1:]):
            if (a['V41_C'] - target) * (b['V41_C'] - target) <= 0 and a['V41_C'] != b['V41_C']:
                t = (target - a['V41_C']) / (b['V41_C'] - a['V41_C'])
                m_star = math.exp(math.log(a['m']) + t * (math.log(b['m']) - math.log(a['m'])))
                vi_star = a['V41_I'] + t * (b['V41_I'] - a['V41_I'])
                break
        out.append(dict(arm=aid, n_points=len(rs), n_K6_and_K7=len(both),
                        m_min_K6_and_K7=min(both) if both else '', m_max_K6_and_K7=max(both) if both else '',
                        m_at_control_target=m_star if m_star is not None else '',
                        V41_I_there=vi_star if vi_star is not None else '',
                        K7_there=S.inside(vi_star, band['K7']) if vi_star is not None else ''))
    return out


# ------------------------------------------------------------------------------------ discovery-watch tables

def watch_row(aid, family, m, C, I):
    """Store, transmission and signature of condition I against C from two stored run summaries."""
    k6c = S.v41(I) / S.v41(C)
    row = dict(arm=aid, family=family, m_cal=m,
               V0_ratio=I['V0'] / C['V0'], V_pre4_ratio=I['V_pre'][3] / C['V_pre'][3],
               V41_C=S.v41(C), V41_I=S.v41(I), K6c_ratio=k6c,
               G1_ratio=I['G'][0] / C['G'][0], G4_ratio=I['G'][3] / C['G'][3],
               G41_C=C['G'][3] / C['G'][0], G41_I=I['G'][3] / I['G'][0],
               F41_C=S.f41(C), F41_I=S.f41(I), E41_C=S.e41(C), E41_I=S.e41(I), S_I=S.signature(I))
    row['store_up_release_down'] = row['V_pre4_ratio'] >= 1. and row['G4_ratio'] < 1.
    row['faster_fractional_store_loss'] = k6c < 0.95                          # the recycling-type signature
    row['slower_fractional_store_loss'] = k6c > 1.05                          # the loading or synthesis-type signature
    row['per_event_fraction_changes'] = abs(row['F41_I'] - 1.) > 0.1          # beyond the structural +-10% (K13)
    return row


def conceal_row(with_dat_arm, without_dat_arm, W, N):
    """Condition I of an arm with a DAT lesion and of the same arm without it, resting store alike by construction."""
    return dict(with_dat=with_dat_arm, without_dat=without_dat_arm,
                V0_ratio=W['V0'] / N['V0'], G1_ratio=W['G'][0] / N['G'][0],
                V_pre4_ratio=W['V_pre'][3] / N['V_pre'][3], G4_ratio=W['G'][3] / N['G'][3],
                G41_with=W['G'][3] / W['G'][0], G41_without=N['G'][3] / N['G'][0])


CONCEAL_PAIRS = (('dat0.75+th@P', 'th@P'), ('dat0.5+th@P', 'th@P'), ('dat0.75+vmat@P', 'vmat@P'),
                 ('dat0.5+vmat@P', 'vmat@P'), ('dat0.75+th@P+xd', 'th@P+xd'), ('dat0.5+th@P+xd', 'th@P+xd'),
                 ('dat0.75+vmat@P+xd', 'vmat@P+xd'), ('dat0.5+vmat@P+xd', 'vmat@P+xd'))


def watch_tables(run):
    """Watch and concealment tables from the stored per-stimulation arrays of the primary cell (nothing is integrated)."""
    cells, _ = S.read_cells(run)
    drive = json.loads((Path(run) / 'drive_selection.json').read_text())
    prim = {r['arm']: r for r in S.read_csv(Path(run) / 'arms.csv')
            if float(r['bath']) == 1. and float(r['period']) == 120. and r['status'] == 'OK'}

    def summ(aid, cond):
        return cells[(aid, 1., 120.)]['obs'][drive[aid]].get(cond)

    watch = []
    for aid, r in prim.items():
        if r['mode'] == 'control':
            continue
        C, I = summ(aid, 'C'), summ(aid, 'I')
        if C is not None and I is not None:
            watch.append(watch_row(aid, r['family'], float(drive[aid]), C, I))
    conceal = []
    for a, b in CONCEAL_PAIRS:
        W, N = summ(a, 'I'), summ(b, 'I')
        if W is not None and N is not None and drive[a] == drive[b]:
            conceal.append(conceal_row(a, b, W, N))
    return watch, conceal


# ------------------------------------------------------------------------------------ lags

def lag_table(scenarios):
    """State lag D6 and parameter lag D6b side by side, by arm: the restoration-pattern claims."""
    return [r for r in scenarios if r['kind'] in ('D6', 'D6b')]


ISI_ARMS = ('datx0.5', 'th@A', 'xa_k0.5', 'xb_s300', 'xb_s1800', 'xc_p3600_a4', 'xd_s300_p900', 'xd_s300_p3600',
            'xd_s300_p14400', 'xd_s1800_p900', 'xd_s1800_p3600', 'xd_s1800_p14400', 'vmat@P+xd')
VARIANT_ARMS = ('datx0.5', 'dat@A', 'th@A', 'vmat@A', 'th@P', 'xb_s300', 'xd_s1800_p3600', 'dat0.5+xd',
                'vmat@P+xd', 'dat0.5+vmat@P+xd')
DRIVE_ARMS_EXTRA = ('th@A', 'vmat@A', 'dat@A', 'th@P', 'vmat@P')
ANALYSES = ('drive', 'watch', 'lags', 'isi', 'variants')
SOURCES = ('experiments/phase06/posthoc.py', 'experiments/phase06/provenance.py', 'experiments/phase06/cells.py',
           'experiments/phase06/engine.py', 'experiments/phase06/catalog.py', 'experiments/phase06/arms.py',
           'experiments/phase06/score.py', 'experiments/phase06/protocol_constants.py',
           'experiments/phase06/reference_data.py', 'experiments/phase05a3/engine.py', 'neurogenesis/model.py')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--only', nargs='*', default=ANALYSES, choices=ANALYSES)
    args = ap.parse_args(argv)
    used = list(sys.argv[1:] if argv is None else argv)
    run, out = Path(args.run), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    arms_rows = S.read_csv(run / 'arms.csv')
    prim = {r['arm']: r for r in arms_rows if float(r['bath']) == 1. and float(r['period']) == 120.}
    mcal = {a: float(r['m_cal']) for a, r in prim.items() if r.get('m_cal')}
    rstar = {a: r['r_star'] for a, r in prim.items() if r.get('r_star')}
    infos = S.read_systems(run)
    written = []

    def emit(name, rows):
        write_csv(out / name, rows)
        written.append(out / name)

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        if 'drive' in args.only:
            ref = [a for a, r in prim.items() if r['mode'] in ('grid', 'R1') and r['status'] == 'OK']
            rows = [r for part in pool.map(drive_job, [(a, 1., 120., M_FINE) for a in ref]) for r in part]
            emit('drive_fine.csv', rows)
            emit('drive_fine_summary.csv', drive_summary(rows))
        if 'watch' in args.only:
            watch, conceal = watch_tables(run)
            emit('watch.csv', watch)
            emit('conceal.csv', conceal)
        if 'lags' in args.only:
            emit('lags.csv', lag_table(S.read_csv(run / 'scenarios.csv')))
        if 'isi' in args.only:
            rows = [r for part in pool.map(isi_job, [(a, mcal, rstar) for a in ISI_ARMS]) for r in part]
            emit('isi.csv', rows)
        if 'variants' in args.only:
            emit('variants.csv', variant_sensitivity(infos, VARIANT_ARMS, pool=pool))
    PV.write_manifest(out / 'posthoc_manifest.json', 'experiments.phase06.posthoc', used, SOURCES,
                      [p for p in sorted(run.glob('*')) if p.is_file()], written,
                      extra=dict(analyses=list(args.only), workers=args.workers, random_seeds='none; deterministic',
                                 solver=dict(K.SOLVER), label='post hoc: written after the frozen scoring had been read'))
    print('post hoc written to', out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
