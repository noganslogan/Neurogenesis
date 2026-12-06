"""Independent DOP853 recomputation with directional flux integrals."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp

from experiments.phase02c1.engine import CDA, EDA, OUT, VDA, WT, params, save
from experiments.phase02c2.score import tag
from experiments.phase02c2.trains import SCHEDULE, blocked
from neurogenesis.model import derivative, fluxes

NAMES = ['loading', 'leak', 'release', 'DAT', 'AADC', 'TH', 'cda_loss', 'extra_cat', 'remove']


def audit(item):
    factor, b, form = item
    p = blocked(params(factor), b, form)
    drive, interval = SCHEDULE['control']
    y = WT.copy()
    rows = []
    for n in range(1, 1001):
        for phase, dt in [('on', .3), ('gap', interval - .3)]:
            q = p._replace(fire=drive) if phase == 'on' else p

            def rhs(t, z):
                a = z[:9]
                j = fluxes(a, q)
                return np.r_[derivative(t, a, q),
                             q.mat_v * a[CDA] / (q.mat_k + a[CDA]), q.leak * a[VDA],
                             j['release'], j['DAT'], j['AADC'], j['TH'], j['cda_loss'],
                             j['CATAB'], j['removal']] / 3600

            sol = solve_ivp(rhs, (0, dt), np.r_[y, np.zeros(9)], method='DOP853',
                            rtol=1e-10, atol=1e-13)
            if not sol.success:
                raise RuntimeError(sol.message)
            before, y, v = y, sol.y[:9, -1], sol.y[9:, -1]
            rows.append(dict(
                pulse=n, phase=phase, **dict(zip(NAMES, v)),
                v_balance=y[VDA] - before[VDA] - v[0] + v[1] + v[2],
                mass_balance=sum(y[[CDA, VDA, EDA]] - before[[CDA, VDA, EDA]])
                - v[4] + v[6] + v[7] + v[8]))
    name = tag(factor, b, 'control', form)
    save(f'budget_{name}.csv', rows)
    original = np.genfromtxt(OUT / f'pulses_{name}.csv', delimiter=',', names=True)
    err = max(abs(r['release'] - a) for r, a in zip(rows[::2], original['gross']))
    worst = max(max(abs(r['v_balance']), abs(r['mass_balance'])) for r in rows)
    total = {k: sum(r[k] for r in rows) for k in NAMES}
    assert err < 1e-5 and worst < 1e-6, (err, worst)
    return dict(run=name, release_discrepancy=err, worst_balance=worst,
                recaptured_DAT=total['DAT'], released=total['release'],
                lost_removal=total['remove'], lost_extra_catabolism=total['extra_cat'],
                lost_cytosolic=total['cda_loss'], synthesised_AADC=total['AADC'],
                recapture_fraction=total['DAT'] / total['release'])


if __name__ == '__main__':
    design = [(f, b, 'capacity') for f in (.6, 1.4) for b in (0., .5, .75)]
    design += [(f, .5, 'competitive') for f in (.6, 1.4)]
    with ProcessPoolExecutor(max_workers=2) as pool:
        summary = list(pool.map(audit, design))
    save('verification.csv', summary)
    for row in summary:
        print(f"{row['run']}: release err {row['release_discrepancy']:.2e}, "
              f"balance {row['worst_balance']:.2e}, "
              f"recapture {100 * row['recapture_fraction']:.2f}%", flush=True)
