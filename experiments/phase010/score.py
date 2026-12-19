"""Read saved raw runs. No parameter changes based on held-out scores."""
import csv
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from .run import ROOT, TARGET, DEFAULT, Split, grid, strkey

HERE = Path(__file__).resolve().parent
H = ['H5','H10','H6','H12']
RULE = dict(zip(H,[1.2,.2,.1,.1]))


def read_inputs():
    table = pd.read_csv(HERE/'sources/dialysis/measurements.csv', keep_default_na=False)
    cal = table.query("role=='calibration'").set_index('analyte').loc[['DA','NE']]
    test = table.query("role=='validation'")
    assert len(test)==1 and set(cal.id)=={'PAN95'} and set(test.id)=={'ENG06'}
    assert test.iloc[0].condition=='Wistar' and test.iloc[0].analyte=='DA'
    assert set(pd.concat([cal,test]).compartment)=={'extracellular'}
    np.testing.assert_allclose(cal.nM.values/1000, TARGET, rtol=0, atol=1e-14)
    assert test.iloc[0].nM==4.8 and test.iloc[0].plus_minus_nM==0.4
    jones = pd.read_csv(ROOT/'evidence/phase07/measurements.tsv',sep='\t').set_index('id')
    return cal, test.iloc[0], table.query("id=='SAM96'").iloc[0], jones


def screen(pred, obs, error):
    ratio = pred/obs
    return dict(pred_nM=pred, obs_nM=obs, printed_pm=error, error_nM=pred-obs,
                ratio=ratio, log2_ratio=np.log2(ratio), scale=0.5<=ratio<=2,
                printed=abs(pred-obs)<=error)


def contrasts(p, s):
    def r(a,k,value):
        return a[k][value]/a['wt'][value]
    net = r(p,'net','peak_d')
    other = r(s,'net','peak_d')
    td, tn = [r(p,'th',k) for k in ['late_d','late_n']]
    dat = r(p,'dat','late_d')
    off = p['off_dat']['late_d']/p['off']['late_d']
    return dict(H5=net, H10=net-other, H6=tn-td, H12=dat-off, str_net=other,
                th_D=td, th_N=tn, dat_coupled=dat, dat_uncoupled=off)


def check(raw, data, mode):
    suffix = '' if mode=='forward' else '_'+mode
    with np.load(raw/(data['name']+suffix+'.npz'),allow_pickle=False) as file:
        for arm, a in data[mode]['arms'].items():
            b = file[arm]
            assert b.shape==(120,72) and np.isfinite(b).all()
            assert a['residual']<1e-8 and np.max(abs(b[:,-1]))<=1e-7
            assert np.min(b[:,3:25])>=-1e-10
            np.testing.assert_allclose([a['ed'],a['en'],a['peak_d'],a['late_d'],a['late_n']],
                [b[0,14],b[0,11],max(b[:60,14]),*(12*(b[59,[65,56]]-b[49,[65,56]]))],
                rtol=1e-10,atol=1e-12)
            yield dict(name=data['name'], mode=mode, arm=arm,
                       **{k:v for k,v in a.items() if k!='drive_totals'})


def diagnosis(cal, test, reserve, jones, out):
    rows, flux = [], []
    for reg in ['pfc','striatum']:
        m = Split(reg,1,{})
        x = m.equilibrium()
        def point(study, analyte, pred, obs, err, role):
            score = screen(pred,obs,err)
            if role=='descriptive':
                score['printed']=score['scale']=None
            rows.append(dict(study=study, region=reg, analyte=analyte, role=role, **score))
        if reg=='pfc':
            for a,i in [('DA',11),('NE',8)]:
                point('PAN95',a,x[i]*1000,cal.loc[a].nM,cal.loc[a].plus_minus_nM,'calibration')
            point('ENG06','DA',x[11]*1000,test.nM,test.plus_minus_nM,'external transfer')
        else:
            for key,d in zip(['M04','M05','M06'],[1,9/16,0]):
                a = jones.loc[key]
                y = Split(reg,1,dict(dat=d)).equilibrium()
                point('J98 '+key,'DA',y[11]*1000,float(a.value),float(a.error),'overlap')
            point('SAM96','DA',x[11]*1000,reserve.nM,reserve.plus_minus_nM,'descriptive')
        for state in ['rest','target_fixed_release','target_sensors_settled']:
            y = x.copy()
            if state!='rest':
                y[11],y[8] = TARGET if reg=='pfc' else (float(jones.loc['M04'].value)/1000,x[8])
            if state=='target_sensors_settled':
                y[20],y[9] = y[11],y[8]
            _,j=m.evaluate(y)
            for a,rel,co,net,dat,cat,esc,th in [
                ('DA',j[17],j[7],j[9],j[18],j[21],j[22],j[13]),
                ('NE',j[8],0,j[10],j[19],0,j[12],j[0])]:
                sink=net+dat+cat+esc
                flux.append(dict(region=reg,state=state,analyte=a,release=rel,corelease=co,
                    net=net,dat=dat,cat=cat,escape=esc,sink=sink,source=rel+co,TH=th,
                    net_accumulation=rel+co-sink,sink_over_source=sink/(rel+co),
                    carrier_share=(net+dat)/sink,noncarrier_over_source=(cat+esc)/(rel+co)))
    df = pd.DataFrame(rows)
    df.to_csv(out/'default.csv',index=False)
    print(df.to_string(index=False))
    pd.DataFrame(flux).to_csv(out/'flux.csv',index=False)


def summarize(frame):
    d = dict(n=len(frame))
    if not len(frame):
        return d
    for k in H:
        d[k]=int(frame[k+'_met'].sum())
        d[k+'_reversed']=int((frame[k] < (1 if k=='H5' else 0)).sum())
    for k in ['DA','NE','str_DA','D','N','label_NE',*H]:
        d[k+'_min']=frame[k].min()
        d[k+'_max']=frame[k].max()
    for k in ['cal','cal_printed','external','external_printed','both_regions','both_regions_B8']:
        d[k]=int(frame[k].sum())
    return d


def main(raw,out):
    out.mkdir(parents=True,exist_ok=False)
    cal,test,reserve,jones = read_inputs()
    diagnosis(cal,test,reserve,jones,out)
    pairs, solves, checks, errors, audit = [], [], [], [], []
    data = {}
    keys=grid()
    for path in sorted(raw.glob('*.json')):
        if path.stem=='schema':
            continue
        row=json.loads(path.read_text())
        data[row['name']]=row
        if 'error' in row:
            errors.append(row['error'])
        for mode in ('forward','radau','inverse','inverse_radau'):
            if mode in row:
                checks.extend(check(raw,row,mode))
    assert len(data)==108 and not errors, errors
    for i,k in enumerate(keys):
        p=data['pfc'+str(i)]
        s=data['striatum'+str(keys.index(strkey(k)))]
        assert tuple(p['key'])==k and tuple(s['key'])==strkey(k)
        if 'solve' in p:
            solves.append(dict(index=i,**p['solve']))
        for mode in ['forward','inverse']:
            if mode not in p:
                continue
            a,b=p[mode],s['forward']
            c=contrasts(a['arms'],b['arms'])
            if k==DEFAULT:
                other=contrasts(p['radau' if mode=='forward' else 'inverse_radau']['arms'],s['radau']['arms'])
                audit.append(dict(check=mode+'_radau',**{q:abs(v-other[q]) for q,v in c.items()}))
                if mode=='forward':
                    hist=json.loads((ROOT/'results/phase-0.9/scores/pfc.json').read_text())
                    z={n:hist[n]['values'] for n in H}
                    old=dict(H5=z['H5'][0], H10=np.subtract(*z['H10'][0]), H6=np.diff(z['H6'][0])[0],
                             H12=np.subtract(*z['H12']))
                    audit.append(dict(check='archive',**{q:abs(c[q]-old[q]) for q in H}))
            w=a['arms']['wt']
            da,ne,st=w['ed']*1000,w['en']*1000,b['arms']['wt']['ed']*1000
            pan=[screen(v,cal.loc[q].nM,cal.loc[q].plus_minus_nM) for q,v in zip(['DA','NE'],[da,ne])]
            ext=screen(da,test.nM,test.plus_minus_nM)
            j=screen(st,float(jones.loc['M04'].value),float(jones.loc['M04'].error))
            ok=all(z['scale'] for z in pan)
            pairs.append(dict(index=i,panel='PC12' if k[-1]==0.179 else mode,
                ECS=k[0],partition=k[1],f=k[2],kn=k[3],D=a['cfg']['da_fraction'],N=a['cfg']['ne_fraction'],
                pfc_share=a['cfg']['dat_share'],str_share=b['cfg']['dat_share'],DA=da,NE=ne,str_DA=st,
                label_NE=w['label_NE'],cal=ok,cal_printed=all(z['printed'] for z in pan),
                external=ext['scale'],external_printed=ext['printed'],
                both_regions=ok and j['scale'],both_regions_B8=ok and abs(j['error_nM'])<=2*j['printed_pm'],
                **c,**{q+'_met':c[q]>=v for q,v in RULE.items()},
                **{f'{lab}_{q}':z[q] for lab,z in zip(['PAN_DA','PAN_NE','ENG','J98'],[*pan,ext,j])
                   for q in ['error_nM','ratio','log2_ratio','scale','printed']}))
    audit=pd.DataFrame(audit).set_index('check')
    audit.to_csv(out/'agreement.csv')
    assert len(audit)>=2 and audit.max().max()<1e-4
    pd.DataFrame(solves).to_csv(out/'inverse.csv',index=False)
    df=pd.DataFrame(pairs)
    df.to_csv(out/'pairs.csv',index=False)
    arms=pd.DataFrame(checks)
    arms.to_csv(out/'arms.csv',index=False)
    summary=[]
    for panel,f in df.groupby('panel'):
        for cohort,g in [('all',f),('cal_compatible',f[f.cal]),('joint_regional',f[f.both_regions])]:
            summary.append(dict(panel=panel,cohort=cohort,**summarize(g)))
        for (part,frac),g in f.groupby(['partition','f']):
            summary.append(dict(panel=panel,cohort=f'split{part}_f{frac}',**summarize(g)))
    result=pd.DataFrame(summary)
    result.to_csv(out/'counts.csv',index=False)
    print(result[['panel','cohort','n',*H,'cal','external','both_regions']].to_string(index=False))
    print('maximum absolute agreement error',audit.max().max())
    print(len(arms),'traces, worst residual',arms.residual.max(),'worst balance',arms.budget.max())
    print('inverse max relative error',pd.DataFrame(solves)['relative_error'].max())


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
