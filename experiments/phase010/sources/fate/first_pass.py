"""Post hoc steady-state fates under the Phase 0.9 Split law. No parameter fit."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import numpy as np

HERE = Path(__file__).resolve().parent


def first_pass(flux, fraction):
    # Four transient pools. Terminal products are released DA, released NE,
    # DA loss before conversion, and NE loss after conversion.
    j = flux
    da_in = j['aadc_n'] + fraction*j['net_da']
    ne_in = j['net_ne'] + j['dbh']
    ld = da_in - j['dbh'] - j['rel_cross']
    ln = ne_in - j['rel_ne']
    assert abs(ld + ln + (1-fraction)*j['net_da'] - j['loss_n']) < 1e-8
    q = np.array([[0, j['load_da'],0,0],
                  [j['leak_da'],0,0,j['dbh']],
                  [0,0,0,j['load_ne']],
                  [0,0,j['leak_ne'],0]])
    b = np.array([[0,0,ld,0],
                  [j['rel_cross'],0,0,0],
                  [0,0,0,ln],
                  [0,j['rel_ne'],0,0]])
    outgoing = q.sum(axis=1) + b.sum(axis=1)
    assert np.allclose(outgoing, q.sum(axis=0) + [da_in,0,j['net_ne'],0],atol=1e-8,rtol=0)
    assert np.min(b)>=0
    probabilities = np.linalg.solve(np.diag(outgoing)-q, b)
    assert np.min(probabilities)>=0 and np.max(abs(probabilities.sum(axis=1)-1))<1e-12
    rd,rn,losd,losn = fraction * probabilities[0]
    assert abs(rd-fraction*j['rel_cross']/da_in)<1e-10
    assert abs(rn+losn-fraction*j['dbh']/da_in)<1e-10
    assert abs(rn+rd+losn+losd-fraction)<1e-10
    return dict(diverted=1-fraction,DA_release=rd,DA_loss=losd,NE_release=rn,NE_loss=losn,
                converted_total=rn+losn,release_from_vesicular_NE=probabilities[3,1])


def main(root):
    p = root/'results/phase-0.9/fate'
    schema = json.loads((p/'schema.json').read_text())
    i = 3+len(schema['states'])
    rows = []
    for region in ['pfc','striatum']:
        for f in json.loads((p/(region+'.json')).read_text()):
            data = p/(region+f+'.npz')
            print(data.name,hashlib.sha256(data.read_bytes()).hexdigest())
            with np.load(data,allow_pickle=False) as a:
                x = a['wt'][0]
            assert tuple(x[:3]) == (0,25,25)
            j = dict(zip(schema['flux'],x[i:i+len(schema['flux'])]))
            # Stored t=0 samples have resting state, stimulated release rates.
            for k in ['rel_cross','rel_ne','rel_d']:
                j[k] /= 25
            rows.append(dict(region=region,f=f,**first_pass(j,float(f))))
    with (HERE/'first_pass.csv').open('w',newline='') as stream:
        w = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows),'stationary cases passed mass, probability and independent flux checks')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parent.parent.parent.parent)
    main(parser.parse_args().root)
