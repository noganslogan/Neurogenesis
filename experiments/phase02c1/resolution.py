"""Post hoc 0.5 ms crossing bounds including gaps and all-state recovery paths."""
from .score import *


def main():
    histories={f:np.load(OUT/f'states_control_{f}.npz')['states'] for f in (.6,1.4)}
    times=[]
    parts={}
    for n in range(60):
        for active,dt,start in ((True,.3,0.),(False,.7,.3)):
            elapsed=np.arange(round(dt*2000))/2000
            values=[]
            for f in (.6,1.4):
                state=histories[f][n,int(not active),0]
                q=params(f)
                if active:
                    q=q._replace(fire=900)
                dense=step(state,q,dt,'DOP853',True)[-1]
                values.append(flux_channels(dense(elapsed)[:9].T,q))
            times.append(n+start+elapsed)
            for key,a in values[0].items():
                b=values[1][key]
                ref={'cda':WT[CDA],'vda':WT[VDA],'eda':WT[EDA]}.get(key,abs(a))
                pct=100*(b-a)/ref
                if key=='gross' and not active:
                    pct[:]=np.nan
                parts.setdefault(key,[]).append(pct)
    t=np.concatenate(times)
    rows=[]
    for key,blocks in parts.items():
        pct=np.concatenate(blocks)
        for level in THRESH:
            rows.append(dict(channel=key,threshold_pct=level,
                             first_grid_s=first(abs(pct)>=level,t)))
    save('early_crossings_0p5ms.csv',rows)
    # Log-spaced series includes all requested waits and long extensions, one unchallenged path per prefix.
    from neurogenesis.model import STATES
    grid=np.unique(np.r_[0,np.geomspace(.001,144*3600,300),REST,np.array([6,12,24,48,144])*3600])
    rows=[]
    for f in (.6,1.4):
        for n in PREFIX:
            p=params(f)
            dense=step(histories[f][n-1,0,-1],p,grid[-1],dense=True)[-1]
            z=dense(grid)
            for i,t in enumerate(grid):
                rows.append(dict(factor=f,prefix=n,rest_s=t,**dict(zip(STATES,z[:9,i])),
                                 cumulative_tonic_release=z[9,i]))
    save('recovery_paths.csv',rows)
    print('60 s paired crossing screen; saved',len(rows),'all-state recovery samples.')


if __name__=='__main__':
    main()
