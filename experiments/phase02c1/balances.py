"""Independent DOP853 integration of directional fluxes and the nine states."""
from .trains import *


def audit(item):
    label,f=item
    p=params(f)
    drive,interval=SCHEDULE[label]
    y=WT.copy()
    rows=[]
    for n in range(1,1001):
        for phase,dt in [('on',.3),('gap',interval-.3)]:
            q=p._replace(fire=drive) if phase=='on' else p
            def rhs(t,z):
                a=z[:9]
                j=fluxes(a,q)
                return np.r_[derivative(t,a,q),q.mat_v*a[CDA]/(q.mat_k+a[CDA]),
                    q.leak*a[VDA],j['release'],j['DAT'],j['AADC'],j['TH'],j['cda_loss'],
                    j['CATAB'],j['removal']]/3600
            sol=solve_ivp(rhs,(0,dt),np.r_[y,np.zeros(9)],method='DOP853',rtol=1e-10,atol=1e-13)
            if not sol.success:
                raise RuntimeError(sol.message)
            before=y
            y=sol.y[:9,-1]
            v=sol.y[9:,-1]
            rows.append(dict(pulse=n,phase=phase,**dict(zip(
                ['loading','leak','release','DAT','AADC','TH','cda_loss','extra_cat','remove'],v)),
                v_balance=y[VDA]-before[VDA]-v[0]+v[1]+v[2],
                mass_balance=sum(y[[CDA,VDA,EDA]]-before[[CDA,VDA,EDA]])-v[4]+v[6]+v[7]+v[8]))
    save(f'budget_{label}_{f}.csv',rows)
    original=np.genfromtxt(OUT/f'pulses_{label}_{f}.csv',delimiter=',',names=True)
    err=max(abs(r['release']-a) for r,a in zip(rows[::2],original['gross']))
    assert err<1e-5
    return label,f,err


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        print(list(pool.map(audit,product(['control','short_gap'],(.6,1.4)))),flush=True)
