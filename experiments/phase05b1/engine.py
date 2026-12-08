"""A phase-local quadrature of the printed equations. Units: µM, hours, seconds."""
import ctypes
import os
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from neurogenesis.model import BASE, STATES, Feedback, derivative, equilibrium, fluxes, seed

OUT = Path(os.environ.get("NG05B1_OUT", "results/phase-0.5B-1"))
OUT.mkdir(parents=True, exist_ok=True)
PREFIX = (1, 5, 10, 25, 50, 100, 250, 500, 1000)
CAP = (0, .1, .25, .5, .75, .9, .95, 1, 1.05, 1.1, 1.25, 1.5, 2)
BUDGET = ("gross", "TH", "AADC", "DAT", "loading", "leakage", "cda_loss", "CATAB", "removal", "external")
WT = equilibrium()
TARGET = WT[3]
TEMP = tempfile.TemporaryDirectory()
FB = Feedback()
DT = .005
# A one-sided source can relax excess precursor but cannot withdraw it.
TARGET_GAIN = 3600.  # 1/h, one-second tracking time


def auto(y, p):
    return p.auto_amp / (1 + p.auto_weight * (y[6]/p.auto_ref)**p.auto_power) + p.auto_floor


def rates(y, p, u=0., target=False):
    j = fluxes(y, p)
    source = max(0., j["AADC"]-j["TH"]+TARGET_GAIN*(TARGET-y[3])) if target else u
    dy = np.asarray(derivative(0, y, p))
    dy[3] += source
    load = p.mat_v*y[4]/(p.mat_k+y[4])
    return np.r_[dy, j["release"], j["TH"], j["AADC"], j["DAT"], load, p.leak*y[5],
                 j["cda_loss"], j["CATAB"], j["removal"], source]


def describe(y, p):
    j = fluxes(y, p)
    return dict(zip(STATES, y)) | j | dict(loading=p.mat_v*y[4]/(p.mat_k+y[4]),
        leakage=p.leak*y[5], autoreceptor=auto(y,p), net_DA_loss=j["cda_loss"]+j["CATAB"]+j["removal"],
        DA_stock_rate=j["AADC"]-j["cda_loss"]-j["CATAB"]-j["removal"],
        ldopa_rate=j["TH"]-j["AADC"])


def steady(p, total=360.):
    if p.th_v == 0:
        # Unique dopamine-free stationary solution with tonic release and positive disposal.
        y = np.zeros(9)
        y[2] = fluxes(y,p)["TYRin"]/(p.loss_t+p.loss_p*p.pool_in/(p.pool_out+p.loss_p))
        y[8] = y[2]*p.pool_in/(p.pool_out+p.loss_p)
        def redox(b):
            y[:2] = (b,total-b)
            return fluxes(y,p)["DRR"]
        b = brentq(redox,0,total)
        y[:2] = (b,total-b)
    else:
        start = WT.copy()
        start[:2] *= total/sum(start[:2])
        y = equilibrium(p,initial=start)
    if min(y)<0 or max(abs(np.array(derivative(0,y,p))))>=1e-8:
        raise ValueError(("equilibrium",y))
    return y


@lru_cache(None)
def compiled():
    """Generate RHS from the live reference. Only the input and accounting are added."""
    y = sp.symbols("y0:9")
    symbols = sp.symbols("p0:"+str(len(BASE)))
    p = type(BASE)(*symbols)._replace(auto_power=4, fire=sp.Symbol("drive"))
    j = fluxes(y,p)
    dy = derivative(0,y,p)
    source = sp.Symbol("source")
    dy[3] += source
    terms = dy + [j["release"],j["TH"],j["AADC"],j["DAT"],p.mat_v*y[4]/(p.mat_k+y[4]),
                  p.leak*y[5],j["cda_loss"],j["CATAB"],j["removal"],source]
    subst = {s:sp.Symbol(f"y[{i}]") for i,s in enumerate(y)}
    subst.update({s:sp.Symbol(f"p[{i}]") for i,s in enumerate(symbols)})
    expr = [v.xreplace(subst) for v in terms]
    common, reduced = sp.cse(expr)
    body = "\n".join(f"const double {s} = {sp.ccode(v)};" for s,v in common)
    body += "\n"+"\n".join(f"d[{i}] = ({sp.ccode(v)})/3600.;" for i,v in enumerate(reduced))
    source_expr = sp.ccode((j["AADC"]-j["TH"]+TARGET_GAIN*(TARGET-y[3])).xreplace(subst))
    template = Path(__file__).with_name("step.c").read_text()
    path = Path(TEMP.name)
    (path/"model.c").write_text(template.replace("SOURCE_EXPR",source_expr).replace("RHS_BODY",body))
    so = path/f"model_{TARGET_GAIN:g}.so"
    subprocess.run(["cc","-O3","-std=c99","-shared","-fPIC",str(path/"model.c"),"-lm","-o",str(so)],check=True)
    fn = ctypes.CDLL(str(so)).segment
    ptr = np.ctypeslib.ndpointer(dtype=np.float64, ndim=1, flags="C_CONTIGUOUS")
    fn.argtypes = [ptr,ptr,ctypes.c_double,ctypes.c_double,ctypes.c_int,ctypes.c_double,
                   ctypes.c_double,ctypes.c_int,ptr]
    fn.restype = ctypes.c_int
    return fn


def step(y,p,duration,drive,dt=DT,u=0.,target=False):
    if p.auto_power!=4:
        raise ValueError("compiled sweep requires archived autoreceptor exponent")
    z=np.r_[y,np.zeros(len(BUDGET))]
    info=np.zeros(3)
    status=compiled()(z,np.array(p),duration,drive,int(np.ceil(duration/dt)),dt,u,int(target),info)
    if status or info[2]>1e-5:
        raise ValueError(("invalid RK segment",status,info))
    return z[:9],z[9:],info


def rest(y,p,seconds,u=0.,target=False,method="LSODA",dense=True):
    """Positive L coordinate for complete block; exact zero stays on its invariant face."""
    log_l = p.th_v==0 and y[3]>0 and u==0 and not target
    initial = y.copy()
    if log_l:
        initial[3]=np.log(y[3])
    def decode(z):
        x=z.copy()
        if log_l:
            x[3]=np.exp(z[3])
        return x
    def rhs(t,z):
        x=decode(z)
        dy=np.array(derivative(0,x,p))
        if log_l:
            dy[3]=-p.aadc_v/(p.aadc_k+x[3])
        elif target:
            dy[3]+=max(0.,-dy[3]+TARGET_GAIN*(TARGET-x[3]))
        else:
            dy[3]+=u
        return dy/3600
    sol=solve_ivp(rhs,(0,seconds),initial,method=method,rtol=2e-9,atol=1e-12,dense_output=dense)
    if not sol.success or np.min(decode(sol.y))<0:
        raise ValueError(("invalid rest",sol.message,np.min(decode(sol.y))))
    return lambda t:decode(sol.sol(t))


def train(y,p,n,interval,dt=DT,u=0.,target=False,drive=900):
    states=[]; budgets=[]; gross=[]; peaks=[]; errs=[]; minima=[]
    total=np.zeros(len(BUDGET))
    maximum=y[6]
    err=0.; minimum=min(y)
    for i in range(n):
        if i:
            y,amount,info=step(y,p,interval-.3,p.fire,dt,u,target)
            total+=amount
            maximum=max(maximum,info[0]); err=max(err,info[2]); minimum=min(minimum,info[1])
        y,amount,info=step(y,p,.3,drive,dt,u,target)
        total+=amount
        maximum=max(maximum,info[0]); err=max(err,info[2]); minimum=min(minimum,info[1])
        states.append(y); budgets.append(total.copy()); gross.append(amount[0])
        peaks.append(maximum); errs.append(err); minima.append(minimum)
    return tuple(map(np.array,(states,budgets,gross,peaks,errs,minima)))
