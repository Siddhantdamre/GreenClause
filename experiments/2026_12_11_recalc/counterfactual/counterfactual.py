"""Exploratory follow-up to H11: for each bond coded YES, which SPT moved, which SPT
made the bond 'near', and what is the margin under each baseline version where both are known.

NOT preregistered (see README.md). Reads the frozen RESULTS_RECALC.json and the specs.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = HERE.parent
sys.path[:0] = [str(R.parent.parent), str(R.parent / "2026_12_11"), str(R.parent / "2026_12_11_enriched"), str(R)]
from greenclause.data import outcome_blind  # noqa
from score_f2 import f2_specs  # noqa
from score_enriched import enriched_specs  # noqa
from score_recalc import margins  # noqa

# SPTs touched by the documented change (from R_codes quotes, fixed before this script ran)
AFFECTED = {"HO11": ["KPI1b"], "F203": ["SPT1.1"], "HO01": ["KPI3a", "KPI3b"], "HO16": ["SPT"],
            "F202": ["KPI2", "KPI3"], "F207": ["SPT1"], "E17": ["SPT"]}

specs = {s["id"]: s for s in outcome_blind() + f2_specs() + enriched_specs()}
res = json.loads((R / "RESULTS_RECALC.json").read_text())
near = {r["id"]: r["near"] for r in res["rows"]}
out = []
for bid, aff in AFFECTED.items():
    s = specs[bid]
    ms = margins(s)
    closest = min(ms, key=lambda t: abs(t[1]))
    versions = []
    for sp in s["spts"]:
        bv = sp.get("baseline_versions") or {}
        if sp["id"] in aff and len(bv) > 1 and isinstance(sp.get("observed"), (int, float)):
            for name, v in bv.items():
                red = (v["value"] - sp["observed"]) / v["value"] * 100
                versions.append({"spt": sp["id"], "version": name, "binding": name == sp.get("binding_baseline"),
                                 "reduction_pct": round(red, 2), "required": sp["required_reduction_pct"],
                                 "met": red >= sp["required_reduction_pct"],
                                 "rel_margin": round((red - sp["required_reduction_pct"]) / sp["required_reduction_pct"], 4)})
    row = {"id": bid, "issuer": s["issuer"], "near": near[bid], "affected_spts": aff,
           "closest_spt": closest[0], "closest_margin": round(closest[1], 4),
           "closeness_driven_by_affected_spt": closest[0] in aff, "baseline_versions": versions}
    out.append(row)
(HERE / "COUNTERFACTUAL.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for r in out:
    print(r["id"], "near" if r["near"] else "far", "closest:", r["closest_spt"], r["closest_margin"],
          "affected:", r["affected_spts"], "driven_by_affected:", r["closeness_driven_by_affected_spt"])
    for v in r["baseline_versions"]:
        print("    ", v)
