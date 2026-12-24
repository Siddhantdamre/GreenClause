import contextlib
import copy
import io
import json
import unittest
from pathlib import Path

from greenclause import check, check_with_basis
from greenclause.cli import main
from greenclause.data import case_series, load_spec, outcome_blind
from greenclause.lookup import get, worked
from greenclause.schema import validate

ROOT = Path(__file__).resolve().parents[1]
E17 = next((ROOT / "experiments").rglob("specs/E17.json"))


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class AccountingBasis(unittest.TestCase):
    def setUp(self):
        self.s = copy.deepcopy(get("CS08"))
        self.block = self.s["spts"][0]["accounting_basis"]

    def test_worley_declines_when_the_two_readings_disagree(self):
        v, _ = check_with_basis(self.s)
        self.assertEqual(v.verdict, "UNDETERMINABLE")
        why = v.spts[0]["computation"]
        for part in ("does not state the accounting basis", "31,009", "57,718", "market-based MET", "location-based MISSED"):
            self.assertIn(part, why)

    def test_a_stated_basis_settles_it_either_way(self):
        for basis, verdict in (("market-based", "MET"), ("location-based", "CONSEQUENCE_TRIGGERED")):
            self.block["stated"] = basis
            with self.subTest(basis):
                self.assertEqual(check_with_basis(self.s)[0].verdict, verdict)

    def test_silent_but_agreeing_readings_keep_the_verdict_and_warn(self):
        self.block["readings"]["location-based"]["observed"] = 50000
        v, w = check_with_basis(self.s)
        self.assertEqual(v.verdict, "MET")
        self.assertIn("every recorded reading agrees", w[0])

    def test_a_single_reading_is_not_proof(self):
        del self.block["readings"]["location-based"]
        v, w = check_with_basis(self.s)
        self.assertEqual(v.verdict, "MET")
        self.assertIn("only one reading is recorded", w[0])

    def test_stated_basis_without_a_reading_is_an_error(self):
        self.block["stated"] = "residual-mix"
        with self.assertRaises(ValueError):
            check_with_basis(self.s)

    def test_input_spec_is_not_modified(self):
        before = json.dumps(self.s)
        check_with_basis(self.s)
        self.assertEqual(json.dumps(self.s), before)

    def test_frozen_worley_spec_keeps_its_verdict_but_now_warns(self):
        v, w = check_with_basis(load_spec(E17))
        self.assertEqual(v.verdict, "MET")
        self.assertIn("market-based or the location-based", w[0])

    def test_no_bundled_verdict_changes(self):
        for s in outcome_blind() + case_series():
            with self.subTest(s["id"]):
                self.assertEqual(check_with_basis(s)[0].to_dict(), check(s).to_dict())

    def test_worked_specs_validate(self):
        for s in worked():
            self.assertEqual(validate(s), [])

    def test_command_line_shows_both_readings_and_prices_a_range(self):
        code, out, _ = run("check", "CS08")
        self.assertEqual(code, 0)
        self.assertIn("UNDETERMINABLE", out)
        self.assertIn("location-based MISSED", out)
        self.assertEqual(run("price", "CS08")[0], 0)


if __name__ == "__main__":
    unittest.main()
