"""Phase 0.7 evidence files: internal consistency and agreement with the frozen protocol.

Verification only. No benchmark value computed from the model is asserted here.
"""
import csv
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "phase07"


def tsv(name):
    with (EVIDENCE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def verifier():
    spec = importlib.util.spec_from_file_location("verify_phase07_sources", ROOT / "tools" / "verify_phase07_sources.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class EvidenceFiles(unittest.TestCase):
    def test_derived_numbers_are_recomputed_from_the_printed_values(self):
        count, bad, _ = verifier().check_derived()
        self.assertGreater(count, 30)
        self.assertEqual(bad, [])

    def test_ids_are_unique_and_every_measurement_names_a_listed_source(self):
        sources = {r["source_id"] for r in tsv("sources.tsv")}
        measurements = tsv("measurements.tsv")
        ids = [r["id"] for r in measurements]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({r["source_id"] for r in measurements} <= sources)
        derived = [r["id"] for r in tsv("derived.tsv")]
        self.assertEqual(len(derived), len(set(derived)))

    def test_roles_are_from_the_frozen_vocabulary(self):
        for r in tsv("measurements.tsv"):
            self.assertRegex(r["role"], r"^(INPUT|CONTEXT|CONTRADICTION|CLAIM( [A-Z]\d+( and [A-Z]\d+)?)?)$", r["id"])

    def test_only_the_downloaded_source_carries_check_phrases_and_is_marked_verified(self):
        for r in tsv("measurements.tsv"):
            if r["check_phrase"]:
                self.assertEqual(r["source_id"], "S01", r["id"])
        verified = {r["source_id"] for r in tsv("sources.tsv") if r["script_verified"] == "yes"}
        self.assertEqual(verified, {"S01"})

    def test_every_claim_row_of_the_protocol_is_backed_by_a_derived_band(self):
        text = (ROOT / "experiments" / "phase07" / "PROTOCOL.md").read_text(encoding="utf-8")
        derived = {r["id"]: r for r in tsv("derived.tsv")}
        claim_to_derived = {"J1": "D01", "J2": "D08", "J3": "D02", "J4": "D05", "J5": "D06", "J6": "D07",
                            "K1": "D09", "R1": "D10", "R2": "D11", "R3": "D12", "R4": "D13", "R5": "D14"}
        for claim, d in claim_to_derived.items():
            row = re.search(rf"^\| {claim} \|[^\n]*$", text, re.M)
            self.assertIsNotNone(row, claim)
            band = re.search(r"\| ([0-9.]+) to ([0-9.]+) \|", row.group(0))
            self.assertIsNotNone(band, claim)
            self.assertAlmostEqual(float(band.group(1)), float(derived[d]["low"]), places=6, msg=claim)
            self.assertAlmostEqual(float(band.group(2)), float(derived[d]["high"]), places=6, msg=claim)

    def test_lesion_scales_in_the_protocol_follow_from_the_printed_values(self):
        m = {r["id"]: r for r in tsv("measurements.tsv")}
        self.assertAlmostEqual(float(m["M02"]["value"]) / float(m["M01"]["value"]), 0.5625, places=12)
        self.assertAlmostEqual(0.409 / 0.648, 0.631173, places=6)
        text = (ROOT / "experiments" / "phase07" / "PROTOCOL.md").read_text(encoding="utf-8")
        for token in ("0.5625", "0.631173", "0.70", "0.80", "3.333333", "0.41"):
            self.assertIn(token, text)

    def test_the_two_release_bands_are_disjoint_on_the_store_ratio(self):
        """Audit section 3: with k_tot ratio 0.565, J1 maps to a store-ratio band that does not meet J2's."""
        derived = {r["id"]: r for r in tsv("derived.tsv")}
        k_ratio = 0.565
        j1_low = float(derived["D01"]["low"]) * k_ratio
        j2_high = float(derived["D08"]["high"])
        self.assertGreater(j1_low, j2_high)
        self.assertAlmostEqual(j1_low - j2_high, 0.067, places=2)


if __name__ == "__main__":
    unittest.main()
