"""E-D: cross-implementation comparison with Yao & Kim (2025).
D1: Yao & Kim's own rate functions (byte-for-byte extract, BSD-3, yaokim/) + their reduced ODE
    assembly with sdat exposed, run in GNU Octave, vs Neurogenesis with tyr/bh4 clamped.
D2: Yao & Kim's '99.9% of full-model vda' statement vs Neurogenesis full model.
D3: Yao & Kim's printed full-model steady state (tyrpool 910.61, hva 7.69) vs analytic relations.
Run from repository root:  python -m experiments.phase12.ed_yaokim
"""
import hashlib
import json
import subprocess

import numpy as np

from experiments.phase12.common import BASE, OUT, ROOT, derivative, equilibrium, manifest, write_csv
from experiments.phase12.fig7 import eq_custom
from neurogenesis.model import BH2, BH4, TYR, POOL, HVA, LDOPA, CDA, VDA, EDA, Feedback, fluxes

HERE = ROOT / "experiments/phase12/yaokim"
DRIVER = r"""1;
%% Phase 1.2 driver (Neurogenesis project). Rate functions below the marker are Yao & Kim's,
%% unmodified (BSD-3, see LICENSE_YaoKim_BSD3.txt). msc_s reproduces their msc from
%% Methods4.3/reducedDA_autoreceptors.m with sdat exposed as an argument (frac = 1, th = mao = 1).
function dy = msc_s(t, y, sdat, auto_on)
  sc = 1; k3 = 10; k4 = 400; th = 1; mao = 1;
  ld = y(1); cda = y(2); vda = y(3); eda = y(4);
  dy = zeros(4,1);
  dy(1) = th*VTH(cda,eda,auto_on,sc) - VAADC(ld,sc);
  dy(2) = VAADC(ld,sc) - VMAT(cda,vda,sc) + sdat*VDAT(eda,sc) - k3.*cda.*sc;
  dy(3) = VMAT(cda,vda,sc) - fire(t).*vda.*sc;
  dy(4) = fire(t).*vda.*sc - sdat*VDAT(eda,sc) - mao*VCATAB(eda,sc) - k4.*eda.*sc;
end
"""
RUN = r"""
opts = odeset('RelTol',1e-8,'AbsTol',1e-12);
fopts = optimset('TolFun',1e-14,'TolX',1e-14,'MaxIter',2000);
for auto_on = [1 0]
  for sdat = [1.5 1 0.5 0]
    Y0 = [0.356; 2.65; 81.03; 0.0020];
    [T,Y] = ode23s(@(t,y) msc_s(t,y,sdat,auto_on), [0 5000], Y0, opts);
    y = Y(end,:)';
    [y, fval, info] = fsolve(@(z) msc_s(0,z,sdat,auto_on), y, fopts);
    printf('RESULT auto=%d sdat=%.2f ld=%.15g cda=%.15g vda=%.15g eda=%.15g maxres=%.3g info=%d\n', auto_on, sdat, y(1), y(2), y(3), y(4), max(abs(fval)), info);
  end
end
"""


def clamped_deriv(t, y, p, fb):
    d = np.array(derivative(t, y, p, fb))
    d[[BH2, BH4, TYR, POOL, HVA]] = 0.0
    return d


def main():
    out = OUT / "ed"
    extract = (HERE / "yaokim_rate_functions_extract.m").read_text()
    ver = subprocess.run(["octave-cli", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    manifest(out, "ed_yaokim", {"octave": ver, "yaokim_repo_commit": "2885611315350deec0484f2197adb47796f2aaa5",
                                "extract_sha256": hashlib.sha256(extract.encode()).hexdigest()})
    mfile = out / "run_yaokim_reduced.m"
    mfile.write_text(DRIVER + "\n%% ---- Yao & Kim rate functions (unmodified extract) ----\n" + extract + "\n%% ---- run ----\n" + RUN)
    res = subprocess.run(["octave-cli", "--no-gui", "--quiet", str(mfile.name)], cwd=out, capture_output=True,
                         text=True, timeout=1200)
    (out / "octave_stdout.txt").write_text(res.stdout + "\nSTDERR:\n" + res.stderr)
    yk = {}
    for line in res.stdout.splitlines():
        if line.startswith("RESULT"):
            kv = dict(tok.split("=") for tok in line.split()[1:])
            yk[(int(kv["auto"]), float(kv["sdat"]))] = np.array([float(kv[k]) for k in ("ld", "cda", "vda", "eda")])
    assert len(yk) == 8, res.stdout + res.stderr

    rows, d1_ok = [], True
    for (auto, sdat), yv in sorted(yk.items(), key=lambda kv: (-kv[0][0], -kv[0][1])):
        fb = Feedback(autoreceptors=bool(auto))
        p = BASE._replace(dat_v=BASE.dat_v * sdat)
        y0 = equilibrium(p, fb)
        y0[TYR], y0[BH4], y0[BH2] = 126.0, 319.0, 41.0
        ng = eq_custom(lambda t, y, pp: clamped_deriv(t, y, pp, fb), p, y0)[[LDOPA, CDA, VDA, EDA]]
        rel = np.abs(ng / yv - 1)
        ok = bool(np.all(rel <= 1e-4))
        d1_ok &= ok
        rows.append((auto, sdat, *yv, *ng, float(rel.max()), "PASS" if ok else "FAIL"))
        print("auto=%d sdat=%.1f YK vda %.9f NG-clamped vda %.9f  max rel diff %.2e %s" % (auto, sdat, yv[2], ng[2], rel.max(), rows[-1][-1]))
    write_csv(out / "d1_reduced_cross_implementation.csv",
              ["autoreceptors", "sdat", "yk_ldopa", "yk_cda", "yk_vda", "yk_eda", "ng_ldopa", "ng_cda", "ng_vda", "ng_eda",
               "max_rel_diff", "result"], rows)

    full = {s: equilibrium(BASE._replace(dat_v=BASE.dat_v * s)) for s in (1.5, 1.0, 0.5, 0.0)}
    d2 = yk[(1, 1.0)][2] / full[1.0][VDA]
    d2_ok = abs(100 * d2 - 99.9) <= 0.05
    best = {1.5: 98.9, 1.0: 81.0, 0.5: 59.0, 0.0: 11.4}
    d2rows = [(s, yk[(1, s)][2], full[s][VDA], best[s], 100 * yk[(1, s)][2] / full[s][VDA]) for s in best]
    write_csv(out / "d2_reduced_vs_full.csv", ["sdat", "yk_reduced_vda", "ng_full_vda", "best_p11_vda",
                                               "reduced_over_full_pct"], d2rows)
    wt = full[1.0]
    j = fluxes(wt)
    d3 = dict(yk_tyrpool=910.61, analytic_tyrpool_at_tyr126=6 * 126 / 0.8, ng_tyrpool=float(wt[POOL]),
              ng_tyr=float(wt[TYR]), yk_hva=7.69, analytic_hva_at_cda265=(10 * 2.65 + 30 * 0.002 / 3.002) / 3.45,
              ng_hva=float(wt[HVA]), ng_hva_analytic=(j["cda_loss"] + j["CATAB"]) / BASE.loss_h)
    summary = dict(D1_pass=d1_ok, D2_ratio_pct=100 * d2, D2_pass=bool(d2_ok), D3=d3)
    (out / "ed_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    for r in d2rows:
        print("sdat %.1f  YK-reduced vda %.6f  NG-full %.6f  Best %.1f  reduced/full %.4f%%" % r)


if __name__ == "__main__":
    main()
