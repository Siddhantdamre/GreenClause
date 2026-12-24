"""Post hoc: what the accounting-basis rule does to the 37-bond pool.

Not a preregistered test. The rule was written after the Worley result was
known, so its numbers never replace the frozen ones (RESULTS_NEAR.json).
Writes RESULTS_BASIS.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT)] + [str(HERE.parent / d) for d in ("2026_12_11", "2026_12_11_enriched", "2026_12_11_near")]

from greenclause import check, check_with_basis, headline_verdict  # noqa: E402
from greenclause.data import outcome_blind  # noqa: E402
from greenclause.lookup import get  # noqa: E402
from greenclause.stats import mcnemar_exact, wilson  # noqa: E402
from score_enriched import enriched_specs  # noqa: E402
from score_f2 import f2_specs  # noqa: E402
from score_near import near_specs, verify  # noqa: E402


def score(rows, arm):
    right = [r[arm] == r["gold"] for r in rows]
    declined = sum(r[arm] == "UNDETERMINABLE" for r in rows)
    b = sum(ok and r["headline"] != r["gold"] for ok, r in zip(right, rows))
    c = sum(not ok and r["headline"] == r["gold"] for ok, r in zip(right, rows))
    return {"correct": sum(right), "declined": declined, "wrong": len(rows) - sum(right) - declined, "n": len(rows),
            "wilson95": wilson(sum(right), len(rows)), "discordant_vs_headline": [b, c], "mcnemar_p": round(mcnemar_exact(b, c), 4)}


def main():
    verify()
    pool = outcome_blind() + f2_specs() + enriched_specs() + near_specs()
    worley = get("CS08")["spts"][0]
    rows, warned = [], []
    for s in pool:
        # E17 is frozen without its second reading; the worked spec CS08 carries both.
        updated = {**s, "spts": [{**worley, "id": s["spts"][0]["id"]}]} if s["id"] == "E17" else s
        if check_with_basis(s)[1]:
            warned.append(s["id"])
        rows.append({"id": s["id"], "gold": s["gold"]["verdict"], "headline": headline_verdict(s)["direction"],
                     "frozen": check(s).direction, "with_basis_rule": check_with_basis(updated)[0].direction})
    rows = [r for r in rows if r["gold"] in ("BREACH", "COMPLIANT")]
    res = {"status": "post hoc, not preregistered", "frozen_checker": score(rows, "frozen"),
           "with_basis_rule": score(rows, "with_basis_rule"),
           "changed": [r for r in rows if r["frozen"] != r["with_basis_rule"]],
           "warned_basis_not_recorded": warned}
    (HERE / "RESULTS_BASIS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
