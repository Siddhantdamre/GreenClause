"""Headline reader: the baseline the paper compares against.

Implements the frozen headline rule (R1-R6, supplementary headline_rule.md):
take the issuer's most prominent figure, compare it with the target printed
next to it, call BREACH on any miss, let a categorical issuer statement in the
same document override the arithmetic, and ignore the contract's averaging,
baseline version, aggregation and consequence. This is how a reader who does
not open the contract reaches a verdict.
"""
from __future__ import annotations

from .checker import _compare


def headline_verdict(spec: dict) -> dict:
    h = spec.get("headline")
    if not h or not h.get("readings"):
        return {"direction": "UNDETERMINABLE", "detail": ["no headline figure or target recorded (R1/R4)"]}
    detail = []
    cat = h.get("categorical")
    misses = 0
    for r in h["readings"]:
        ok = _compare(r["observed"], r["comparator"], r["target"])
        misses += not ok
        detail.append(f"{r['label']}: {r['observed']} {r['comparator']} {r['target']}: {'met' if ok else 'missed'}")
    if cat == "achieved":
        direction, why = "COMPLIANT", "categorical issuer statement 'achieved' overrides arithmetic (R5)"
    elif cat == "not_achieved":
        direction, why = "BREACH", "categorical issuer statement 'not achieved' overrides arithmetic (R5)"
    else:
        direction = "BREACH" if misses else "COMPLIANT"
        why = f"any-miss aggregation (R5): {misses} miss(es); contract trigger and consequence ignored (R6)"
    detail.append(why)
    return {"direction": direction, "detail": detail}
