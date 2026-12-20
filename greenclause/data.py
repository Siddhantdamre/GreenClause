"""Load the bundled instrument specs."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data"


def load_spec(path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def outcome_blind() -> list:
    """The 26 instruments drawn outcome-blind from two pre-specified frames (paper Section 6.10)."""
    return [load_spec(p) for p in sorted((ROOT / "outcome_blind").glob("*.json"))]


def case_series() -> list:
    return [load_spec(p) for p in sorted((ROOT / "case_series").glob("*.json"))]


def find(instrument_id: str) -> dict:
    for p in list((ROOT / "outcome_blind").glob("*.json")) + list((ROOT / "case_series").glob("*.json")):
        if p.name.split("_")[0].upper() == instrument_id.upper():
            return load_spec(p)
    raise KeyError(instrument_id)


def economics() -> dict:
    """Cash terms of each instrument's consequence (data/economics.json), keyed by id."""
    with open(ROOT / "economics.json", encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if not k.startswith("_")}


def with_economics(spec: dict) -> dict:
    """The spec with its ``economics`` block filled from data/economics.json when it has none."""
    if spec.get("economics"):
        return spec
    e = economics().get(spec["id"])
    return {**spec, "economics": e} if e else spec
