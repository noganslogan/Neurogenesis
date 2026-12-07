"""Printed nine-state ODE. Internal units are micromolar and hours."""
import csv
from collections import namedtuple
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

DATA = Path(__file__).with_name("data")


def table(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


PARAMETERS = table("parameters.tsv")
Params = namedtuple("Params", [p["id"] for p in PARAMETERS])
BASE = Params(*(float(p["value"]) for p in PARAMETERS))
STATES = tuple(s["id"] for s in table("states.tsv"))
BH2, BH4, TYR, LDOPA, CDA, VDA, EDA, HVA, POOL = range(9)


@dataclass(frozen=True)
class Feedback:
    autoreceptors: bool = True
    # A supplied factor replaces the entire substrate-inhibition multiplier.
    fixed_substrate_factor: float | None = None
    # Phase 0.4 attribution extensions. Every default reproduces the printed
    # reference exactly, by the identity branches in fluxes() below.
    # Exponent on cytosolic loss, referenced to loss_reference so that the flux
    # is unchanged at that concentration for any exponent.
    loss_exponent: float = 1.0
    loss_reference: float = 2.6469496086676427
    # Replaces the product-inhibition constant when supplied.
    th_ki_c: float | None = None


def saturation(x, k):
    return x / (k + x)


def cytosolic_loss(cda, p=BASE, feedback=Feedback()):
    """Cytosolic disposal. The reference is first order; an exponent above one
    makes disposal accelerate with concentration while leaving the flux at
    feedback.loss_reference unchanged, so the wild-type equilibrium is preserved.
    """
    if feedback.loss_exponent == 1.0:
        return p.loss_c * cda
    r = feedback.loss_reference
    return p.loss_c * r * (cda / r)**feedback.loss_exponent


def fluxes(y, p=BASE, feedback=Feedback()):
    b2, b4, tyr, ldopa, cda, vda, eda, hva, pool = y
    substrate = feedback.fixed_substrate_factor
    if substrate is None:
        substrate = p.sub_gain / (1 + tyr / p.th_ki_t)
    auto = 1
    if feedback.autoreceptors:
        auto = p.auto_amp / (1 + p.auto_weight * (eda / p.auto_ref)**p.auto_power) + p.auto_floor
    ki_c = p.th_ki_c if feedback.th_ki_c is None else feedback.th_ki_c
    denominator = tyr*b4 + p.th_kt*b4 + p.th_kt*p.th_k4*(1 + cda/ki_c)
    th = substrate * auto * p.th_v * tyr*b4 / denominator
    drr = (p.drr_f * saturation(b2, p.drr_k2) * saturation(p.nadph, p.drr_kred)
           - p.drr_b * saturation(b4, p.drr_k4) * saturation(p.nadp, p.drr_kox))
    return dict(TH=th, DRR=drr, TYRin=p.tyrin_v*saturation(p.blood,p.tyrin_k),
                AADC=p.aadc_v*saturation(ldopa,p.aadc_k),
                MAT=p.mat_v*saturation(cda,p.mat_k) - p.leak*vda,
                DAT=p.dat_v*saturation(eda,p.dat_k), release=p.fire*vda,
                CATAB=p.cat_v*saturation(eda,p.cat_k), removal=p.remove*eda,
                cda_loss=cytosolic_loss(cda, p, feedback), hva_loss=p.loss_h*hva,
                tyr_loss=p.loss_t*tyr, pool_loss=p.loss_p*pool,
                exchange=p.pool_in*tyr - p.pool_out*pool)


def derivative(t, y, p=BASE, feedback=Feedback()):
    j = fluxes(y, p, feedback)
    pterin = j["TH"] - j["DRR"]
    return [pterin, -pterin,
            j["TYRin"] - j["TH"] - j["exchange"] - j["tyr_loss"],
            j["TH"] - j["AADC"],
            j["AADC"] - j["MAT"] + j["DAT"] - j["cda_loss"],
            j["MAT"] - j["release"],
            j["release"] - j["DAT"] - j["CATAB"] - j["removal"],
            j["cda_loss"] + j["CATAB"] - j["hva_loss"],
            j["exchange"] - j["pool_loss"]]


def seed(p=BASE):
    """Starting estimate; the paper does not give the original initial vector."""
    y = [float(row["figure1_uM"]) if row["figure1_uM"] else 0.
         for row in table("states.tsv")]
    j = fluxes(y, p)
    y[HVA] = (j["cda_loss"] + j["CATAB"]) / p.loss_h
    y[POOL] = p.pool_in*y[TYR] / (p.pool_out+p.loss_p)
    return np.array(y)


def integrate(y, duration, p=BASE, feedback=Feedback(), *, method="BDF",
              rtol=1e-9, atol=1e-12, **kwargs):
    result = solve_ivp(derivative, (0, duration), y, args=(p, feedback),
                       method=method, rtol=rtol, atol=atol, **kwargs)
    if not result.success:
        raise RuntimeError(result.message)
    return result


def equilibrium(p=BASE, feedback=Feedback(), initial=None, **options):
    """Integrate on the pterin-conservation surface selected by the seed."""
    y = seed(p) if initial is None else np.array(initial)
    for _ in range(5):
        y = integrate(y, 144., p, feedback, **options).y[:, -1]
        if np.max(np.abs(derivative(0, y, p, feedback))) < 1e-8:
            return y
    raise RuntimeError("Equilibration failed the absolute rate residual criterion")
