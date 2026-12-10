"""Shared Phase 1.2 utilities. Wrappers only: the archived model is imported unchanged."""
import json, platform, subprocess, sys, datetime
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from neurogenesis.model import (BASE, EDA, VDA, CDA, HVA, Feedback, derivative,
                                equilibrium, fluxes)  # noqa: E402

SEC = 3600.0
GENO = {"TG": 1.5, "WT": 1.0, "HET": 0.5, "KO": 0.0}
OUT = ROOT / "results" / "phase-1.2"
PANELS = {"B": dict(fire=900.0, km=0.2), "C": dict(fire=90.0, km=0.2), "D": dict(fire=900.0, km=1.6)}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def model_unchanged():
    r = subprocess.run(["git", "diff", "--quiet", "v0.3.0", "--", "neurogenesis"], cwd=ROOT)
    return r.returncode == 0


def manifest(outdir, name, extra=None):
    import scipy, numpy
    outdir.mkdir(parents=True, exist_ok=True)
    m = dict(experiment=name,
             utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
             python=platform.python_version(), numpy=numpy.__version__, scipy=scipy.__version__,
             git_head=git("rev-parse", "HEAD"),
             protocol_commit=git("log", "-1", "--format=%H", "--", "experiments/phase12/PROTOCOL.md"),
             model_identical_to_v0_3_0=model_unchanged(),
             command=" ".join([Path(sys.executable).name] + sys.argv))
    if extra:
        m.update(extra)
    (outdir / f"manifest_{name}.json").write_text(json.dumps(m, indent=1))
    assert m["model_identical_to_v0_3_0"], "neurogenesis/ differs from v0.3.0"
    return m


def params(genotype="WT", km=0.2, p=BASE):
    return p._replace(dat_v=p.dat_v * GENO[genotype], dat_k=km)


@lru_cache(maxsize=None)
def _eq(key):
    p, fb, deriv_id = key
    return equilibrium(p, fb) if deriv_id is None else None


def eq(p, fb=Feedback()):
    return _eq((p, fb, None))


def pulse_trace(p, y0, fire_pulse, width_s, post_s, deriv=None, n_pulse=400, n_post=6000):
    """Integrate a pulse as its own segment (no step crosses the forcing edge).
    Returns time (s from pulse onset) and full state."""
    f = deriv or derivative
    d = width_s / SEC
    s1 = solve_ivp(f, (0, d), y0, args=(p._replace(fire=fire_pulse),), method="Radau",
                   rtol=1e-10, atol=1e-13, dense_output=True)
    s2 = solve_ivp(f, (0, post_s / SEC), s1.y[:, -1], args=(p,), method="Radau",
                   rtol=1e-10, atol=1e-13, dense_output=True)
    if not (s1.success and s2.success):
        raise RuntimeError("pulse integration failed")
    t1 = np.linspace(0, d, n_pulse)
    # dense near the start of the recovery, geometric afterwards
    t2 = np.unique(np.r_[np.linspace(0, min(2, post_s) / SEC, n_post // 2),
                          np.geomspace(1e-4, post_s, n_post // 2) / SEC])
    t = np.r_[t1, d + t2[1:]] * SEC
    y = np.c_[s1.sol(t1), s2.sol(t2[1:])]
    return t, y


def peak_metrics(t, e, base):
    i = int(np.argmax(e))
    apex, tpk = e[i], t[i]
    half = base + (apex - base) / 2
    after = np.flatnonzero((t > tpk) & (e <= half))
    thalf = t[after[0]] - tpk if len(after) else np.nan
    return dict(apex=apex, excess=apex - base, t_peak=tpk, decay_half=thalf)


def write_csv(path, header, rows):
    import csv
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
