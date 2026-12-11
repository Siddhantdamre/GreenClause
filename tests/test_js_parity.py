"""The demo's JavaScript checker gives the same verdicts as the Python checker on every bundled spec."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from greenclause import check, headline_verdict
from greenclause.data import case_series, outcome_blind

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "node not installed")
class JsParity(unittest.TestCase):
    def test_same_verdicts(self):
        specs = outcome_blind() + case_series()
        script = (
            f"const GC=require({json.dumps(str(ROOT / 'demo' / 'checker.js'))});"
            "const specs=JSON.parse(require('fs').readFileSync(0,'utf8'));"
            "const out=specs.map(s=>({id:s.id,v:GC.check(s).verdict,h:GC.headline(s).direction,"
            "o:s.spts.some(x=>x.baseline_versions)?GC.check(s,'original').verdict:null}));"
            "process.stdout.write(JSON.stringify(out));"
        )
        res = subprocess.run([NODE, "-e", script], input=json.dumps(specs), capture_output=True, text=True, check=True)
        js = {r["id"]: r for r in json.loads(res.stdout)}
        for s in specs:
            with self.subTest(i=s["id"]):
                self.assertEqual(js[s["id"]]["v"], check(s).verdict)
                self.assertEqual(js[s["id"]]["h"], headline_verdict(s)["direction"])
                if js[s["id"]]["o"]:
                    self.assertEqual(js[s["id"]]["o"], check(s, "original").verdict)

    def test_demo_page_is_built_from_current_sources(self):
        built = (ROOT / "demo" / "index.html").read_text(encoding="utf-8")
        self.assertIn((ROOT / "demo" / "checker.js").read_text(encoding="utf-8"), built)
        for s in outcome_blind():
            self.assertIn(f'"id":"{s["id"]}"', built)


if __name__ == "__main__":
    unittest.main()
