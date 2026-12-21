import unittest
import numpy as np
from neurogenesis_ca.central import CentralNEModel, carrier


class CentralTests(unittest.TestCase):
    def test_occupancy(self):
        for s in (0, 0.01, 1, 1e6):
            a, b = carrier(10, s, 2 * s)
            self.assertLessEqual(a + b, 10)
            self.assertEqual(2 * a, b)
            self.assertEqual(carrier(10, s, 0)[0], 10 / (1 + s) * s)
            self.assertLessEqual(carrier(10, s, 2 * s, 1)[0], a)

    def test_ne(self):
        for region in ["pfc", "striatum"]:
            m = CentralNEModel(region)
            y = m.equilibrium()
            self.assertLess(max(abs(m.rhs(0, y))), 1e-8)
            for i in range(len(y)):
                x = y.copy()
                x[i] = 0
                self.assertGreaterEqual(m.rhs(0, x)[i], 0)
            protocol = [(3, 1, 25, 20), (100, 1, 1, 20)]
            a = m.simulate(protocol, initial=y)
            b = m.simulate(protocol, initial=y, method="Radau", rtol=1e-10, atol=1e-13)
            np.testing.assert_allclose(a.states, b.states, rtol=3e-6, atol=2e-9)
            self.assertLess(max(abs(a.balance)), 1e-9)
            self.assertGreater(a["ene"].max(), y[8])

    def test_conversion(self):
        m = CentralNEModel()
        x = m.seed()
        v, j = m.evaluate(x)
        w, _ = m.changed(dbh=0).evaluate(x)
        self.assertAlmostEqual((v - w)[6] * m.N, j[4])
        self.assertAlmostEqual((v - w)[4] * m.N, -j[4])
        self.assertAlmostEqual(m.amount(v), m.budget(j))


class CoupledTests(unittest.TestCase):
    def test_factorization(self):
        from neurogenesis_ca import CentralDAModel, CoupledCatecholamineModel

        for region in ["pfc", "striatum"]:
            opts = dict(cross=0, corelease=0, dn=0)
            m = CoupledCatecholamineModel(region, opts)
            x = m.equilibrium()
            protocol = [(10, 9, 5, 10), (90, 1, 1, 9)]
            joint = m.simulate(protocol, initial=x)
            for model, idx in [
                (CentralDAModel, slice(11, None)),
                (CentralNEModel, slice(0, 11)),
            ]:
                arm = model(region, opts)
                a = arm.simulate(protocol)
                np.testing.assert_allclose(
                    a.states[:, idx], joint.states[:, idx], rtol=4e-6, atol=1e-8
                )

    def test_original(self):
        from neurogenesis_ca import CentralDAModel
        from neurogenesis_ca.coupled import BEST_INDEX
        from neurogenesis import model as b

        m = CentralDAModel(
            "striatum",
            dict(
                d2=0,
                activation=0,
                instant=1,
                density_d=21,
                dat=b.BASE.dat_v / (3600 * 16 * b.BASE.dat_k),
            ),
        )
        y = m.seed()
        np.testing.assert_allclose(
            m.rhs(0, y)[BEST_INDEX], b.derivative(0, y[BEST_INDEX]), atol=1e-11
        )
        x = m.equilibrium()
        np.testing.assert_allclose(x[BEST_INDEX], b.equilibrium(), rtol=1e-8)
        a = m.simulate([(0.3, 900, 1, 30)], initial=x)
        z = b.integrate(
            x[BEST_INDEX],
            0.3 / 3600,
            b.BASE._replace(fire=900),
            method="Radau",
            t_eval=a.seconds / 3600,
        )
        np.testing.assert_allclose(a.states[:, BEST_INDEX], z.y.T, rtol=2e-6, atol=1e-8)

    def test_numerics(self):
        from neurogenesis_ca import CoupledCatecholamineModel

        for region in ["pfc", "striatum"]:
            m = CoupledCatecholamineModel(region)
            x = m.equilibrium()
            self.assertLess(max(abs(m.rhs(0, x))), 1e-8)
            for i in range(len(x)):
                y = x.copy()
                y[i] = 0
                self.assertGreaterEqual(m.rhs(0, y)[i], -1e-12)
            np.testing.assert_allclose(x, m.equilibrium("Radau"), rtol=1e-7, atol=1e-10)
            protocol = [(0.3, 900, 30, 6), (12, 6, 30, 8), (300, 1, 1, 12)]
            a = m.simulate(protocol, initial=x)
            self.assertTrue(
                np.array_equal(a.states, m.simulate(protocol, initial=x).states)
            )
            for opts in [
                dict(method="Radau", rtol=1e-10, atol=1e-13),
                dict(max_step=0.25),
                dict(rtol=2e-10, atol=1e-13),
            ]:
                b = m.simulate(protocol, initial=x, **opts)
                np.testing.assert_allclose(a.states, b.states, rtol=1e-5, atol=2e-8)
                np.testing.assert_allclose(
                    a.cumulative, b.cumulative, rtol=1e-5, atol=2e-8
                )
                self.assertLess(max(abs(b.balance)), 1e-9)

    def test_transfers(self):
        from neurogenesis_ca import CoupledCatecholamineModel, REGIONS

        for key, r in REGIONS.items():
            m = CoupledCatecholamineModel(key, dict(dn=1, density_d=1.3, density_n=0.8))
            y = m.seed()
            y[11] = 0.1
            v, j = m.evaluate(y, (100, 70))
            self.assertAlmostEqual(m.amount(v), m.budget(j))
            a, _ = m.changed(cross=0).evaluate(y, (100, 70))
            self.assertAlmostEqual((v - a)[3] * m.N, j[9])
            self.assertAlmostEqual((v - a)[11] * m.E, -j[9])
            y[8] = 0
            _, j = m.evaluate(y)
            self.assertAlmostEqual(j[18] / (j[18] + j[9]), r["dat_share"])
            self.assertLessEqual(j[9] + j[10], m.net)
            self.assertLessEqual(j[18] + j[19], m.dat)


class ScientificRecords(unittest.TestCase):
    def test_archived_compatibility(self):
        import json
        from neurogenesis_ca.central import DATA
        from experiments.phase09.benchmark import score

        data = DATA.parents[1] / "results/phase-0.9/benchmark"
        scored = score(json.loads((data / "observations.json").read_text()))
        self.assertEqual(scored, json.loads((data / "scores.json").read_text()))
        self.assertEqual(
            {k for k, v in scored.items() if not v}, {"B3", "B5", "B7", "B8"}
        )

    def test_archive_amounts(self):
        from neurogenesis_ca.central import DATA
        from experiments.phase09.verify import check

        check(DATA.parents[1] / "results/phase-0.9")

    def test_dbh_null_no_ne_source(self):
        m = CentralNEModel(parameters={"dbh": 0})
        x = m.seed()
        x[[5, 6, 8, 9]] = 0
        a = m.simulate([(30, 1, 10, 12)], initial=x)
        np.testing.assert_array_equal(a.states[:, [5, 6, 8]], 0)

    def test_parameter_handling(self):
        from neurogenesis_ca import CoupledCatecholamineModel

        m = CoupledCatecholamineModel()
        for opts in [dict(ecs=1), dict(ka=0), dict(alpha=-1), dict(dat=np.nan)]:
            with self.assertRaises(ValueError):
                m.changed(**opts)
        with self.assertRaises(KeyError):
            m.changed(net_affinity=1)
        self.assertEqual(m.changed(net=0).net, 0)
        self.assertGreater(m.net, 0)

    def test_alternative_fates(self):
        from experiments.phase09.fate import Split, source
        from experiments.phase09.attribute import Diversion
        from neurogenesis_ca import CoupledCatecholamineModel

        for f, cls in [(0, Diversion), (1, CoupledCatecholamineModel)]:
            m = Split("pfc", f, {})
            y = m.equilibrium()
            np.testing.assert_allclose(cls().equilibrium(), y, atol=1e-9)
            fractions = source(m.evaluate(y)[1], f)
            self.assertTrue(np.all((fractions >= 0) & (fractions <= 1)))
            if f == 0:
                self.assertEqual(fractions[1], 0)
