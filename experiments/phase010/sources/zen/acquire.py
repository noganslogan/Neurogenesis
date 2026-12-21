"""Reconstruct linked primary-paper summary data. Python 3.10+, standard library only."""
import csv, json, hashlib, re, argparse
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent
RAW = ROOT / 'raw'
RAW.mkdir(exist_ok=True)
pmc = 'https://pmc-oa-opendata.s3.amazonaws.com/'
cdn = 'https://cdn.ncbi.nlm.nih.gov/pmc/blobs/a16f/11632670/'
dc = 'https://api.datacite.org/dois/'
urls = {
    'oa2': 'https://api.openaire.eu/graph/v2/researchProducts?search=10630239',
    'drydc': dc + '10.5061/dryad.sf7m0cgcn',
    '20255735.json': dc + '10.5281/zenodo.20255735',
    'aws': pmc+'PMC13533832.1/PMC13533832.1.xml',
    'wxml': pmc+'PMC11632670.1/PMC11632670.1.xml',
    'nihms-2027372-f0001.jpg': cdn+'1ee3a594fba8/nihms-2027372-f0001.jpg',
    'nihms-2027372-f0002.jpg': cdn+'98bb31327971/nihms-2027372-f0002.jpg',
}
def write(fn, header, rows):
    with (ROOT/fn).open('w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(header.split(','))
        w.writerows(rows)

def digest(buf):
    return hashlib.sha256(buf).hexdigest()

def deposits():
    """Retry original repositories. Quarantine unaudited workbooks, never ingest them silently."""
    log = []
    for rec in ('10630239','20255735','dryad.sf7m0cgcn'):
        dry = rec.startswith('dryad')
        url = ('https://datadryad.org/api/v2/datasets/doi:10.5061%2F'+rec+'/download'
               if dry else 'https://zenodo.org/api/records/'+rec)
        try:
            with urlopen(url, timeout=40) as resp:
                data = resp.read(100_000_001)
            if len(data)>100_000_000:
                raise ValueError("archive exceeds 100 MB")
            if dry:
                if not data.startswith(b'PK'):
                    raise ValueError("expected ZIP")
                (RAW/(rec+'.zip')).write_bytes(data)
            else:
                meta=json.loads(data)
                assert str(meta['id'])==rec
                (RAW/(rec+'.json.meta')).write_bytes(data)
                for f in meta['files']:
                    if f['size']>100_000_000:
                        continue
                    target=f['links']['self']
                    assert target.startswith('https://zenodo.org/')
                    with urlopen(target,timeout=60) as r:
                        b=r.read(f['size']+1)
                    assert len(b)==f['size']
                    algorithm,checksum=f['checksum'].split(':')
                    assert hashlib.new(algorithm,b).hexdigest()==checksum
                    (RAW/(rec+'-'+Path(f['key']).name)).write_bytes(b)
                    log.append([rec,target,'downloaded, pending review',digest(b)])
            log.append([rec,url,'downloaded, pending review',digest(data)])
        except HTTPError as e:
            log.append([rec,url,e.code,''])
        except Exception as e:
            log.append([rec,url,str(e),''])
    write('deposit_attempts.csv','record,url,status,sha256',log)

def load():
    lock = json.loads((ROOT/'fingerprints.json').read_text())
    for name,url in urls.items():
        path = RAW/name
        if not path.exists():
            with urlopen(url, timeout=45) as r:
                data = r.read()
            path.write_bytes(data)
        expected=lock[name]
        if digest(path.read_bytes()) != expected:
            if name in ('oa2','drydc','20255735.json'):
                print('Metadata changed, checking pivotal fields:',name)
            else:
                raise RuntimeError('Source changed, recheck extraction: '+name)
    op = json.loads((RAW/'oa2').read_text())
    d = next(x for x in op['results'] if 'oai:zenodo.org:10630239' in x['originalIds'])
    assert '10.5061/dryad.sf7m0cgcn' in d['originalIds']
    assert any('https://zenodo.org/records/10630239' in x.get('urls',[]) and
               x.get('license')=='CC 0' for x in d['instances'])
    da = json.loads((RAW/'drydc').read_text())['data']['attributes']
    assert da['rightsList'][0]['rightsIdentifier']=='cc0-1.0'
    assert '10.1111/ejn.16495' in [x['relatedIdentifier'] for x in da['relatedIdentifiers']]
    lo = json.loads((RAW/'20255735.json').read_text())['data']['attributes']
    assert lo['rightsList'][0]['rightsIdentifier']=='cc-by-4.0'
    assert '10.5281/zenodo.20255734' in [x['relatedIdentifier'] for x in lo['relatedIdentifiers']]
    assert '10.5061/dryad.sf7m0cgcn' in (RAW/'wxml').read_text()
    assert '10.5281/zenodo.20255734' in (RAW/'aws').read_text()
    assert '10.1038/s41593-026-02379-w' in (RAW/'aws').read_text()
    assert '10.1111/ejn.16495' in (RAW/'wxml').read_text()
    print('Verified metadata, rights, article identifiers and reviewed file checksums.')

def kuiper():
    # Table 6. Means of within-preparation ratios, not ratios of plotted means.
    ratios = []
    sexed=True
    for tr in ET.parse(RAW/'wxml').findall(".//table-wrap[@id='T6']//tr"):
        row = [''.join(c.itertext()).strip() for c in tr]
        if row[0] in ('Mouse','Rat'):
            species=row[0]
        elif row[0]=='Subregion comparison':
            sexed=False
        elif row[0] in ('Female','Male','dlCPu','vmCPu','core','lshell','mshell'):
            sex = row[0] if sexed else 'pooled'
            area = row[int(sexed)]
            mean,sem=row[1+int(sexed)].split(' ± ')
            ratios.append([species,area,sex,mean,sem])
    assert len(ratios)==30 and len({tuple(x[:3]) for x in ratios})==30
    write('kuiper_table6.csv','species,region,sex,evoked_DA_over_Vmax_s,SEM_s',ratios)
    # Figures 1 and 2, a and b. Manual reading of top of bar outline, pixel y from top.
    # [y0, yMax, axisMax, yBar...], male then female by region. Retain pixel anchors.
    rows=[]
    for species,figure,peak,vmax in (
        ('Mouse',1,(563,193,5,[456,441,430,464,455,487,521,519,545,519]),
                   (564,193,10,[488,437,464,447,495,485,517,495,544,519])),
        ('Rat',2,(561,202,2.5,[456,486,423,452,428,485,491,495,529,540]),
                 (560,201,5,[413,397,413,419,430,452,477,450,514,504]))):
        for i,region in enumerate(['dlCPu','vmCPu','core','lshell','mshell']):
            for j,sex in enumerate(['Male','Female']):
                row=[species,region,sex,figure]
                for y0,ymax,maximum,tops in (peak,vmax):
                    y=tops[2*i+j]
                    assert ymax<y<y0
                    row.extend([round(maximum*(y0-y)/(y0-ymax),2),y0,ymax,maximum,y])
                rows.append(row)
    write('kuiper_figures.csv','species,region,sex,figure,evoked_peak_uM_approx,a_zero_px,a_max_px,a_axis_max,a_bar_px,Vmax_uM_per_s_approx,b_zero_px,b_max_px,b_axis_max,b_bar_px',rows)

def lopez():
    fulltext=' '.join(''.join(p.itertext()) for p in ET.parse(RAW/'aws').findall('.//body//p'))
    rows=[]
    for fig,endpoint,pattern,unit in [
        ('1c','NET+ pixels M1 / dorsal striatum',r'~(\d+) times more norepinephrine innervation','fold'),
        ('1d','RFP+ pixels dorsal striatum / M1',r'~(\d+) times denser in striatum','fold'),
        ('1g,h','M1 GRABNE peak 20 stimuli (20 Hz) / 1',r'peak amplitude approximately (five) times','fold'),
        ('2f–h','dorsal striatum nLightG RIM cKO DA reduction',r'~(\d+)% reduced nLightG','%'),
        ('3l–o','M1 GRABDA LC lesion reduction',r'impaired by ~(\d+)% following','%'),
        ('ED10e–h','mPFC GRABNE LC lesion reduction',r'in mPFC are reduced by ~(\d+)%','%')]:
        n=re.search(pattern,fulltext).group(1)
        rows.append([fig,endpoint,5 if n=='five' else int(n),unit])
    write('lopez_summary.csv','figure,endpoint,approximate_value,unit',rows)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--deposits',action='store_true',help='retry source files separately')
    if p.parse_args().deposits:
        deposits()
    load()
    kuiper()
    lopez()
    print('Extracted 30 Table 6 entries, 20 figure summaries and six López observations.')
