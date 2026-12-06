"""Exploratory paired trajectory experiment imposing the low trajectory's flux on high."""
from concurrent.futures import ProcessPoolExecutor
from .engine import *
from neurogenesis.model import TYR,LDOPA,BH2,BH4,HVA


def test_clamp(name):
    lo,hi=params(.6),params(1.4)
    rows=[]
    y=np.tile(WT,2)
    for n in range(1,1001):
        for active,dt in ((True,.3),(False,.2)):
            a,b=[p._replace(fire=900) if active else p for p in (lo,hi)]
            def rhs(t,z):
                left,right=z[:9],z[9:18]
                dl=np.array(derivative(t,left,a))
                dr=np.array(derivative(t,right,b))
                jl,jr=fluxes(left,a),fluxes(right,b)
                if name=='loading':
                    d=a.mat_v*left[CDA]/(a.mat_k+left[CDA])-b.mat_v*right[CDA]/(b.mat_k+right[CDA])
                    dr[CDA]-=d
                    dr[VDA]+=d
                elif name=='leak':
                    d=a.leak*left[VDA]-b.leak*right[VDA]
                    dr[CDA]+=d
                    dr[VDA]-=d
                elif name=='DAT':
                    d=jl[name]-jr[name]
                    dr[EDA]-=d
                    dr[CDA]+=d
                elif name=='TH':
                    d=jl[name]-jr[name]
                    dr[[BH2,LDOPA]]+=d
                    dr[[BH4,TYR]]-=d
                elif name=='cda_loss':
                    d=jl[name]-jr[name]
                    dr[CDA]-=d
                    dr[HVA]+=d
                elif name=='removal':
                    dr[EDA]-=jl[name]-jr[name]
                external=jr['AADC']-(jl if name=='cda_loss' else jr)['cda_loss']-jr['CATAB']-(jl if name=='removal' else jr)['removal']
                return np.r_[dl,dr,jl['release'],jr['release'],external]/3600
            def boundary(t,z):
                return min(z[:18])+1e-9
            boundary.terminal=True
            s=solve_ivp(rhs,(0,dt),np.r_[y,0.,0.,0.],rtol=1e-8,atol=1e-11,
                        method='LSODA',events=boundary)
            if not s.success:
                raise RuntimeError(s.message)
            last=s.y[:,-1]
            residual=sum(last[9+np.array([CDA,VDA,EDA])]-y[9+np.array([CDA,VDA,EDA])])-last[20]
            assert abs(residual)<1e-6
            y=last[:18]
            stopped=bool(len(s.t_events[0]))
            if active or stopped:
                rows.append(dict(pulse=n,phase='on' if active else 'gap',elapsed_s=s.t[-1],
                    gross_low=last[18],gross_clamped=last[19],da_residual=residual,boundary_stop=stopped))
            if stopped:
                break
        if stopped:
            break
    save('clamp_'+name+'.csv',rows)
    return name,n,stopped


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(test_clamp,('loading','leak','DAT','TH','cda_loss','removal')):
            print(result,flush=True)
