"""Optional Dryad v5 retrieval. Verify published sizes and digests before ZIP inventory."""
import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
import requests

HOME=Path(__file__).resolve().parent
files=json.loads((HOME/'metadata/dryad_files.json').read_text())['_embedded']['stash:files']


def verify(path,item):
    if path.stat().st_size!=item['size']:
        raise ValueError(f'Size mismatch: {path}')
    with path.open('rb') as fp:
        if hashlib.file_digest(fp,'sha256').hexdigest()!=item['digest']:
            raise ValueError(f'Digest mismatch: {path}')
    if path.suffix=='.zip':
        with zipfile.ZipFile(path) as z:
            print(path.name,len(z.infolist()),'members, first names',z.namelist()[:5])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--file',choices=[x['path'] for x in files])
    a=parser.parse_args()
    a.folder.mkdir(exist_ok=True,parents=True)
    for item in files:
        if a.file and item['path']!=a.file:
            continue
        dest=a.folder/Path(item['path']).name
        if a.fetch and not dest.exists():
            url='https://datadryad.org'+item['_links']['stash:download']['href']
            with requests.get(url,stream=True,timeout=90) as r:
                r.raise_for_status()
                if shutil.disk_usage(a.folder).free<=item['size']:
                    raise OSError('Insufficient disk space for '+dest.name)
                tmp=dest.with_suffix('.partial')
                with tmp.open('xb') as f:
                    for chunk in r.iter_content(1024*1024):
                        f.write(chunk)
                if tmp.stat().st_size!=item['size']:
                    raise ValueError('Unexpected size or login response')
                verify(tmp,item)
                tmp.rename(dest)
        verify(dest,item)
        print(dest.name,'verified')


if __name__=='__main__':
    main()
