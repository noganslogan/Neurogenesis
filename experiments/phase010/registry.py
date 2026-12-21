"""Assemble a single source registry with explicit study-level allocation."""
import csv
import sys
from pathlib import Path

SOURCES=Path(__file__).resolve().parent/'sources'
REQUESTS=['WEST24','WANG25','DANDI1950','HANSEN22','LOPEZ26','AHBA13']
SPLIT={'PAN95':'calibration', 'ENG06':'external transfer', 'SAM96':'descriptive reserve',
       'J98':'prior overlap','WEST24':'prior overlap','KUIP24':'same study as WEST24',
       **{k:'post hoc geometry' for k in ['AN3627435','AN3359247','AN2464617','AN2116602']},
       'ZHU16':'post hoc kinetic sensitivity','PMID36170295':'affinity stress',
       **{k:'prior inputs' for k in ['Q1','Q2','PMID11784783','Q4','LOPEZ26']}}
def assemble():
    rows=[]
    for file in sorted(SOURCES.glob('*/registry.csv')):
        group=file.parent.name
        with file.open(encoding='utf8') as f:
            for r in csv.DictReader(f):
                assert len(r)==14 and all(r.values()),r
                key=r['id']
                path=r.pop('source_file')
                if group=='anatomy':
                    path='anatomy/geometry.csv'
                if group=='evoked':
                    path='evoked/measurements.csv'
                assert all((SOURCES/name).is_file() for name in path.split(' and '))
                rows.append(dict(id=key,allocation=SPLIT.get(key,'context'),
                    requested='yes' if key in REQUESTS else 'no',module=group,
                    **{k:v for k,v in r.items() if k!='id'},source_file=path,
                    methods=group+'/README.md'))
    assert len(set(r['id'] for r in rows))==len(rows)==45
    ids=REQUESTS+['PAN95','ENG06','J98','SAM96']
    assert set(ids).issubset({r['id'] for r in rows})
    return sorted(rows,key=lambda r:ids.index(r['id']) if r['id'] in ids else len(ids))

def main(out):
    rows=assemble()
    with out.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows),'records,',len(REQUESTS),'requested records. All evidence paths verified.')

if __name__=='__main__':
    main(Path(sys.argv[1]))
