"""Descriptive: does the recycling budget survive the loss-curvature change?"""
import numpy as np
from scipy.integrate import solve_ivp
from neurogenesis.model import BASE, CDA, EDA, VDA, Feedback, derivative, equilibrium, fluxes

for exponent, auto in [(1., True), (2., True), (2., False), (4., False)]:
    fb = Feedback(autoreceptors=auto, loss_exponent=exponent)
    p = BASE._replace(mat_v=BASE.mat_v * .6)
    leak = .6 * (BASE.leak + BASE.fire) - BASE.fire
    p = p._replace(leak=leak)
    y = equilibrium(p, fb)
    totals = np.zeros(3)
    for n in range(1000):
        for phase, dt in [('on', .3), ('gap', .7)]:
            q = p._replace(fire=900) if phase == 'on' else p
            def rhs(t, z):
                a = z[:9]; j = fluxes(a, q, fb)
                return np.r_[derivative(t, a, q, fb),
                             j['release'], j['DAT'], j['AADC']] / 3600
            s = solve_ivp(rhs, (0, dt), np.r_[y, np.zeros(3)], method='LSODA',
                          rtol=1e-9, atol=1e-12)
            y = s.y[:9, -1]; totals += s.y[9:, -1]
    rel, dat, aadc = totals
    print(f'n={exponent}, auto={auto}: released {rel:7.1f}, recaptured {dat:7.1f} '
          f'({100*dat/rel:5.2f}%), synthesised {aadc:6.2f} ({100*aadc/rel:5.2f}%), '
          f'ratio {dat/aadc:7.1f}x')
