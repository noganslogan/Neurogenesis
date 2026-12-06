"""Diagnostics around the unchanged Best ODE. All integrations use seconds."""
import csv
from pathlib import Path
import os

import numpy as np
from scipy.integrate import solve_ivp

from neurogenesis.model import BASE, CDA, VDA, EDA, derivative, equilibrium, fluxes

OUT=Path(os.environ.get('NG02C_OUT','results/phase-0.2C-1'))
OUT.mkdir(parents=True,exist_ok=True)
WT=equilibrium()
PREFIX=(1,5,10,25,50,100,250,500,1000)
REST=(1,5,10,30,60,300,1800,7200)


def params(factor):
    return BASE._replace(mat_v=BASE.mat_v*factor,leak=factor*(BASE.leak+BASE.fire)-BASE.fire)


def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def step(y,p,duration,method='LSODA',dense=False):
    def rhs(t,z):
        state=z[:9]
        dy=derivative(t,state,p)
        j=fluxes(state,p)
        external=j['AADC']-j['cda_loss']-j['CATAB']-j['removal']
        return np.array([*dy,j['release'],external])/3600
    sol=solve_ivp(rhs,(0,duration),np.r_[y,0.,0.],method=method,
                  rtol=2e-9,atol=1e-12,dense_output=True)
    if not sol.success:
        raise RuntimeError(sol.message)
    balance=np.sum(sol.y[[CDA,VDA,EDA]],axis=0)-sum(y[[CDA,VDA,EDA]])-sol.y[10]
    err=max(abs(balance))
    minimum=sol.y[:9].min()
    if err>1e-6 or minimum < -1e-9:
        raise ValueError((err,minimum))
    return sol.y[:9,-1],sol.y[9,-1],err,minimum,sol.sol if dense else None


def reproduce():
    rows=[]
    for f,expected in [(0.6,(5.850924,3.238728)),(1.4,(5.851378,3.524677))]:
        p=params(f)
        delta=max(abs(equilibrium(p)-WT))
        assert delta<1e-6
        y=WT.copy()
        for n in range(1,11):
            y,r,*_=step(y,p._replace(fire=900),.3,'Radau')
            rows.append(dict(factor=f,pulse=n,gross=r,rest_max_difference=delta))
            if n in (1,10):
                assert abs(r-expected[n==10])<1e-5
            y=step(y,p,.7,'Radau')[0]
    save('control.csv',rows)


if __name__=='__main__':
    reproduce()
