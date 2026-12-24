"""Scope 2 accounting basis: decline when the contract does not say which one binds.

The GHG Protocol allows two Scope 2 figures, market-based and location-based.
When a covenant covers Scope 2 and does not name one, both are readings of the
same term, and they can fall on opposite sides of the threshold (Worley, CS08).

An SPT may carry an ``accounting_basis`` block::

    {"stated": null, "readings": {"market-based": {"observed": 31009},
                                  "location-based": {"observed": 57718}}}

``stated`` names the basis the contract fixes, or is null when it is silent.
This module settles that block *before* the checker runs, so ``checker.py``
stays byte-identical to the version frozen for the experiments:

* basis stated: its reading is used;
* silent, and every recorded reading gives the same status: that status stands;
* silent, and the readings disagree: the observed value is withheld, and the
  checker's three-valued trigger decides whether that leaves the verdict open;
* Scope 2 KPI with no basis recorded at all: the verdict stands with a warning.
"""
from __future__ import annotations

import copy
import re
from dataclasses import dataclass, field
from typing import Optional

from .checker import Verdict, check, evaluate_spt

_SCOPE_2 = re.compile(r"\bscopes?\s*(?:2\b|1\s*(?:\+|&|,|/|and)\s*2\b|1\s*(?:-|–|to)\s*[23]\b)", re.I)
_NAMED = re.compile(r"\b(?:market|location)[- ]based\b", re.I)


@dataclass
class BasisReport:
    """What was settled per SPT: ``withheld`` maps an SPT id to the reason."""
    withheld: dict = field(default_factory=dict)
    warnings: list = field(default_factory=list)


def resolve(spec: dict, baseline_version: Optional[str] = None) -> tuple[dict, BasisReport]:
    """Return a copy of the spec with each accounting basis settled, and a report."""
    out, rep = copy.deepcopy(spec), BasisReport()
    for spt in out["spts"]:
        block = spt.get("accounting_basis")
        if not block:
            if spt.get("observed") is not None or spt.get("observed_reduction_pct") is not None:
                if _SCOPE_2.search(spt["kpi"]) and not _NAMED.search(spt["kpi"]):
                    rep.warnings.append(f"{spt['id']}: covers Scope 2, but the spec does not record whether the "
                                        "contract uses the market-based or the location-based figure")
            continue
        readings, stated = block["readings"], block.get("stated")
        if stated is not None:
            if stated not in readings:
                raise ValueError(f"SPT {spt['id']}: stated basis {stated!r} has no reading in {sorted(readings)}")
            spt["observed"] = readings[stated]["observed"]
            continue
        results = {name: evaluate_spt({**spt, "observed": r["observed"]}, baseline_version)
                   for name, r in readings.items()}
        shown = "; ".join(f"{name} {r.status} ({r.computation})" for name, r in results.items())
        if len({r.status for r in results.values()}) == 1 and len(results) > 1:
            spt["observed"] = next(iter(readings.values()))["observed"]
            rep.warnings.append(f"{spt['id']}: the contract does not state the accounting basis; "
                                f"every recorded reading agrees: {shown}")
        elif len(results) > 1:
            spt["observed"] = None
            spt.pop("observed_reduction_pct", None)
            rep.withheld[spt["id"]] = f"the contract does not state the accounting basis, and the readings disagree: {shown}"
        else:
            spt["observed"] = next(iter(readings.values()))["observed"]
            rep.warnings.append(f"{spt['id']}: the contract does not state the accounting basis "
                                f"and only one reading is recorded: {shown}")
    return out, rep


def check_with_basis(spec: dict, baseline_version: Optional[str] = None) -> tuple[Verdict, list]:
    """``check`` after settling the accounting basis. Returns the verdict and any warnings."""
    settled, rep = resolve(spec, baseline_version)
    v = check(settled, baseline_version)
    if rep.withheld:
        for r in v.spts:
            r["computation"] = rep.withheld.get(r["id"], r["computation"])
        v.evidence_chain[2]["detail"] = [
            f"{r['id']}: {r['status']} ({r['computation']})" + ("" if r["binding"] else " [not linked to consequence]")
            for r in v.spts]
    return v, rep.warnings
