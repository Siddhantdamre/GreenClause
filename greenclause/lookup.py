"""Find a spec by id or path, with a readable error when there is none.

``data.find`` covers the 26 outcome-blind bonds and the case series, which feed
the experiments. ``data/worked/`` holds cases added after those were frozen, so
they can be checked without entering any reported count.
"""
from __future__ import annotations

import difflib
from pathlib import Path

from . import data

WORKED = data.ROOT / "worked"


class SpecNotFound(LookupError):
    """No spec with that id or at that path. The message is written for the user."""


def worked() -> list:
    return [data.load_spec(p) for p in sorted(WORKED.glob("*.json"))]


def bundled() -> list:
    return data.outcome_blind() + data.case_series() + worked()


def get(target: str) -> dict:
    """The spec for a bundled id (any case) or a path to a spec JSON file."""
    if target.lower().endswith(".json"):
        if not Path(target).is_file():
            raise SpecNotFound(f"no such file: {target}")
        return data.load_spec(target)
    specs = {s["id"].upper(): s for s in bundled()}
    try:
        return specs[target.upper()]
    except KeyError:
        near = difflib.get_close_matches(target.upper(), specs, n=3, cutoff=0.6)
        hint = f" Did you mean {', '.join(near)}?" if near else ""
        raise SpecNotFound(f"no bundled bond has the id '{target}'.{hint} "
                           "Run 'python -m greenclause list' to see every id.") from None
