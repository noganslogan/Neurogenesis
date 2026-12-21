"""Post hoc only. Keep primary scores unchanged."""
import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from .run import Split, DEFAULT, REGIONS, SUSTAIN, archive, OFF, metrics
from .score import contrasts


def early(m, state):
    grid = np.r_[np.linspace(0,3,601),np.linspace(3.05,30,540)]
    sol = solve_ivp(lambda t,y:m.evaluate(y,(25,25))[0],(0,30/3600),
                    state,method='LSODA',atol=2e-12,rtol=2e-9,t_eval=grid/3600)
    if not sol.success:
        raise ArithmeticError(sol.message)
    m.check(sol.y.T)
    i = sol.y[11].argmax()
    j = m.evaluate(sol.y[:,i],(25,25))[1]
    return dict(peak=1000*sol.y[11,i], sec=grid[i], onset=m.evaluate(state,(25,25))[1][17],
                net_share=j[9]/(j[9]+j[18]), store=state[17])


def timing(raw, scores, dest):
    rows=[]
    for rec in pd.read_csv(scores/'pairs.csv').itertuples():
        name = 'pfc'+str(rec.index)
        inv = rec.panel=='inverse'
        spec=json.loads((raw/(name+'.json')).read_text())['inverse' if inv else 'forward']
        t={}
        with np.load(raw/(name+('_inverse' if inv else '')+'.npz')) as xf:
            for arm,net in [('wt',1),('net',0.5)]:
                m = Split(spec['cfg'],spec['f'],spec['overrides'] | dict(net=net))
                t[arm]=early(m,xf[arm][0,3:25])
                later = 1000*max(xf[arm][31:60,14])
                if later>t[arm]['peak']:
                    raise ArithmeticError('later maximum')
            acute = early(m,xf['wt'][0,3:25])['peak']/t['wt']['peak'] if rec.index==0 else None
        rows.append(dict(index=rec.index,panel=rec.panel,sampled=rec.H5,
                         dense=t['net']['peak']/t['wt']['peak'],acute_early=acute,
                         **{arm+'_'+key:v for arm,d in t.items() for key,v in d.items()}))
    df=pd.DataFrame(rows)
    df.to_csv(dest/'onset.csv',index=False)
    print(df[df['index']==0].to_string(index=False))
    print(df.groupby('panel').dense.agg(['min','max',lambda s:(s>=1.2).sum()]))


def paired(dest):
    rows=[]
    for f in [0,0.05,1]:
        for kn,kx in [(.0395,.060),(.179,.219)]:
            results={}
            traces={}
            for reg,km,rel in [('pfc',.075,.8/17.8),('striatum',.041,1)]:
                base=Split(reg,f,{})
                dat=16*.041*.21*3600*rel/base.dat
                results[reg]={}
                for arm,more in dict(wt={},net={'net':.5},th=dict(th=20,d_th_v=62.5),
                          dat=dict(dat=dat/2),off=OFF,off_dat=OFF | dict(dat=dat/2)).items():
                    if reg=='striatum' and arm not in ('wt','net'):
                        continue
                    m=Split(reg,f,dict(kn=kn,kx=kx,d_dat_k=km,dat=dat)|more)
                    x=m.equilibrium()
                    assert max(abs(m.rhs(0,x)))<1e-8
                    a=m.simulate(SUSTAIN,initial=x)
                    traces[reg+'_'+arm]=a
                    results[reg][arm]=metrics(m,a)
            archive(dest/f'rat_{f}_{kn}',traces)
            p,s=results['pfc'],results['striatum']
            rows.append(dict(f=f,kn=kn,kx=kx,DA=1000*p['wt']['ed'],NE=1000*p['wt']['en'],
                             str_DA=1000*s['wt']['ed'],**contrasts(p,s)))
    df=pd.DataFrame(rows)
    df.to_csv(dest/'paired.csv',index=False)
    print(df.to_string(index=False))


if __name__=='__main__':
    root=Path(sys.argv[1])
    out=root/'diagnostics'
    out.mkdir(exist_ok=False)
    paired(out)
    timing(root/'raw',root/'scores',out)
