import unittest
import numpy as np
from neurogenesis_ca.central import CentralNEModel, carrier


class CentralTests(unittest.TestCase):
    def test_occupancy(self):
        for s in (0, .01, 1, 1e6):
            a,b = carrier(10,s,2*s)
            self.assertLessEqual(a+b,10)
            self.assertEqual(2*a,b)
            self.assertEqual(carrier(10,s,0)[0],10/(1+s)*s)
            self.assertLessEqual(carrier(10,s,2*s,1)[0],a)

    def test_ne(self):
        for region in ['pfc','striatum']:
            m = CentralNEModel(region)
            y = m.equilibrium()
            self.assertLess(max(abs(m.rhs(0,y))),1e-8)
            for i in range(len(y)):
                x=y.copy()
                x[i]=0
                self.assertGreaterEqual(m.rhs(0,x)[i],0)
            protocol=[(3,1,25,20),(100,1,1,20)]
            a=m.simulate(protocol,initial=y)
            b=m.simulate(protocol,initial=y,method='Radau',rtol=1e-10,atol=1e-13)
            np.testing.assert_allclose(a.states,b.states,rtol=3e-6,atol=2e-9)
            self.assertLess(max(abs(a.balance)),1e-9)
            self.assertGreater(a['ene'].max(),y[8])

    def test_conversion(self):
        m=CentralNEModel()
        x=m.seed()
        v,j=m.evaluate(x)
        w,_=m.changed(dbh=0).evaluate(x)
        self.assertAlmostEqual((v-w)[6]*m.N,j[4])
        self.assertAlmostEqual((v-w)[4]*m.N,-j[4])
        self.assertAlmostEqual(m.amount(v),m.budget(j))
