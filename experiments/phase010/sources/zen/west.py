"""Check the archived Zenodo 10630239 v1 workbook and aggregate within each animal."""
import argparse
import csv
import hashlib
import math
import statistics
import sys
from collections import defaultdict, Counter
from pathlib import Path

from openpyxl import load_workbook
from acquire import ROOT, write

SHA = '738bd335fbb03e03ad33d753d4560353e23ec38bfdd6ae00439bb783127a6580'
MD5 = '13ed7b31da872a32a799f677ccff4cfd'
WORKBOOK = 'evidence/validation/West2024-Mouse_Data.xlsx'


def main(repo):
    src = repo/WORKBOOK
    b = src.read_bytes()
    assert hashlib.sha256(b).hexdigest() == SHA and hashlib.md5(b).hexdigest() == MD5
    print(WORKBOOK, 'sha256', SHA)
    counts = Counter()
    slices = {}
    book = load_workbook(src, read_only=True, data_only=True)
    try:
        rows = book['Sheet1'].values
        headers = next(rows)
        idx = [headers.index(n) for n in [
            'Animal', 'Slice', 'Sex', 'Subregion', 'baseline uM', 'Baseline Vmax (nM/s)']]
        for row in rows:
            a, s, sex, r, peak, vmax = [row[i] for i in idx]
            key = (a, s, sex, r)
            counts[key] += 1
            assert slices.setdefault(key, (peak, vmax)) == (peak, vmax), key
    finally:
        book.close()
    assert len(slices) == 240 and set(counts.values()) == {15}
    animal = defaultdict(list)
    for (a, s, sex, r), (peak, vmax) in sorted(slices.items()):
        if (peak, vmax) == ('NA', 'NA'):
            continue
        assert math.isfinite(peak) and math.isfinite(vmax) and peak > 0 and vmax > 0
        animal[(sex, r, a)].append((peak, vmax / 1000))
    print(sum(counts.values()), 'rows,', len(slices), 'placements,', sum(map(len,animal.values())), 'paired usable')
    obs = []
    groups = defaultdict(list)
    with (repo/'results/phase-0.1/validation/animal_predictions.csv').open() as fp:
        prev = {(r['sex'],r['region'],r['animal']):r for r in csv.DictReader(fp)}
    assert set(prev) == set(animal)
    for (sex, r, a), pairs in sorted(animal.items()):
        peak, vmax = map(statistics.mean, zip(*pairs))
        old = prev[sex,r,a]
        assert int(old['n_slices']) == len(pairs)
        assert math.isclose(vmax, float(old['observed_mean_uM_s']), abs_tol=1e-12, rel_tol=0)
        obs.append((a,sex,r,len(pairs),vmax,peak))
        groups[sex,r].append((peak, vmax))
    write('west_animals.csv', 'animal,sex,region,n_slices,observed_mean_uM_s,evoked_peak_uM',obs)
    print(len(obs), 'animal-region means reproduced from v1 within 1e-12 uM/s of Phase 0.1')
    sys.path.insert(0,str(repo))
    from neurogenesis_ca import CoupledCatecholamineModel
    m = CoupledCatecholamineModel('striatum')
    pred = m.dat / (m.E*3600)
    print('Model capacity in extracellular volume per second',pred,'uM/s, DAT Km',m.dp.dat_k,'uM')
    stats = []
    for (sex, r), pairs in sorted(groups.items()):
        peaks, vmaxes = zip(*pairs)
        med = statistics.median(vmaxes)
        stats.append([sex,r,len(pairs),statistics.mean(peaks),statistics.median(peaks),
                      statistics.mean(vmaxes),med,min(vmaxes),max(vmaxes),pred,pred/med,
                      pred/m.dp.dat_k,med/0.160])
        if r=='dlCPu':
            print(sex, r, len(pairs), 'peak median uM', statistics.median(peaks),
                  'Vmax median uM/s',med, 'model/median',pred/med)
    write('west_summary.csv',
          'sex,region,n_animals,mean_peak_uM,median_peak_uM,mean_Vmax_uM_s,median_Vmax_uM_s,min_Vmax_uM_s,max_Vmax_uM_s,CA_R0_generic_striatum_DAT_uM_s,model_over_median,model_Vmax_Km_per_s,observed_median_Vmax_fixed_Km_per_s',
          stats)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,default=next((d for d in ROOT.parents if (d/WORKBOOK).exists()), Path.cwd()))
    main(p.parse_args().repo.resolve())
