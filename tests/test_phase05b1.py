"""Verification of the phase-local input, directional bookkeeping and archived scores."""
import unittest
import numpy as np
import pandas as pd
from experiments.phase05b1 import engine as e
from experiments.phase05b1.screen import Arm, params, recovery

class LDopaAtlas(unittest.TestCase):
    def test_unmodified_rhs_and_input_units(self):
        y=e.WT.copy()
        y[6]*=10
        base=e.rates(y,e.BASE)
        np.testing.assert_array_equal(base[:9],e.derivative(0,y))
        supplied=e.rates(y,e.BASE,u=7.)
        np.testing.assert_allclose(supplied-base,[0,0,0,7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7],atol=1e-12)
        self.assertAlmostEqual(supplied[4:7].sum(), supplied[11]-sum(supplied[15:18]), places=10)

    def test_complete_block_stationary_face(self):
        p=params(Arm(0))
        y=e.steady(p)
        self.assertEqual(sum(y[3:8]),0.)
        self.assertLess(max(abs(np.array(e.derivative(0,y,p)))),1e-8)
        end,b,_=e.step(y,p,.3,900)
        self.assertEqual(b[0],0.)
        self.assertGreaterEqual(min(end),0.)

    def test_directional_budget_through_two_pulses(self):
        p=params(Arm(.5,.75))
        y=e.steady(p)
        st,b,g,*_=e.train(y,p,2,1,u=3)
        last=st[-1]; budget=dict(zip(e.BUDGET,b[-1]))
        self.assertGreater(budget["gross"],sum(g))
        self.assertAlmostEqual(last[3]-y[3],budget["TH"]+budget["external"]-budget["AADC"],places=9)
        self.assertAlmostEqual(last[5]-y[5],budget["loading"]-budget["leakage"]-budget["gross"],places=9)
        self.assertAlmostEqual(budget["external"],3*1.3/3600,places=12)
        self.assertAlmostEqual(last[:2].sum(),y[:2].sum(),places=9)

    def test_wt_pulse_against_reference(self):
        from neurogenesis.protocols import pulse
        p=e.BASE
        _,y=pulse(e.WT,p,900,recovery=.1,method="Radau")
        x,_,_=e.step(e.WT,p,.3,900)
        np.testing.assert_allclose(x,y[:,120],atol=2e-6,rtol=2e-8)

    def test_aadc_distinction(self):
        a=e.steady(params(Arm(variant="AADC_half")))
        b=e.steady(params(Arm(variant="AADC_double_Km")))
        self.assertGreater(a[3],2*e.WT[3])
        self.assertAlmostEqual(b[3],2*e.WT[3],places=7)
        np.testing.assert_allclose(a[4:7],e.WT[4:7],atol=2e-7)

    def test_one_sided_target_and_zero_excursion(self):
        p=params(Arm(.25))
        y=e.WT.copy()
        f=e.rates(y,p,target=True)
        self.assertAlmostEqual(f[3],0.,places=10)
        self.assertGreater(f[-1],0.)
        y[3]*=2
        self.assertEqual(e.rates(y,p,target=True)[-1],0.)
        _,times=recovery(e.WT,e.BASE,e.WT,0.,False)
        self.assertTrue(np.isnan(times["own_t90_s"]))

    def test_archived_primary_coverage_and_scoring(self):
        a=pd.read_csv(e.OUT/"phenotype_atlas.csv")
        a=a[a.record_class=="primary"]
        iso=a[(a.variant=="native")&(a.dat==1)&a.th.isin(e.CAP)]
        self.assertEqual(len(iso),13*2*3*9)
        self.assertEqual(len(pd.read_csv(e.OUT/"factorial_equilibria.csv")),42)
        cases=iso.query("n==1000 and initial=='equilibrated' and th<1 and near_rest_initial")
        self.assertEqual(len(cases),6)
        self.assertGreater(cases.vda_after_15min_ratio.min(),.92)
        self.assertLess(a[["DA_balance_error","V_balance_error","L_balance_error"]].abs().to_numpy().max(),1e-5)
        v=pd.read_csv(e.OUT/"hypothesis_verdicts.csv").set_index("hypothesis")
        self.assertEqual(set(v[v.verdict=="unsupported"].index),{"P3","P4","P8"})
