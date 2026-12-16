"""Goldstein et al. 2019 myocardial sympathetic noradrenergic neuron model, reconstructed from the printed specification.

Source: Goldstein DS, Pekker MJ, Eisenhofer G, Sharabi Y. JCI Insight 2019;4(16):e130441, doi 10.1172/jci.insight.130441 (Appendix 2
gives the nine differential equations and the 17 reaction definitions; Table 7 the 17 rate constants; Tables 3 and 5 the amounts).

Model. Nine reactants (amounts in nmol): TYRc, DOPAc, DAc, DOPACc, DAv, NEv, NEc, DHPGc, NEe (c cytoplasm, v vesicles, e extracellular
fluid). Seventeen reactions, all unidirectional first-order in the amount of their substrate (rate = k x amount, k in 1/min, rate in
nmol/min) except TYR_Uptake, a constant rate (zero order, k in nmol/min). Algebra, amount basis (no concentrations, no volumes):

    d x / d t = S r(x),  r_j = k_j x_{s(j)}  (j = 2..17),  r_1 = k_1,

with S the 9 x 17 stoichiometry matrix (-1 at the substrate, +1 at the product of a reaction; a loss has no product, the uptake no
substrate). Equilibrium: S r = 0 (Appendix 1: A r = 0, m = 9, n = 17, rank 9). Writing r = b + L x with b = k_1 e_TYRc, the model is
linear, d x / d t = M x + b, M = S_2..17 diag(k) P, and the equilibrium is x* = -M^{-1} b. The total amount of the nine reactants
changes only through the boundary fluxes: d(sum x)/dt = TYR_Uptake - (TYR_Loss + DOPA_Loss + DOPAC_Loss + DHPG_Loss + NE_Loss).

No parameter is added or changed here; values come from `data/goldstein2019_tables.tsv` (see `data/SOURCE.md`).
"""
import csv
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

SPECIES = ('TYRc', 'DOPAc', 'DAc', 'DOPACc', 'DAv', 'NEv', 'NEc', 'DHPGc', 'NEe')
# (name, substrate, product) in the order of the printed Table 7; substrate None marks the zero-order input
REACTIONS = (('TYR_Uptake', None, 'TYRc'), ('TYR_Loss', 'TYRc', None), ('TH', 'TYRc', 'DOPAc'), ('LAAAD', 'DOPAc', 'DAc'),
             ('DOPA_Loss', 'DOPAc', None), ('MAO_DA', 'DAc', 'DOPACc'), ('VMAT_DA', 'DAc', 'DAv'), ('DBH', 'DAv', 'NEv'),
             ('Leak_DA', 'DAv', 'DAc'), ('NE_Release', 'NEv', 'NEe'), ('Leak_NE', 'NEv', 'NEc'), ('VMAT_NE', 'NEc', 'NEv'),
             ('MAO_NE', 'NEc', 'DHPGc'), ('U1', 'NEe', 'NEc'), ('DOPAC_Loss', 'DOPACc', None), ('DHPG_Loss', 'DHPGc', None),
             ('NE_Loss', 'NEe', None))
NAMES = tuple(r[0] for r in REACTIONS)
BOUNDARY = ('TYR_Uptake', 'TYR_Loss', 'DOPA_Loss', 'DOPAC_Loss', 'DHPG_Loss', 'NE_Loss')
DATA = Path(__file__).resolve().parent / 'data' / 'goldstein2019_tables.tsv'


def stoichiometry():
    S = np.zeros((len(SPECIES), len(REACTIONS)))
    for j, (_, sub, prod) in enumerate(REACTIONS):
        if sub is not None:
            S[SPECIES.index(sub), j] -= 1.0
        if prod is not None:
            S[SPECIES.index(prod), j] += 1.0
    return S


def substrate_index():
    return np.array([-1 if sub is None else SPECIES.index(sub) for _, sub, _ in REACTIONS])


S = stoichiometry()
SUB = substrate_index()


def rates(x, k):
    """Reaction rates in nmol/min for amounts x (nmol, shape (9,) or (9, m)) and constants k (shape (17,) or (17, m))."""
    x, k = np.asarray(x, float), np.asarray(k, float)
    r = k.copy()
    if x.ndim == 1:
        r[1:] = k[1:] * x[SUB[1:]]
    else:
        r[1:] = k[1:] * x[SUB[1:], :]
    return r


def linear_system(k):
    """M (9 x 9) and b (9,) with dx/dt = M x + b."""
    k = np.asarray(k, float)
    M = np.zeros((len(SPECIES), len(SPECIES)))
    for j in range(1, len(REACTIONS)):
        M[:, SUB[j]] += S[:, j] * k[j]
    return M, S[:, 0] * k[0]


def steady_state(k):
    M, b = linear_system(k)
    return np.linalg.solve(M, -b)


def steady_state_batch(K):
    """Steady states for many constant vectors, K of shape (17, m); returns amounts of shape (9, m)."""
    K = np.asarray(K, float)
    m = K.shape[1]
    M = np.zeros((m, len(SPECIES), len(SPECIES)))
    for j in range(1, len(REACTIONS)):
        M[:, :, SUB[j]] += S[:, j][None, :] * K[j][:, None]
    b = np.zeros((m, len(SPECIES)))
    b[:] = S[:, 0][None, :] * K[0][:, None]
    return np.linalg.solve(M, -b[:, :, None])[:, :, 0].T


def rhs(t, x, k):
    return S @ rates(x, k)


def boundary_flux(x, k):
    """Net flux of catecholamine-ring equivalents across the boundary, nmol/min: uptake minus the five losses."""
    r = rates(x, k)
    return r[0] - sum(r[NAMES.index(n)] for n in BOUNDARY[1:])


def integrate(k, x0, t_end, method='LSODA', rtol=1e-12, atol=1e-14, t_eval=None):
    """Integrate the nine equations plus the cumulative boundary flux (a tenth state) so that the ring balance can be checked."""
    k = np.asarray(k, float)
    M, b = linear_system(k)
    w = np.zeros(len(SPECIES))
    for n in BOUNDARY[1:]:
        j = NAMES.index(n)
        w[SUB[j]] -= k[j]
    A = np.zeros((10, 10)); A[:9, :9] = M; A[9, :9] = w
    c = np.zeros(10); c[:9] = b; c[9] = k[0]

    def f(t, y):
        return A @ y + c
    kw = dict(method=method, rtol=rtol, atol=atol)
    if method in ('Radau', 'BDF', 'LSODA'):
        kw['jac'] = lambda t, y: A
    return solve_ivp(f, (0.0, t_end), np.append(np.asarray(x0, float), 0.0), t_eval=t_eval, **kw)


def ring_balance_residual(sol):
    """max over saved times of |sum x(t) - sum x(0) - cumulative boundary flux(t)| divided by the largest total."""
    tot = sol.y[:9].sum(axis=0)
    cum = sol.y[9]
    return float(np.max(np.abs(tot - tot[0] - cum)) / np.max(np.abs(tot)))


def normalized_sensitivities(k):
    """(9 x 17) matrix of d ln x*_i / d ln k_j by implicit differentiation of M x + b = 0."""
    k = np.asarray(k, float)
    M, b = linear_system(k)
    x = np.linalg.solve(M, -b)
    out = np.zeros((len(SPECIES), len(REACTIONS)))
    for j in range(len(REACTIONS)):
        dM = np.zeros_like(M); db = np.zeros_like(b)
        if j == 0:
            db = S[:, 0].copy()
        else:
            dM[:, SUB[j]] += S[:, j]
        dx = np.linalg.solve(M, -(dM @ x + db))
        out[:, j] = k[j] * dx / x
    return out


def finite_difference_sensitivities(k, h=1e-6):
    k = np.asarray(k, float)
    out = np.zeros((len(SPECIES), len(REACTIONS)))
    for j in range(len(REACTIONS)):
        kp, km = k.copy(), k.copy()
        kp[j] *= 1 + h
        km[j] *= 1 - h
        out[:, j] = (np.log(steady_state(kp)) - np.log(steady_state(km))) / (np.log(1 + h) - np.log(1 - h))
    return out


def jacobian_eigenvalues(k):
    return np.linalg.eigvals(linear_system(k)[0])


def constants_from(amounts, rates_):
    """Rate constants recomputed from amounts (nmol, order SPECIES) and rates (nmol/min, order NAMES)."""
    amounts, rates_ = np.asarray(amounts, float), np.asarray(rates_, float)
    k = rates_.copy()
    k[1:] = rates_[1:] / amounts[SUB[1:]]
    return k


def load_table(table, group=None, path=DATA):
    """Rows of the transcribed data as dicts, optionally filtered by table and group."""
    with open(path, newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    return [r for r in rows if r['table'] == table and (group is None or r['group'] == group)]


def printed_decimals(s):
    s = str(s).strip()
    return len(s.split('.')[1]) if '.' in s else 0


def half_unit(s):
    return 0.5 * 10.0 ** (-printed_decimals(s))


def constants(group):
    rows = {r['item']: r for r in load_table('T7', group)}
    return [rows[n]['value'] for n in NAMES]


def amounts(group):
    table = 'T3' if group == 'control' else 'T5'
    rows = {r['item']: r for r in load_table(table, group)}
    return [rows[s]['value'] for s in SPECIES]


def printed_rates(group):
    table = 'T4' if group == 'control' else 'T6'
    rows = {r['item']: r for r in load_table(table, group)}
    return [rows[n]['value'] for n in NAMES]
