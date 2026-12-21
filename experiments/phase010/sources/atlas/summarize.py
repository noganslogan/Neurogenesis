"""Produce descriptive human atlas context from the two verified input extracts."""
import csv
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parent

def rows(name):
    with (BASE / name).open() as f:
        return list(csv.DictReader(f))

def save(name, entries):
    with (BASE/name).open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(entries[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(entries)

def main():
    inventory = rows('allen_inventory.csv')
    assert len(inventory)==6 and all(int(r['probes'])==73 for r in inventory)
    selected = sum(int(r['regional_samples']) for r in inventory)
    total = sum(int(r['all_samples']) for r in inventory)
    data = rows('allen_by_probe.csv')
    assert len(data)==5110
    print(total,'samples,',selected,'selected by anatomical acronym')
    result = []
    for acronym in sorted({r['acronym'] for r in data}):
        pool = [r for r in data if r['acronym']==acronym]
        for probe in sorted({r['probe'] for r in pool}):
            group = [r for r in pool if r['probe']==probe]
            assert len(group)==len({r['donor'] for r in group})
            n = sum(int(r['samples']) for r in group)
            p = sum(int(r['present']) for r in group)
            assert 0 <= p <= n
            med = median(float(r['median_log2_all']) for r in group)
            passing = [float(r['median_log2_present']) for r in group if r['median_log2_present']]
            result.append(dict(acronym=acronym, gene=group[0]['gene'], probe=probe, donors=len(group),
                               donors_present=len(passing), samples=n, present=p,
                               donor_median_log2=med, donor_median_log2_present=median(passing) if passing else ''))
    assert len(result) == 12*73 and sum(x['samples'] for x in result) == selected*73
    save("allen_region_probe.csv",result)
    for r in result:
        if (r['gene']=='SLC6A2' and r['acronym']=='LC') or (r['gene']=='SLC6A3' and r['acronym'] in ('Pu','SNC')):
            print(r)
    for r in rows('hansen_summary.csv'):
        print(r)

if __name__=='__main__':
    main()
