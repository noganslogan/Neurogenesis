"""Compute descriptive neural/optical summaries from the pinned sample. No fitting."""
import json
import h5py
import numpy as np
import pandas as pd
from scipy.io import loadmat
import xml.etree.ElementTree as ET
from acquire import RAW, HOME, verify, entries

def provenance():
    dryad=json.loads((HOME/'metadata/dryad.json').read_text())
    files=json.loads((HOME/'metadata/dryad_files.json').read_text())['_embedded']['stash:files']
    assert dryad['versionNumber']==5 and 'CC0-1.0' in dryad['license']
    assert any('sciadv.adr9916' in x['identifier'] for x in dryad['relatedWorks'])
    assert sum(x['size'] for x in files)==dryad['storageSize']
    d=json.loads((RAW/'dandi.json').read_text())
    assert d['license']==['spdx:CC-BY-4.0']
    assert any('s41586-026-11026-0' in x['url'] for x in d['relatedResource'])
    assets=[v for n in ['', '2', '3', '4'] for v in json.loads((RAW/f'assets{n}.json').read_text())['results']]
    assert len(assets)==len(set(v['asset_id'] for v in assets))==385
    selected={r['url'].split('/')[-3]:r for r in entries() if r['file'].endswith('.nwb')}
    zs={v['asset_id'] for v in assets if v['path'].startswith('sub-ZS') and v['path'].endswith('behavior+ecephys.nwb')}
    assert len(zs)==106 and set(selected)==zs|{'ca5f6833-4d68-48fb-89dc-528353eb17d1'}
    for v in assets:
        if v['asset_id'] in selected:
            assert v['size']==int(selected[v['asset_id']]['bytes'])
    print('DANDI',len(selected),'NWB of',len(assets),'assets. Dryad',len(files),'metadata entries, ZIPs excluded.')

def spikes():
    rows = []
    for f in sorted(RAW.glob('sub-ZS*_behavior+ecephys.nwb')):
        with h5py.File(f) as h:
            u = h['units']
            subj = h['general/subject/subject_id'][()].decode()
            assert h['general/subject/sex'][()]==b'M' and h['general/subject/genotype'][()]==b'Dbh-Cre-KI/wt'
            trials = h['intervals/trials']
            t = trials['goCue_start_time'][:]
            use = ((trials['trial_type'][:] == b'CSplus') & (trials['laser_on_trial'][:] == 0)
                   & (t - .5 >= trials['start_time'][:]) & (t + .5 <= trials['stop_time'][:]))
            cues = t[use]
            assert np.isfinite(cues).all() and len(cues)
            start = 0
            for j, stop in enumerate(u['spike_times_index'][:]):
                x = u['spike_times'][start:stop]
                start = stop
                assert np.isfinite(x).all() and np.all(np.diff(x)>=0)
                b = np.searchsorted(x, cues[:,None] + [-.5, 0., .5])
                pre, post = np.diff(b, axis=1).mean(axis=0) / .5
                rows.append(dict(session=f.name, subject=subj, unit=u['unit_id'][j].decode(),
                                 tagged=bool(u['opto_tagged_midbar'][j]), qc=bool(u['default_qc'][j]),
                                 real=bool(u['if_real_unit'][j]), label=u['decoder_label'][j].decode(),
                                 n_spikes=len(x), n_cues=len(cues), rate_Hz=u['firing_rate'][j],
                                 pre_Hz=pre, post_Hz=post, change_Hz=post-pre))
            assert start == len(u['spike_times'])
    df = pd.DataFrame(rows)
    assert df.session.nunique()==106
    df['include'] = df.tagged & df.qc & df.real & (df.label=='sua')
    df.to_csv(HOME/'units.csv',index=False,float_format='%.9g')
    a = df[df.include]
    cols=['rate_Hz','pre_Hz','post_Hz','change_Hz']
    by_session = a.groupby(['subject','session'])[cols].median()
    mouse = by_session.groupby('subject').median()
    mouse['sessions'] = by_session.groupby('subject').size()
    mouse.to_csv(HOME/'mice.csv',float_format='%.9g')
    print('Units qualified',len(a),'of',len(df),'sessions represented',mouse.sessions.sum())
    print('Whole-record rate zero despite spikes',len(df[(df.rate_Hz==0)&(df.n_spikes>0)]))
    print(a[cols].describe(),mouse,mouse[cols].median(),sep='\n')

def photometry():
    with h5py.File(RAW/'fib.nwb') as h:
        out = []
        for key in ['G_PL-L','Iso_PL-L','G_PL-L_tri-exp_mc']:
            s = h['acquisition/'+key]
            x = s['data'][:]
            t = s['timestamps'][:]
            assert s['data'].attrs['unit']=='a.u.' and len(x)==len(t)
            out.append(dict(channel=key, unit='a.u.', n=len(x), n_finite=np.isfinite(x).sum(),
                             median_dt_s=np.median(np.diff(t)), lo=np.nanmin(x),
                             median=np.nanmedian(x), hi=np.nanmax(x)))
        pd.DataFrame(out).to_csv(HOME/'photometry.csv',index=False,float_format='%.9g')

def optical():
    rows = []
    half = round(60*30.03)
    for p in sorted(RAW.glob('*.mat')):
        d = loadmat(p,simplify_cells=True)
        y = pd.Series(d['cellf'],dtype=float)
        assert np.isfinite(y).all() and np.sum(d['bw']) == 64
        # Use only complete centered windows, treating frames as contiguous.
        base = y.rolling(2*half+1,center=True).quantile(.1)
        assert (base.dropna()>0).all()
        dff = (y/base-1).dropna()
        rows.append(dict(file=p.name, n=len(y), raw_min=y.min(), raw_median=y.median(),
                         raw_max=y.max(), finite_neuropil=np.isfinite(d['neuropilf']).sum(),
                         n_centered=len(dff), dff_p10=dff.quantile(.1), dff_p50=dff.median(),
                         dff_p90=dff.quantile(.9)))
    assert len(rows)==10
    pd.DataFrame(rows).to_csv(HOME/'optical.csv',index=False,float_format='%.9g')
    
if __name__=='__main__':
    verify()
    provenance()
    for f,doi in [('wang.xml','10.1126/sciadv.adr9916'),('su.xml','10.1038/s41586-026-11026-0')]:
        assert doi in [a.text for a in ET.parse(RAW/f).iter('article-id')]
    spikes()
    photometry()
    optical()
    for filename in ('optical.csv','photometry.csv'):
        print((HOME/filename).read_text())
