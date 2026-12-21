"""Verification of archived Phase 0.10 calculations and the evidence firewall."""
import csv
import json
from pathlib import Path
import unittest
import numpy as np

from experiments.phase010.run import TARGET, DEFAULT, Split, grid, strkey, design, inverse
from experiments.phase010.registry import assemble

ROOT=Path(__file__).resolve().parents[1]
RES=ROOT/'results/phase-0.10'
SRC=ROOT/'experiments/phase010/sources'

def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))

class Verification(unittest.TestCase):
    def test_role_boundaries(self):
        reg=assemble()
        self.assertEqual([r['id'] for r in reg if r['allocation']=='external transfer'],['ENG06'])
        self.assertEqual([r['id'] for r in reg if r['allocation']=='calibration'],['PAN95'])
        self.assertEqual(reg,rows(ROOT/'evidence/phase010/registry.csv'))
        obs=rows(SRC/'dialysis/measurements.csv')
        self.assertTrue(all(r['compartment']=='extracellular' or r['role']=='context' for r in obs))
        self.assertEqual([(r['id'],r['condition']) for r in obs if r['role']=='validation'],[('ENG06','Wistar')])
        self.assertTrue(all(r['allocation'] not in ['external transfer','calibration']
                            for r in reg if r['requested']=='yes'))

    def test_grid(self):
        self.assertEqual((len(set(grid())),len(set(map(strkey,grid())))),(72,36))
        self.assertEqual(grid()[0],DEFAULT)
        self.assertEqual(design('pfc',grid()[3])[-1]['kx'],.219)

    def test_inverse_root_and_replay(self):
        cfg,f,p=design('pfc',DEFAULT)
        m=Split(cfg,f,p)
        z=inverse(cfg,f,p,m.equilibrium())
        self.assertTrue(z['feasible_root'])
        mm=Split(cfg | dict(da_fraction=z['D'],ne_fraction=z['N']),f,p)
        self.assertEqual((m.dat,m.net),(mm.dat,mm.net))
        np.testing.assert_allclose(mm.equilibrium()[[11,8]],TARGET,rtol=1e-4,atol=0)

    def test_absolute_mass_budgets(self):
        for r in rows(RES/'scores/flux.csv'):
            sink=sum(float(r[k]) for k in ['net','dat','cat','escape'])
            self.assertAlmostEqual(float(r['sink']),sink)
            if r['state']=='rest':
                self.assertAlmostEqual(float(r['source']),sink)
            if r['state']=='target_fixed_release' and r['region']=='striatum' and r['analyte']=='DA':
                self.assertGreater(sink/float(r['source']),60)

    def test_hypotheses_from_raw(self):
        pairs=rows(RES/'scores/pairs.csv')
        self.assertEqual(len(pairs),126)
        for r in pairs:
            idx=int(r['index'])
            ext='_inverse' if r['panel']=='inverse' else ''
            sid=grid().index(strkey(grid()[idx]))
            with np.load(RES/f'raw/pfc{idx}{ext}.npz') as p, np.load(RES/f'raw/striatum{sid}.npz') as s:
                def peak(f):
                    return max(f['net'][:60,14])/max(f['wt'][:60,14])
                def late(arm,which=65):
                    y=p[arm]
                    i=np.searchsorted(y[:,0],599.99)
                    self.assertAlmostEqual(y[i,0],600)
                    return y[59,which]-y[i,which]
                values=[peak(p),peak(p)-peak(s),late('th',56)/late('wt',56)-late('th')/late('wt'),
                    late('dat')/late('wt')-late('off_dat')/late('off')]
                for name,obs,threshold in zip(['H5','H10','H6','H12'],values,[1.2,.2,.1,.1]):
                    self.assertAlmostEqual(obs,float(r[name]))
                    self.assertEqual(obs>=threshold,r[name+'_met']=='True')

    def test_scale_decisions(self):
        for r in rows(RES/'scores/pairs.csv'):
            da,ne=float(r['DA']),float(r['NE'])
            self.assertEqual(r['cal']=='True',1.19<=da<=4.76 and .795<=ne<=3.18)
            self.assertEqual(r['external']=='True',2.4<=da<=9.6)
            self.assertEqual(r['both_regions']=='True',r['cal']=='True' and 3.475<=float(r['str_DA'])<=13.9)

    def test_absorbing_outcomes(self):
        for r in rows(SRC/'fate/first_pass.csv'):
            self.assertAlmostEqual(sum(float(r[k]) for k in ('diverted','DA_release','DA_loss','NE_release','NE_loss')),1)
            self.assertAlmostEqual(float(r['NE_release'])+float(r['NE_loss']),float(r['converted_total']))
            self.assertLessEqual(float(r['converted_total']),float(r['f']))

    def test_west_aggregation(self):
        w=rows(SRC/'zen/west_animals.csv')
        self.assertEqual(len(w),60)
        self.assertEqual(sum(int(r['n_slices']) for r in w),205)

    def test_domain_and_solver(self):
        arms=rows(RES/'scores/arms.csv')
        self.assertEqual(len(arms),842)
        for r in arms:
            self.assertLess(float(r['residual']),1e-8)
            self.assertLessEqual(float(r['budget']),1e-7)
            self.assertGreaterEqual(float(r['minimum']),-1e-10)
        agree=rows(RES/'scores/agreement.csv')
        self.assertEqual(len(agree),3)
        self.assertLess(max(float(v) for r in agree for k,v in r.items() if k!='check' and v),1e-4)

    def test_anatomical_denominators(self):
        data=rows(RES/'anatomy/results.csv')
        self.assertEqual(len(data),12)
        g=rows(SRC/'anatomy/geometry.csv')
        for r in data:
            for j,k,carrier in [(0,'D','dat'),(1,'N','net')]:
                fraction=float(g[j]['density_per_um3'])*np.pi*float(g[j]['diameter_um'])**3/6
                self.assertAlmostEqual(float(r[k])*1.05,fraction)
                expected=float(r[k])/.01 if r['capacity_per']=='host' else 1
                self.assertAlmostEqual(float(r[carrier]),expected)
