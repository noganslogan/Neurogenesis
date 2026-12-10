"""Review experiment E5 (plausibility probe only): does a stiff solver with
MATLAB-like default tolerances and no breakpoint at the pulse edges deliver the
intended pulse dose? fire(t) is defined as a discontinuous function of t."""
import numpy as np
from scipy.integrate import solve_ivp
from neurogenesis.model import BASE, equilibrium, derivative, EDA, VDA
y0=equilibrium()
def run(t_end_h, t_on_s, width_ms, fire_hi, rtol, max_step=np.inf):
    on=t_on_s/3600; off=on+width_ms/1000/3600
    def rhs(t,y):
        p=BASE._replace(fire=fire_hi if on<=t<off else 1.0)
        return derivative(t,y,p)
    s=solve_ivp(rhs,(0,t_end_h),y0,method="BDF",rtol=rtol,atol=1e-6*rtol,max_step=max_step,dense_output=False)
    return s.y[EDA].max(), s.t.size
for tend in (10/3600*2, 0.05, 0.5, 2.0):
    for rtol in (1e-3,1e-6):
        pk,n=run(tend, tend*3600/2, 300, 900, rtol)
        print("span %.4f h, rtol %g: max eda over output steps %.4f uM (%d steps)"%(tend,rtol,pk,n))
pk,n=run(20/3600,10,300,900,1e-9,max_step=1e-6); print("reference (max_step 3.6 ms): %.4f uM"%pk)
