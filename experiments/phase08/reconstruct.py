"""Phase 0.8 stage A reconstruction of Goldstein et al. 2019 under the criteria of experiments/phase08/PROTOCOL.md (section D and Erratum 1).

    python -m experiments.phase08.reconstruct --out results/phase-0.8/reconstruction

Runs the verification gates G1 to G8 on the printed rate constants, scores the reproduction targets P1, P2 (as frozen) and P1b, P2b, G5b
(rounding-aware, Erratum 1), and writes P3, P5 and P6 as separate checks. Pure functions below are tested on synthetic arrays
(tests/test_phase08_reconstruct_score.py). Deterministic except for 20,000 random interior points of the rounding boxes (seed 20261216).
Verification and publication reproduction only; nothing here is a statement about central neurons or any person.
"""
import argparse
import csv
import hashlib
import itertools
import json
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import scipy

from neurogenesis_ne import goldstein2019 as G

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261216
N_RANDOM = 20000
GROUPS = ('control', 'lewy')
SOLVER = dict(rtol=1e-12, atol=1e-14, t_gate=1000.0, t_far=1e6)


# ----------------------------------------------------------------------------------------------- scoring primitives (pure)
def within_half_unit(model, printed):
    """Frozen rule: |model - printed| at most half a unit of the last printed digit (absolute difference)."""
    return bool(abs(model - float(printed)) <= G.half_unit(printed) + 1e-12)


def overlaps(lo, hi, printed):
    """Rounding-aware rule: the printed value widened by half a unit of its own last printed digit overlaps [lo, hi]."""
    h = G.half_unit(printed)
    return bool(lo <= float(printed) + h + 1e-12 and hi >= float(printed) - h - 1e-12)


def interval(printed):
    v, h = float(printed), G.half_unit(printed)
    return v - h, v + h


def div_interval(a, b):
    (alo, ahi), (blo, bhi) = a, b
    return alo / bhi, ahi / blo


def mul_interval(a, b):
    return a[0] * b[0], a[1] * b[1]


def decision(met_flags, gates_pass):
    """D3: Reproduced (every target met and all gates pass), Partly reproduced (at least 80 percent met), Not reproduced."""
    n, m = len(met_flags), sum(bool(x) for x in met_flags)
    if n and m == n and gates_pass:
        return 'Reproduced'
    return 'Partly reproduced' if n and m >= 0.8 * n else 'Not reproduced'


def propagate(const_strings, rng=None, n_random=N_RANDOM, chunk=16384):
    """Min and max of the steady-state amounts (9) and rates (17) over the box of half-unit rounding of 17 printed constants:
    all 2^17 vertices plus n_random random interior points. Returns (amount_lo, amount_hi, rate_lo, rate_hi)."""
    lo = np.array([interval(s)[0] for s in const_strings]); hi = np.array([interval(s)[1] for s in const_strings])
    a_lo, a_hi = np.full(9, np.inf), np.full(9, -np.inf)
    r_lo, r_hi = np.full(17, np.inf), np.full(17, -np.inf)

    def consume(K):
        x = G.steady_state_batch(K)
        r = G.rates(x, K)
        np.minimum(a_lo, x.min(axis=1), out=a_lo); np.maximum(a_hi, x.max(axis=1), out=a_hi)
        np.minimum(r_lo, r.min(axis=1), out=r_lo); np.maximum(r_hi, r.max(axis=1), out=r_hi)

    bits = np.array(list(itertools.product((0, 1), repeat=17)), dtype=bool)
    for s in range(0, len(bits), chunk):
        b = bits[s:s + chunk]
        consume(np.where(b, hi[None, :], lo[None, :]).T)
    rng = rng or np.random.default_rng(SEED)
    consume((lo[:, None] + (hi - lo)[:, None] * rng.random((17, n_random))))
    return a_lo, a_hi, r_lo, r_hi


# ------------------------------------------------------------------------------------------------------------- targets
P2_TARGETS = (
    ('E04', 'kTH / kLAAAD, controls, percent', '1.9', 'ratio', ('TH', 'LAAAD'), None),
    ('E05', 'kVMAT_DA / kMAO_DA, controls, fold', '7', 'ratio', ('VMAT_DA', 'MAO_DA'), None),
    ('E06', 'kVMAT_NE / kMAO_NE, controls, fold', '11', 'ratio', ('VMAT_NE', 'MAO_NE'), None),
    ('E07a', 'kU1 / kNE_Loss, controls, fold (Results)', '11', 'ratio', ('U1', 'NE_Loss'), None),
    ('E07b', 'kU1 / kNE_Loss, controls, fold (Discussion)', '11.5', 'ratio', ('U1', 'NE_Loss'), None),
    ('E11', 'kLeak_NE / kNE_Release, controls, fold', '5', 'ratio', ('Leak_NE', 'NE_Release'), None),
) + tuple(('E12', f'k{n} Lewy body, percent of control', v, 'pct', (n,), None) for n, v in
          (('U1', '2'), ('LAAAD', '8'), ('TH', '30'), ('NE_Loss', '19'), ('MAO_DA', '27'), ('VMAT_NE', '28'), ('MAO_NE', '35'), ('VMAT_DA', '74'))) \
  + tuple(('E13', f'k{n} Lewy body, percent of control', v, 'pct', (n,), None) for n, v in
          (('DBH', '320'), ('Leak_DA', '208'), ('Leak_NE', '205'), ('NE_Release', '141'))) \
  + (('E14', 'product of the Lewy body percentages of control of kTH, kLAAAD and kVMAT_DA, percent', '1.9', 'prod', ('TH', 'LAAAD', 'VMAT_DA'), None),)


def p2_values(consts):
    """For every P2 target: (value from the printed constants, interval from rounding of the printed constants)."""
    c, l = consts['control'], consts['lewy']
    ci = {n: interval(c[G.NAMES.index(n)]) for n in G.NAMES}
    li = {n: interval(l[G.NAMES.index(n)]) for n in G.NAMES}
    cv = {n: float(c[G.NAMES.index(n)]) for n in G.NAMES}
    lv = {n: float(l[G.NAMES.index(n)]) for n in G.NAMES}
    out = []
    for tid, label, printed, kind, names, _ in P2_TARGETS:
        if kind == 'ratio':
            a, b = names
            val = cv[a] / cv[b]; iv = div_interval(ci[a], ci[b])
            if tid == 'E04':
                val, iv = 100 * val, (100 * iv[0], 100 * iv[1])
        elif kind == 'pct':
            n = names[0]
            val = 100 * lv[n] / cv[n]; iv = div_interval(li[n], ci[n]); iv = (100 * iv[0], 100 * iv[1])
        else:
            val, iv = 100.0, (100.0, 100.0)
            ivp = (1.0, 1.0)
            for n in names:
                val *= lv[n] / cv[n]; ivp = mul_interval(ivp, div_interval(li[n], ci[n]))
            iv = (100 * ivp[0], 100 * ivp[1])
        out.append((tid, label, printed, val, iv))
    return out


# ---------------------------------------------------------------------------------------------------------------- run
def git_head():
    try:
        return subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return 'unknown'


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_csv(path, header, rows):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)


def run_gates(consts):
    gates = {}
    for g in GROUPS:
        k = np.array([float(s) for s in consts[g]]); xs = G.steady_state(k)
        res = {}
        x0 = np.zeros(9)
        res['G1_ring_balance'] = {m: G.ring_balance_residual(G.integrate(k, x0, SOLVER['t_gate'], method=m, rtol=SOLVER['rtol'], atol=SOLVER['atol'], t_eval=np.linspace(0, SOLVER['t_gate'], 401)))
                                  for m in ('LSODA', 'Radau')}
        res['G2_equilibrium_residual_nmol_per_min'] = float(np.max(np.abs(G.rhs(0.0, xs, k))))
        mins = [float(xs.min())]
        far = {}
        for m in ('LSODA', 'Radau'):
            sol = G.integrate(k, x0, SOLVER['t_far'], method=m, rtol=SOLVER['rtol'], atol=SOLVER['atol'], t_eval=np.geomspace(1e-3, SOLVER['t_far'], 400))
            far[m] = sol.y[:9, -1]; mins.append(float(sol.y[:9].min()))
        res['G3_minimum_amount_nmol'] = min(mins)
        res['G4_solver_agreement_max_relative'] = float(max(np.max(np.abs(far['LSODA'] / xs - 1)), np.max(np.abs(far['Radau'] / xs - 1)), np.max(np.abs(far['LSODA'] / far['Radau'] - 1))))
        res['G6_linear_solve_vs_long_integration_max_relative'] = float(max(np.max(np.abs(far['LSODA'] / xs - 1)), np.max(np.abs(far['Radau'] / xs - 1))))
        a, f = G.normalized_sensitivities(k), G.finite_difference_sensitivities(k)
        res['G7_sensitivity_max_relative_discrepancy'] = float(np.max(np.abs(a - f) / np.maximum(np.abs(a), 1e-6)))
        res['G7_pass_rule_all_within_1_percent'] = bool(np.all(np.abs(a - f) <= 0.01 * np.abs(a) + 1e-8))
        ev = G.jacobian_eigenvalues(k)
        res['G8_max_real_part_of_eigenvalues'] = float(ev.real.max())
        gates[g] = res
    return gates


def gates_pass(gates):
    ok = True
    for g in GROUPS:
        r = gates[g]
        ok &= all(v <= 1e-10 for v in r['G1_ring_balance'].values())
        ok &= r['G2_equilibrium_residual_nmol_per_min'] <= 1e-9
        ok &= r['G3_minimum_amount_nmol'] >= -1e-9
        ok &= r['G4_solver_agreement_max_relative'] <= 1e-6
        ok &= r['G6_linear_solve_vs_long_integration_max_relative'] <= 1e-8
        ok &= r['G7_pass_rule_all_within_1_percent']
        ok &= r['G8_max_real_part_of_eigenvalues'] < 0
    return bool(ok)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        print('refusing to write into a directory that already holds a run:', out)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    consts = {g: G.constants(g) for g in GROUPS}
    amounts = {g: G.amounts(g) for g in GROUPS}
    prates = {g: G.printed_rates(g) for g in GROUPS}
    rng = np.random.default_rng(SEED)

    # ---- gates G1 to G4, G6 to G8 on the printed constants
    gates = run_gates(consts)
    all_gates_ok = gates_pass(gates)

    # ---- model steady states from the printed constants
    model = {}
    for g in GROUPS:
        k = np.array([float(s) for s in consts[g]]); x = G.steady_state(k); model[g] = (x, G.rates(x, k))

    # ---- P1 (frozen) and P1b (rounding-aware)
    prop = {g: propagate(consts[g], rng) for g in GROUPS}
    p1_rows, p1_met, p1b_met = [], [], []
    for g in GROUPS:
        x, r = model[g]; a_lo, a_hi, r_lo, r_hi = prop[g]
        for i, sp in enumerate(G.SPECIES):
            pv = amounts[g][i]; met = within_half_unit(x[i], pv); metb = overlaps(a_lo[i], a_hi[i], pv)
            p1_rows.append([g, 'amount', sp, pv, f'{x[i]:.10g}', f'{abs(x[i]-float(pv)):.6g}', G.half_unit(pv), met, f'{a_lo[i]:.10g}', f'{a_hi[i]:.10g}', metb]); p1_met.append(met); p1b_met.append(metb)
        for j, nm in enumerate(G.NAMES):
            pv = prates[g][j]; met = within_half_unit(r[j], pv); metb = overlaps(r_lo[j], r_hi[j], pv)
            p1_rows.append([g, 'rate', nm, pv, f'{r[j]:.10g}', f'{abs(r[j]-float(pv)):.6g}', G.half_unit(pv), met, f'{r_lo[j]:.10g}', f'{r_hi[j]:.10g}', metb]); p1_met.append(met); p1b_met.append(metb)
    write_csv(out / 'p1.csv', ['group', 'kind', 'name', 'printed', 'model_from_printed_constants', 'abs_difference', 'half_unit_of_last_printed_digit', 'met_frozen_P1', 'rounding_interval_low', 'rounding_interval_high', 'met_rounding_aware_P1b'], p1_rows)

    # ---- P2 (frozen) and P2b
    p2_rows, p2_met, p2b_met = [], [], []
    for tid, label, printed, val, iv in p2_values(consts):
        met = within_half_unit(val, printed); metb = overlaps(iv[0], iv[1], printed)
        p2_rows.append([tid, label, printed, f'{val:.6g}', G.half_unit(printed), met, f'{iv[0]:.6g}', f'{iv[1]:.6g}', metb, 'source-inconsistent' if not metb else '']); p2_met.append(met); p2b_met.append(metb)
    write_csv(out / 'p2.csv', ['id', 'target', 'printed', 'value_from_printed_Table_7', 'half_unit', 'met_frozen_P2', 'rounding_interval_low', 'rounding_interval_high', 'met_rounding_aware_P2b', 'tag'], p2_rows)

    # ---- G5 (frozen) and G5b: constants recomputed from printed amounts and rates
    g5_rows, g5_met, g5b_met = [], [], []
    for g in GROUPS:
        xs = [float(v) for v in amounts[g]]; hx = [G.half_unit(v) for v in amounts[g]]
        for j, nm in enumerate(G.NAMES):
            pv = prates[g][j]; kp = consts[g][j]; h = G.half_unit(pv)
            if j == 0:
                kc, lo, hi = float(pv), float(pv) - h, float(pv) + h
            else:
                s = G.SUB[j]; kc = float(pv) / xs[s]; lo, hi = (float(pv) - h) / (xs[s] + hx[s]), (float(pv) + h) / (xs[s] - hx[s])
            met = within_half_unit(kc, kp); metb = overlaps(lo, hi, kp)
            g5_rows.append([g, nm, kp, f'{kc:.6g}', G.half_unit(kp), met, f'{lo:.6g}', f'{hi:.6g}', metb]); g5_met.append(met); g5b_met.append(metb)
    write_csv(out / 'g5.csv', ['group', 'constant', 'printed_Table_7', 'recomputed_from_printed_amounts_and_rates', 'half_unit', 'met_frozen_G5', 'rounding_interval_low', 'rounding_interval_high', 'met_rounding_aware_G5b'], g5_rows)

    # ---- P3: single changes (computed, not digitized)
    kc = np.array([float(s) for s in consts['control']]); kl = np.array([float(s) for s in consts['lewy']])
    xc = G.steady_state(kc)
    obs = np.array([float(v) for v in amounts['lewy']]) / np.array([float(v) for v in amounts['control']])
    p3_rows, p3_hold = [], []
    for nm in ('VMAT_DA', 'LAAAD', 'U1', 'TH'):
        j = G.NAMES.index(nm); k2 = kc.copy(); k2[j] = kl[j]
        ratio = G.steady_state(k2) / xc
        dev = np.log2(ratio / obs)
        hold = bool(np.max(np.abs(dev)) > 1.0)
        p3_hold.append(hold)
        p3_rows.append([nm, f'{np.max(np.abs(dev)):.4g}', G.SPECIES[int(np.argmax(np.abs(dev)))], hold] + [f'{v:.5g}' for v in ratio])
    write_csv(out / 'p3.csv', ['single_change', 'max_abs_log2_model_over_observed', 'reactant_with_max_deviation', 'claim_holds_for_this_change'] + [f'model_ratio_{s}' for s in G.SPECIES], p3_rows)
    write_csv(out / 'p3_observed_ratios.csv', ['reactant', 'observed_lewy_over_control_amount'], [[s, f'{v:.6g}'] for s, v in zip(G.SPECIES, obs)])

    # ---- P5 and P6: derived amounts and rates
    conc = {g: {r['item']: float(r['value']) for r in G.load_table('T2', g)} for g in GROUPS}
    spill = {g: {r['item']: float(r['value']) for r in G.load_table('T1', g)} for g in GROUPS}
    a2 = {r['item']: float(r['value']) for r in G.load_table('A2')}
    p5_rows, p5_met = [], []
    derived_amt = {}
    for g in GROUPS:
        for sp, tissue in (('NEv', 'NE'), ('DAv', 'DA'), ('DOPAc', 'DOPA'), ('DOPACc', 'DOPAC'), ('DHPGc', 'DHPG')):
            v = conc[g][tissue] * a2['myocardial_mass'] * a2['myocardial_density']; derived_amt[(g, sp)] = v
            pv = amounts[g][G.SPECIES.index(sp)]; met = within_half_unit(v, pv)
            p5_rows.append([g, sp, f'{conc[g][tissue]} pmol/mg x {a2["myocardial_mass"]} g', pv, f'{v:.6g}', f'{abs(v-float(pv)):.6g}', G.half_unit(pv), met]); p5_met.append(met)
        for sp, src, fac in (('DAc', 'DOPACc', a2['DOPACc_over_DAc']), ('NEc', 'DHPGc', a2['DHPGc_over_NEc'])):
            base = float(amounts[g][G.SPECIES.index(src)]); v = base / fac
            pv = amounts[g][G.SPECIES.index(sp)]; met = within_half_unit(v, pv)
            p5_rows.append([g, sp, f'printed {src} {base} / {fac}', pv, f'{v:.6g}', f'{abs(v-float(pv)):.6g}', G.half_unit(pv), met]); p5_met.append(met)
    write_csv(out / 'p5.csv', ['group', 'amount', 'derivation', 'printed', 'derived', 'abs_difference', 'half_unit', 'met'], p5_rows)
    p6_rows, p6_met = [], []
    uptake_c = a2['coronary_sinus_plasma_flow'] * a2['plasma_tyrosine'] * a2['nerve_fraction_of_myocardium'] * a2['cytoplasm_fraction_of_nerve']
    for g in GROUPS:
        rate_of = lambda n: prates[g][G.NAMES.index(n)]
        leak = (a2['leak_percent_control'] if g == 'control' else a2['leak_percent_lewy']) / 100.0
        items = [('MAO_DA', 'DOPAC spillover', spill[g]['DOPAC'] / 1000.0),
                 ('NE_Loss', f'{a2["NE_Loss_factor_on_NE_spillover"]} x NE spillover', a2['NE_Loss_factor_on_NE_spillover'] * spill[g]['NE'] / 1000.0),
                 ('MAO_NE', f'{a2["MAO_NE_factor_on_DHPG_spillover"]} x DHPG spillover', a2['MAO_NE_factor_on_DHPG_spillover'] * spill[g]['DHPG'] / 1000.0),
                 ('TYR_Uptake', 'flow x tyrosine x 1% x 90%' + ('' if g == 'control' else ' x 0.256'), uptake_c * (1.0 if g == 'control' else a2['TYR_uptake_lewy_factor'])),
                 ('Leak_DA', f'{leak*100:g} percent x DAv from Table 2', leak * derived_amt[(g, 'DAv')]),
                 ('Leak_NE', f'{leak*100:g} percent x NEv from Table 2', leak * derived_amt[(g, 'NEv')])]
        for nm, how, v in items:
            pv = rate_of(nm); met = within_half_unit(v, pv)
            p6_rows.append([g, nm, how, pv, f'{v:.6g}', f'{abs(v-float(pv)):.6g}', G.half_unit(pv), met]); p6_met.append(met)
    write_csv(out / 'p6.csv', ['group', 'rate', 'derivation', 'printed', 'derived', 'abs_difference', 'half_unit', 'met'], p6_rows)

    # ---- verdict
    frozen = p1_met + p2_met; aware = p1b_met + p2b_met
    verdict = {
        'gates_G1_G2_G3_G4_G6_G7_G8_pass': all_gates_ok,
        'G5_frozen': {'met': int(sum(g5_met)), 'of': len(g5_met)}, 'G5b_rounding_aware': {'met': int(sum(g5b_met)), 'of': len(g5b_met)},
        'P1_frozen': {'met': int(sum(p1_met)), 'of': len(p1_met)}, 'P2_frozen': {'met': int(sum(p2_met)), 'of': len(p2_met)},
        'P1b_rounding_aware': {'met': int(sum(p1b_met)), 'of': len(p1b_met)}, 'P2b_rounding_aware': {'met': int(sum(p2b_met)), 'of': len(p2b_met)},
        'decision_frozen_P1_P2': decision(frozen, all_gates_ok and all(g5_met)), 'decision_rounding_aware_P1b_P2b': decision(aware, all_gates_ok and all(g5b_met)),
        'P3_claim_holds_for_each_single_change': dict(zip(('VMAT_DA', 'LAAAD', 'U1', 'TH'), p3_hold)),
        'P5_derived_amounts': {'met': int(sum(p5_met)), 'of': len(p5_met)}, 'P6_derived_rates': {'met': int(sum(p6_met)), 'of': len(p6_met)},
        'P4': 'not attempted', 'source_inconsistent_P2_targets': [r[0] + ' ' + r[1] for r in p2_rows if r[-1]],
        'note': 'decisions follow section D3 of the protocol; the rule for Reproduced includes all gates, with G5 (frozen) or G5b (rounding-aware) respectively',
    }
    (out / 'gates.json').write_text(json.dumps(gates, indent=1) + '\n')
    (out / 'verdict.json').write_text(json.dumps(verdict, indent=1) + '\n')
    files = [ROOT / 'neurogenesis_ne' / 'goldstein2019.py', ROOT / 'neurogenesis_ne' / 'data' / 'goldstein2019_tables.tsv', ROOT / 'experiments' / 'phase08' / 'reconstruct.py', ROOT / 'experiments' / 'phase08' / 'PROTOCOL.md']
    prot = (ROOT / 'experiments' / 'phase08' / 'PROTOCOL.md').read_text()
    manifest = {'command': ' '.join([sys.executable, '-m', 'experiments.phase08.reconstruct'] + (argv if argv is not None else sys.argv[1:])), 'git_head': git_head(),
                'python': platform.python_version(), 'numpy': np.__version__, 'scipy': scipy.__version__, 'solver': SOLVER, 'seed': SEED, 'random_interior_points': N_RANDOM,
                'source_sha256': {str(p.relative_to(ROOT)): sha256(p) for p in files},
                'protocol_frozen_text_sha256': hashlib.sha256(prot[:prot.index('\n## Errata')].encode()).hexdigest(),
                'protocol_erratum_1_present': 'Erratum 1' in prot,
                'outputs_sha256': {p.name: sha256(p) for p in sorted(out.glob('*.csv')) + [out / 'gates.json', out / 'verdict.json']}}
    (out / 'run_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print('written to', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
