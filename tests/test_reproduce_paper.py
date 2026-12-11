"""The checker reproduces the paper's outcome-blind result (Section 6.10) and agrees with the frozen files."""
import json
import unittest
from pathlib import Path

from greenclause.data import outcome_blind
from greenclause.reproduce import run

FROZEN = Path(__file__).resolve().parent.parent / "data" / "frozen"


class ReproducePaper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = run()
        cls.rows = {r["id"]: r for r in cls.res["rows"]}

    def test_population_is_26_outcome_blind_instruments(self):
        self.assertEqual(self.res["n"], 26)
        ids = set(self.rows)
        self.assertEqual(sum(i.startswith("HO") for i in ids), 16)  # held-out frame, HO09 dropped before scoring
        self.assertEqual(sum(i.startswith("NF") for i in ids), 10)  # Japan MoE frame
        self.assertNotIn("HO09", ids)
        self.assertEqual(self.res["breaches"], 6)

    def test_contract_bound_verdicts_24_of_26(self):
        self.assertEqual(self.res["checker_correct"], 24)
        self.assertEqual(self.res["checker_wilson"], (75.9, 97.9))  # paper: 92.3%, 75.9-97.9%
        self.assertEqual(self.res["checker_undeterminable"], ["HO06", "HO08"])

    def test_headline_rule_22_correct_differs_on_2_of_24(self):
        self.assertEqual(self.res["headline_correct"], 22)
        self.assertEqual((self.res["headline_differ"], self.res["headline_determinable"]), (2, 24))
        self.assertEqual(self.res["headline_differ_wilson"], (2.3, 25.8))  # paper: 8.3%, 2.3-25.8%
        self.assertEqual(self.res["headline_differ_ids"], ["HO15", "NF05"])  # Shui On Land, ANA Holdings

    def test_agrees_with_paper_arm_verdicts_row_by_row(self):
        frozen = {r["id"]: r for r in json.loads((FROZEN / "exp_2026_12_09_heldout_newframe_RESULTS.json").read_text())["rows"]}
        self.assertEqual(set(frozen), set(self.rows))
        for i, r in self.rows.items():
            with self.subTest(i=i):
                self.assertEqual(r["checker"], frozen[i]["B"], "checker vs field-instructed arm")
                self.assertEqual(r["headline"], frozen[i]["H"], "headline reader vs headline arm")
                self.assertEqual(r["gold"], frozen[i]["g"])

    def test_gold_labels_match_frozen_gold_files(self):
        gold = {}
        for fn in ("exp_2026_12_09_heldout_stage2_GOLD.json", "newframe_GOLD.json", "newframe_GOLD_addendum.json"):
            for r in json.loads((FROZEN / fn).read_text())["rows"]:
                gold[r["id"]] = (r["gold"], r["tier"])
        for spec in outcome_blind():
            with self.subTest(i=spec["id"]):
                self.assertEqual((spec["gold"]["verdict"], spec["gold"]["tier"]), gold[spec["id"]])

    def test_frozen_files_unchanged(self):
        import hashlib
        for line in (FROZEN / "SHA256SUMS.txt").read_text().splitlines():
            digest, name = line.split()
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((FROZEN / name).read_bytes()).hexdigest(), digest)


if __name__ == "__main__":
    unittest.main()
