"""Secondary (non-decisive) description of A49 after its frozen-rule FAIL: vda decline after fire 1->3 /h.
Run from repository root: python -m experiments.phase12.ea_a49_secondary"""
import json
import numpy as np
from scipy.integrate import solve_ivp
from experiments.phase12.common import BASE, OUT, EDA, VDA, SEC, derivative, equilibrium, manifest

def main():
    out = OUT / "ea"; manifest(out, "ea_a49_secondary")
    wt = equilibrium(); p3 = BASE._replace(fire=3.0); new = equilibrium(p3, initial=wt)
    s = solve_ivp(derivative, (0, 60), wt, args=(p3,), method="BDF", rtol=1e-9, atol=1e-12, dense_output=True)
    t = np.linspace(0, 60, 600001); y = s.sol(t)
    frac = (wt[VDA] - y[VDA]) / (wt[VDA] - new[VDA])
    res = {f"t{int(q*100)}_h": float(t[np.argmax(frac >= q)]) for q in (0.5, 0.63, 0.9, 0.95, 0.99)}
    res.update(fraction_of_decline_at_9h=float(np.interp(9, t, frac)), vda_new_over_wt=float(new[VDA] / wt[VDA]),
               eda_peak_over_wt=float(y[EDA].max() / wt[EDA]), eda_at_9h_over_wt=float(np.interp(9, t, y[EDA]) / wt[EDA]),
               eda_final_over_wt=float(new[EDA] / wt[EDA]))
    (out / "a49_secondary.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
