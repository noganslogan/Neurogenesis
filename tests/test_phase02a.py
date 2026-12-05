import unittest

import numpy as np

from experiments.phase02a.h1 import bracket, effective, rhs, solve, spectral_abscissa, steady, wt_flux
from experiments.phase02a.recovery import recover
from experiments.phase02a.scenarios import roots
from neurogenesis.model import BASE, CDA, EDA, VDA, derivative, equilibrium, seed


class ExperimentalModelTests(unittest.TestCase):
    def test_zero_cost_is_reference_and_wt_anchor_is_fixed(self):
        y = seed()
        y[CDA] *= 3
        p = BASE._replace(leak=BASE.leak*1.2,fire=900)
        np.testing.assert_array_equal(rhs(0,y,p,0),derivative(0,y,p))
        self.assertIs(effective(y,p,0),p)
        wt = equilibrium()
        self.assertAlmostEqual(wt_flux(),BASE.loss_c*wt[CDA])
        for k in (.05, .5, 4):
            self.assertEqual(bracket(wt,BASE,k),1.)
            np.testing.assert_allclose(rhs(0,wt,BASE,k),0,atol=1e-8)

    def test_floor_low_flux_enhancement_mass_and_units(self):
        y = equilibrium()
        y[CDA] *= .5
        self.assertAlmostEqual(effective(y,BASE,2).mat_v,2*BASE.mat_v)
        for ratio in (0., .5, 1., 2., 5.):
            y[CDA] = wt_flux()/BASE.loss_c*ratio
            changed = np.subtract(rhs(0,y,BASE,2),derivative(0,y))
            self.assertAlmostEqual(changed[CDA]+changed[VDA],0,places=9)
            self.assertTrue(np.all(np.delete(changed,[CDA,VDA])==0))
            if ratio>1.5:
                self.assertEqual(effective(y,BASE,2).mat_v,0)

    def test_independent_scalar_equilibrium_and_convergence(self):
        p=BASE._replace(dat_v=1.5*BASE.dat_v)
        y=steady(p,.1)
        self.assertLess(min(np.max(abs(z-y)) for z in roots(p,.1)),1e-6)
        self.assertLess(spectral_abscissa(y,p,.1),0)
        t=np.linspace(0,.3/3600,81)
        for method in ('Radau','BDF'):
            sol=solve(y,t[-1],p._replace(fire=900),.1,method,t_eval=t)
            self.assertGreaterEqual(sol.y.min(),0)
            np.testing.assert_allclose(sol.y[0]+sol.y[1],360,atol=1e-9,rtol=0)
            if method=='Radau':
                reference=sol.y.copy()
            else:
                np.testing.assert_allclose(sol.y,reference,rtol=2e-7,atol=2e-8)

    def test_matched_storage_and_recovery_crossings(self):
        wt=equilibrium()
        p=BASE._replace(mat_v=2*BASE.mat_v,leak=2*(BASE.leak+BASE.fire)-BASE.fire)
        np.testing.assert_allclose(steady(p,0),wt,atol=1e-6,rtol=0)
        r=recover(wt,p,deficit=5)
        self.assertAlmostEqual(r['deficit_uM'],5)
        times=[r[f't{f}_h'] for f in (25,50,75,90)]
        self.assertTrue(np.all(np.diff(times)>0))
        # Compare the finite-time endpoint to an independent stiff integrator.
        initial=wt.copy()
        initial[VDA]-=5.
        check=solve(initial,24,p,0,'Radau').y[VDA,-1]
        self.assertAlmostEqual(r['at_24h_restored_uM'],check-initial[VDA],places=7)

    def test_caption_and_cross_panel_prediction(self):
        from experiments.phase02a.figure7 import simulate
        from scipy.optimize import brentq
        factor=brentq(lambda s:simulate('B',scale=s)-2.736111111111111,.5,.7)
        self.assertAlmostEqual(factor,.55894,places=4)
        self.assertLess(abs(simulate('C',scale=factor)-.13852459016393442),.0014)
        self.assertGreater(simulate('D','TG',factor),simulate('D','WT',factor))

