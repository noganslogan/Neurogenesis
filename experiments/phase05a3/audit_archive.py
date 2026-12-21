"""Read-only audit of archived data for the Stage A3 (DAT route) design.

No model is integrated here. Inputs are files that already exist:
  results/phase-0.5/s2_pulses.npz   Stage A per-pulse records, reference arm only
  results/phase-0.5/systems.csv     Stage A chronic equilibria
  atlas files read with `git show <ref>:<path>` from the separately authored
  phase-0.5b-1 branch (a different protocol and different experiment code)

Conventions. All states are concentrations in the model's normalized common
volume with equal compartment weights, so a change in concentration equals a
change in amount: every flux below is in uM-equivalent per 1 s cycle.

Identities used (engine.py defines the accumulators):
  gross    = integral of release                     (vesicle -> extracellular)
  aadc     = integral of AADC                        (synthesis into the pool)
  external = integral of AADC - cda_loss - CATAB - removal
  disposal D = aadc - external = integral of cda_loss + CATAB + removal
  unrecovered fraction  eps = D / gross
  therefore  gross = D / eps  exactly, and at a steady floor D = aadc.
  pool P = cda + vda + eda; P_n - P_0 = sum of external over cycles 1..n.
"""
import argparse
import csv
import hashlib
import subprocess
import sys

import numpy as np

NPZ = "results/phase-0.5/s2_pulses.npz"
SYS = "results/phase-0.5/systems.csv"
REF = "chronic_phi1_d1"
DAT75 = "chronic_phi1_d0.75"
TH_ONLY = ["chronic_phi0.75_d1", "chronic_phi0.5_d1", "chronic_phi0.25_d1", "chronic_phi0.1_d1"]
COMBO = ["chronic_phi0.5_d0.75", "chronic_phi0.1_d0.75"]
WINDOWS = [(1, 10), (11, 30), (31, 100), (101, 300), (301, 900), (901, 1800), (1801, 3600)]
FLOOR = (3301, 3600)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def git_show(ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], check=True,
                          capture_output=True, text=True).stdout


def load():
    z = np.load(NPZ, allow_pickle=False)
    cols = [str(c) for c in z["columns"]]
    ix = {c: i for i, c in enumerate(cols)}
    rec = {k[:-5]: z[k] for k in z.files if k.endswith("__REF")}
    with open(SYS) as fh:
        rest = {r["sid"]: r for r in csv.DictReader(fh)}
    return rec, ix, rest


def series(a, ix):
    gross = a[:, ix["gross"]]
    aadc = a[:, ix["aadc_cycle"]]
    ext = a[:, ix["external_cycle"]]
    dat = a[:, ix["dat_cycle"]]
    disp = aadc - ext
    pool = a[:, ix["cda_offset"]] + a[:, ix["vda_offset"]] + a[:, ix["eda_offset"]]
    return dict(gross=gross, aadc=aadc, ext=ext, dat=dat, disp=disp, pool=pool,
                vda=a[:, ix["vda_offset"]])


def win(s, lo, hi, key):
    return float(np.sum(s[key][lo - 1:hi]))


def window_means(s, window=FLOOR):
    lo, hi = window
    n = hi - lo + 1
    return {k: win(s, lo, hi, k) / n for k in ("gross", "aadc", "disp", "ext")}


def floor_decomposition(S, sid, ref=REF, window=FLOOR):
    """Exact split of ln(gross/gross_ref) into a disposal-flux term and a loss-fraction term.

    gross = D / eps, so ln(g/gR) = ln(D/DR) - ln(eps/epsR). Shares are the two terms
    divided by ln(g/gR) and sum to 1. D equals AADC at a steady floor.
    """
    m, mr = window_means(S[sid], window), window_means(S[ref], window)
    eps, eps_r = m["disp"] / m["gross"], mr["disp"] / mr["gross"]
    g, d, a, e = m["gross"] / mr["gross"], m["disp"] / mr["disp"], m["aadc"] / mr["aadc"], eps_r / eps
    out = dict(gross=m["gross"], aadc=m["aadc"], disp=m["disp"], eps=eps, g_ratio=g,
               d_ratio=d, aadc_ratio=a, eps_ratio_inv=e, ext_over_aadc=abs(m["ext"]) / m["aadc"])
    if abs(np.log(g)) > 1e-9:
        out["supply_share"] = float(np.log(d) / np.log(g))
        out["loss_share"] = float(np.log(e) / np.log(g))
    else:
        out["supply_share"] = out["loss_share"] = float("nan")
    return out


def retention(S, sid, ref=REF):
    """R_n = (g_n/g_1)_system / (g_n/g_1)_reference, one value per pulse."""
    return (S[sid]["gross"] / S[sid]["gross"][0]) / (S[ref]["gross"] / S[ref]["gross"][0])


def first_crossing(R, threshold, start=11):
    """1-based index of the first pulse >= start with R below threshold; -1 if none."""
    idx = np.where(R[start - 1:] < threshold)[0]
    return int(idx[0] + start) if idx.size else -1


def secant_exponent(S, sid, n, capacity, ref=REF):
    """k in gross_n(system)/gross_n(reference) = capacity**k."""
    return float(np.log(S[sid]["gross"][n - 1] / S[ref]["gross"][n - 1]) / np.log(capacity))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--atlas-ref", default="origin/phase-0.5b-1")
    args = ap.parse_args()
    rec, ix, rest = load()
    S = {sid: series(a, ix) for sid, a in rec.items()}
    atlas_commit = subprocess.run(["git", "rev-parse", args.atlas_ref], capture_output=True,
                                  text=True, check=True).stdout.strip()

    print("AUDIT OF ARCHIVED DATA FOR STAGE A3 (read-only; no model integration)")
    print("python", sys.version.split()[0], "numpy", np.__version__)
    print("sha256", NPZ, sha(NPZ))
    print("sha256", SYS, sha(SYS))
    print("atlas ref", args.atlas_ref, "=", atlas_commit)
    print()

    # 1. integrity of the records used
    print("1. INTEGRITY (reference arm records used below)")
    for sid in [REF, DAT75] + TH_ONLY + COMBO:
        a = rec[sid]
        print(f"  {sid:24s} max balance err {a[:, ix['err']].max():.2e}   min state {a[:, ix['min_state']].min():.2e}")
    print()

    # 2. exact floor decomposition
    lo, hi = FLOOR
    print(f"2. LATE-FLOOR DECOMPOSITION, mean of pulses {lo}-{hi} (uM-equivalent per 1 s cycle)")
    print("   gross = D / eps exactly; D = disposal = AADC - external; eps = D / gross")
    head = f"  {'system':24s} {'gross':>9s} {'AADC':>9s} {'D':>9s} {'eps %':>7s} | {'g/gR':>7s} {'D/DR':>7s} {'AADC/AR':>8s} {'epsR/eps':>9s} | {'supply share':>12s} {'loss share':>10s} | {'|ext|/AADC':>10s}"
    print(head)
    for sid in [REF, DAT75] + TH_ONLY + COMBO:
        f_ = floor_decomposition(S, sid)
        print(f"  {sid:24s} {f_['gross']:9.5f} {f_['aadc']:9.5f} {f_['disp']:9.5f} {100*f_['eps']:7.3f} | {f_['g_ratio']:7.4f} {f_['d_ratio']:7.4f} {f_['aadc_ratio']:8.4f} {f_['eps_ratio_inv']:9.4f} | {f_['supply_share']:12.3f} {f_['loss_share']:10.3f} | {f_['ext_over_aadc']:10.4f}")
    print("   supply share = ln(D/D_ref)/ln(gross/gross_ref); loss share = ln(eps_ref/eps)/ln(gross/gross_ref);")
    print("   the two shares sum to 1 by the identity. A negative share means that factor moved against the deficit.")
    print()

    # 3. windowed pool budget
    print("3. WINDOWED BUDGET (sums over each window of pulses; pool P = cda+vda+eda at window end)")
    for sid, label in [(REF, "REFERENCE"), (DAT75, "DAT-only d=0.75"), ("chronic_phi0.5_d1", "TH-only phi=0.5")]:
        s = S[sid]
        p0 = float(rest[sid]["store"]) + float(rest[sid]["cda"]) + float(rest[sid]["eda_rest_nM"]) / 1000.0
        print(f"  {label}   resting pool P0 = {p0:.4f}")
        print(f"   {'window':>11s} {'release':>9s} {'recapt %':>9s} {'AADC':>8s} {'D':>8s} {'eps %':>7s} {'net ext':>9s} {'P end':>8s} {'vda end':>8s}")
        for lo_, hi_ in WINDOWS:
            g = win(s, lo_, hi_, "gross"); d = win(s, lo_, hi_, "dat"); aa = win(s, lo_, hi_, "aadc")
            dd = win(s, lo_, hi_, "disp"); ee = win(s, lo_, hi_, "ext")
            print(f"   {lo_:5d}-{hi_:<5d} {g:9.3f} {100*d/g:9.2f} {aa:8.4f} {dd:8.3f} {100*dd/g:7.3f} {ee:9.3f} {s['pool'][hi_-1]:8.3f} {s['vda'][hi_-1]:8.3f}")
    print()
    print("   DAT-only / REFERENCE by window")
    print(f"   {'window':>11s} {'release':>9s} {'D':>8s} {'AADC':>8s} {'eps ratio':>9s} {'P end':>8s}")
    sr, sd = S[REF], S[DAT75]
    for lo_, hi_ in WINDOWS:
        g = win(sd, lo_, hi_, "gross") / win(sr, lo_, hi_, "gross")
        d = win(sd, lo_, hi_, "disp") / win(sr, lo_, hi_, "disp")
        aa = win(sd, lo_, hi_, "aadc") / win(sr, lo_, hi_, "aadc")
        er = (win(sd, lo_, hi_, "disp") / win(sd, lo_, hi_, "gross")) / (win(sr, lo_, hi_, "disp") / win(sr, lo_, hi_, "gross"))
        pe = sd["pool"][hi_ - 1] / sr["pool"][hi_ - 1]
        print(f"   {lo_:5d}-{hi_:<5d} {g:9.4f} {d:8.4f} {aa:8.4f} {er:9.4f} {pe:8.4f}")
    print()

    # 4. fade metrics (context only)
    print("4. FADE METRICS FROM THE ARCHIVE (single pulse values; context, not scored)")
    print(f"   {'system':24s} " + " ".join(f"g{n}/g1".rjust(8) for n in (10, 30, 100, 300, 900, 1800, 3600)) + "  n(g/g1<.5)  n(g/g1<.25)")
    for sid in [REF, DAT75, "chronic_phi0.5_d1", "chronic_phi0.1_d1"]:
        g = S[sid]["gross"]
        vals = " ".join(f"{g[n-1]/g[0]:8.4f}" for n in (10, 30, 100, 300, 900, 1800, 3600))
        def first_below(th):
            idx = np.where(g / g[0] < th)[0]
            return int(idx[0] + 1) if idx.size else -1
        print(f"   {sid:24s} {vals}  {first_below(0.5):10d}  {first_below(0.25):11d}")
    print(f"   {'g_n/g_100 (slow phase)':24s} " + " ".join(f"n={n}".rjust(8) for n in (300, 900, 1800, 3600)))
    for sid in [REF, DAT75, "chronic_phi0.5_d1"]:
        g = S[sid]["gross"]
        print(f"   {sid:24s} " + " ".join(f"{g[n-1]/g[99]:8.4f}" for n in (300, 900, 1800, 3600)))
    print()

    # 4b. retention relative to reference, crossing times, and floor elasticities
    print("4b. RETENTION RELATIVE TO REFERENCE  R_n = (g_n/g_1)_system / (g_n/g_1)_reference  (context, not scored)")
    cross_ids = [DAT75, "chronic_phi0.75_d1", "chronic_phi0.5_d1", "chronic_phi0.25_d1", "chronic_phi0.1_d1"]
    print(f"   {'system':24s} " + " ".join(f"R{n}".rjust(7) for n in (30, 100, 300, 900, 1800, 3600)) + "   first n with R<0.9   first n with R<0.8")
    for sid in cross_ids:
        R = retention(S, sid)
        print(f"   {sid:24s} " + " ".join(f"{R[n-1]:7.4f}" for n in (30, 100, 300, 900, 1800, 3600)) + f"   {first_crossing(R, 0.9):17d}   {first_crossing(R, 0.8):17d}")
    print("   (-1 means no crossing within 3600 pulses; crossings counted from pulse 11)")
    print()
    print("   secant exponent k in  gross_n(system)/gross_n(reference) = (capacity)^k  at a 25% capacity cut")
    print(f"   {'pulse n':>8s} {'DAT d=.75':>10s} {'TH phi=.75':>11s} {'DAT/TH':>8s}")
    for n in (30, 100, 300, 1000, 1800, 3600):
        kd_ = secant_exponent(S, DAT75, n, 0.75)
        kt_ = secant_exponent(S, "chronic_phi0.75_d1", n, 0.75)
        print(f"   {n:8d} {kd_:10.3f} {kt_:11.3f} {kd_/kt_:8.2f}")
    print()

    # 5. atlas cross-checks
    print(f"5. ATLAS CROSS-CHECKS (phase-0.5b-1 @ {atlas_commit[:7]}; separately frozen protocol and code)")
    fe = list(csv.DictReader(git_show(args.atlas_ref, "results/phase-0.5B-1/factorial_equilibria.csv").splitlines()))
    f = lambda r_, k: float(r_[k])
    wt = [x for x in fe if f(x, "th") == 1.0 and f(x, "dat") == 1.0][0]
    print("   resting equilibria, TH intact: ratios to WT")
    print(f"   {'DAT':>5s} {'vda':>7s} {'eda nM':>8s} {'cda':>7s} {'TH flux':>8s} {'autoreceptor':>12s} {'|TH-auto|':>10s}")
    worst = 0.0
    for d in (0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
        x = [y for y in fe if f(y, "th") == 1.0 and f(y, "dat") == d][0]
        th_r = f(x, "TH") / f(wt, "TH"); au_r = f(x, "autoreceptor") / f(wt, "autoreceptor")
        worst = max(worst, abs(th_r - au_r))
        print(f"   {d:5.2f} {f(x,'vda')/f(wt,'vda'):7.4f} {1000*f(x,'eda'):8.4f} {f(x,'cda'):7.4f} {th_r:8.4f} {au_r:12.4f} {abs(th_r-au_r):10.4f}")
    print(f"   largest |TH flux ratio - autoreceptor ratio| over the DAT grid: {worst:.4f}")
    print()
    ia = list(csv.DictReader(git_show(args.atlas_ref, "results/phase-0.5B-1/interaction_analysis.csv").splitlines()))
    W = f(ia[0], "wt")
    dat_only = {}; th_only = {}
    for x in ia:
        dat_only[f(x, "dat")] = f(x, "dat_only"); th_only[f(x, "th")] = f(x, "th_only")
    print("   pulse-1000 release on the 1 s train (late release), ratio to WT, atlas values")
    print(f"   {'capacity':>9s} {'DAT-only':>9s} {'TH-only':>8s}")
    for c in (0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
        t = f"{th_only[c]/W:8.4f}" if c in th_only else "       -"
        print(f"   {c:9.2f} {dat_only[c]/W:9.4f} {t}")
    kd = np.log(dat_only[0.75] / W) / np.log(0.75)
    kt = np.log(th_only[0.75] / W) / np.log(0.75)
    print(f"   secant exponent k in (late release / WT) = (capacity)^k at 0.75: DAT {kd:.3f}, TH {kt:.3f}, ratio {kd/kt:.1f}")
    g900 = S[DAT75]["gross"][899] / S[REF]["gross"][899]
    print(f"   Stage A gross-release ratio DAT-only d=0.75 / reference: pulse 900 {g900:.4f}; pulse 1000 {S[DAT75]['gross'][999]/S[REF]['gross'][999]:.4f}; atlas pulse 1000 {dat_only[0.75]/W:.4f}")
    print()
    print("END OF AUDIT")


if __name__ == "__main__":
    main()
