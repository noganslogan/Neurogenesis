"""Check printed landmarks for previously used experimental constraints."""
import hashlib, json, re
from pathlib import Path
import requests
from bs4 import BeautifulSoup
D = Path(__file__).resolve().parent
URL = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search'
DOI = dict(Q1='10.1016/0006-8993(90)91474-U', Q2='10.1016/j.jneumeth.2004.02.022',
           Q4='10.1152/jn.1991.65.2.264', J98='10.1073/pnas.95.7.4029')
def main():
    raw = D/'raw'
    raw.mkdir(exist_ok=True)
    for k, doi in DOI.items():
        r = requests.get(URL, params={'query':f'DOI:"{doi}"','format':'json','resultType':'core'},timeout=40)
        r.raise_for_status()
        study, = r.json()['resultList']['result']
        assert study['doi'].lower()==doi.lower()
        txt = BeautifulSoup(study['abstractText'],'html.parser').get_text(' ',strip=True)
        (raw/(k+'.txt')).write_text(txt)
        print(k, study.get('title'), study['pmid'],study.get('license','license unspecified'),hashlib.sha256(txt.encode()).hexdigest())
        if k=='J98':
            r = requests.get('https://pmc.ncbi.nlm.nih.gov/articles/PMC19957/', timeout=40)
            r.raise_for_status()
            (raw/'J98.html').write_bytes(r.content)
            txt = ' '.join(BeautifulSoup(r.content,'html.parser').stripped_strings)
            print(k, 'html',hashlib.sha256(r.content).hexdigest())
        for v in dict(Q1=['39.5','7.5'],Q2=['60','6.5'],Q4=['0.21','0.18','0.24'],J98=['6.95','12.2','34.5','0.51'])[k]:
            assert v in txt, (k,v)
if __name__=='__main__':
    main()
