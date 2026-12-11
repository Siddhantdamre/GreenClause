"""Contract-bound covenant checker.

Given an instrument spec (KPI/SPT definitions, observed figures and the
consequence clause), evaluate every Sustainability Performance Target, apply
the contract's consequence-aggregation rule, and return a verdict with an
evidence chain. Deterministic, standard library only, no model calls.

Verdict labels
--------------
MET                     every binding SPT met
MISSED_NO_CONSEQUENCE   at least one SPT missed, but the trigger rule is not satisfied
CONSEQUENCE_TRIGGERED   the trigger rule is satisfied (step-up, premium, donation, ...)
UNDETERMINABLE          a missing threshold or observed value could change the outcome

Direction (the paper's gold-label space): CONSEQUENCE_TRIGGERED -> BREACH;
MET and MISSED_NO_CONSEQUENCE -> COMPLIANT.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Optional

MET = "MET"
MISSED = "MISSED"
UNKNOWN = "UNDETERMINABLE"

V_MET = "MET"
V_MISSED_NO_CONSEQUENCE = "MISSED_NO_CONSEQUENCE"
V_TRIGGERED = "CONSEQUENCE_TRIGGERED"
V_UNDETERMINABLE = "UNDETERMINABLE"

DIRECTION = {
    V_MET: "COMPLIANT",
    V_MISSED_NO_CONSEQUENCE: "COMPLIANT",
    V_TRIGGERED: "BREACH",
    V_UNDETERMINABLE: "UNDETERMINABLE",
}

CONSEQUENCE_WORDS = {
    "coupon_step_up": "coupon step-up",
    "redemption_premium": "redemption premium",
    "premium_at_maturity": "premium payment at maturity",
    "mandatory_redemption": "mandatory redemption",
    "donation": "donation",
    "credit_purchase": "emission-credit purchase",
    "coupon_step_down_forgone": "loss of the coupon step-down",
    "coupon_grid": "coupon adjustment on the rating grid",
    "coupon_step_up_or_donation": "step-up or donation",
    "unspecified_adjustment": "adjustment to financial characteristics",
}


@dataclass
class SptResult:
    id: str
    kpi: str
    status: str
    binding: bool
    computation: str
    note: Optional[str] = None


@dataclass
class Verdict:
    instrument_id: str
    issuer: str
    verdict: str
    direction: str
    spts: list = field(default_factory=list)
    trigger_rule: str = ""
    missed: int = 0
    unknown: int = 0
    consequence: str = ""
    evidence_chain: list = field(default_factory=list)
    baseline_version: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)


def _fmt(x: Any) -> str:
    if isinstance(x, float):
        return f"{x:,.4f}".rstrip("0").rstrip(".")
    if isinstance(x, int) and not isinstance(x, bool):
        return f"{x:,}"
    return str(x)


def _compare(observed: float, comparator: str, threshold: float) -> bool:
    if comparator == ">=":
        return observed >= threshold
    if comparator == "<=":
        return observed <= threshold
    if comparator == ">":
        return observed > threshold
    if comparator == "<":
        return observed < threshold
    raise ValueError(f"unknown comparator {comparator!r}")


def _baseline_for(spt: dict, baseline_version: Optional[str]) -> tuple[Optional[float], Optional[str]]:
    """Resolve the baseline the contract binds to.

    A spec may carry several baseline versions (e.g. original vs recalculated
    after a Recalculation Event). The spec's ``binding_baseline`` names the one
    the contract uses; ``baseline_version`` lets a caller ask "what if".
    """
    versions = spt.get("baseline_versions")
    if versions:
        name = baseline_version or spt.get("binding_baseline")
        if name not in versions:
            raise KeyError(f"SPT {spt['id']}: baseline version {name!r} not in {sorted(versions)}")
        return versions[name]["value"], name
    return spt.get("baseline"), None


def evaluate_spt(spt: dict, baseline_version: Optional[str] = None) -> SptResult:
    t = spt["type"]
    binding = spt.get("binding", True)
    note = spt.get("note")
    obs = spt.get("observed")

    if t == "threshold":
        thr, comp, unit = spt.get("threshold"), spt["comparator"], spt.get("unit", "")
        if thr is None or obs is None:
            missing = "threshold" if thr is None else "observed value"
            return SptResult(spt["id"], spt["kpi"], UNKNOWN, binding, f"{missing} not available", note)
        ok = _compare(obs, comp, thr)
        comp_txt = f"observed {_fmt(obs)} {unit} {comp} threshold {_fmt(thr)} {unit}".replace("  ", " ")
        return SptResult(spt["id"], spt["kpi"], MET if ok else MISSED, binding,
                         f"{comp_txt}: {'true' if ok else 'false'}", note)

    if t == "reduction":
        req = spt["required_reduction_pct"]
        base, version = _baseline_for(spt, baseline_version)
        red = spt.get("observed_reduction_pct")
        if obs is not None and base is not None:
            red = (base - obs) / base * 100.0
            how = f"reduction = ({_fmt(base)} - {_fmt(obs)}) / {_fmt(base)} = {red:.1f}%"
            if version:
                how += f" [baseline version: {version}]"
        elif red is not None:
            how = f"reported reduction {red:.2f}%"
        else:
            return SptResult(spt["id"], spt["kpi"], UNKNOWN, binding, "observed value or baseline not available", note)
        ok = red >= req
        return SptResult(spt["id"], spt["kpi"], MET if ok else MISSED, binding,
                         f"{how} >= required {_fmt(req)}%: {'true' if ok else 'false'}", note)

    if t == "boolean":
        if obs is None:
            return SptResult(spt["id"], spt["kpi"], UNKNOWN, binding, "status not available", note)
        txt = spt.get("observed_text")
        return SptResult(spt["id"], spt["kpi"], MET if obs else MISSED, binding,
                         f"target condition {'achieved' if obs else 'not achieved'}" + (f" (report: {txt})" if txt else ""), note)

    if t == "rating":
        scale, minimum = spt["scale"], spt["minimum"]
        if obs is None:
            return SptResult(spt["id"], spt["kpi"], UNKNOWN, binding, "rating not available", note)
        ok = scale.index(obs) >= scale.index(minimum)
        return SptResult(spt["id"], spt["kpi"], MET if ok else MISSED, binding,
                         f"rating {obs} {'at or above' if ok else 'below'} minimum {minimum}", note)

    raise ValueError(f"unknown SPT type {t!r}")


def _trigger(rule: dict, missed: int, unknown: int, n: int) -> Optional[bool]:
    """Three-valued trigger: True, False, or None when unknown SPTs could decide it."""
    kind = rule.get("rule", "any")
    if kind == "any":
        k = 1
    elif kind == "at_least":
        k = int(rule["k"])
    elif kind == "all":
        k = n
    else:
        raise ValueError(f"unknown trigger rule {kind!r}")
    if missed >= k:
        return True
    if missed + unknown < k:
        return False
    return None


def _rule_text(rule: dict, n: int) -> str:
    kind = rule.get("rule", "any")
    if kind == "any":
        return f"any 1 of {n} binding SPTs missed"
    if kind == "at_least":
        return f"{rule['k']} or more of {n} binding SPTs missed"
    return f"all {n} binding SPTs missed"


def check(spec: dict, baseline_version: Optional[str] = None) -> Verdict:
    results = [evaluate_spt(s, baseline_version) for s in spec["spts"]]
    binding = [r for r in results if r.binding]
    n = len(binding)
    missed = sum(r.status == MISSED for r in binding)
    unknown = sum(r.status == UNKNOWN for r in binding)
    cons = spec["consequence"]
    rule = cons.get("trigger", {"rule": "any"})
    fired = _trigger(rule, missed, unknown, n)

    if fired is None:
        verdict = V_UNDETERMINABLE
    elif fired:
        verdict = V_TRIGGERED
    elif missed:
        verdict = V_MISSED_NO_CONSEQUENCE
    else:
        # Unknown non-deciding SPTs cannot fire the trigger, so the outcome is still MET.
        verdict = V_MET

    ev = spec.get("evidence", {})
    chain = []

    def cite(key):
        e = ev.get(key) or {}
        return {"clause": key, "quote": e.get("quote"), "url": e.get("url")}

    chain.append({"step": 1, "what": "Defined term (KPI) and binding threshold",
                  "detail": "; ".join(f"{s['id']}: {s['kpi']}" for s in spec["spts"]),
                  "sources": [cite("kpi_definition (F1)"), cite("binding_threshold (F3)")]})
    chain.append({"step": 2, "what": "Observation window and baseline version",
                  "detail": f"observation date {spec.get('observation_date') or 'not located'}"
                            + (f"; baseline version: {baseline_version}" if baseline_version else ""),
                  "sources": [cite("observation_window (F2)"), cite("baseline_and_restatement (F4)")]})
    chain.append({"step": 3, "what": "Observed figure against each SPT",
                  "detail": [f"{r.id}: {r.status} ({r.computation})" + ("" if r.binding else " [not linked to consequence]")
                             for r in results],
                  "sources": [cite("observed_value")]})
    word = CONSEQUENCE_WORDS.get(cons.get("type"), cons.get("type", "consequence"))
    outcome = {True: f"trigger satisfied: {word} applies", False: "trigger not satisfied: no consequence",
               None: "cannot decide: missing values could satisfy the trigger"}[fired]
    chain.append({"step": 4, "what": "Consequence aggregation",
                  "detail": f"rule: {_rule_text(rule, n)}; missed {missed}, undeterminable {unknown}; {outcome}. "
                            f"Clause: {cons.get('description', '')}",
                  "sources": [cite("consequence (F5)")]})

    return Verdict(
        instrument_id=spec["id"], issuer=spec.get("issuer", ""), verdict=verdict, direction=DIRECTION[verdict],
        spts=[asdict(r) for r in results], trigger_rule=_rule_text(rule, n), missed=missed, unknown=unknown,
        consequence=cons.get("description", ""), evidence_chain=chain, baseline_version=baseline_version,
    )
