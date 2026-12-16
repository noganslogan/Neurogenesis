"""Phase 0.8 post hoc analyses of the stage A reconstruction. WRITTEN AFTER THE FROZEN VERDICTS WERE READ; changes none of them.

    python -m experiments.phase08.posthoc --run results/phase-0.8/reconstruction --out results/phase-0.8/posthoc

1. Lewy body kMAO_DA variants (exploratory). The frozen run found that every one of the 19 failed rounding-aware P1b targets belongs to the
   Lewy body group, and the transcription check had already found one printed constant, kMAO_DA = 1.10 (Table 7), that contradicts Tables 5 and 6
   (0.004 nmol/min over 0.05 nmol gives 0.08) and the Results text (27 percent of control, 0.081). The hypothesis tested here is that this single
   constant explains the failures. Two substitutions are tried: 0.08 (implied by Tables 5 and 6) and 0.081 (27 percent of the control 0.30). They are
   readings of the source, not reproductions: the printed constant is not replaced in any frozen result.
2. Normalized sensitivities d ln x / d ln k of the amounts at the printed control and Lewy constants, and the slowest relaxation times.
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from experiments.phase08 import reconstruct as R
from neurogenesis_ne import goldstein2019 as G

ROOT = Path(__file__).resolve().parents[2]
VARIANTS = (('printed_1.10', None), ('implied_by_tables_5_and_6_0.08', '0.08'), ('text_27_percent_of_control_0.081', '0.081'))


def with_lewy_mao_da(consts, value):
    out = {g: list(v) for g, v in consts.items()}
    if value is not None:
        out['lewy'][G.NAMES.index('MAO_DA')] = value
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    run = Path(args.run)
    if not (run / 'verdict.json').exists():
        print('no frozen run found at', run)
        return 2
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        print('refusing to write into a directory that already holds a run:', out)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    base = {g: G.constants(g) for g in R.GROUPS}
    amounts, prates = G.amounts('lewy'), G.printed_rates('lewy')
    rows, summary = [], {}
    for label, val in VARIANTS:
        consts = with_lewy_mao_da(base, val)
        a_lo, a_hi, r_lo, r_hi = R.propagate(consts['lewy'], np.random.default_rng(R.SEED))
        k = np.array([float(s) for s in consts['lewy']]); x = G.steady_state(k); r = G.rates(x, k)
        met = []
        for i, sp in enumerate(G.SPECIES):
            m = R.overlaps(a_lo[i], a_hi[i], amounts[i]); met.append(m)
            rows.append([label, 'amount', sp, amounts[i], f'{x[i]:.6g}', f'{a_lo[i]:.6g}', f'{a_hi[i]:.6g}', m])
        for j, nm in enumerate(G.NAMES):
            m = R.overlaps(r_lo[j], r_hi[j], prates[j]); met.append(m)
            rows.append([label, 'rate', nm, prates[j], f'{r[j]:.6g}', f'{r_lo[j]:.6g}', f'{r_hi[j]:.6g}', m])
        p2 = [(t, m_) for t, lab, pr, v, iv in R.p2_values(consts) for m_ in [R.overlaps(iv[0], iv[1], pr)] if lab.startswith('kMAO_DA Lewy')]
        summary[label] = {'lewy_P1b_met': int(sum(met)), 'of': len(met), 'E12_kMAO_DA_met_rounding_aware': bool(p2[0][1]), 'dominant_failures': [f'{r_[1]} {r_[2]}' for r_ in rows if r_[0] == label and r_[7] is False]}
    R.write_csv(out / 'lewy_kMAO_DA_variants.csv', ['variant', 'kind', 'name', 'printed', 'model', 'rounding_interval_low', 'rounding_interval_high', 'met_rounding_aware'], rows)
    sens = {}
    for g in R.GROUPS:
        k = np.array([float(s) for s in base[g]])
        S = G.normalized_sensitivities(k)
        R.write_csv(out / f'sensitivities_{g}.csv', ['reactant'] + list(G.NAMES), [[sp] + [f'{v:.5g}' for v in S[i]] for i, sp in enumerate(G.SPECIES)])
        ev = np.sort(-G.jacobian_eigenvalues(k).real)
        sens[g] = {'relaxation_times_min': [float(1.0 / e) for e in ev[::-1]][:3], 'slowest_relaxation_time_min': float(1.0 / ev[0]),
                   'largest_abs_sensitivity': float(np.abs(S).max())}
    (out / 'summary.json').write_text(json.dumps({'variants': summary, 'dynamics': sens}, indent=1) + '\n')
    manifest = {'command': ' '.join([sys.executable, '-m', 'experiments.phase08.posthoc'] + (argv if argv is not None else sys.argv[1:])), 'git_head': R.git_head(),
                'inputs_sha256': {'verdict.json': R.sha256(run / 'verdict.json'), 'goldstein2019_tables.tsv': R.sha256(ROOT / 'neurogenesis_ne' / 'data' / 'goldstein2019_tables.tsv')},
                'outputs_sha256': {p.name: R.sha256(p) for p in sorted(out.glob('*.csv')) + [out / 'summary.json']}, 'note': 'written after the frozen verdicts were read; changes none of them'}
    (out / 'posthoc_manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
    print('post hoc written to', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
