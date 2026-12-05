"""Regression checks for the new experiment boundaries and bookkeeping."""
import unittest

import numpy as np

from neurogenesis.discrepancy import volume_derivative
from neurogenesis.model import BASE, CDA, EDA, HVA, LDOPA, VDA, derivative, fluxes, seed
from neurogenesis.sensitivity import METRICS, outcomes, shifted
from neurogenesis.validation import SOURCE, read_slices
from neurogenesis.reproduce import ROOT


class ScenarioTests(unittest.TestCase):
    def test_unit_volumes_reduce_to_reference(self):
        state = seed()*1.31
        np.testing.assert_allclose(volume_derivative(0, state, BASE, 1, 1),
                                   derivative(0, state), rtol=0, atol=1e-12)

    def test_weighted_internal_amount_balance(self):
        state = seed()*0.82
        rates = volume_derivative(0, state, BASE, 0.5, 2)
        j = fluxes(state)
        weighted_sum = rates[LDOPA]+rates[CDA]+0.5*rates[VDA]+2*rates[EDA]+rates[HVA]
        self.assertAlmostEqual(weighted_sum, j["TH"]-2*j["removal"]-j["hva_loss"], places=11)

    def test_nominal_sensitivity_protocol_and_product_equivalence(self):
        base = outcomes(BASE)
        self.assertEqual(len(base), len(METRICS))
        self.assertTrue(np.all(base > 0))
        self.assertAlmostEqual(base[METRICS.index("bolus_half_excess_s")], 0.0670447115, places=8)
        alt = outcomes(shifted({"th_v": 0.1, "sub_gain": -0.1}))
        np.testing.assert_allclose(alt, base, rtol=1e-7)

    def test_validation_pairing_deduplicates_by_placement(self):
        slices = read_slices(ROOT/SOURCE)
        self.assertLess(len(slices), 3600)
        self.assertEqual(len({key[0] for key in slices if key[2] == "Female"}), 6)
        self.assertEqual(len({key[0] for key in slices if key[2] == "Male"}), 6)
        self.assertEqual(slices["MsM1", "R1", "Male", "dlCPu"], (2.08, 2947.6))
