"""Piecewise constant forcing: restart implicit solver at every boundary."""
import numpy as np
from scipy.integrate import solve_ivp
from .model import BASE, EDA, LDOPA, VDA, Feedback, derivative, equilibrium, integrate

SEC = 3600.
GENOTYPES = {"TG": 1.5, "WT": 1., "HET": .5, "KO": 0.}


def pieces(y, segments, feedback=Feedback(), **options):
    """Segments (duration in hours, parameter set, number of sampling intervals)."""
    times, states, offset = [], [], 0.
    for duration, p, count in segments:
        t = np.linspace(0, duration, count+1)
        sol = integrate(y, duration, p, feedback, t_eval=t, **options)
        start = 1 if times else 0
        times.extend(offset+t[start:])
        states.extend(sol.y[:,start:].T)
        offset += duration
        y = sol.y[:,-1]
    return np.array(times), np.array(states).T


def meals(p, feedback):
    levels = [(7,.25),(3,1.75),(2,.25),(3,1.75),(3,.25),(3,3.25),(3,.25)]*2
    seg = [(h, p._replace(blood=p.blood*m), h*36) for h,m in levels]
    return pieces(equilibrium(p, feedback), seg, feedback)


def pulse(y, p, strength, seconds=.3, recovery=10, **options):
    return pieces(y, [(seconds/SEC,p._replace(fire=strength),120),
                      (recovery/SEC,p,500)], **options)


def decay(y, p, bolus=False, **options):
    y = y.copy()
    baseline = y[EDA]
    if bolus:
        y[EDA] *= 10
        times = np.unique(np.r_[0., np.geomspace(1e-5,20,800)])/SEC
    else:
        p = p._replace(th_v=0.)
        times = np.linspace(0,4,401)

    def half_excess(t, values, *_):
        return values[EDA] - (5.5 if bolus else .5)*baseline

    def half_initial(t, values, *_):
        return values[EDA] - (5 if bolus else .5)*baseline

    if bolus:
        sol = integrate(y,times[-1],p,t_eval=times,events=(half_excess,half_initial),**options)
    else:
        # During complete TH block, dL/dt = -V*L/(K+L). The exact solution
        # stays positive while spanning >100 decades. Evolve log(L/1 uM)
        # to avoid the tiny negative BDF interpolation values in linear L.
        def block_rhs(t,z):
            values = z.copy()
            values[LDOPA] = np.exp(z[LDOPA])
            rates = derivative(t,values,p)
            rates[LDOPA] = -p.aadc_v/(p.aadc_k+values[LDOPA])
            return rates

        z = y.copy()
        z[LDOPA] = np.log(y[LDOPA])
        settings = dict(method='BDF',rtol=1e-9,atol=1e-12)
        settings.update(options)
        sol = solve_ivp(block_rhs,(0,times[-1]),z,t_eval=times,
                        events=(half_excess,half_initial),**settings)
        if not sol.success:
            raise RuntimeError(sol.message)
        sol.y[LDOPA] = np.exp(sol.y[LDOPA])
        for event_states in sol.y_events:
            if len(event_states):
                event_states[:,LDOPA] = np.exp(event_states[:,LDOPA])

    return sol, [events[0] for events in sol.t_events]


def impulses(hz, y, p=BASE):
    """Fig 10 approximation: instantaneous pulses with a known tonic mean."""
    off = p._replace(fire=0.)
    # Same integrated fractional release hazard as 1/h tonic at 5 Hz.
    fraction = -np.expm1(-p.fire/(5*SEC))
    start = 0.
    ts, ys = [0.], [y.copy()]
    for end in [0.1+i/hz for i in range(3 if hz==5 else 6)] + [0.6]:
        t, states = pieces(y,[((end-start)/SEC,off,90)])
        ts.extend(start+t[1:]*SEC)
        ys.extend(states[:,1:].T)
        y = states[:,-1].copy()
        if end < .6:
            released = fraction*y[VDA]
            y[VDA] -= released
            y[EDA] += released
            ts.append(end)
            ys.append(y.copy())
        start = end
    return np.array(ts)*1000, np.array(ys).T


def extracellular_peak(fraction, release_uM_s, vmax_uM_s=4., km_uM=.2, duration_s=2.):
    """Results E Eq 1. Zero initial E, constant release during stimulation."""
    def rhs(t,e):
        return fraction*(release_uM_s - vmax_uM_s*e/(km_uM+e))
    sol=solve_ivp(rhs,(0,duration_s),[0.],rtol=1e-9,atol=1e-12)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y[0,-1]
