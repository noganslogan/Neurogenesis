"""Re-fetch pinned files. Existing files are verified and never overwritten."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hashlib import sha256
from time import sleep
import csv, json
import argparse
import requests

HOME = Path(__file__).resolve().parent
RAW = HOME/'raw'

def entries():
    with (HOME/'manifest.csv').open() as fp:
        return list(csv.DictReader(fp))

def verify():
    for r in entries():
        f = (HOME/"metadata" if r["file"].startswith("dryad") else RAW)/r["file"]
        if not f.exists() or sha256(f.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError(f'Absent or changed file: {f}. Run acquire.py or review the snapshot.')

def fetch(r):
    f = (HOME/"metadata" if r["file"].startswith("dryad") else RAW)/r["file"]
    if f.exists(): return
    for attempt in range(3):
        try:
            res = requests.get(r['url'],timeout=90)
            res.raise_for_status()
            data = res.content
            if r["file"] == 'dryad.json':
                x=res.json()
                out={k:x[k] for k in ('identifier','title','storageSize','relatedWorks','versionNumber','curationStatus','license')}
                data=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
            if sha256(data).hexdigest()!=r['sha256']:
                raise ValueError('Source changed: '+r['url'])
            f.write_bytes(data)
            return
        except requests.RequestException:
            if attempt==2: raise
            sleep(2**attempt)

def probe():
    for i in [3737773,3737774,3737776,3737882]:
        url = f'https://datadryad.org/api/v2/files/{i}/download'
        with requests.get(url,headers={'Range':'bytes=0-255'},stream=True,timeout=30) as r:
            print(url, r.status_code)
    # The landing page changes with session and time. Inspect it without caching cookies.
    res=requests.get('https://doi.org/10.5061/dryad.h44j0zpwk',timeout=30)
    print('Dryad DOI',res.status_code, 'cellf' in res.text, 'must be logged in' in res.text.lower())

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--probe-dryad',action='store_true',help='Refresh anonymous download status')
    args=parser.parse_args()
    RAW.mkdir(exist_ok=True)
    (HOME/"metadata").mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch,entries()))
    verify()
    print('Verified',len(entries()),'SHA256 values including the selected Dryad metadata fields')
    if args.probe_dryad: probe()
