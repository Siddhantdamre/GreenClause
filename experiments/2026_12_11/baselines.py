"""Baseline readers and the verdict mask for EXP-2026-12-11-VALUE-SUITE.

Every function takes an instrument spec in the repository schema and returns
a direction: BREACH, COMPLIANT or UNDETERMINABLE. Rules are fixed in PREREG.md.
"""
from __future__ import annotations

import copy

from greenclause.checker import check, evaluate_spt, MISSED
from greenclause.headline import headline_verdict

B, C, U = "BREACH", "COMPLIANT", "UNDETERMINABLE"


def mask(spec: dict) -> dict:
    """Masking rule M: remove every issuer verdict, keep measurements."""
    s = copy.deepcopy(spec)
    for spt in s["spts"]:
        spt.pop("observed_text", None)               # M2
        if spt["type"] == "boolean":
            spt["observed"] = None                   # M1
    if s.get("headline"):
        s["headline"]["categorical"] = None          # M3
    return s


def b0_majority(spec: dict) -> str:
    return C


def b1_issuer_claim(spec: dict) -> str:
    cat = (spec.get("headline") or {}).get("categorical")
    return {"achieved": C, "not_achieved": B}.get(cat, U)


def b2_headline(spec: dict) -> str:
    return headline_verdict(spec)["direction"]


def b3_any_miss(spec: dict) -> str:
    """Contract figures, but every SPT counts and any miss is a breach."""
    res = [evaluate_spt(s) for s in spec["spts"]]
    if any(r.status == MISSED for r in res):
        return B
    if any(r.status == "UNDETERMINABLE" for r in res):
        return U
    return C


def b4_checker_masked(spec: dict) -> str:
    return check(mask(spec)).direction


def b5_checker(spec: dict) -> str:
    return check(spec).direction


READERS = {
    "B0_majority": b0_majority,
    "B1_issuer_claim": b1_issuer_claim,
    "B2_headline_rule": b2_headline,
    "B3_kpi_any_miss": b3_any_miss,
    "B4_checker_masked": b4_checker_masked,
    "B5_checker": b5_checker,
}
