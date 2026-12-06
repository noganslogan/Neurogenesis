"""Post-score audit: distinguish scale changes from changes in the shape of a pulse."""
import csv
import gzip

import numpy as np
from matplotlib import pyplot as plt
from .run import OUT, save


def run():
    with gzip.open(OUT/'traces.csv.gz','rt') as handle:
        traces=list(csv.DictReader(handle))
    rows=[]
    fig,axes=plt.subplots(1,3,figsize=(11,3.4),constrained_layout=True)
    for factor in (.6,1.,1.4):
        selected=[r for r in traces if r['case']==f'D_{factor}' and r['segment']=='0']
        t,gross,release=np.array([[float(r[k]) for k in ('s','cumulative_release','release')]
                                  for r in selected]).T
        half=np.interp(gross[-1]/2,gross,t)
        rows.append(dict(case=f'D_{factor}',initial_flux=release[0],time_half_pulse_gross_s=half,
                         final_over_initial_flux=release[-1]/release[0]))
        axes[0].plot(t,release,label=f'{factor}×')
        axes[1].plot(t,release/release[0])
        pulses=[]
        for i in range(0,19,2):
            points=[float(r['cumulative_release']) for r in traces
                    if r['case']==f'E_{factor}' and r['segment']==str(i)]
            pulses.append(points[-1]-points[0])
        axes[2].plot(range(1,11),pulses,'o-',label=f'{factor}×')
    axes[0].set(xlabel='Time (s)',ylabel='Gross release (µM/s)',title='Equal resting extracellular DA')
    axes[1].set(xlabel='Time (s)',ylabel='Release / initial release',title='Same three pulses, normalized')
    axes[2].set(xlabel='Pulse number',ylabel='Gross amount (µM equivalent)',title='Equal resting stores')
    axes[0].legend(title='DAT and TH')
    axes[2].legend(title='MAT capacity')
    fig.savefig(OUT/'matched_dynamics.png',dpi=150)
    save('pulse_shape.csv',rows)


if __name__=='__main__':
    run()
