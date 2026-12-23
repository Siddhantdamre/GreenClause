"""Tamper-evident log: every entry includes the fingerprint of the one before it."""
from __future__ import annotations

import hashlib
import json


def _digest(prev: str, body: dict) -> str:
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()


class Ledger:
    def __init__(self, entries=None):
        self.entries = list(entries or [])

    def add(self, kind: str, **data) -> dict:
        prev = self.entries[-1]["hash"] if self.entries else "0" * 64
        body = json.loads(json.dumps({"n": len(self.entries), "kind": kind, **data}))
        e = {**body, "prev": prev, "hash": _digest(prev, body)}
        self.entries.append(e)
        return e

    def verify(self) -> bool:
        prev = "0" * 64
        for i, e in enumerate(self.entries):
            body = {k: v for k, v in e.items() if k not in ("prev", "hash")}
            if e["prev"] != prev or body.get("n") != i or e["hash"] != _digest(prev, body): return False
            prev = e["hash"]
        return True
