"""Worked cases: ANA (consequence aggregation), Shui On (which target binds), Nokian (baseline version)."""
import copy
import unittest

from greenclause import check, headline_verdict
from greenclause.data import find


class AnaConsequenceAggregation(unittest.TestCase):
    def setUp(self):
        self.spec = find("NF05")

    def test_one_of_four_missed_has_no_consequence(self):
        v = check(self.spec)
        self.assertEqual(v.verdict, "MISSED_NO_CONSEQUENCE")
        self.assertEqual(v.direction, "COMPLIANT")
        self.assertEqual((v.missed, v.unknown), (1, 0))
        self.assertEqual([s["id"] for s in v.spts if s["status"] == "MISSED"], ["SPT3"])  # MSCI index

    def test_headline_any_miss_reading_reports_a_breach(self):
        self.assertEqual(headline_verdict(self.spec)["direction"], "BREACH")

    def test_the_aggregation_field_is_what_decides(self):
        any_miss = copy.deepcopy(self.spec)
        any_miss["consequence"]["trigger"] = {"rule": "any", "k": 1}
        self.assertEqual(check(any_miss).verdict, "CONSEQUENCE_TRIGGERED")
        two_misses = copy.deepcopy(self.spec)
        two_misses["spts"][1]["observed"] = False
        self.assertEqual(check(two_misses).verdict, "CONSEQUENCE_TRIGGERED")

    def test_evidence_chain_cites_the_clause(self):
        v = check(self.spec)
        step4 = v.evidence_chain[3]
        self.assertIn("2 or more of 4", step4["detail"])
        self.assertIn("2項目以上が未達成", step4["sources"][0]["quote"])


class ShuiOnWhichTarget(unittest.TestCase):
    def test_bond_spt_met_but_headline_reads_2030_target(self):
        spec = find("HO15")
        v = check(spec)
        self.assertEqual(v.verdict, "MET")
        self.assertIn("51.3%", v.spts[0]["computation"])
        self.assertEqual(headline_verdict(spec)["direction"], "BREACH")


class NokianBaselineVersion(unittest.TestCase):
    def test_recalculated_baseline_binds_and_both_spts_met(self):
        v = check(find("CS07"))
        self.assertEqual(v.verdict, "MET")
        self.assertIn("19.2%", v.spts[1]["computation"])

    def test_what_if_original_baseline_flips_spt2(self):
        v = check(find("CS07"), baseline_version="original")
        self.assertEqual([s["status"] for s in v.spts], ["MET", "MISSED"])
        self.assertEqual(v.verdict, "CONSEQUENCE_TRIGGERED")


class Breaches(unittest.TestCase):
    def test_legrand_one_limb_missed_triggers_step_up(self):
        v = check(find("HO01"))
        self.assertEqual(v.verdict, "CONSEQUENCE_TRIGGERED")
        self.assertEqual([s["id"] for s in v.spts if s["status"] == "MISSED"], ["KPI3b"])

    def test_non_binding_kpis_are_ignored(self):
        v = check(find("HO02"))
        self.assertEqual(v.verdict, "CONSEQUENCE_TRIGGERED")
        self.assertEqual(v.trigger_rule, "any 1 of 1 binding SPTs missed")


if __name__ == "__main__":
    unittest.main()
