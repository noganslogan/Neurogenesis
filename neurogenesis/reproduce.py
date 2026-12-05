"""Run from the repository root: python -m neurogenesis.reproduce."""
import argparse
import csv
import hashlib
import json
import platform
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy

from .model import (BASE, CDA, EDA, STATES, TYR, VDA, Feedback, derivative,
                    equilibrium, fluxes, seed, table)
from .protocols import GENOTYPES, SEC, decay, extracellular_peak, impulses, meals, pieces, pulse

ROOT = Path(__file__).resolve().parents[1]


def write_csv(path, header, rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


class Results:
    def __init__(self, destination):
        self.path = destination
        self.path.mkdir(exist_ok=True, parents=True)
        self.points = {}
        with (ROOT/'evidence/figure_readings.csv').open() as f:
            for r in csv.DictReader(f):
                self.points.setdefault(r['series'],[]).append(
                    (float(r['x_axis_value']),float(r['read_value'])))
        self.traces = []
        self.metrics = []
        self.errors = []

    def reference(self, name, series, x, y, units, ax=None):
        """Compare to sampled paper curve in its original axes."""
        if series not in self.points:
            return
        xx, ref = np.array(self.points[series]).T
        if min(xx) < min(x)-1e-10 or max(xx)>max(x)+1e-10:
            raise ValueError(f"Reference outside simulation: {series}")
        val = np.interp(xx,x,y)
        for a,b,c in zip(xx,ref,val):
            self.errors.append((name,series,a,b,c,c-b,units))
        if ax is not None:
            ax.scatter(xx,ref,s=11,color='black',alpha=.48,zorder=4)

    def curve(self, ax, tag, x, y, label, xu, yu, ref=None):
        ax.plot(x,y,label=label,linewidth=1.65)
        self.traces.extend((tag,label,a,b,xu,yu) for a,b in zip(x,y))
        if ref:
            self.reference(tag+' '+label,ref,x,y,yu,ax)

    def value(self, tag, name, value, target, unit, source):
        self.metrics.append((tag,name,value,target,unit,
                             None if target is None else value-target,
                             None if not target else 100*(value-target)/target,source))

    def save(self, fig, name, title):
        fig.suptitle(title,fontsize=13)
        fig.tight_layout()
        fig.savefig(self.path/(name+'.png'),dpi=160)
        plt.close(fig)

    def finish(self):
        write_csv(self.path/'metrics.csv',['experiment','quantity','computed','reported','unit',
                  'signed_difference','percent_difference','target_source'],self.metrics)
        write_csv(self.path/'traces.csv',['figure','series','x','y','x_units','y_units'],self.traces)
        write_csv(self.path/'curve_errors.csv',['run','reference','x','paper','computed','signed_difference','unit'],self.errors)
        grouped={}
        for name,ref,x,y,z,d,unit in self.errors:
            grouped.setdefault((name,ref,unit),[]).append(d)
        write_csv(self.path/'curve_scores.csv',['run','series','unit','samples','rmse','max_abs_error'],
                  [(n,r,u,len(v),np.sqrt(np.mean(np.square(v))),max(np.abs(v)))
                   for (n,r,u),v in grouped.items()])


def label(axis, x, y, legend=True):
    axis.set(xlabel=x, ylabel=y)
    if legend:
        axis.legend(fontsize=7,frameon=False)
    axis.spines[['top','right']].set_visible(False)


def run(out):
    R = Results(out)
    p = BASE
    y = equilibrium()
    j = fluxes(y)
    # Use the published conservation surface. No optimizer or parameter search.
    for row,v in zip(table('states.tsv'),y):
        R.value('Fig 1',row['id'],v,float(row['figure1_uM']) if row['figure1_uM'] else None,
                'uM','Fig 1 rounded steady state' if row['figure1_uM'] else 'not reported in 2009')
    for key,ref in dict(DRR=27.3,TH=27.3,TYRin=241,AADC=27.3,DAT=80.1,MAT=81,
                        release=81,removal=.81,CATAB=.02,cda_loss=26.5).items():
        R.value('Fig 1',key,j[key],ref,'uM/h','Fig 1 rounded flux')
    R.value('Methods','TYRin prose',j['TYRin'],244,'uM/h','Methods p6')
    R.value('Later reference','tyrpool',y[8],910.61,'uM','Yao and Kim 2025 section 4.1')
    R.value('Later reference','hva',y[7],7.69,'uM','Yao and Kim 2025 section 4.1')
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    for ax,unit in zip(axes,['uM','uM/h']):
        sel=[v for v in R.metrics if v[0]=='Fig 1' and v[4]==unit and v[3] is not None]
        ax.barh([v[1] for v in sel],[v[6] for v in sel],color='#287783')
        ax.axvline(0,color='black',lw=.8)
        label(ax,'Difference from printed value (%)','Concentration' if unit=='uM' else 'Flux',False)
    R.save(fig,'fig01_equilibrium','Steady state compared with Figure 1 • rounded paper values')

    # Figure 2 is a one-substrate kinetic illustration.
    fig, ax=plt.subplots(figsize=(6,4))
    tyr=np.linspace(0,500,501)
    for mode in ['MM','uncompetitive','competitive scenario']:
        def shape(x):
            s=x/(p.th_kt+x)
            if mode=='competitive scenario':
                # Competitive Ki is not specified for Fig 2. Explicitly reuse
                # the uncompetitive value only to illustrate this ambiguity.
                return x/(p.th_kt*(1+x/p.th_ki_t)+x)
            return s if mode=='MM' else s/(1+x/p.th_ki_t)
        R.curve(ax,'Fig 2',tyr,100*shape(tyr)/shape(125),mode,'uM','uM/h','2_'+mode)
    label(ax,'Tyrosine (µM)','TH velocity (µM/h)')
    R.save(fig,'fig02_kinetics','Figure 2 • curves normalized at 125 µM')

    fig,axes=plt.subplots(3,1,figsize=(8,8),sharex=True)
    sub0=p.sub_gain/(1+y[TYR]/p.th_ki_t)
    for mode,fb in [('on',Feedback()),('matched',Feedback(fixed_substrate_factor=sub0)),
                    ('literal off',Feedback(fixed_substrate_factor=1.))]:
        t, yy = meals(p,fb)
        th=fluxes(yy,p,fb)['TH']
        phase=t%24
        blood=np.select([(phase>=7)&(phase<10),(phase>=12)&(phase<15),(phase>=18)&(phase<21)],
                        [1.75,1.75,3.25],default=.25)*p.blood
        if mode=='on':
            R.curve(axes[0],'Fig 3',t,blood,'blood','h','uM')
            R.curve(axes[0],'Fig 3',t,yy[TYR],'cytosolic','h','uM')
        for ax,values,k,unit in [(axes[1],th,'TH','uM/h'),(axes[2],yy[VDA],'vda','uM')]:
            R.curve(ax,'Fig 3 '+k,t,values,mode,'h',unit,'3_'+k+'_'+mode)
        targets={'on':[27,28],'matched':[23.5,28]}.get(mode,[None,None])
        for stat,v,ref in zip(['min','max'],[min(th),max(th)],targets):
            R.value('Fig 3',mode+' TH '+stat,v,ref,'uM/h','Results A approximate range')
    for ax,name in zip(axes,['Tyrosine (µM)','TH (µM/h)','Vesicular DA (µM)']):
        label(ax,'Time (h)',name)
    R.save(fig,'fig03_meals','Figure 3 • ordinary meals and two interpretations of inhibition removal')

    fig,ax=plt.subplots(figsize=(7,4))
    for fire in [90,900]:
        t,yy=pieces(y,[(10/SEC,p,100),(10/SEC,p._replace(fire=fire),400),(20/SEC,p,400)])
        R.curve(ax,'Fig 4 sensitivity',t*SEC,yy[EDA],f'{fire}/h','s','uM','4_paper')
    label(ax,'Time (s)','Extracellular DA (µM)')
    R.save(fig,'fig04_stimulation','Figure 4 • ten-second stimulus, amplitude unspecified')

    gen={}
    for name,f in GENOTYPES.items():
        g=p._replace(dat_v=p.dat_v*f)
        eq=equilibrium(g)
        gen[name]=(g,eq)
        R.value('Results D',name+' vda',eq[VDA],dict(TG=98.9,WT=81,HET=59,KO=11.4)[name],
                'uM','Results D genotype equilibrium')
        if name in ['HET','KO']:
            R.value('Results C',name+' eda fold',eq[EDA]/y[EDA],{'HET':1.5,'KO':10}[name],
                    'fold','Results C approximate')
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    for name in ['WT','KO']:
        g,eq=gen[name]
        for bolus,ax in zip([False,True],axes):
            sol,half=decay(eq,g,bolus)
            scale=SEC if bolus else 60
            idx='6' if bolus else '5'
            tu='s' if bolus else 'min'
            R.curve(ax,'Fig '+idx,sol.t*scale,100*sol.y[EDA]/eq[EDA],name,tu,'% baseline',idx+'_'+name)
            target=({'WT':.067,'KO':6} if bolus else {'WT':160,'KO':37})[name]
            R.value('Fig '+idx,name+' half excess' if bolus else name+' half initial',
                    half[0]*scale,target,tu,'Fig '+idx+' caption')
            if bolus:
                R.value('Fig 6 alternative crossing',name+' half initial',half[1]*scale,
                        None,tu,'5 times baseline instead of 5.5')
    axes[0].set_xlim(0,180)
    axes[1].set_xlim(-.05,6)
    label(axes[0],'Minutes after TH inhibition','Extracellular DA (% of baseline)')
    label(axes[1],'Seconds after bolus','Extracellular DA (% of baseline)')
    R.save(fig,'fig05_06_decay','Figures 5 and 6 • synthesis block and 10× extracellular bolus')

    fig,axes=plt.subplots(2,2,figsize=(11,8))
    for ax,(panel,strength,km,acute) in zip(axes.flat,[('B',900,.2,False),('C',90,.2,False),
                                      ('D',900,1.6,False),('D acute Km',900,1.6,True)]):
        for name,(g,eq) in gen.items():
            h=g._replace(dat_k=km)
            init=eq if km==.2 or acute else equilibrium(h)
            t,yy=pulse(init,h,strength,recovery=12)
            R.curve(ax,'Fig 7'+panel,t*SEC,yy[EDA],name,'s','uM')
            peak=max(yy[EDA])
            tag='7'+panel[0]+'_'+name
            ref=R.points[tag][0][1]
            ax.scatter([.3],[ref],color=ax.lines[-1].get_color(),marker='x',zorder=4)
            R.value('Fig 7'+panel,name+' peak',peak,ref,'uM','Image-derived apex, Fig 7'+panel[0])
        ax.set_title(panel+'  |  '+str(strength)+'/h')
        label(ax,'Seconds from pulse onset','Extracellular DA (µM)')
    R.save(fig,'fig07_DAT_pulses','Figure 7 • 300 ms stimulation and DAT kinetics')

    # Results E gives C symbolically. Normalize limiting approximations at f=1.
    fig,ax=plt.subplots(figsize=(6,4))
    f=np.linspace(0,1,201)
    small=-np.expm1(-2*f*4/.2)/(-np.expm1(-2*4/.2))
    R.curve(ax,'Fig 8 limits',f,small,'Low E / Km','surviving fraction','fraction of intact peak')
    R.curve(ax,'Fig 8 limits',f,f,'Saturated DAT','surviving fraction','fraction of intact peak')
    for panel,approx,rel in [('B',small,.5),('D',f,1.5)]:
        # Absolute input C is unknown. Plot exact Eq 1 at two disclosed ratios;
        # compare only the scale-free analytical limits to normalized markers.
        ratio=np.array([extracellular_peak(v,4*rel) for v in f[::5]])
        R.curve(ax,'Fig 8 example',f[::5],ratio/ratio[-1],f'Eq 1, C/Vmax = {rel:g}',
                'surviving fraction','fraction of intact peak')
        pts=R.points['8'+panel]
        R.points['8'+panel+'_normalized']=[(x,v/pts[-1][1]) for x,v in pts]
        R.reference('Fig 8 limit '+panel,'8'+panel+'_normalized',f,approx,
                    'fraction of intact peak',ax)
    label(ax,'Surviving terminal fraction','Peak / intact peak')
    R.save(fig,'fig08_limits','Figure 8 • analytical limits of the separate extracellular model')

    fig,axes=plt.subplots(1,2,figsize=(10,4))
    for mode,fb in [('on',Feedback()),('off',Feedback(autoreceptors=False))]:
        scales=np.linspace(.5,2,31)
        v_th,eda=[],[]
        for factor in scales:
            h=p._replace(th_v=p.th_v*factor)
            v_th.append(fluxes(equilibrium(h,fb),h,fb)['TH'])
            h=p._replace(fire=p.fire*factor)
            eda.append(equilibrium(h,fb)[EDA])
        R.curve(axes[0],'Fig 9 TH',100*scales,v_th,mode,'% normal','uM/h','9_TH_'+mode)
        R.curve(axes[1],'Fig 9 fire',100*scales,100*np.array(eda)/eda[10],mode,'% normal','% baseline','9_fire_'+mode)
    label(axes[0],'TH expression (% of normal)','TH velocity (µM/h)')
    label(axes[1],'Firing rate (% of normal)','Extracellular DA (% of own baseline)')
    R.save(fig,'fig09_feedback','Figure 9 • steady-state response to TH expression and firing')

    fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
    for ax,hz in zip(axes,[5,15]):
        t,yy=impulses(hz,y)
        R.curve(ax,'Fig 10',t,1000*yy[EDA],str(hz)+' Hz','ms','nM','10_'+str(hz))
        label(ax,'Time (ms)','Extracellular DA (nM)')
    R.save(fig,'fig10_spikes','Figure 10 • inferred impulse size from tonic release')
    fig,ax=plt.subplots(figsize=(7,4))
    t,yy=pieces(y,[(1,p,100),(9,p._replace(fire=3*p.fire),1000)])
    for idx,scale,k in [(EDA,1000,'eda'),(VDA,.1,'vda'),(CDA,1,'cda')]:
        R.curve(ax,'Fig 11',t,yy[idx]*scale,f'{k} × {scale:g}','h','scaled uM','11_'+k)
    label(ax,'Time (h)','Scaled concentration (µM)')
    R.save(fig,'fig11_habituation','Figure 11 • sustained threefold firing from hour 1')
    R.finish()

    provenance = {'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,
                  'scipy':scipy.__version__,'matplotlib':matplotlib.__version__,
                  'solver':'BDF','rtol':1e-9,'atol_uM':1e-12,'seed_uM':seed().tolist(),
                  'state_order':STATES,'max_abs_equilibrium_rate_uM_per_h':max(abs(np.array(derivative(0,y)))),
                  'sha256':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()
                            for base in ['evidence','neurogenesis','tools'] for f in sorted((ROOT/base).rglob('*'))
                            if f.is_file() and '__pycache__' not in f.parts}}
    (out/'run.json').write_text(json.dumps(provenance,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('results'))
    run(parser.parse_args().out)
