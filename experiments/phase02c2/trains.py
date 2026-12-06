"""Acute reuptake reduction on the hidden-turnover pair. Unchanged Best equations."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from experiments.phase02c1.engine import (BASE, CDA, EDA, OUT, PREFIX, VDA, WT, params,
                                          save, step)
from neurogenesis.model import equilibrium

BLOCK = (0., .25, .5, .75)
FACTORS = (.6, 1.4)
SCHEDULE = {'control': (900, 1.), 'short_gap': (900, .5)}
PULSES = 1000
SAMPLES = np.array([0, .01, .1, .5, 1.])


def blocked(p, b, form='capacity'):
    """Primary form scales DAT capacity. Competitive form raises its Km instead."""
    if b == 0:
        return p
    if form == 'capacity':
        return p._replace(dat_v=p.dat_v * (1 - b))
    return p._replace(dat_k=p.dat_k / (1 - b))


def run(factor, b, label='control', form='capacity', equilibrate=False):
    base = params(factor)
    rest_error = float(np.max(np.abs(equilibrium(base) - WT)))
    p = blocked(base, b, form)
    start = equilibrium(p) if equilibrate else WT.copy()
    baseline = float(start[EDA])
    drive, interval = SCHEDULE[label]
    y = start.copy()
    records, traces = [], []
    for n in range(1, PULSES + 1):
        for active, duration in [(True, .3), (False, interval - .3)]:
            q = p._replace(fire=drive) if active else p
            y, total, err, minimum, dense = step(y, q, duration, dense=True)
            traces.append(dense(SAMPLES * duration)[:9].T)
            if active:
                grid = dense(np.linspace(0, duration, 301))
                records.append(dict(
                    pulse=n, gross=total, peak_eda=float(grid[EDA].max()),
                    peak_excess=float(grid[EDA].max()) - baseline,
                    eda_offset=y[EDA], cda_offset=y[CDA], vda_offset=y[VDA],
                    onset_release=q.fire * traces[-1][0, VDA] / 3600,
                    pulse_balance_error=err, min_pulse_state=minimum))
            else:
                records[-1].update(gap_balance_error=err, min_gap_state=minimum)
    tag = f'{label}_{form}_{factor}_b{b}' + ('_eq' if equilibrate else '')
    save('pulses_' + tag + '.csv', records)
    np.savez_compressed(OUT / ('states_' + tag + '.npz'),
                        states=np.array(traces).reshape(PULSES, 2, len(SAMPLES), 9),
                        fractional_times=SAMPLES, phase_seconds=[.3, interval - .3],
                        start_state=start, resting_eda=baseline,
                        rest_max_difference=rest_error)
    return tag


def job(item):
    return run(*item[:2], label=item[2], form=item[3], equilibrate=item[4])


def design():
    for factor, b in product(FACTORS, BLOCK):
        yield factor, b, 'control', 'capacity', False
    for factor, b in product(FACTORS, (.5,)):
        yield factor, b, 'control', 'competitive', False
        yield factor, b, 'control', 'capacity', True
    for factor, b in product(FACTORS, (0., .5)):
        yield factor, b, 'short_gap', 'capacity', False


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:
        for tag in pool.map(job, list(design())):
            print(tag, flush=True)
