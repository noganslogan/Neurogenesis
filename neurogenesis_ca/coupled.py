"""Best intracellular machinery with regional transport and optional feedback."""

import numpy as np
from neurogenesis import model as best
from .central import CentralNEModel, NAMES

BEST_INDEX = [12, 13, 14, 15, 16, 17, 11, 18, 19]


class CoupledCatecholamineModel(CentralNEModel):
    names = (
        NAMES
        + "bh2_d bh4_d tyr_d ldopa_d da_d vda_d product_d pool_d sense_d act_d".split()
    )
    has_d = True

    def seed(self):
        x = super().seed()
        if not self.has_n:
            x[:11] = 0
        return np.r_[x, best.seed(self.dp)[[0, 1, 2, 3, 4, 5, 7, 8]], x[11], 0.0]

    def dopamine(self, y, u, dd, dn, dy, j):
        p, q, D, E = self.p, self.dp, self.D, self.E
        b2, b4, T, L, C, V, M, P, F, A = y[12:]
        ed = y[11]
        f = best.fluxes((b2, b4, T, L, C, V, ed, M, P), q, best.Feedback(False))
        sensed = ed if p["instant"] else F
        auto = (
            q.auto_amp / (1 + q.auto_weight * (sensed / q.auto_ref) ** q.auto_power)
            + q.auto_floor
        )
        th = f["TH"] * (1 + p["d_auto"] * (auto - 1)) * (1 + p["activation"] * A)
        a = f["AADC"]
        leak = q.leak * V
        load = (f["MAT"] + leak) * p["acid"]
        r = q.fire * u * V / (1 + p["d2"] * F / q.auto_ref)
        loss, cat, esc = f["cda_loss"], f["CATAB"], f["removal"]
        dy[11] += D * r / E - cat - esc
        dy.extend(
            [
                th - f["DRR"],
                f["DRR"] - th,
                f["TYRin"] - th - f["exchange"] - f["tyr_loss"],
                th + p["dopa"] - a,
                a + dd / D - load + leak - loss,
                load - leak - r,
                loss + (E * cat + dn) / D - f["hva_loss"],
                f["exchange"] - f["pool_loss"],
                3600 * (ed - F) / p["tau_d"],
                3600 * (max(0, u - 1) / max(1, u) - A) / p["tau_th"],
            ]
        )
        j.extend(
            [
                D * th,
                D * a,
                D * load,
                D * leak,
                D * r,
                dd,
                dn,
                D * loss,
                E * cat,
                E * esc,
            ]
        )


class CentralDAModel(CoupledCatecholamineModel):
    """DA arm in scenario geometry. The unchanged reference is neurogenesis.model."""

    has_n = False
