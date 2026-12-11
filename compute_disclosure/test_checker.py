"""Tests for the compute-disclosure checker. Run: python3 -m unittest test_checker"""
import unittest
from pathlib import Path

import checker

DATA = Path(__file__).with_name("disclosures.json")


class Engine(unittest.TestCase):
    def test_missing_input_is_cannot_verify_not_a_guess(self):
        m = {"active_params": 1e9, "total_params": 1e9, "tokens": None, "gpu_hours": None}
        est = checker.estimates(m)
        self.assertTrue(all(v == checker.CANNOT for v in est.values()))

    def test_6nd(self):
        m = {"active_params": 1e9, "total_params": 2e9, "tokens": 1e12}
        est = checker.estimates(m)
        self.assertAlmostEqual(est["D2_6ND_active"], 6e21)
        self.assertAlmostEqual(est["D3_6ND_total"], 1.2e22)

    def test_flip_definition(self):
        s = checker.summarise({"a": 2e25, "b": 5e24})
        self.assertTrue(s["flip"])
        self.assertFalse(checker.summarise({"a": 2e24, "b": 5e24})["flip"])


class Results(unittest.TestCase):
    rows = {r["id"]: r for r in checker.run(DATA)}

    def test_positive_control_agrees_within_2x(self):
        r = self.rows["llama31_405b"]
        self.assertLess(r["all_definitions"]["spread"], 2.0)

    def test_moe_total_params_flips_but_guidance_does_not(self):
        for mid in ("llama4_scout", "llama4_maverick", "deepseek_v3"):
            self.assertTrue(self.rows[mid]["all_definitions"]["flip"], mid)
            self.assertFalse(self.rows[mid]["guidance_admissible"]["flip"], mid)

    def test_dense_models_never_flip_on_point_estimates(self):
        for mid, r in self.rows.items():
            if not r["moe"]:
                self.assertFalse(r["all_definitions"]["flip"], mid)

    def test_hardware_band_straddles_threshold(self):
        for mid in ("llama31_70b", "llama4_scout"):
            lo, hi = self.rows[mid]["hardware_band"]
            self.assertLess(lo, checker.THRESHOLD)
            self.assertGreater(hi, checker.THRESHOLD)

    def test_maverick_distillation_breakeven(self):
        d = self.rows["llama4_maverick"]["distillation"]
        self.assertAlmostEqual(d["breakeven_fraction"], 0.612, places=3)

    def test_llama33_emissions_inconsistent_with_its_own_hours(self):
        g = self.rows["llama33_70b"]["grid_g_per_kwh"]
        self.assertLess(g, 10)  # no real grid is this clean; Meta's other rows are ~410
        self.assertGreater(self.rows["llama31_70b"]["grid_g_per_kwh"], 300)


if __name__ == "__main__":
    unittest.main()
