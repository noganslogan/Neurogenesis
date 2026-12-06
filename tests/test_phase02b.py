import unittest
import numpy as np
from experiments.phase02b.run import BASE, WT, measures, pulse
from experiments.phase02b.sur import reconstruct
from neurogenesis.checks import reduced_equilibrium
from neurogenesis.model import CDA,VDA,EDA,fluxes


class ReleaseDynamics(unittest.TestCase):
    def test_reference_balances_and_initial_slope(self):
        np.testing.assert_allclose(WT,reduced_equilibrium(),atol=1e-6,rtol=0)
        j=fluxes(WT)
        self.assertAlmostEqual(j['DAT'],BASE.dat_v*WT[EDA]/(BASE.dat_k+WT[EDA]))
        self.assertAlmostEqual(BASE.mat_v*WT[CDA]/(BASE.mat_k+WT[CDA]),(BASE.leak+BASE.fire)*WT[VDA],places=7)
        m=measures(pulse())
        self.assertAlmostEqual(m['initial_slope'],(900-BASE.fire)*WT[VDA]/3600)

    def test_integrated_flux_and_convergence(self):
        a=measures(pulse())
        b=measures(pulse(method='Radau'))
        for key in ['gross','excess_peak','auc_stim','depletion']:
            self.assertAlmostEqual(a[key],b[key],places=5)
        self.assertLess(a['max_balance_error'],1e-8)

    def test_source_example_and_declining_release_pool(self):
        z=reconstruct()
        self.assertAlmostEqual(max(z[::5,2]),1.0266983514274046,places=9)
        self.assertLess(measures(pulse())['gross'],900*WT[VDA]*.3/3600)

    def test_equal_rest_different_loading_and_repeated_release(self):
        from experiments.phase02b.run import simulate
        from neurogenesis.model import equilibrium
        releases=[]
        for factor in (.6,1.4):
            p=BASE._replace(mat_v=BASE.mat_v*factor,leak=(BASE.leak+BASE.fire)*factor-BASE.fire)
            y=equilibrium(p)
            np.testing.assert_allclose(y,WT,rtol=1e-7,atol=1e-7)
            last=simulate(p,y,[(.3,900),(.7,1)]*9+[(.3,900)])[-1]
            releases.append(last[-1,4]-last[0,4])
        self.assertGreater(releases[1]/releases[0],1.01)
