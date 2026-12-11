"""Optional extraction hook.

The checker never calls a model. Specs are written by hand (or by any tool)
from the bond terms and the issuer report. If you want a model to draft a spec,
pass any ``complete(prompt) -> str`` function to ``LLMExtractor``; the result is
schema-validated and still has to be reviewed against the quoted sources. No
provider SDK or API key is required by this package.
"""
from __future__ import annotations

import json
from typing import Callable

from .schema import SCHEMA, validate

FIELD_LIST = """Extract these fields from the bond's own documents, quoting each verbatim with its URL:
F1 defined term of every KPI (scope, perimeter, unit)
F2 observation date or measurement window (single year, cumulative, average)
F3 the binding threshold for THIS bond (not an internal or science-based target)
F4 baseline value, year, version, and any recalculation/restatement rule
F5 consequence and its aggregation rule (any miss, two or more misses, all)
Then give the observed value from the issuer report for the observation window."""


class LLMExtractor:
    def __init__(self, complete: Callable[[str], str]):
        self.complete = complete

    def prompt(self, terms_text: str, report_text: str) -> str:
        return (f"{FIELD_LIST}\n\nReturn only JSON valid against this schema:\n{json.dumps(SCHEMA)}\n\n"
                f"--- BOND TERMS ---\n{terms_text}\n\n--- ISSUER REPORT ---\n{report_text}\n")

    def extract(self, terms_text: str, report_text: str) -> dict:
        raw = self.complete(self.prompt(terms_text, report_text))
        start, end = raw.find("{"), raw.rfind("}")
        spec = json.loads(raw[start:end + 1])
        errs = validate(spec)
        if errs:
            raise ValueError("extracted spec failed validation: " + "; ".join(errs))
        spec.setdefault("notes", []).append("Drafted by an extraction model; verify every field against its quote.")
        return spec
