"""Write frame.jsonl: eligible bonds WITHOUT observed values or margins."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT), str(HERE.parent / "2026_12_11"), str(HERE.parent / "2026_12_11_enriched")]
from greenclause.data import outcome_blind  # noqa
from score_f2 import f2_specs  # noqa
from score_enriched import enriched_specs  # noqa
EXCL = {"N02"}
GHG = ("ghg", "co2", "scope", "emission", "carbon", "sox", "aer")


def numeric(sp):
    o = sp.get("observed")
    if sp.get("type") == "threshold":
        return isinstance(o, (int, float)) and isinstance(sp.get("threshold"), (int, float))
    if sp.get("type") == "reduction":
        return isinstance(sp.get("required_reduction_pct"), (int, float)) and (
            isinstance(sp.get("observed_reduction_pct"), (int, float)) or isinstance(o, (int, float)))
    return False


def urls(s):
    ev = s.get("evidence") or {}
    out = []
    for v in ev.values():
        if isinstance(v, dict) and v.get("url"):
            out.append(v["url"])
    return out


rows = []
for s in outcome_blind() + f2_specs() + enriched_specs():
    if s["id"] in EXCL or not any(numeric(sp) for sp in s["spts"]):
        continue
    kpis = " ".join(sp.get("kpi", "") for sp in s["spts"] if numeric(sp)).lower()
    rows.append(dict(id=s["id"], issuer=s.get("issuer"), instrument=s.get("instrument"),
                     isin=s.get("identifier"), observation_date=s.get("observation_date"),
                     kpi_class="GHG" if any(g in kpis for g in GHG) else "other",
                     evidence_urls=urls(s)))
(HERE / "frame.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
print(len(rows), "bonds;", sum(r["kpi_class"] == "GHG" for r in rows), "GHG")
