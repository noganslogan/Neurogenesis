"""Post hoc anatomical scales under two different carrier normalizations."""
import sys, json
from pathlib import Path
import pandas as pd
from .run import grid,design,Split,SUSTAIN,metrics,archive,OFF,strkey
from .score import contrasts


def main(root):
    dest=root/'anatomy'
    dest.mkdir(exist_ok=False)
    data=pd.read_csv(Path(__file__).parent/'sources/anatomy/geometry.csv',float_precision='round_trip')
    rows=[]
    for i,k in enumerate(grid()):
        if i>=12 or k[-1] not in [.0395,.179]:
            continue
        sid=grid().index(strkey(k))
        other=json.loads((root/f'raw/striatum{sid}.json').read_text())['forward']['arms']
        cfg,f,p=design('pfc',k)
        volume=data.set_index('analyte').fraction/(1+Split(cfg,f,p).p['ves'])
        geo=cfg | dict(da_fraction=volume.DA,ne_fraction=volume.NE)
        for norm in ['tissue','host']:
            dat,net=(1.,1.) if norm=='tissue' else (volume.DA/.01,volume.NE/.01)
            arms,traces={},{}
            for key,update in dict(wt={},dat=dict(dat=dat/2),net=dict(net=net/2),
                    th=dict(th=20,d_th_v=62.5),off=OFF,off_dat=OFF|dict(dat=dat/2)).items():
                m=Split(geo,f,p|dict(dat=dat,net=net)|update)
                x=m.equilibrium()
                assert max(abs(m.rhs(0,x)))<1e-8
                a=traces[key]=m.simulate(SUSTAIN,initial=x)
                arms[key]=metrics(m,a)
            archive(dest/f'{i}_{norm}',traces)
            rows.append(dict(index=i,capacity_per=norm,f=f,kn=k[-1],D=volume.DA,N=volume.NE,
                     dat=dat,net=net,DA=1000*arms['wt']['ed'],NE=1000*arms['wt']['en'],
                     **contrasts(arms,other)))
    df=pd.DataFrame(rows)
    df.to_csv(dest/'results.csv',index=False)
    print(df.to_string(index=False))
if __name__=='__main__':
    main(Path(sys.argv[1]))
