"""Provisional central terminals. Public time in seconds, internal time hours."""

import csv
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

from neurogenesis.model import BASE

DATA = Path(__file__).resolve().parents[1] / "evidence/phase09"
with (DATA / "parameters.tsv").open() as fp:
    DEFAULT = {r["name"]: float(r["value"]) for r in csv.DictReader(fp, delimiter="\t")}
REGIONS = json.loads((DATA / "regions.json").read_text())

NAMES = (
    "tyr_n bh4_n ldopa_n da_n vda_n ne_n vne_n product_n ene sense_n act_n eda".split()
)
FLUX = (
    "th_n aadc_n load_da load_ne dbh leak_da leak_ne rel_cross rel_ne net_da net_ne "
    "loss_n escape_n th_d aadc_d load_d leak_d rel_d dat_da dat_ne loss_d cat_d escape_d"
).split()


def carrier(capacity, a, b, inhibitor=0):
    scale = capacity / (1 + inhibitor + a + b)
    return scale * a, scale * b


def capacities(region):
    """Probe-flux matching. Changing affinity later does not reset capacity."""
    x, k = 0.1, BASE.dat_k
    anchor = REGIONS["striatum"]
    j = (
        DEFAULT["ecs"]
        * 3600
        * DEFAULT["str_slope"]
        * k
        * x
        / (k + x)
        / anchor["dat_share"]
    )
    rate = j * region["uptake"] / anchor["uptake"]
    s = region["dat_share"]
    return rate * s * (k + x) / x, rate * (1 - s) * (DEFAULT["kx"] + x) / x


@dataclass
class Trace:
    seconds: np.ndarray
    states: np.ndarray
    rates: np.ndarray
    cumulative: np.ndarray
    drive: np.ndarray
    balance: np.ndarray
    names: list

    def __getitem__(self, key):
        if key in self.names:
            return self.states[:, self.names.index(key)]
        return self.rates[:, FLUX.index(key)]


class CentralNEModel:
    """Standalone N population, including its own extracellular DA."""

    names = NAMES
    has_d = False
    has_n = True

    def __init__(self, region="pfc", parameters=None):
        self.region = region
        cfg = REGIONS[region] if isinstance(region, str) else region
        self.cfg = dict(cfg)
        self.p = p = DEFAULT | (parameters or {})
        if p.keys() - DEFAULT.keys():
            raise KeyError(p.keys() - DEFAULT.keys())
        if any(not np.isfinite(v) or v < 0 for v in p.values()):
            raise ValueError("negative or nonfinite parameter")
        if not 0 <= cfg["dat_share"] <= 1 or cfg["uptake"] < 0:
            raise ValueError("invalid transport partition")
        if any(
            p[k] <= 0
            for k in (
                "ecs ves kt kty kb km ka kn kx kdn tau_d tau_n tau_th "
                "density_n density_d d_dat_k d_auto_ref"
            ).split()
        ):
            raise ValueError("nonpositive scale")
        if p["d_auto"] > 1:
            raise ValueError("feedback interpolation")
        self.E = p["ecs"]
        self.D = cfg["da_fraction"] * p["density_d"]
        self.N = cfg["ne_fraction"] * p["density_n"]
        if min(self.D, self.N) <= 0 or (self.D + self.N) * (1 + p["ves"]) + self.E > 1:
            raise ValueError("invalid volumes")
        dat, net = capacities(cfg)
        self.dat = dat * p["dat"] * self.has_d
        self.net = net * p["net"] * self.has_n
        self.dp = BASE._replace(**{k: p["d_" + k] for k in BASE._fields})
        if p["d_dat_v"] != BASE.dat_v or p["str_slope"] != DEFAULT["str_slope"]:
            raise ValueError(
                "regional Vmax fixed at construction, use dat or custom region"
            )

    def changed(self, **parameters):
        return type(self)(self.region, self.p | parameters)

    def seed(self):
        return np.array(
            [
                100.0,
                self.p["bh"] * 0.7,
                0.4,
                0.1,
                0.1,
                0.5,
                40.0,
                3.0,
                0.002,
                0.002,
                0.0,
                0.001,
            ]
        )

    def evaluate(self, y, drive=(1.0, 1.0)):
        p, E, N = self.p, self.E, self.N
        T, B, L, C, V, H, W, M, en, F, A, ed = y[:12]
        u = drive[1]
        nd, nn = carrier(self.net, p["cross"] * ed / p["kx"], en / p["kn"], p["net_i"])
        dd, dn = carrier(
            self.dat, ed / self.dp.dat_k, p["dn"] * en / p["kdn"], p["dat_i"]
        )
        t = (
            p["th"]
            * (1 + p["activation"] * A)
            * T
            / (p["kty"] + T)
            * B
            / (p["kb"] + B)
            / (1 + p["n_auto"] * F / p["ka"])
        )
        a = p["aadc"] * L
        m, h = carrier(p["vm"] * p["acid"], C / p["km"], H / p["km"])
        lv, lw = p["leak"] * V, p["leak"] * W
        b = p["dbh"] * p["copper"] * p["asc"] * p["local"] * V
        r = p["fire"] * u / (1 + p["alpha"] * F / p["ka"])
        rd, rn = p["corelease"] * r * V, r * W
        loss = p["loss"] * (C + H)
        escape = p["clear"] * en
        dy = [
            p["supply"] * p["tyr"] / (p["tyr"] + p["kt"]) - p["tloss"] * T - t,
            p["regen"] * (p["bh"] - B) - t,
            t + p["dopa"] - a,
            a + nd / N + lv - m - p["loss"] * C,
            m - lv - b - rd,
            nn / N + lw - h - p["loss"] * H,
            h + b - lw - rn,
            loss - p["out"] * M,
            (N * rn - nn - dn) / E - escape,
            3600 * (en - F) / p["tau_n"],
            3600 * (max(0, u - 1) / max(1, u) - A) / p["tau_th"],
            (N * rd - nd - dd) / E,
        ]
        j = [
            N * t,
            N * a,
            N * m,
            N * h,
            N * b,
            N * lv,
            N * lw,
            N * rd,
            N * rn,
            nd,
            nn,
            N * loss,
            E * escape,
        ]
        if not self.has_n:
            dy[:11] = [0.0] * 11
            dy[11] = -dd / E
            j = [0.0] * 13
        if self.has_d:
            self.dopamine(y, drive[0], dd, dn, dy, j)
        else:
            cat = self.dp.cat_v * ed / (self.dp.cat_k + ed)
            removal = self.dp.remove * ed
            dy[11] -= cat + removal
            j.extend([0.0] * 8 + [E * cat, E * removal])
        return np.asarray(dy), np.asarray(j)

    def rhs(self, time, y):
        return self.evaluate(y)[0]

    def check(self, y):
        if (
            not np.all(np.isfinite(y))
            or np.min(y) < -1e-10
            or np.max(y[..., 1]) > self.p["bh"] + 1e-9
        ):
            raise ArithmeticError("outside biochemical domain")

    def equilibrium(self, method="LSODA", initial=None):
        y = self.seed() if initial is None else np.array(initial, float)
        self.check(y)
        # Eliminate one pterin coordinate and inactive states for Newton polish.
        active = list(range(12)) if self.has_n else [11]
        if self.has_d:
            active.extend(range(13, len(y)))
            total = y[12] + y[13]

        def fill(z):
            state = y.copy()
            state[active] = z
            if self.has_d:
                state[12] = total - state[13]
            return state

        for _ in range(4):
            sol = solve_ivp(self.rhs, (0, 48), y, method=method, rtol=2e-9, atol=2e-12)
            if not sol.success:
                raise ArithmeticError(sol.message)
            self.check(sol.y.T)
            y = sol.y[:, -1]
            z = root(lambda x: self.rhs(0, fill(x))[active], y[active])
            trial = fill(z.x)
            for state in (trial, y):
                if np.min(state) >= 0 and np.max(abs(self.rhs(0, state))) < 1e-8:
                    self.check(state)
                    return state
        raise ArithmeticError("equilibrium failed")

    def amount(self, y):
        return (
            self.N * np.sum(y[..., 3:7], axis=-1)
            + self.E * (y[..., 8] + y[..., 11])
            + (self.D * (y[..., 16] + y[..., 17]) if self.has_d else 0)
        )

    @staticmethod
    def budget(j):
        return (
            j[..., 1]
            + j[..., 14]
            - j[..., 11]
            - j[..., 12]
            - np.sum(j[..., 19:23], axis=-1)
        )

    def simulate(
        self,
        protocol,
        parameters=None,
        initial=None,
        method="LSODA",
        rtol=2e-8,
        atol=2e-11,
        max_step=np.inf,
    ):
        """Each tuple is (seconds, DA drive, NE drive, output intervals).
        Initial point uses first drive. At switches the stored rate is left-sided.
        """
        if parameters:
            return self.changed(**parameters).simulate(
                protocol, None, initial, method, rtol, atol, max_step
            )
        y = self.equilibrium() if initial is None else np.array(initial, float)
        self.check(y)
        n = len(y)
        z = np.r_[y, np.zeros(len(FLUX))]
        t, states, drives = [], [], []
        offset = 0.0
        for seconds, d, u, count in protocol:
            if (
                seconds <= 0
                or min(d, u) < 0
                or count < 1
                or not np.all(np.isfinite([seconds, d, u]))
            ):
                raise ValueError("invalid segment")

            def fun(_, state):
                dy, j = self.evaluate(state[:n], (d, u))
                return np.concatenate((dy, j))

            grid = np.linspace(0, seconds / 3600, count + 1)
            sol = solve_ivp(
                fun,
                (0, grid[-1]),
                z,
                method=method,
                rtol=rtol,
                atol=atol,
                max_step=max_step / 3600,
                t_eval=grid,
            )
            if not sol.success:
                raise ArithmeticError(sol.message)
            start = int(bool(t))
            t.extend(offset + grid[start:] * 3600)
            states.extend(sol.y.T[start:])
            drives.extend([(d, u)] * (len(grid) - start))
            z = sol.y[:, -1]
            offset += seconds
        if not t:
            raise ValueError("empty protocol")
        X = np.array(states)
        Y, J = X[:, :n], X[:, n:]
        self.check(Y)
        rates = np.array([self.evaluate(v, w)[1] for v, w in zip(Y, drives)])
        balance = self.amount(Y) - self.amount(y) - self.budget(J)
        if np.max(abs(balance)) > 1e-7:
            raise ArithmeticError("live amount budget")
        return Trace(np.array(t), Y, rates, J, np.array(drives), balance, self.names)
