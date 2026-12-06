"""Verification of compensated turnover, pulse integration and late reversal."""
import unittest
import numpy as np
from experiments.phase02c1.engine import WT, EDA, CDA, VDA, OUT, params, step, fluxes, derivative


class CompensatedTurnover(unittest.TestCase):
    def test_gross_and_net_at_rest(self):
        low,high=params(.6),params(1.4)
        self.assertGreater(high.leak*WT[VDA],2*low.leak*WT[VDA])
        self.assertAlmostEqual(fluxes(WT,low)['MAT'],fluxes(WT,high)['MAT'],places=7)
        for p in (low,high):
            self.assertLess(max(abs(np.array(derivative(0,WT,p)))),1e-7)

    def test_first_pulse_conservation_and_convergence(self):
        for f,expected in ((.6,5.850924),(1.4,5.851378)):
            for solver in ('Radau','LSODA'):
                y,r,error,minimum,_=step(WT,params(f)._replace(fire=900),.3,solver)
                self.assertAlmostEqual(r,expected,places=5)
                self.assertLess(error,1e-8)
                self.assertGreaterEqual(minimum,0)

    def test_reversal_from_saved_states(self):
        responses=[]
        for f in (.6,1.4):
            data=np.load(OUT/f'states_short_gap_{f}.npz')['states']
            responses.append([step(data[i-1,0,0],params(f)._replace(fire=900),.3,'Radau')[1]
                              for i in (903,904)])
        self.assertGreater(responses[1][0],responses[0][0])
        self.assertLess(responses[1][1],responses[0][1])
