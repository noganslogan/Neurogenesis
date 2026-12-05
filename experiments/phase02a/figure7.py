"""Score Figure 7 model panels from the archived PDF, independently of H1."""
from functools import lru_cache

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

from neurogenesis.discrepancy import volume_derivative, volume_equilibrium
from neurogenesis.model import BASE, EDA
from neurogenesis.protocols import GENOTYPES, SEC
from .common import OUT, ROOT, read, save

# Independent time tick locations in the archived 2 pixels/point figure.
AXES = {'B': ((82,152),(182,253),(284,355),(403,474)),
        'C': ((81,152),(181,252),(283,354),(402,481)),
        'D': ((79,149),(179,250),(281,352),(400,479))}
ZERO = {'B':495,'C':831,'D':1144}


def digitized():
    import pymupdf
    with pymupdf.open(ROOT/'evidence/Best2009.pdf') as pdf:
        page = pdf[11]
        rect = page.get_image_rects(page.get_images()[0][0])[0]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), clip=rect)
        rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height,pix.width,pix.n)
    blue = (rgb[:,:,2]>140) & (rgb[:,:,:2].max(axis=2)<100)
    readings = {r['series']:r for r in read(ROOT/'evidence/figure_readings.csv')}
    targets = {}
    for panel, ticks in AXES.items():
        for g,(x0,x40) in zip(GENOTYPES,ticks):
            row = readings['7'+panel+'_'+g]
            px = float(row['y_units_per_pixel'])
            peak = float(row['read_value'])
            # Crop each subplot individually. The principal trace is blue.
            y0 = ZERO[panel]
            top = {'B':249,'C':587,'D':898}[panel]
            end = 755 if g=='KO' else x0+47
            baseline_pixels = np.where(blue[y0-6:y0+4,x0+2:x0+13])[0]+y0-6
            measured = len(baseline_pixels)>0
            baseline = (y0-np.median(baseline_pixels))*px if measured else 0.
            points = []
            for x in range(x0+5,end):
                ys = np.flatnonzero(blue[top:y0+4,x])+top
                if len(ys):
                    points.append((x,(y0-np.median(ys))*px))
            apex, high = max(points,key=lambda z:z[1])
            onset = next(x for x,c in points if c>baseline+2*px)
            half = next(x for x,c in points if x>apex and c<=(high+baseline)/2)
            unit = 40/(x40-x0)
            targets[panel,g] = dict(paper_peak=peak,paper_uM_per_px=px,
                paper_baseline_uM=baseline,baseline_visible=measured,
                rise_axis=(apex-onset)*unit,decay_axis=(half-apex)*unit,
                time_units_per_px=unit)
    return targets


@lru_cache(maxsize=None)
def resting(g, km, volume):
    p = BASE._replace(dat_v=BASE.dat_v*GENOTYPES[g],dat_k=km)
    return volume_equilibrium(p,1.,volume)[0]


def segment(y, duration, p, volume, **options):
    sol = solve_ivp(volume_derivative,(0,duration),y,args=(p,1.,volume),
                    method='BDF',rtol=1e-9,atol=1e-12,**options)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def simulate(panel, g='WT', scale=1., volume=1., duration=.3, acute=False, decay=False):
    km = 1.6 if panel=='D' else .2
    y = resting(g,.2 if acute else km,volume)
    p = BASE._replace(dat_v=BASE.dat_v*GENOTYPES[g],dat_k=km)
    drive = (90 if panel=='C' else 900)*scale
    stim = segment(y,duration/SEC,p._replace(fire=drive),volume)
    idx = np.argmax(stim.y[EDA])
    peak = stim.y[EDA,idx]
    if not decay:
        return peak
    # Acute Km persists after the pulse. Decay to half the excursion above
    # pre-pulse baseline may be censored by the new baseline.
    def halfway(t,state,*_):
        return state[EDA]-(y[EDA]+peak)/2
    halfway.direction = -1
    halfway.terminal = True
    post = segment(stim.y[:,-1],60/SEC,p,volume,events=halfway)
    times = post.t_events[0]
    return y[EDA],peak,stim.t[idx]*SEC,times[0]*SEC if len(times) else np.nan


def run():
    targets = digitized()
    fits, bounds = {}, []
    for panel in ('B','C'):
        obs = targets[panel,'WT']
        for offset in (-2,-1,0,1,2):
            target = obs['paper_peak']+offset*obs['paper_uM_per_px']
            factor = brentq(lambda s:simulate(panel,scale=s)-target,.2,1.2)
            bounds.append(dict(panel=panel,apex_offset_px=offset,factor=factor))
            if offset==0:
                fits[panel] = factor
    def objective(s):
        return sum(np.log(simulate(panel,scale=s)/targets[panel,'WT']['paper_peak'])**2
                   for panel in ('B','C'))
    shared = minimize_scalar(objective,bounds=(.3,.9),method='bounded').x
    scenarios = [('caption',1,1,.3,1),('short',1,1,.15,1),('half',.5,1,.3,1),
                 ('fit_B',fits['B'],1,.3,1),('fit_C',fits['C'],1,.3,1),('shared',shared,1,.3,1)]
    for vol in (.5,1.5,2,3,4):
        scenarios.append(('volume_'+str(vol),1,vol,.3,1))
    vol_b = brentq(lambda v:simulate('B',volume=v)-targets['B','WT']['paper_peak'],1,4)
    gain = targets['B','WT']['paper_peak']/simulate('B')
    scenarios.extend([('volume_B_fit',1,vol_b,.3,1),('observation_B_fit',1,1,.3,gain)])
    rows, scores = [], []
    for label,scale,volume,duration,gain in scenarios:
        for panel,acute in [('B',False),('C',False),('D',False),('D',True)]:
            group = []
            for g in GENOTYPES:
                baseline,peak,rise,half = simulate(panel,g,scale,volume,duration,acute,True)
                obs = targets[panel,g]
                error = gain*peak-obs['paper_peak']
                excess = gain*(peak-baseline)
                group.append(dict(scenario=label,panel=panel,acute_km=acute,genotype=g,drive_scale=scale,
                    Ve_Vc=volume,duration_s=duration,observation_gain=gain,**obs,
                    model_baseline=gain*baseline,model_peak=gain*peak,model_excess=excess,
                    peak_error_uM=error,peak_error_px=error/obs['paper_uM_per_px'],
                    excess_error_uM=excess-(obs['paper_peak']-obs['paper_baseline_uM']),
                    model_peak_s=rise,model_decay_s=half,rise_axis_over_s=obs['rise_axis']/rise,
                    decay_axis_over_s=obs['decay_axis']/half if half>0 else np.nan))
            rows.extend(group)
            peaks = {r['genotype']:r['model_peak'] for r in group}
            scores.append(dict(scenario=label,panel=panel,acute_km=acute,
                order='>'.join(sorted(peaks,key=peaks.get,reverse=True)),
                WT_above_TG_and_HET=peaks['WT']>max(peaks['TG'],peaks['HET']),
                rmse_uM=np.sqrt(np.mean([r['peak_error_uM']**2 for r in group]))))
    ratios = []
    for row in [r for r in rows if r['panel']=='B']:
        c = next(r for r in rows if r['panel']=='C' and r['genotype']==row['genotype']
                 and r['scenario']==row['scenario'])
        ratios.append(dict(scenario=row['scenario'],genotype=row['genotype'],
                           model=row['model_peak']/c['model_peak'],paper=row['paper_peak']/c['paper_peak']))
    # Log-Jacobian with per-observable scaling. Observation gain column is exactly one.
    jac = []
    for panel in ('B','C'):
        for g in GENOTYPES:
            def peak(ds,dv):
                return np.log(simulate(panel,g,shared*np.exp(ds),np.exp(dv)))
            h=.01
            jac.append(dict(panel=panel,genotype=g,drive=(peak(h,0)-peak(-h,0))/(2*h),
                            volume=(peak(0,h)-peak(0,-h))/(2*h),gain=1))
    save('figure7_peaks.csv',rows)
    save('figure7_scores.csv',scores)
    save('figure7_ratios.csv',ratios)
    save('figure7_fit_pixel.csv',bounds)
    save('figure7_jacobian.csv',jac)
    print('Panel fits',fits,'shared',shared,'volume only B',vol_b,'observation gain B',gain)
    for subset in ([r for r in jac if r['genotype']=='WT'],jac):
        matrix=np.array([[r['drive'],r['volume'],1] for r in subset])
        print('log peak Jacobian',matrix.shape,'singular values',np.linalg.svd(matrix,compute_uv=False))


if __name__ == '__main__':
    run()
