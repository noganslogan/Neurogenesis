"""Verify literature landmarks, derive limited tracer ratios, read Phase 0.9 results."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
RAW = HERE / 'raw'
LOG = []
FIELDS = 'id,url,access,license,publication,species,region,preparation,units,numerical_evidence,limitations,constraints,role,source_file'.split(',')


def read(name):
    with (HERE/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write(name, records, keys=None):
    with (HERE/name).open('w',encoding='utf-8',newline='') as f:
        w = csv.DictWriter(f,fieldnames=keys or list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def fetch(name, url, download):
    path = RAW / name
    if download and not path.exists():
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        if name.endswith('.json'):
            path.write_text(json.dumps(r.json()))
        else:
            path.write_bytes(r.content)
    data = path.read_bytes()
    LOG.append(dict(file=name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),url=url))
    return data


def text(html):
    return ' '.join(BeautifulSoup(html,'html.parser').get_text().split())


def examine(download):
    if download:
        RAW.mkdir(exist_ok=True)
    studies = {}
    for r in read('search.tsv'):
        if r['key'] not in ['e','h','l','u']:
            continue
        url = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?' + urlencode(dict(
            query=r['query'], format='json',resultType='core',pageSize=r['page_size']))
        data = json.loads(fetch(r['key']+'.json',url,download))
        for st in data['resultList']['result']:
            studies[st['id']] = st
    out = []
    for r in read('evidence.tsv'):
        pmid = r.pop('pmid')
        st = studies[pmid]
        assert pmid == st['pmid']
        article = text(st['abstractText'])
        url = 'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'
        access = 'Europe PMC MED abstract only'
        if st.get('pmcid'):
            url = 'https://pmc.ncbi.nlm.nih.gov/articles/'+st['pmcid']+'/'
            html = fetch(pmid+'.htm',url,download).decode('utf8')
            if pmid=='836996':
                access = 'Europe PMC abstract and scanned PMC article, Fig 1b'
                src = re.search(r'https://cdn.ncbi.nlm.nih.gov/pmc/blobs/[^"]+/brjpharm00497-0164.png',html)
                fig = fetch('figure1.png',src.group(),download)
                assert hashlib.sha256(fig).hexdigest()=='a37e47a6f53656a022f9d90a69839aeb12fd6f7ccfd63a5e1594bca0c4133333', 'Scan changed, check pixel coordinates'
            else:
                access = 'Full PMC article'
                soup = BeautifulSoup(html,'html.parser')
                article = ' '.join(' '.join(t.get_text().split()) for t in soup.select('h1,h2,h3,p,tr'))
                if pmid=='36170295':
                    verify_net(soup)
        markers = r.pop('verify').split('|')
        assert all(m in article for m in markers), (pmid, [m for m in markers if m not in article])
        citation = f"{st['authorString']} {st['pubYear']}. {text(st['title'])} DOI {st['doi']} PMID {pmid}"
        out.append(dict(id='PMID'+pmid,url=url,access=access,publication=citation,**r,
                        source_file='fate/evidence.tsv'))
        print(pmid,st['doi'],len(markers),'text checks passed')
    write('registry.csv',out,FIELDS)
    write('downloads.csv',LOG)


def verify_net(soup):
    table = [[' '.join(cell.text.split()) for cell in t.select('th,td')] for t in soup.find('table').select('tr')]
    assert 'WT hNET' in table[0]
    records = []
    for i, chemical, default in [(1,'DA',0.06),(4,'NE',0.0395)]:
        assert chemical in table[i][0]
        vm, vmse = map(float,table[i+1][1].split(' ± '))
        km, kmse = map(float,table[i+2][1].split(' ± '))
        assert 'μM' in table[i+2][0] and 'fmol/min' in table[i+1][0]
        records.append(dict(substrate=chemical,Km_uM=km,SEM_uM=kmse,Km_nM=round(1000*km),
                            Vmax_fmol_min_per_million=vm,Vmax_SEM=vmse,
                            CA_R0_default_uM=default,assay_over_default=km/default))
    write('net.csv',records)


def conversions():
    # Manual marker centers from PMC1667704 page 160, Fig 1b. Linear y, +down.
    pts = [('control',544,156),('MMI 20 mg/kg',542,260),('MMI 40 mg/kg',543,317)]
    write('tracer.csv',[dict(pmid=836996,pretreatment_h=2,group=cond,x=x,y=y,
        labelled_NE_nCi_g=round((406-y)*100/(406-122),1),
        relative_to_control=round((406-y)/(406-156),3)) for cond,x,y in pts])
    print('Pituitary retained total radioactivity fractions, NE',0.92*0.30,'DA',0.92*0.70)
    print('Devoto 2015 lesion/control basal DA (dialysate)',3.22/1.5)


def prior(base):
    records = []
    for region in ('pfc','striatum'):
        f = base/'results/phase-0.9/fate'/(region+'.json')
        print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
        for frac, case in json.loads(f.read_text()).items():
            wt, low = case['wt'], case['low']
            d, n = (low[k]/wt[k] for k in ['late_d','late_n'])
            records.append(dict(region=region,f=frac,model_origin_NE=wt['source'][1],
                DA_rest_nM=1000*wt['ed'],NE_rest_nM=1000*wt['en'],half_TH_late_DA=d,
                half_TH_late_NE=n,NE_minus_DA=n-d,positive_H6=n-d>=0.10))
    write('phase09.csv',records)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--fetch',action='store_true',help='download missing sources into raw/')
    p.add_argument('--root',type=Path,default=HERE.parent.parent.parent.parent,help='Neurogenesis checkout')
    args = p.parse_args()
    examine(args.fetch)
    conversions()
    prior(args.root)
