"""Tests for study 2. Run: python3 -m unittest test_study2"""
import unittest

import study2

ROWS = {r["id"]: r for r in study2.run()}


class Study2(unittest.TestCase):
    def test_controls_agree_and_are_determinate(self):
        for mid in ("olmo2_7b", "olmo2_13b", "olmo2_32b", "llama31_405b"):
            r = ROWS[mid]
            self.assertNotEqual(r["class_1e+25"], "INDETERMINATE", mid)
            rep = [i for i in r["intervals"] if i[0] == "reported"][0]
            pd = [i for i in r["intervals"] if i[0] == "6PD_total"][0]
            # reported vs 6PD point estimates agree within 10%
            self.assertLess(abs((rep[1] + rep[2]) / (pd[1] + pd[2]) - 1), 0.10, mid)

    def test_classification_rules(self):
        self.assertEqual(study2.classify([("x", 2e25, 3e25)], 1e25), "ABOVE")
        self.assertEqual(study2.classify([("x", 2e24, 3e24)], 1e25), "BELOW")
        self.assertEqual(study2.classify([("x", 2e24, 3e24), ("y", 2e25, 3e25)], 1e25), "INDETERMINATE")
        self.assertEqual(study2.classify([], 1e25), "CANNOT_VERIFY")

    def test_headline_counts(self):
        s = study2.summary(list(ROWS.values()))
        self.assertEqual(s["n_models"], 34)
        self.assertEqual((s["pooled"]["indeterminate"], s["pooled"]["pairs"]), (12, 43))
        self.assertEqual((s["1e+25"]["indeterminate"], s["1e+25"]["near"]), (8, 23))

    def test_moe_gap_survives_every_tightening(self):
        _, _ = study2.sensitivity()["all three tightened"]
        study2.MARGIN, study2.U_RANGE = 0.0, (0.4, 0.4)
        try:
            for mid in ("llama4_maverick", "deepseek_v3", "qwen3_235b", "llama4_scout"):
                m = [x for x in study2.load() if x["id"] == mid][0]
                m["precision_stated"] = True
                m["precision"] = m["precision"] or "BF16"
                self.assertEqual(study2.classify(study2.intervals(m), 1e25), "INDETERMINATE", mid)
        finally:
            study2.MARGIN, study2.U_RANGE = 0.30, (0.30, 0.50)

    def test_wilson(self):
        lo, hi = study2.wilson(12, 43)
        self.assertAlmostEqual(lo, 0.167, places=2)
        self.assertAlmostEqual(hi, 0.427, places=2)


if __name__ == "__main__":
    unittest.main()
