"""Render archived numerical experiments without refitting."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from .common import OUT, read


def run():
    peaks=read(OUT/'figure7_peaks.csv')
    fig,axes=plt.subplots(1,3,figsize=(12,4),constrained_layout=True)
    names=['TG','WT','HET','KO']
    for panel,ax in zip('BCD',axes):
        for label,marker in [('caption','s'),('short','^'),('shared','o'),('volume_B_fit','v')]:
            subset=[r for r in peaks if r['scenario']==label and r['panel']==panel and r['acute_km']=='False']
            ax.plot(names,[float(r['model_peak']) for r in subset],marker=marker,label=label)
        ax.errorbar(names,[float(r['paper_peak']) for r in subset],
                    yerr=[float(r['paper_uM_per_px']) for r in subset],fmt='kx',label='Published ±1 px')
        ax.set(title='Figure 7'+panel,ylabel='Absolute extracellular peak (µM)')
    axes[0].legend(fontsize=8)
    fig.savefig(OUT/'figure7.png',dpi=140)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
    r=read(OUT/'recovery.csv')
    for ax,mode in zip(axes,['stimulated','fixed_5uM']):
        for design in ['loading_only','fixed_baseline','fixed_loading_leak_ratio']:
            group=[row for row in r if row['design']==design and row['mode']==mode]
            ax.plot([float(v['mat']) for v in group],[float(v['t50_h']) for v in group],
                    marker='o',label=design.replace('_',' '))
        ax.set(xlabel='Loading capacity / reference',ylabel='Half-recovery time (h)',
               title='Sustained stimulus' if mode=='stimulated' else 'Fixed 5 µM depletion')
    axes[0].legend(fontsize=8)
    fig.savefig(OUT/'recovery.png',dpi=140)
    plt.close(fig)
    roots=read(OUT/'h1_roots.csv')
    bench=read(OUT/'h1_wt_dynamics.csv')
    fig,axes=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
    for k in (0,.25,.5,1,2):
        grp=[v for v in roots if float(v['k'])==k and float(v['mat'])==float(v['leak'])==1]
        for stable,marker in [(True,'o'),(False,'x')]:
            pts=[v for v in grp if (float(v['max_real_eigen_h'])<0)==stable]
            axes[0].scatter([float(v['dat']) for v in pts],[float(v['vda']) for v in pts],s=15,
                marker=marker,color=f'C{(0,.25,.5,1,2).index(k)}',label=f'k={k}' if stable else None)
    axes[0].set(xlabel='DAT capacity / reference',ylabel='Equilibrium vesicular DA (µM)',
                title='Stable (circles) and unstable (crosses)')
    axes[0].legend(fontsize=8)
    axes[1].plot([float(v['k']) for v in bench],[float(v['th_block_half_min']) for v in bench],'o-')
    axes[1].axhline(160,color='black',ls=':',label='Published target')
    axes[1].set(xlabel='Hypothetical k',ylabel='TH-block half-time (min)',title='WT dynamic preservation')
    axes[1].legend(fontsize=8)
    fig.savefig(OUT/'h1.png',dpi=140)
    plt.close(fig)


if __name__=='__main__':
    run()
