"""Money engine: hand-computed cases on real bonds, plus invariants."""
import copy
import unittest

from greenclause import data
from greenclause.money import consequence_cash, price, payee


def spec(i):
    if i.startswith("F2"):
        return data.with_economics(data.load_spec(data.ROOT.parent / f"experiments/2026_12_11/f2/specs/{i}.json"))
    return data.with_economics(data.find(i))


class HandComputed(unittest.TestCase):
    def test_legrand_four_stepped_coupons(self):
        # 0.125% p.a. on EUR700m for the four periods from 29 May 2025 to maturity
        p = price(spec("HO01"))
        self.assertEqual(p.verdict, "CONSEQUENCE_TRIGGERED")
        self.assertAlmostEqual(p.cash["per_100"], 0.5)
        self.assertEqual(p.owed_total, (3_500_000.0, 3_500_000.0))
        self.assertEqual([d for d, _ in p.cash["schedule"]], ["2026-05-29", "2027-05-29", "2028-05-29", "2029-05-29"])

    def test_lq_first_period_is_prorated(self):
        c = consequence_cash(spec("HO02"))
        first = c.schedule[0]
        self.assertEqual(first[0], "2025-03-31")
        self.assertAlmostEqual(first[1], 0.125 * 182 / 365, places=6)
        self.assertAlmostEqual(c.per_100, 0.125 * (7 + 182 / 365), places=6)

    def test_loreal_premium_follows_the_number_missed(self):
        p = price(spec("HO11"))
        self.assertEqual(p.cash["per_100"], 0.25)        # two of three SPTs missed
        self.assertEqual(p.cash["total"], 3_125_000.0)

    def test_orico_donation_goes_to_a_third_party(self):
        p = price(spec("NF40"))
        self.assertEqual(p.cash["payee"], "third party")
        self.assertEqual(p.cash["total"], 20_000_000.0)

    def test_ana_headline_misassigns_sixty_million_yen(self):
        p = price(spec("NF05"))
        self.assertEqual(p.verdict, "MISSED_NO_CONSEQUENCE")
        self.assertEqual(p.owed_total, (0.0, 0.0))
        self.assertEqual(p.headline_error_total, 60_000_000.0)
        self.assertIn("donation_date", p.cash["missing"])

    def test_shui_on_only_the_yearly_rate_is_known(self):
        p = price(spec("HO15"))
        self.assertIsNone(p.cash["per_100"])
        self.assertEqual(p.headline_error_total_per_year, 1_000_000.0)


class Invariants(unittest.TestCase):
    def test_undeterminable_gives_an_interval(self):
        s = copy.deepcopy(spec("HO01"))
        for t in s["spts"]:
            t["observed"] = None
            t.pop("observed_reduction_pct", None)
        p = price(s)
        self.assertEqual(p.verdict, "UNDETERMINABLE")
        self.assertEqual(p.owed_total, (0.0, 3_500_000.0))
        self.assertIsNone(p.headline_error_total)

    def test_met_owes_nothing(self):
        p = price(spec("CS07"))
        self.assertEqual(p.owed_per_100, (0.0, 0.0))

    def test_call_counts_stepped_accrued_interest(self):
        s = copy.deepcopy(spec("HO01"))
        s["economics"]["first_call"] = {"date": "2028-11-29", "price_pct": 100}
        c = consequence_cash(s)
        # three full stepped coupons, plus half a period of stepped accrual
        self.assertAlmostEqual(c.if_called_per_100, 0.375 + 0.125 * 184 / 365, places=4)
        self.assertLess(c.if_called_per_100, c.per_100)

    def test_pv_falls_with_the_discount_rate(self):
        s = spec("HO02")
        pv = [consequence_cash(s, r).pv_per_100 for r in (0.0, 0.03, 0.06)]
        self.assertAlmostEqual(pv[0], consequence_cash(s).per_100, places=6)
        self.assertTrue(pv[0] > pv[1] > pv[2])

    def test_missing_fields_are_reported_not_guessed(self):
        s = copy.deepcopy(spec("F207"))
        del s["economics"]["maturity"]
        c = consequence_cash(s)
        self.assertIn("maturity", c.missing)
        self.assertIsNone(c.per_100)
        self.assertEqual(c.per_100_per_year, 0.25)

    def test_payee_map(self):
        self.assertEqual(payee("coupon_step_up"), "bondholders")
        self.assertEqual(payee("credit_purchase"), "third party")
        self.assertEqual(payee("mandatory_redemption"), "other")


class Cli(unittest.TestCase):
    def test_price_and_portfolio_run(self):
        import contextlib, io
        from greenclause.cli import main
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(main(["price", "NF05"]), 0)
            self.assertEqual(main(["portfolio"]), 0)
        out = buf.getvalue()
        self.assertIn("headline reading misassigns: JPY 60,000,000", out)
        self.assertIn("EUR 3,500,000", out)


if __name__ == "__main__":
    unittest.main()
