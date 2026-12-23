"""Run Evenkeel on a site: a state file on disk, one record per finished day, one plan per new day."""
from __future__ import annotations

import csv
import json
import os
import tempfile

from .autopilot import Autopilot, daytype
from .knobs import discover, write_value

NEED = ("cost", "co2", "temp", "weekday")


class Site:
    """Everything is rebuilt from the state file, so a restart cannot change the schedule."""
    def __init__(self, path: str):
        self.path = path; self.state = json.load(open(path))
        self.knobs, self.refused = discover(self.state["points"])
        self.pilot = Autopilot(self.knobs, self.state["seed"], history=self.state.get("history"))
        for r in self.state["days"]: self.pilot.record(r["day"], **{k: v for k, v in r.items() if k != "day"})
        old = self.state.get("ledger_head")
        if old and old != self.pilot.ledger.entries[-1]["hash"]:
            raise ValueError("the saved days no longer match the saved log: the state file was edited")

    @classmethod
    def create(cls, path, points, seed, history=None):
        if os.path.exists(path): raise FileExistsError(path)
        if history is not None and len(history) < 300: raise ValueError("history needs at least 300 days, or leave it out")
        for h in history or []: h.setdefault("type", daytype(int(h["weekday"]), bool(h.get("holiday", False))))
        cls._save(path, dict(points=points, seed=seed, history=history, days=[]))
        return cls(path)

    @staticmethod
    def _save(path, state):
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)))
        with os.fdopen(fd, "w") as f: json.dump(state, f)
        os.replace(tmp, path)       # a crash leaves the old file or the new one, never half of one

    @property
    def today(self): return len(self.pilot.days)

    def plan(self) -> dict:
        on = self.pilot.settings(self.today)
        return dict(day=self.today, change=[dict(kind=k.kind, label=k.label, points=k.points) for k, o in zip(self.knobs, on) if o])

    def finish_day(self, **reading) -> dict:
        miss = [k for k in NEED if reading.get(k) is None]
        if miss: raise ValueError(f"missing readings: {', '.join(miss)}")
        if not reading["cost"] > 0: raise ValueError("energy cost must be above zero; check the meter")
        reading.setdefault("discomfort", None); day = self.today
        self.pilot.record(day, **reading)
        self.state["days"].append(dict(day=day, **reading)); self.state["ledger_head"] = self.pilot.ledger.entries[-1]["hash"]
        self._save(self.path, self.state)
        return self.plan()


async def apply_plan(site: Site, port, occupied: bool = True) -> list[tuple]:
    """Write the settings for now; call it every hour. Points not in the plan go back to the building."""
    out = []; on = site.pilot.settings(site.today)
    active = {p for k, o in zip(site.knobs, on) if o for p in k.points}
    try:
        for p in sorted({p for k in site.knobs for p in k.points}):
            if p in active: out.append((p, *await port.hold(p, lambda v, p=p: write_value(site.knobs, on, p, v, occupied))))
            elif p in port.held: await port.release(p)
    except Exception:
        await port.release_all(); raise
    return out


def read_csv(path) -> list[dict]:
    conv = {"weekday": int, "holiday": lambda v: v.strip().lower() in ("1", "true", "yes")}
    return [{k: (None if v == "" else conv.get(k, float)(v)) for k, v in r.items() if k != "date"} for r in csv.DictReader(open(path, newline=""))]
