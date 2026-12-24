"""Build demo/index.html: a single self-contained page with every bundled spec and the JS checker inlined."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
specs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data" / "outcome_blind").glob("*.json"))]
specs += [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data" / "case_series").glob("*.json"))]
specs += [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data" / "worked").glob("*.json"))]
data = json.dumps(specs, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
checker = (ROOT / "demo" / "checker.js").read_text(encoding="utf-8")
html = (ROOT / "demo" / "template.html").read_text(encoding="utf-8")
html = html.replace("/*CHECKER*/", checker).replace("/*DATA*/", data)
(ROOT / "demo" / "index.html").write_text(html, encoding="utf-8")
print(f"demo/index.html: {len(specs)} specs, {len(html) // 1024} KB")
