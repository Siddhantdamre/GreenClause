"""Decide which building settings may be touched, by how much, and which never.

Input is a plain points list (one dict per writable point), the kind a building
management system can export: name, kind, and what it serves.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# Never adjusted, whatever the potential saving.
#  - domestic hot water: lowering it can let Legionella grow
#  - clinical, laboratory, food-safety and IT rooms: the temperature is the job
_WORDS = ("shw swh dhw domestic operating or icu patient pat lab labs laboratory er exam surgery surgical freezer "
          "refrigeration refrigerator cooler case cases kitchen datacenter server critical humidity humidistat").split()
NEVER = re.compile(r"(?<![a-z])(?:" + "|".join(_WORDS) + r")(?![a-z])|shwsys|swhsys|water.?heater|data.?cent", re.I)

CLINICAL = re.compile(r"(?<![a-z])(?:or|icu|patient|pat|er|surgery|surgical|operating|critical)(?![a-z])", re.I)
CENTRAL = {"supply_air_temp", "chilled_water_temp", "hot_water_temp", "condenser_water_temp", "fan_schedule"}


def _words(p: dict) -> str:
    """Split CamelCase so 'BathKitchen' is read as two words."""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", f"{p['name']} {p.get('serves', '')}")


# kind -> (step, unit, label, limits on the value actually written)
CATALOGUE = {
    "zone_cooling_setpoint": (+1.0, "degC", "Cool occupied rooms to 1 degree warmer", (20.0, 25.5)),
    "zone_heating_setpoint": (-1.0, "degC", "Heat occupied rooms to 1 degree cooler", (19.5, 24.0)),
    "supply_air_temp": (+2.0, "degC", "Send out air 2 degrees warmer", (10.0, 18.0)),
    "chilled_water_temp": (+2.0, "degC", "Make chilled water 2 degrees warmer", (5.0, 12.0)),
    "hot_water_temp": (-12.0, "degC", "Make heating water 12 degrees cooler", (55.0, 90.0)),
    "condenser_water_temp": (-3.0, "degC", "Let cooling towers run 3 degrees colder", (18.0, 32.0)),
    "fan_schedule": (-1.0, "h", "Start the fans 1 hour later", (0.0, 1.0)),
}


@dataclass
class Knob:
    kind: str
    points: list[str] = field(default_factory=list)

    @property
    def step(self): return CATALOGUE[self.kind][0]
    @property
    def label(self): return CATALOGUE[self.kind][2]

    def apply(self, base: float) -> float:
        """Value to write when the knob is on, given what the building would do anyway."""
        lo, hi = CATALOGUE[self.kind][3]
        if self.kind == "fan_schedule":
            raise ValueError("fan schedules are shifted in time, not offset")
        # Unoccupied setbacks are already at or beyond the target: leave them alone.
        if self.kind == "zone_cooling_setpoint" and base >= hi: return base
        if self.kind == "zone_heating_setpoint" and base <= lo: return base
        v = base + self.step
        # Clamp only in the direction of travel, and never move the wrong way.
        return max(base, min(v, hi)) if self.step > 0 else min(base, max(v, lo))


def discover(points: list[dict]) -> tuple[list[Knob], list[dict]]:
    """Group writable points into knobs. Returns (knobs, points refused with a reason)."""
    found: dict[str, Knob] = {}
    refused = []
    clinical = any(CLINICAL.search(_words(p)) for p in points)
    for p in points:
        text = _words(p)
        if NEVER.search(text):
            refused.append({**p, "reason": "protected: hygiene, clinical, food or IT"})
        elif p.get("driven"):
            refused.append({**p, "reason": "another program already controls this point"})
        elif clinical and p["kind"] in CENTRAL:
            refused.append({**p, "reason": "protected: central plant also serves clinical rooms"})
        elif p["kind"] not in CATALOGUE:
            refused.append({**p, "reason": "not a setting this version knows how to test safely"})
        else:
            k = found.setdefault(p["kind"], Knob(p["kind"]))
            if p["name"] not in k.points: k.points.append(p["name"])
    return [found[k] for k in CATALOGUE if k in found], refused
