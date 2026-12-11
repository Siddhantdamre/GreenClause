"""Validate an instrument spec. Uses jsonschema when installed, else a built-in subset."""
from __future__ import annotations

import json
from pathlib import Path

SCHEMA = json.loads((Path(__file__).parent / "instrument.schema.json").read_text(encoding="utf-8"))


def validate(spec: dict) -> list:
    try:
        import jsonschema  # optional
    except ImportError:
        return _basic(spec)
    v = jsonschema.Draft202012Validator(SCHEMA)
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in v.iter_errors(spec)]


def _basic(spec: dict) -> list:
    errs = [f"<root>: missing {k}" for k in SCHEMA["required"] if k not in spec]
    for i, s in enumerate(spec.get("spts", [])):
        for k in ("id", "kpi", "type"):
            if k not in s:
                errs.append(f"spts/{i}: missing {k}")
        if s.get("type") not in ("threshold", "reduction", "boolean", "rating"):
            errs.append(f"spts/{i}: bad type {s.get('type')!r}")
    trig = spec.get("consequence", {}).get("trigger", {})
    if trig.get("rule") not in ("any", "at_least", "all"):
        errs.append("consequence/trigger: bad rule")
    return errs
