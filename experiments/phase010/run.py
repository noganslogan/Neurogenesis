"""Raw Phase 0.10 forward and inverse experiments. Run score separately."""
import csv
import json
import sys
import traceback
import platform
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import least_squares
from experiments.phase09.common import SUSTAIN, archive, save, FLUX
from experiments.phase09.analysis import metrics
from experiments.phase09.atlas import OFF
from experiments.phase09.fate import Split, source
from neurogenesis_ca import REGIONS

ROOT = Path(__file__).resolve().parents[2]
with (ROOT/'evidence/phase09/posthoc_rest.tsv').open() as f:
    PAN = list(csv.DictReader(f, delimiter='\t'))
TARGET = np.array([float(r['nM']) for r in PAN])/1000
DEFAULT = (0.21, 0, 1, 0.0395)
PAIR = (0.21, 0, 1, 0.179)


def design(region, key):
    ecs, alt, fraction, kn = key
    cfg = REGIONS[region].copy()
    if alt:
        cfg['dat_share'] = 0.45 if region == 'pfc' else 0.76
    p = dict(ecs=ecs, kn=kn)
    if kn == 0.179:
        p['kx'] = 0.219
    return cfg, fraction, p


def inverse(cfg, fraction, p, initial):
    """Invert two effective volumes at known concentrations. Forward check separately."""
    m = Split(cfg, fraction, p)
    x = initial.copy()
    x[[11, 20]] = TARGET[0]
    x[[8, 9]] = TARGET[1]
    # Rest N precursor pathway is independent (n_auto=0). Product pools are downstream.
    idx = [3, 4, 5, 6, 13, 14, 15, 16, 17, 19]
    total = sum(initial[12:14])

    def residual(logz):
        z = np.exp(logz)
        x[idx] = z[:-2]
        x[12] = total - x[13]
        m.D, m.N = z[-2:]  # tissue carriers stay fixed
        d = m.rhs(0, x)
        return [d[3]+d[4], d[4], d[5]+d[6], d[6], d[13], d[14],
                d[15], d[16]+d[17], d[17], d[19], d[11], d[8]]

    start = np.r_[x[idx], m.D, m.N]
    hi = np.full(len(start), np.inf)
    hi[[4, -2, -1]] = [total, 1, 1]
    fit = least_squares(residual, np.log(start), bounds=(-35, np.log(hi)),
                        max_nfev=1000, xtol=1e-13, ftol=1e-13, gtol=1e-13)
    err = max(abs(np.array(residual(fit.x))))
    info = dict(D=m.D, N=m.N, error=err, evaluations=fit.nfev, message=fit.message)
    info['feasible_root'] = bool(fit.success and err < 1e-8 and
                                  (m.D+m.N)*(1+p.get('ves', m.p['ves']))+m.E <= 1)
    return info


def simulate(folder, name, cfg, fraction, p, strict=False, striatal=False):
    options = dict(method='Radau', rtol=2e-10, atol=2e-13) if strict else {}
    arms = dict(wt={}, net=dict(net=0.5))
    if not striatal:
        arms.update(th=dict(th=20, d_th_v=62.5), dat=dict(dat=0.5),
                    off=OFF, off_dat=OFF | dict(dat=0.5))
    traces, rows = {}, {}
    for arm, update in arms.items():
        m = Split(cfg, fraction, p | update)
        x = m.equilibrium(method=options.get('method', 'LSODA'))
        a = m.simulate(SUSTAIN, initial=x, **options)
        traces[arm] = a
        rows[arm] = metrics(m, a) | dict(residual=max(abs(m.rhs(0, x))),
                                         label_NE=source(a.rates[0], fraction)[1])
    archive(folder/name, traces)
    return dict(cfg=cfg, f=fraction, overrides=p, arms=rows), traces['wt'].states[0]


def worker(job):
    folder, number, key, region = job
    cfg, fraction, p = design(region, key)
    name = region + str(number)
    data = dict(name=name, key=key, region=region)
    try:
        data['forward'], x = simulate(folder, name, cfg, fraction, p, striatal=region=='striatum')
        if key == DEFAULT:
            data['radau'], _ = simulate(folder, name+'_radau', cfg, fraction, p, True, region=='striatum')
        if region == 'pfc' and key[-1] != 0.179:
            info = data['solve'] = inverse(cfg, fraction, p, x)
            if info['feasible_root']:
                geom = cfg | dict(da_fraction=info['D'], ne_fraction=info['N'])
                inv, y = simulate(folder, name+'_inverse', geom, fraction, p)
                info['relative_error'] = max(abs(y[[11, 8]]/TARGET-1))
                if info['relative_error'] > 1e-4:
                    raise ArithmeticError('inverse forward check')
                data['inverse'] = inv
                if key == DEFAULT:
                    data['inverse_radau'], _ = simulate(folder, name+'_inverse_radau', geom, fraction, p, True)
    except Exception:
        data['error'] = traceback.format_exc()
    save(folder/(name+'.json'), data)
    return name, data.get('error', 'ok'), data.get('solve', {}).get('feasible_root')


def strkey(key):
    return (*key[:3], 0.179 if key[3]==0.179 else 0.0395)


def grid():
    return list(product([0.21,0.18,0.24], [0,1], [1,0.05,0], [0.0395,0.032,0.047,0.179]))


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    print(sys.argv, platform.python_version(), np.__version__, scipy.__version__)
    save(out/'schema.json', dict(states=Split.names, flux=FLUX, protocol=SUSTAIN,
        columns='seconds, 2 drives, 22 states, 23 rates, 23 integrals, balance. Units as in experiments/phase09/README.md'))
    jobs = [(out, i, key, 'pfc') for i,key in enumerate(grid())]
    jobs += [(out, i, key, 'striatum') for i,key in enumerate(grid()) if strkey(key)==key]
    with ProcessPoolExecutor(2) as pool:
        for row in pool.map(worker, jobs):
            print(*row, flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
