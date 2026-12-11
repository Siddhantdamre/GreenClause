"""Re-run the paper's outcome-blind comparison (Section 6.10) with the checker."""
from __future__ import annotations

from .checker import check
from .data import outcome_blind
from .headline import headline_verdict
from .stats import wilson, mcnemar_exact


def run() -> dict:
    rows = []
    for spec in outcome_blind():
        v = check(spec)
        h = headline_verdict(spec)
        gold = spec["gold"]["verdict"]
        rows.append(dict(id=spec["id"], issuer=spec["issuer"], gold=gold, tier=spec["gold"]["tier"],
                         checker=v.direction, checker_label=v.verdict, checker_ok=v.direction == gold,
                         headline=h["direction"], headline_ok=h["direction"] == gold,
                         paper_B=spec["paper_arms"]["field_instructed_B"], paper_H=spec["paper_arms"]["headline_rule_H"]))
    n = len(rows)
    k_c = sum(r["checker_ok"] for r in rows)
    k_h = sum(r["headline_ok"] for r in rows)
    det = [r for r in rows if r["headline"] in ("BREACH", "COMPLIANT")]
    differ = [r for r in det if r["headline"] != r["gold"]]
    b = sum(r["checker_ok"] and not r["headline_ok"] for r in rows)
    c = sum(r["headline_ok"] and not r["checker_ok"] for r in rows)
    return dict(
        rows=rows,
        n=n,
        breaches=sum(r["gold"] == "BREACH" for r in rows),
        checker_correct=k_c, checker_wilson=wilson(k_c, n),
        checker_undeterminable=[r["id"] for r in rows if r["checker"] == "UNDETERMINABLE"],
        headline_correct=k_h,
        headline_differ=len(differ), headline_determinable=len(det), headline_differ_ids=[r["id"] for r in differ],
        headline_differ_wilson=wilson(len(differ), len(det)),
        mcnemar_checker_vs_headline=dict(discordant=(b, c), p=round(mcnemar_exact(b, c), 4)),
        matches_paper_B=sum(r["checker"] == r["paper_B"] for r in rows),
        matches_paper_H=sum(r["headline"] == r["paper_H"] for r in rows),
    )
