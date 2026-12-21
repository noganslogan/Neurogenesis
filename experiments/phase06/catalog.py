"""Phase 0.6 arm catalog: which arms exist, how their lesions are solved, and how conditions are built.

An arm is a mechanism hypothesis for the iron-deficient condition I relative to the control C, built from
parameter replacements of the unchanged reference model (`arms.py`) and, for the C4 arms, from the
exocytotic wrapper of `engine.py`. Store-setter solves (rule R1) are bath specific, so `build_arms(bath)`
solves them for one bath variant. Protocol: experiments/phase06/PROTOCOL.md.

Component groups used by the persistence scenarios D and the rescue E:

    dat    DAT capacity                     (dat)
    synth  synthesis regulators             (th, auto)
    load   vesicular loading                (vmat, km, leak)
    exo    exocytotic parameters            (kappa_h, tau_p multiplier, pore rate epsilon)
"""
import math
from dataclasses import dataclass

from scipy.optimize import brentq

from experiments.phase06 import protocol_constants as K
from experiments.phase06.arms import AUTO_GRID, D_GRID, D_SENSITIVITY, KM_GRID, LEAK_GRID, TH_GRID, VMAT_GRID
from experiments.phase06.engine import Unreachable, rest_state
from neurogenesis.model import VDA

GROUP = {'dat': 'dat', 'th': 'synth', 'auto': 'synth', 'vmat': 'load', 'km': 'load', 'leak': 'load'}
GROUPS = ('dat', 'synth', 'load', 'exo')
SETTERS = ('th', 'auto', 'vmat', 'km', 'leak')
FAMILY_OF = {'dat': 'C1', 'th': 'C2', 'auto': 'C2', 'vmat': 'C3', 'km': 'C3', 'leak': 'C3'}


@dataclass(frozen=True)
class ExtDef:
    """Definition of an extension sub-arm. kappa_I and a_I are the iron-deficient hazard multiplier and
    re-priming-time multiplier; pore says whether the per-event fraction has dynamics."""
    sub: str
    q: float
    pore: bool
    tau_p: float
    tau_s: float
    kappa_I: float = 1.
    a_I: float = 1.

    @property
    def tag(self):
        if self.sub == 'a':
            return f'xa_k{self.kappa_I:g}'
        if self.sub == 'b':
            return f'xb_s{self.tau_s:g}'
        if self.sub == 'c':
            return f'xc_p{self.tau_p:g}_a{self.a_I:g}'
        return f'xd_s{self.tau_s:g}_p{self.tau_p:g}'

    @property
    def iron_dependent(self):
        return self.sub == 'a' or self.pore or self.a_I != 1.


def ext_defs():
    """The 17 extension arms of the protocol."""
    out = [ExtDef('a', 1., False, K.TAU_P_CENTRAL, K.TAU_S_CENTRAL, kappa_I=k) for k in K.KAPPA_H_GRID]
    out += [ExtDef('b', 0., True, K.TAU_P_CENTRAL, ts) for ts in K.TAU_S_GRID]
    out += [ExtDef('c', 1., False, tp, K.TAU_S_CENTRAL, a_I=a) for tp in K.TAU_P_GRID for a in K.AVAIL_SLOW]
    out += [ExtDef('d', 1., True, tp, ts) for ts in K.TAU_S_GRID for tp in K.TAU_P_GRID]
    return out


XD_CENTRAL = ExtDef('d', 1., True, K.TAU_P_CENTRAL, K.TAU_S_CENTRAL)


@dataclass(frozen=True)
class ArmSpec:
    aid: str
    family: str                      # C1 .. C5
    cls: str                         # 'REF' or the extension sub-arm letter a, b, c, d
    mode: str                        # grid, R1, ext, combo
    lesion: tuple                    # ((component, multiplier), ...) of condition I, bath excluded
    ext: ExtDef = None
    mapping: str = 'P'               # which store target the arm's baseline claims use
    n_solves: int = 0                # store-setter solves (rule R1)
    n_severity: int = 0              # chosen grid severities (DAT capacity, kappa_h, a, a grid lesion)
    unreachable: str = ''            # non-empty: the R1 target is outside its bounds, arm not integrated

    @property
    def lesion_dict(self):
        return dict(self.lesion)

    @property
    def groups(self):
        """Component groups with an iron effect in this arm."""
        g = {GROUP[c] for c, _ in self.lesion}
        if self.ext is not None and self.ext.iron_dependent:
            g.add('exo')
        return tuple(x for x in GROUPS if x in g)

    @property
    def n_params(self):
        """Fitted parameters P of the protocol's penalty: m, r*, solves, severities, pore rates, onset fractions."""
        p = 1 + (1 if self.groups else 0) + self.n_solves + self.n_severity
        if self.ext is not None:
            p += (2 if self.ext.pore else 0) + 3
        return p

    @property
    def claims(self):
        base = K.DATA_CLAIMS_A if self.mapping == 'A' else K.DATA_CLAIMS
        return tuple(c for c in base if c != 'K12' or self.ext is not None)

    @property
    def has_dat(self):
        return any(c == 'dat' for c, _ in self.lesion)

    @property
    def dat_mult(self):
        return self.lesion_dict.get('dat')

    @property
    def grid_family(self):
        return self.lesion[0][0] if self.mode == 'grid' else ''

    @property
    def without_dat(self):
        """Id of the same arm without its DAT component (combinations only), for the necessity test of Q3."""
        if self.mode != 'combo' or not self.has_dat:
            return ''
        rest = self.aid.split('+', 1)[1]
        return XD_CENTRAL.tag if rest == 'xd' else rest

    @property
    def ext_params(self):
        e = self.ext
        return None if e is None else dict(sub=e.sub, q=e.q, pore=e.pore, tau_p=e.tau_p, tau_s=e.tau_s,
                                           kappa_I=e.kappa_I, a_I=e.a_I)


# ------------------------------------------------------------------------------------ store-setter solves

def store_ratio(lesion, bath):
    """Resting store of the lesion over the resting store of the control of the same bath variant."""
    ctrl = rest_state({'bath': float(bath)})[0][VDA]
    return rest_state({**lesion, 'bath': float(bath)})[0][VDA] / ctrl


def solve_setter(component, target, base_lesion, bath):
    """Rule R1: multiplier of `component` at which the resting store ratio equals `target`.

    brentq on the log multiplier within the family bounds; Unreachable if the target is outside the range
    the bounds reach or an equilibrium cannot be found. Returns (multiplier, achieved ratio).
    """
    lo, hi = K.FAMILY_BOUNDS[component]

    def g(logmult):
        return store_ratio({**base_lesion, component: math.exp(logmult)}, bath) - target

    try:
        glo, ghi = g(math.log(lo)), g(math.log(hi))
    except RuntimeError as err:                                   # equilibrium failure at a bound
        raise Unreachable(f'{component}: {err}') from err
    if glo * ghi > 0.:
        reach = sorted((glo + target, ghi + target))
        raise Unreachable(f'{component}: target {target:g} outside the store range {reach[0]:.4g} to {reach[1]:.4g}')
    root = brentq(g, math.log(lo), math.log(hi), xtol=1e-13, rtol=1e-13, maxiter=300)
    mult = math.exp(root)
    ratio = store_ratio({**base_lesion, component: mult}, bath)
    if abs(ratio / target - 1.) > K.STORE_TOL:
        raise Unreachable(f'{component}: solve missed the target ({ratio:.8g} against {target:g})')
    return mult, ratio


# ------------------------------------------------------------------------------------ the catalog

def _grid_arms():
    out = []
    for comp, grid in (('dat', D_GRID + D_SENSITIVITY), ('th', TH_GRID), ('auto', AUTO_GRID),
                       ('vmat', VMAT_GRID), ('km', KM_GRID), ('leak', LEAK_GRID)):
        for v in grid:
            out.append(ArmSpec(f'{comp}x{v:g}', FAMILY_OF[comp], 'REF', 'grid', ((comp, float(v)),), n_severity=1))
    return out


def _r1_arms(bath):
    out = []
    for mapping, target in (('P', K.TARGET_P['I']), ('A', K.TARGET_A['I'])):
        for comp in ('th', 'auto', 'vmat', 'km', 'leak', 'dat'):
            aid = f'{comp}@{mapping}'
            if comp == 'dat' and mapping == 'P':
                out.append(ArmSpec(aid, 'C1', 'REF', 'R1', (), mapping=mapping, n_solves=1,
                                   unreachable='a DAT insufficiency lowers the store, the P target is above 1'))
                continue
            try:
                mult, _ = solve_setter(comp, target, {}, bath)
                out.append(ArmSpec(aid, FAMILY_OF[comp], 'REF', 'R1', ((comp, mult),), mapping=mapping, n_solves=1))
            except Unreachable as err:
                out.append(ArmSpec(aid, FAMILY_OF[comp], 'REF', 'R1', (), mapping=mapping, n_solves=1,
                                   unreachable=str(err)))
    return out


def _ext_arms():
    out = []
    for e in ext_defs():
        sev = 1 if (e.sub == 'a' or (e.sub == 'c' and e.a_I != 1.)) else 0
        out.append(ArmSpec(e.tag, 'C4', e.sub, 'ext', (), ext=e, n_severity=sev))
    return out


def _combo_arms(bath):
    out = []
    target = K.TARGET_P['I']
    for d in K.DAT_COMBO_D:
        dat = {'dat': float(d)}
        for setter in ('th', 'vmat'):
            aid = f'dat{d:g}+{setter}@P'
            try:
                mult, _ = solve_setter(setter, target, dat, bath)
                out.append(ArmSpec(aid, 'C5', 'REF', 'combo', (('dat', float(d)), (setter, mult)),
                                   n_solves=1, n_severity=1))
            except Unreachable as err:
                out.append(ArmSpec(aid, 'C5', 'REF', 'combo', (), n_solves=1, n_severity=1, unreachable=str(err)))
        out.append(ArmSpec(f'dat{d:g}+xd', 'C5', 'd', 'combo', (('dat', float(d)),), ext=XD_CENTRAL, n_severity=1))
    for setter in ('vmat', 'th'):
        aid = f'{setter}@P+xd'
        try:
            mult, _ = solve_setter(setter, target, {}, bath)
            out.append(ArmSpec(aid, 'C5', 'd', 'combo', ((setter, mult),), ext=XD_CENTRAL, n_solves=1))
        except Unreachable as err:
            out.append(ArmSpec(aid, 'C5', 'd', 'combo', (), ext=XD_CENTRAL, n_solves=1, unreachable=str(err)))
    for d in K.DAT_COMBO_D:
        dat = {'dat': float(d)}
        for setter in ('vmat', 'th'):
            aid = f'dat{d:g}+{setter}@P+xd'
            try:
                mult, _ = solve_setter(setter, target, dat, bath)
                out.append(ArmSpec(aid, 'C5', 'd', 'combo', (('dat', float(d)), (setter, mult)), ext=XD_CENTRAL,
                                   n_solves=1, n_severity=1))
            except Unreachable as err:
                out.append(ArmSpec(aid, 'C5', 'd', 'combo', (), ext=XD_CENTRAL, n_solves=1, n_severity=1,
                                   unreachable=str(err)))
    return out


def build_arms(bath=1.):
    """All 67 arms of the protocol (plus the recorded unreachable DAT@P entry) for one bath variant."""
    return _grid_arms() + _r1_arms(bath) + _ext_arms() + _combo_arms(bath)


def control_arm():
    """Experiment B: the unchanged reference, no lesion and no extension (not one of the 67 arms)."""
    return ArmSpec('control', 'REF0', 'REF', 'control', ())


# ------------------------------------------------------------------------------------ conditions

def control_lesion(bath):
    return {'bath': float(bath)}


def condition_lesion(arm, bath, r_by_group):
    """Lesion dict of a condition: each group restored by r_by_group[group] (default 0, still lesioned)."""
    out = {'bath': float(bath)}
    for comp, mult in arm.lesion:
        r = r_by_group.get(GROUP[comp], 0.)
        out[comp] = 1. + (1. - r) * (mult - 1.)
    return out


def uniform_r(r):
    """The same restoration fraction for every group (the R condition of the main arms)."""
    return {g: float(r) for g in GROUPS}


def persistence(persisting):
    """r_by_group of a scenario in which the named groups persist (r = 0) and the others are restored."""
    return {g: (0. if g in persisting else 1.) for g in GROUPS}
