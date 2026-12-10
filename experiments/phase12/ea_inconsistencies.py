"""E-A (inconsistency audit I1-I14): implementation-independent checks of suspected
inconsistencies in Best et al. 2009 (and one in Yao & Kim 2025), using only printed
equations and printed numbers. SymPy for exact algebra; one variant run for I7.
Run from repository root:  python -m experiments.phase12.ea_inconsistencies
"""
import math

import sympy as sp

from experiments.phase12.common import BASE, OUT, EDA, manifest, write_csv
from neurogenesis.model import equilibrium, fluxes

rows = []


def rec(i, claim, derivation, value, verdict):
    rows.append((i, claim, derivation, value, verdict))
    print(f"{i}: {verdict}\n    claim: {claim}\n    {derivation}\n    -> {value}")


def main():
    out = OUT / "ea"
    manifest(out, "ea_inconsistencies", {"sympy": sp.__version__})
    x = sp.symbols("x", nonnegative=True)

    # I1 substrate-inhibition normalisation
    g = sp.Rational(56, 100) / (1 + x)
    sup = sp.limit(g, x, 0)
    val = float(g.subs(x, sp.Rational(126, 160)))
    recip = float(1 / (sp.Rational(56, 100) * (1 + sp.Rational(126, 160))))
    rec("I1", "p.6: 0.56 chosen so that at steady state 0.56/(1+tyr/Ki) equals one",
        f"sup_x>=0 0.56/(1+x) = {sup} < 1, so no positive Ki can give 1; at tyr=126, Ki=160 the factor is {val:.6f}. "
        f"Reciprocal reading 1/(0.56(1+126/160)) = {recip:.6f}. Printed form with printed V_TH reproduces printed TH flux 27.3 "
        "(E-A A08); Yao & Kim's code (Methods4.3, VTH) also implements the printed form.",
        val, "INTERNAL INCONSISTENCY of original prose; printed formula is what reproduces printed outputs")

    # I2 DAT-null 'factor of 10'
    e = sp.symbols("e", positive=True)
    eko = sp.nsolve(400 * e + 30 * e / (3 + e) - sp.Rational(114, 10), e, 0.03)
    rec("I2", "p.9: steady-state eda rises by a factor of 10 when DATs are off",
        "At DAT=0 the eda balance is fire*vda = k_rem*eda + Vcat*eda/(Kcat+eda) with printed fire=1/h, vda=11.4, "
        f"k_rem=400, Vcat=30, Kcat=3 -> eda_KO={float(eko):.6f} uM; ratio vs 0.002024 = {float(eko)/0.002024:.3f}, vs 0.002 = {float(eko)/0.002:.3f}",
        float(eko) / 0.002024, "INTERNAL INCONSISTENCY of original (printed vda 11.4 forces ~13.7)")

    # I3 V_TYRin 244
    v = sp.Rational(400) * 97 / (64 + 97)
    btyr = sp.solve(sp.Eq(400 * x / (64 + x), 244), x)[0]
    rec("I3", "p.6: V_TYRin(97) = 244 uM/hr (Figure 1 label: 241)",
        f"400*97/(64+97) = {sp.nsimplify(v)} = {float(v):.4f}; 244 would require btyr = {float(btyr):.2f} uM",
        float(v), "INTERNAL INCONSISTENCY (text arithmetic vs own formula and own Figure 1)")

    # I4 tyrpool ~10x tyr
    k1, km1, kp = sp.symbols("k1 km1 kp", positive=True)
    ratio = k1 / (km1 + kp)
    rec("I4", "p.6: k1=6, k-1=0.6 chosen so tyrpool is approximately 10x tyr",
        f"steady state of d(tyrpool)/dt = k1 tyr - k-1 tyrpool - k_pool tyrpool gives tyrpool/tyr = k1/(k-1+k_pool) = "
        f"{ratio.subs({k1: 6, km1: sp.Rational(6, 10), kp: sp.Rational(2, 10)})} (=10 only if k_pool=0)",
        7.5, "APPROXIMATION in original that omits printed k_pool=0.2 (25% off; fails T2)")

    # I5 HVA half-life
    t_half = math.log(2) / 3.45
    rec("I5", "p.7: HVA half-life approximately 15 hr determines k_hva = 3.45/hr",
        f"ln2/3.45 = {t_half:.4f} h = {60*t_half:.2f} min; a 15 h half-life gives k = {math.log(2)/15:.4f}/h; "
        f"15 min gives {math.log(2)/0.25:.3f}/h. Cited ref 69 reports ~13 min",
        t_half, "INTERNAL INCONSISTENCY (unit typo 'hr' for 'min' most consistent with k=3.45)")

    # I6 units
    rec("I6", "p.6 'fire = 1 uM/hr'; p.5 'k1 = 6 uM/hr and k-1 = 0.6 uM/hr'",
        "d(vda)/dt [uM/h] = ... - fire*vda [uM] => fire has units 1/h; k1*tyr [uM/h] => k1 has units 1/h",
        "1/h", "UNIT MISPRINT in original (values usable as 1/h)")

    # I7 K_TH,bh4 60 vs literature 13
    for kb in (60.0, 13.0):
        p = BASE._replace(th_k4=kb)
        y = equilibrium(p)
        j = fluxes(y, p)
        rec("I7", f"Table 2 TH K_bh4 model value 60 vs literature 13 (variant K_bh4={kb:g})",
            f"TH flux {j['TH']:.4f} (printed 27.3); vda {y[5]:.4f} (81); cda {y[4]:.4f} (2.65); l-dopa {y[3]:.4f} (0.36); "
            f"bh4 {y[1]:.3f} (319); eda {y[EDA]:.6f} (0.002)",
            j["TH"], f"{kb:g}: passes {sum(abs(a-b)<=h for a,b,h in ((j['TH'],27.3,.05),(y[5],81,.5),(y[4],2.65,.005),(y[3],.36,.005),(y[1],319,.5),(y[EDA],.002,.0005)))}/6 T1 Figure 1 targets")

    # I8 tyrosine partition 'about 10%'
    rec("I8", "p.7: only about 10% of cellular tyrosine input goes to dopamine synthesis",
        f"from Best's own Figure 1 labels: TH/TYRin = 27.3/241 = {100*27.3/241:.2f}%",
        100 * 27.3 / 241, "PRINTED APPROXIMATION (original's own numbers give 11.3%; reconstruction 11.33%)")

    # I9 DAT+/- eda +50% from printed vda 59
    eh = sp.nsolve(4000 * e / (sp.Rational(2, 10) + e) + 400 * e + 30 * e / (3 + e) - 59, e, 0.003)
    rec("I9", "p.9: model eda increases by 50% at DAT x0.5",
        f"eda balance at printed vda=59 with half DAT capacity -> eda_HET={float(eh):.7f}; ratio vs 0.002024 = {float(eh)/0.002024:.4f}",
        float(eh) / 0.002024, "PRINTED APPROXIMATION ('50%' for ~46% implied by own vda 59)")

    # I10 KO vda '81 to 11' vs p.11 '11.4'
    rec("I10", "p.9 'vda declines from 81 to 11' vs p.11 'vda = 11.4'", "11.4 rounds to 11", 11.4,
        "CONSISTENT (rounding)")

    # I11 Yao & Kim tyrpool 910.61
    rec("I11", "Yao & Kim 2025 s4.1: full-model steady state tyr=126, tyrpool=910.61 (PMC12494296)",
        f"their stated equations (k1=6, k-1=0.6, k_pool=0.2) give tyrpool = 7.5*tyr = {7.5*126:.2f} at tyr=126 "
        f"(Neurogenesis 7.5*125.703 = {7.5*125.70270342:.2f}); 910.61 implies tyr = {910.61/7.5:.2f} or a non-steady value",
        7.5 * 126, "INCONSISTENCY in Yao & Kim's reported value (requires author confirmation)")

    # I12-I14 arithmetic checks that pass
    rec("I12", "p.8: .25 x 97 = 24.2", "0.25*97 = 24.25", 24.25, "CONSISTENT (rounding)")
    rec("I13", "p.9: vda declines by 27% at DAT x0.5 vs p.11 59 and 81", f"1-59/81 = {100*(1-59/81):.2f}%",
        100 * (1 - 59 / 81), "CONSISTENT")
    rec("I14", "p.10: bolus half-life ratio about 90 (6 s / .067 s)", f"6/0.067 = {6/0.067:.2f}", 6 / 0.067,
        "CONSISTENT")
    write_csv(out / "inconsistencies.csv", ["id", "claim", "derivation", "value", "verdict"], rows)


if __name__ == "__main__":
    main()
