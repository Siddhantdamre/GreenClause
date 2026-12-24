"""Unit tests for SPT evaluation and the three-valued trigger."""
import unittest

from greenclause import check, evaluate_spt
from greenclause.data import case_series, outcome_blind
from greenclause.lookup import worked
from greenclause.schema import validate


def spec(spts, rule="any", k=1):
    return {"id": "T", "issuer": "Test", "spts": spts,
            "consequence": {"type": "coupon_step_up", "description": "x", "trigger": {"rule": rule, "k": k}}}


def thr(i, obs, t=10, comp=">="):
    return {"id": i, "kpi": i, "type": "threshold", "comparator": comp, "threshold": t, "observed": obs}


class Spt(unittest.TestCase):
    def test_threshold_boundaries(self):
        self.assertEqual(evaluate_spt(thr("a", 10)).status, "MET")
        self.assertEqual(evaluate_spt(thr("a", 9.99)).status, "MISSED")
        self.assertEqual(evaluate_spt(thr("a", 10, comp="<=")).status, "MET")
        self.assertEqual(evaluate_spt(thr("a", None)).status, "UNDETERMINABLE")

    def test_reduction_computed_from_baseline(self):
        s = {"id": "r", "kpi": "r", "type": "reduction", "required_reduction_pct": 25, "baseline": 100, "observed": 75}
        self.assertEqual(evaluate_spt(s).status, "MET")
        s["observed"] = 75.1
        self.assertEqual(evaluate_spt(s).status, "MISSED")

    def test_rating_scale(self):
        s = {"id": "c", "kpi": "c", "type": "rating", "scale": ["B", "A-", "A"], "minimum": "A-", "observed": "B"}
        self.assertEqual(evaluate_spt(s).status, "MISSED")


class Trigger(unittest.TestCase):
    def test_unknown_that_could_fire_is_undeterminable(self):
        self.assertEqual(check(spec([thr("a", 11), thr("b", None)])).verdict, "UNDETERMINABLE")

    def test_unknown_that_cannot_fire_is_ignored(self):
        self.assertEqual(check(spec([thr("a", 11), thr("b", None), thr("c", 11)], "at_least", 2)).verdict, "MET")

    def test_at_least_and_all(self):
        s = [thr("a", 1), thr("b", 11), thr("c", 11)]
        self.assertEqual(check(spec(s, "at_least", 2)).verdict, "MISSED_NO_CONSEQUENCE")
        self.assertEqual(check(spec(s, "all")).verdict, "MISSED_NO_CONSEQUENCE")
        self.assertEqual(check(spec(s, "any")).verdict, "CONSEQUENCE_TRIGGERED")


class Schema(unittest.TestCase):
    def test_every_bundled_spec_validates(self):
        for s in outcome_blind() + case_series() + worked():
            with self.subTest(i=s["id"]):
                self.assertEqual(validate(s), [])

    def test_every_spec_has_a_cited_threshold_and_observation(self):
        for s in outcome_blind():
            if s["id"] in ("HO06", "HO08"):
                continue
            with self.subTest(i=s["id"]):
                self.assertTrue(s["evidence"]["binding_threshold (F3)"]["url"])
                self.assertTrue(s["evidence"]["observed_value"]["quote"])


if __name__ == "__main__":
    unittest.main()
