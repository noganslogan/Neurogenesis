"""Phase 0.11 verification tests. They check algebra, conventions, solver behaviour and
record integrity on synthetic inputs only. They are not reproduction or validation of
any measured value, and no measurement enters them."""
import csv
import hashlib
import math
import unittest
from pathlib import Path

import numpy as np

from experiments.phase011 import engine
from neurogenesis_ca import CentralDAModel, CoupledCatecholamineModel, REGIONS

ROOT = Path(__file__).resolve().parents[1]
PHASE = ROOT / "experiments/phase011"


class FrozenProtocol(unittest.TestCase):
    def test_frozen_part_hash(self):
        text = (PHASE / "PROTOCOL.md").read_text(encoding="utf-8")
        frozen = text.split("## Errata (appended after freeze)")[0]
        recorded = (PHASE / "FROZEN_SHA256.txt").read_text().split()[0]
        self.assertEqual(hashlib.sha256(frozen.encode()).hexdigest(), recorded)

    def test_queries_match_protocol_text(self):
        from experiments.phase011.evidence import QUERIES
        text = (PHASE / "PROTOCOL.md").read_text(encoding="utf-8")
        for q in QUERIES.values():
            self.assertIn(q, text)


class Conversions(unittest.TestCase):
    def test_mass_units(self):
        v, flags = engine.to_umol_per_litre(107.0, "ng/g", "DA")
        self.assertAlmostEqual(v, 107.0 / 153.18, places=12)
        self.assertTrue(any("free-base" in f for f in flags))
        # ng/mg equals ug/g, a thousand times ng/g
        a, _ = engine.to_umol_per_litre(1.0, "ng/mg", "NE")
        b, _ = engine.to_umol_per_litre(1000.0, "ng/g", "NE")
        self.assertAlmostEqual(a, b, places=12)
        c, _ = engine.to_umol_per_litre(1.0, "ug/g", "NE")
        self.assertAlmostEqual(a, c, places=12)

    def test_molar_units_and_density(self):
        # pmol/mg and nmol/g are the same quantity; at 1 g/mL both are umol/L of tissue
        a, _ = engine.to_umol_per_litre(0.7, "pmol/mg", "DA")
        b, _ = engine.to_umol_per_litre(0.7, "nmol/g", "DA")
        self.assertEqual(a, b)
        self.assertAlmostEqual(a, 0.7 * engine.RHO)
        f, _ = engine.to_umol_per_litre(700.0, "fmol/mg", "DA")
        self.assertAlmostEqual(f, 0.7)

    def test_salt_flag_and_weight(self):
        v, flags = engine.to_umol_per_litre(100.0, "ng/g", "DA", salt="hydrochloride")
        self.assertAlmostEqual(v, 100.0 / 189.64, places=12)
        self.assertTrue(any("salt" in f for f in flags))
        free, _ = engine.to_umol_per_litre(100.0, "ng/g", "DA")
        self.assertAlmostEqual(v / free, 153.18 / 189.64, places=12)

    def test_per_protein_units_refused(self):
        for bad in ("ng/mg protein", "pmol/mg protein", "ng/ml", "nM"):
            with self.assertRaises(ValueError):
                engine.to_umol_per_litre(1.0, bad, "DA")


class Accounting(unittest.TestCase):
    def test_partitions_make_up_the_engine_amount(self):
        m = CoupledCatecholamineModel("pfc")
        y = m.equilibrium()
        da, ne = engine.contents(m, y)
        # amount() counts N (y3..y6), E (y8, y11) and D (y16, y17); products are excluded from all three
        self.assertAlmostEqual(da + ne, m.amount(y), places=12)

    def test_default_contents_reproduce_design_time_log(self):
        log = (ROOT / "results/phase-0.11/design_time.log").read_text()
        for kind, region_cls, name in (("PFC", CoupledCatecholamineModel, "coupled PFC"),):
            m = region_cls("pfc")
            y = m.equilibrium()
            da, ne = engine.contents(m, y)
            self.assertIn(f"tissue DA={da:.5f} NE={ne:.5f}", log)

    def test_carrier_capacity_independent_of_host_fractions(self):
        a = CentralDAModel("striatum")
        cfg = dict(REGIONS["striatum"], da_fraction=0.05)
        b = CentralDAModel(cfg)
        self.assertEqual((a.dat, a.net), (b.dat, b.net))
        c = CoupledCatecholamineModel("pfc")
        d = CoupledCatecholamineModel(dict(REGIONS["pfc"], da_fraction=0.003, ne_fraction=0.02))
        self.assertEqual((c.dat, c.net), (d.dat, d.net))

    def test_reference_value(self):
        self.assertAlmostEqual(engine.reference_eda_nM(), 2.023684, places=6)


class Solver(unittest.TestCase):
    def test_round_trip_pfc(self):
        D0, N0 = 0.004, 0.02
        m = CoupledCatecholamineModel(dict(REGIONS["pfc"], da_fraction=D0, ne_fraction=N0))
        y = m.equilibrium()
        da, ne = engine.contents(m, y)
        r = engine.anchor("PFC", da, ne)
        self.assertTrue(r["feasible"], r["reason"])
        self.assertAlmostEqual(r["D"] / D0, 1.0, places=5)
        self.assertAlmostEqual(r["N"] / N0, 1.0, places=5)
        self.assertLess(r["rhs_max"], 1e-8)
        self.assertLess(max(r["rel_err_da"], r["rel_err_ne"]), 1e-6)

    def test_round_trip_striatum_one_unknown(self):
        D0 = 0.08
        m = CentralDAModel(dict(REGIONS["striatum"], da_fraction=D0))
        y = m.equilibrium()
        da, _ = engine.contents(m, y)
        r = engine.anchor("STR", da)
        self.assertTrue(r["feasible"], r["reason"])
        self.assertAlmostEqual(r["D"] / D0, 1.0, places=5)
        self.assertAlmostEqual(r["eda_nM"], 1000 * y[11], places=6)

    def test_impossible_content_is_retained_not_clipped(self):
        r = engine.anchor("STR", 1.0e5)  # far above anything the volume bound allows
        self.assertFalse(r["feasible"])
        self.assertTrue(r["reason"])
        self.assertTrue(r["D"] > 0)

    def test_cross_integrator(self):
        D0, N0 = 0.006, 0.012
        m = CoupledCatecholamineModel(dict(REGIONS["pfc"], da_fraction=D0, ne_fraction=N0))
        y = m.equilibrium()
        y2 = m.equilibrium(method="Radau")
        self.assertLess(abs(y2[11] / y[11] - 1), 1e-6)
        self.assertLess(abs(y2[8] / y[8] - 1), 1e-6)


class Ledger(unittest.TestCase):
    def test_ledger_balances_at_equilibrium(self):
        m = CoupledCatecholamineModel("pfc")
        y = m.equilibrium()
        led = engine.ledger(m, y)
        # at rest the extracellular DA and NE sources and sinks balance
        self.assertAlmostEqual(led["da_ratio"], 1.0, places=6)
        self.assertAlmostEqual(led["ne_ratio"], 1.0, places=6)


class Records(unittest.TestCase):
    def test_retrieval_log_rows_complete(self):
        path = ROOT / "results/phase-0.11/retrieval_log.tsv"
        with path.open(encoding="utf-8") as fp:
            rows = list(csv.DictReader(fp, delimiter="\t"))
        self.assertGreater(len(rows), 5)
        for r in rows:
            manual = r["purpose"].startswith("[manual entry")
            if r["http_status"] == "200":
                self.assertEqual(len(r["sha256"]), 64, r["url"])
                if not manual:
                    self.assertTrue(r["utc"], r["url"])
            if manual:
                # hand-entered probes made before logging existed: no timestamp was recorded, so
                # none is invented; each must say what happened.
                self.assertEqual(r["utc"], "", r["url"])
                self.assertTrue(r["error"].strip(), r["url"])
            self.assertTrue(r["url"] and r["purpose"])

    def test_screening_ranks_consecutive_and_decided(self):
        path = ROOT / "evidence/phase011/screening.tsv"
        if not path.exists():
            self.skipTest("screening not started")
        with path.open(encoding="utf-8") as fp:
            rows = list(csv.DictReader(fp, delimiter="\t"))
        for q in {r["query"] for r in rows}:
            ranks = [int(r["rank"]) for r in rows if r["query"] == q]
            self.assertEqual(ranks, list(range(1, len(ranks) + 1)), q)
        for r in rows:
            self.assertIn(r["decision"], ("accept", "reject"))
            self.assertTrue(r["rule_or_reason"].strip())


class ScorerRules(unittest.TestCase):
    def test_bounds_match_protocol_numbers(self):
        from experiments.phase011.series import bounds
        b = bounds(engine.reference_eda_nM())
        self.assertAlmostEqual(b["PAN95-DA"], 0.2340, places=4)
        self.assertAlmostEqual(b["ENG06-DA"], 1.2461, places=4)
        self.assertAlmostEqual(b["J98-DA"], 1.7800, places=4)
        self.assertAlmostEqual(b["SAM96-DA"], 1.6835, places=4)
        self.assertEqual(b["PAN95-NE"], max(b["PAN95-DA"], b["ENG06-DA"]))

    def test_verdict_vocabulary(self):
        from experiments.phase011.score import verdict
        self.assertEqual(verdict([True, True, True]), "met uniformly")
        self.assertEqual(verdict([False, False, False]), "not met")
        self.assertEqual(verdict([True, False, True]), "conditional")
        self.assertEqual(verdict([True, True]), "indeterminate")  # fewer than three eligible sources

    def test_pipeline_on_synthetic_sources(self):
        """Mechanics only: the rows below are synthetic and are not evidence."""
        import json
        import tempfile
        from experiments.phase011 import run, score
        cols = ["source_id", "query", "species", "strain", "region", "analyte", "mean", "unit", "salt", "flags"]
        data = []

        def add(sid, q, sp, an, mean, unit):
            data.append(dict(source_id=sid, query=q, species=sp, strain="SYNTHETIC", region="synthetic", analyte=an,
                             mean=mean, unit=unit, salt="", flags="synthetic test row"))
        for i, (da, ne) in enumerate([(60, 250), (110, 300), (160, 380)], 1):
            add(f"SYN-PFC{i}", "Q-PFC", "rat", "DA", da, "ng/g")
            add(f"SYN-PFC{i}", "Q-PFC", "rat", "NE", ne, "ng/g")
        for i, v in enumerate([20, 40, 1e5], 1):
            add(f"SYN-STRM{i}", "Q-STRM", "mouse", "DA", v, "nmol/g")
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            with (tmp / "m.tsv").open("w", newline="") as fp:
                w = csv.DictWriter(fp, fieldnames=cols, delimiter="\t", lineterminator="\n")
                w.writeheader()
                w.writerows(data)
            run.main(tmp / "raw", tmp / "m.tsv", workers=1, do_e2=False)
            e1 = {f.stem[3:]: json.loads(f.read_text()) for f in (tmp / "raw").glob("e1_*.json")}
            self.assertEqual(len(e1), 6)
            self.assertTrue(e1["SYN-PFC2"]["feasible"] and e1["SYN-PFC2"]["gates"]["all_pass"])
            # an impossible content is retained as infeasible, not clipped or dropped
            self.assertFalse(e1["SYN-STRM3"]["feasible"])
            self.assertTrue(e1["SYN-STRM3"]["reason"])
            score.main(tmp / "raw", tmp / "scores")
            names = {f.name for f in (tmp / "scores").glob("*.csv")}
            for need in ("per_source.csv", "series_verdicts.csv", "claims.csv", "decision.csv", "e0_scale_audit.csv"):
                self.assertIn(need, names)
            rows = list(csv.DictReader((tmp / "scores/series_verdicts.csv").open()))
            by = {r["series"]: r for r in rows}
            self.assertEqual(by["J98-DA"]["verdict"], "indeterminate")  # two eligible mouse sources only
            self.assertEqual(by["SAM96-DA"]["verdict"], "descriptive only")


class MeasurementTable(unittest.TestCase):
    def test_rows_are_valid_if_present(self):
        path = ROOT / "evidence/phase011/measurements.tsv"
        if not path.exists():
            self.skipTest("evidence not extracted yet")
        from experiments.phase011.evidence import MEAS_COLUMNS, READ_LEVELS, QUERIES
        with path.open(encoding="utf-8") as fp:
            rows = list(csv.DictReader(fp, delimiter="\t"))
        self.assertEqual(list(rows[0]), MEAS_COLUMNS)
        by_source = {}
        for r in rows:
            self.assertIn(r["query"], QUERIES)
            self.assertIn(r["unit"], engine.UNITS)
            self.assertIn(r["read_level"], READ_LEVELS)
            self.assertLessEqual(len(r["check_phrase"].split()), 25)
            self.assertTrue(r["locator"].strip() and r["pmcid"].strip())
            self.assertGreater(float(r["mean"]), 0)
            by_source.setdefault(r["source_id"], set()).add(r["analyte"])
        for sid, an in by_source.items():
            q = next(r["query"] for r in rows if r["source_id"] == sid)
            self.assertEqual(an, {"DA", "NE"} if q == "Q-PFC" else {"DA"}, sid)


class RegistryAndReplay(unittest.TestCase):
    def test_registry_entries(self):
        import json
        entries = json.loads((ROOT / "evidence/discoveries.json").read_text())
        ids = [e["id"] for e in entries]
        self.assertEqual(len(ids), len(set(ids)), "duplicate registry ids")
        for need in ("NG-H8", "NG-036", "NG-037", "NG-038", "NG-039"):
            e = next(x for x in entries if x["id"] == need)
            for key in ("date_registered", "originating_commit", "claim", "protocol", "numerical_evidence", "status",
                        "falsification_conditions", "reproduction_command", "independent_validation_requirements"):
                self.assertTrue(str(e.get(key, "")).strip(), f"{need} lacks {key}")
        index = (ROOT / "DISCOVERIES.md").read_text()
        for need in ("NG-H8", "NG-036", "NG-037", "NG-038", "NG-039"):
            self.assertIn(need, index)

    def test_scorer_replay_is_byte_identical(self):
        import tempfile
        from experiments.phase011 import score
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "scores"
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                score.main(ROOT / "results/phase-0.11/raw", out)
            committed = ROOT / "results/phase-0.11/scores"
            names = sorted(f.name for f in committed.glob("*.csv"))
            self.assertEqual(names, sorted(f.name for f in out.glob("*.csv")))
            for n in names:
                self.assertEqual((committed / n).read_bytes(), (out / n).read_bytes(), n)

    def test_one_anchored_solve_replays(self):
        import json
        raw = json.loads((ROOT / "results/phase-0.11/raw/e1_PMC13361798-STR.json").read_text())
        r = engine.anchor("STR", raw["target_da"])
        self.assertTrue(r["feasible"])
        self.assertAlmostEqual(r["D"] / raw["D"], 1.0, places=6)
        self.assertAlmostEqual(r["eda_nM"] / raw["eda_nM"], 1.0, places=6)

    def test_infeasible_sources_are_recorded_not_dropped(self):
        import json
        for sid in ("PMC12984789-STR", "PMC13130313-STR"):
            raw = json.loads((ROOT / f"results/phase-0.11/raw/e1_{sid}.json").read_text())
            self.assertFalse(raw["feasible"])
            self.assertAlmostEqual(raw["D"], 0.75, places=6)
            self.assertTrue(raw["reason"])

    def test_evidence_sources_hashes_recorded(self):
        rows = list(csv.DictReader((ROOT / "evidence/phase011/sources.tsv").open(), delimiter="\t"))
        self.assertEqual(len(rows), 8)
        for r in rows:
            self.assertEqual(len(r["xml_sha256"]), 64)


class Manifest(unittest.TestCase):
    def test_manifest_matches_files(self):
        path = ROOT / "manifests/phase011-sha256.txt"
        if not path.exists():
            self.skipTest("manifest not written yet")
        for line in path.read_text().splitlines():
            digest, name = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)


if __name__ == "__main__":
    unittest.main()
