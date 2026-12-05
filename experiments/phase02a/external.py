"""Unmodified nine-state terminal compared with the frozen TG measurement map."""
import numpy as np
from scipy.integrate import trapezoid

from neurogenesis.model import BASE, CDA, VDA, EDA, equilibrium, integrate
from neurogenesis.protocols import SEC
from .common import save


def run():
    rows = []
    for genotype, dat in [('WT', 1), ('TG_caption', 1.5), ('TG_Fig4D', 7.48/4.63), ('KO', 0)]:
        p = BASE._replace(dat_v=BASE.dat_v*dat)
        y = equilibrium(p)
        for drive in (90, 900):
            for blocked in (False, True):
                q = p._replace(fire=drive, dat_v=0 if blocked else p.dat_v)
                t = np.linspace(0, .3/SEC, 121)
                curve = integrate(y, t[-1], q, t_eval=t).y
                row = dict(genotype=genotype, dat_fraction=dat, drive_h=drive,
                           block_at_onset=blocked, basal_eda_nM=y[EDA]*1000, cda_uM=y[CDA],
                           vda_uM=y[VDA], tonic_release_uM_h=p.fire*y[VDA],
                           pulse_gross_release_uM=trapezoid(drive*curve[VDA], t),
                           peak_excess_uM=curve[EDA].max()-y[EDA])
                wt = next((r for r in rows if r['genotype']=='WT' and r['drive_h']==drive
                           and r['block_at_onset']==blocked), row)
                for key in ('basal_eda_nM','vda_uM','pulse_gross_release_uM','peak_excess_uM'):
                    row[key+'_over_WT'] = row[key]/wt[key]
                rows.append(row)
    save('external_reference.csv', rows)


if __name__ == '__main__':
    run()
