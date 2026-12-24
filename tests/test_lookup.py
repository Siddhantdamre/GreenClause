import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from greenclause.cli import main
from greenclause.lookup import SpecNotFound, get


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class UnknownIds(unittest.TestCase):
    def test_unknown_id_is_one_readable_line(self):
        for cmd in ("check", "price"):
            with self.subTest(cmd):
                code, out, err = run(cmd, "ZZ99")
                self.assertEqual((code, out), (1, ""))
                self.assertIn("no bundled bond has the id 'ZZ99'", err)
                self.assertIn("greenclause list", err)
                self.assertEqual(err.count("\n"), 1)

    def test_near_miss_is_suggested(self):
        self.assertIn("NF05", run("check", "NF5")[2])

    def test_missing_file_is_readable(self):
        code, _, err = run("check", str(Path(tempfile.gettempdir()) / "nope.json"))
        self.assertEqual(code, 1)
        self.assertIn("no such file", err)

    def test_unknown_baseline_is_readable(self):
        code, _, err = run("check", "CS07", "--baseline", "nope")
        self.assertEqual(code, 1)
        self.assertIn("original, recalculated", err)

    def test_ids_ignore_case(self):
        self.assertEqual(get("nf05")["id"], "NF05")
        with self.assertRaises(SpecNotFound):
            get("")


if __name__ == "__main__":
    unittest.main()
