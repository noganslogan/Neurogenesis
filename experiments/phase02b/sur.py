"""Independent reconstruction of DARELA's published SUR example, on its native grid."""
import argparse
import sys
from pathlib import Path
import numpy as np
from .run import save


def reconstruct():
    t=np.arange(251)*.02
    h=np.ones(3)
    site=electrode=adsorbed=0.
    rows=[]
    for s in t:
        rows.append((s,site,electrode,*h))
        on=.34-1e-9<=s<=.94+1e-9
        if on:
            h*=1+np.array([.0105,-.003,-.0011])
        else:
            h+=.02*(1-h)/np.array([7.5,12.5,900])
        release=.9*.43*.4*50*on*np.prod(h)
        site,electrode,adsorbed=(
            site+.02*(release-4.8*site/(.2+site)),
            electrode+.02*(.9*site-1.05*electrode+adsorbed),
            adsorbed+.02*(.035*electrode-.14*electrode*adsorbed-.09*adsorbed))
    return np.array(rows)


def verify(source):
    import subprocess
    rev=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()
    assert rev=='125c27bc59b0c493c902c8724f58fa3d9d8b354d'
    sys.path.insert(0,str(source.resolve()))
    from darela import SUR
    model=SUR()
    model.initialize([.34],50,30,.4)
    model.loss(.9)
    model.release_params(dict(Vm=4.8,Km=.2,DAp=.43,kS=.9,kE=1.05,kads1=.035,kads2=.14,kads3=.09))
    model.kinetic_params(dict(ktypes=['stf','std','ltd'],p=[.0105,-.003,-.0011],tau=[7.5,12.5,900]))
    t=np.linspace(0,5,51)
    ref=model.solve(t)
    local=reconstruct()[::5]
    error=np.max(np.abs(local[:,1:3].T-ref))
    save('sur.csv',[dict(s=s,local_site=x,local_electrode=y,source_site=a,source_electrode=b)
                    for (s,x,y,*_),a,b in zip(local,*ref)])
    print('upstream commit',rev,'max absolute difference',error,'electrode peak',max(ref[1]))
    assert error<1e-10


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    verify(p.parse_args().source)
