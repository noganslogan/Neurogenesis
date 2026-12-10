"""Independent algebraic check of four printed equilibria, not a repo suite run.
Equations/parameters transcribed from Neurogenesis at 714fec41 (model.py,
parameters.tsv, states.tsv); conserved pterin sum 360 uM.
"""
import csv, platform, sys
import numpy as np
import scipy
from scipy.optimize import root

def quantities(x, d):
    c,e,b2=x
    b4=360-b2
    v=7082*c/(3+c)/41
    q=10*c+30*e/(3+e)+400*e
    t=(400*97/(64+97)-q)/(0.2+6*0.2/(0.6+0.2))
    th=0.56/(1+t/160)*(4.5/(1+8*(e/0.002024)**4)+0.5)*125*t*b4/(t*b4+46*b4+46*60*(1+c/110))
    drr=200*b2/(100+b2)*330/(75+330)-80*b4/(10+b4)*26/(75+26)
    return np.array([v-8000*d*e/(0.2+e)-30*e/(3+e)-400*e, th-q, th-drr]),v

def main():
    print(f'Python {platform.python_version()}, NumPy {np.__version__}, SciPy {scipy.__version__}')
    print('Independent algebraic equilibrium check; not full repository test suite.')
    rows=[]
    for name,d,published,guess in [('DAT-tg',1.5,98.9,[4,.00165,41]),('WT',1,81,[2.65,.002,41]),('DAT+/-',.5,59,[1.57,.003,41]),('DAT-/-',0,11.4,[.213,.028,41])]:
        s=root(lambda x:quantities(x,d)[0],guess,tol=1e-11)
        residual,v=quantities(s.x,d)
        error=100*(v-published)/published
        maxres=float(np.max(np.abs(residual)))
        assert s.success and maxres<1e-8 and abs(error)<0.5 and min(s.x)>0 and s.x[2]<360
        print(f'{name}: {v:.9f} uM, published {published}, error {error:+.6f}%, residual {maxres:.3g} uM/h')
        rows.append((name,d,published,v,error,maxres))
    print(f'Maximum absolute relative deviation: {max(abs(r[4]) for r in rows):.6f}%')
    if len(sys.argv)>1:
        with open(sys.argv[1],'w',newline='') as f:
            w=csv.writer(f);w.writerow(['genotype','dat_fraction','published_uM','computed_uM','relative_error_percent','max_residual_uM_per_h']);w.writerows(rows)
if __name__=='__main__': main()
