"""A stand-in building: US Department of Energy models run in EnergyPlus, day by day.

The autopilot sees only what a real one would: meters, room temperatures, outdoor
temperature. Because the same year can be re-run untouched, the true saving is known.
"""
from __future__ import annotations

import csv
import datetime as dt
import os
import random
import re
import tempfile

from .autopilot import Autopilot, daytype
from .knobs import Knob, busy_hours, discover, write_value

PRICE = {"elec": 0.13, "gas": 0.040}       # USD per kWh; round US commercial figures, change per site
CARBON = {"elec": 0.37, "gas": 0.181}      # kg CO2 per kWh
SITE = ("Site Outdoor Air Drybulb Temperature", "Site Outdoor Air Dewpoint Temperature",
        "Site Diffuse Solar Radiation Rate per Area")
BAND = (19.5, 26.5)                        # EN 16798 category II (20 to 26 degC) with 0.5 K sensor tolerance


def parse(path):
    txt = re.sub(r"!.*", "", open(path, errors="ignore").read())
    return [[f.strip() for f in o.split(",")] for o in txt.split(";") if o.strip()]


def points(objs) -> list[dict]:
    """Writable points of a model, in the form a building system would export them."""
    out, seen = [], set()
    def add(name, kind, serves):
        if name and (name.lower(), kind) not in seen:
            seen.add((name.lower(), kind)); out.append(dict(name=name, kind=kind, serves=serves))
    control = {}
    for o in objs:
        if o[0].lower() == "zonecontrol:thermostat":
            for n in o[5::2]: control.setdefault(n.lower(), []).append(o[2])
    for o in objs:
        t = o[0].lower()
        if t == "thermostatsetpoint:dualsetpoint":
            serves = " ".join(control.get(o[1].lower(), []))
            add(o[2], "zone_heating_setpoint", serves); add(o[3], "zone_cooling_setpoint", serves)
        elif t == "setpointmanager:scheduled" and o[2].lower() == "temperature":
            n = f"{o[1]} {o[3]}".lower()
            kind = ("supply_air_temp" if "sat" in n else "hot_water_temp" if "heatsys" in n else
                    "chilled_water_temp" if "coolsys" in n else "condenser_water_temp" if "tower" in n else "other")
            add(o[3], kind, o[1])
        elif t == "availabilitymanager:nightcycle":
            add(o[3], "fan_schedule", o[1])
    # Points another program already drives (optimum start, for example) are left to it.
    driven = {o[2].lower() for o in objs if o[0].lower() == "energymanagementsystem:actuator"}
    for p in out: p["driven"] = p["name"].lower() in driven
    return out


def extreme_days(epw):
    d = {}
    for r in list(csv.reader(open(epw, errors="ignore")))[8:]:
        d.setdefault((int(r[1]), int(r[2])), []).append(float(r[6]))
    m = {k: sum(v) / len(v) for k, v in d.items() if len(v) == 24 and k != (2, 29)}
    return min(m, key=m.get), max(m, key=m.get)


def second_year(epw, out, seed):
    """Another plausible year for the same place: days reshuffled within +/-10 days, months warmer or cooler."""
    L = open(epw, errors="ignore").read().splitlines(); head, body = L[:8], L[8:]
    days = [body[i:i + 24] for i in range(0, 8760, 24)]; r = random.Random(seed)
    order = sorted(range(365), key=lambda i: i + r.uniform(-10, 10))
    off = [r.gauss(0, 1.0) for _ in range(13)]
    new = []
    for i, j in enumerate(order):
        pos = i / 365 * 12; a = int(pos); shift = off[a] + (off[a + 1] - off[a]) * (pos - a)
        for h, old in zip(days[j], days[i]):
            f, stamp = h.split(","), old.split(",")
            f[:5] = stamp[:5]
            f[6] = f"{float(f[6]) + shift:.1f}"; f[7] = f"{float(f[7]) + shift:.1f}"
            new.append(",".join(f))
    open(out, "w").write("\n".join(head + new) + "\n")
    return out


def prepare(idf, epw, out):
    """Resize the equipment to the local climate and copy each schedule we may override."""
    objs = parse(idf); names = {}
    pts = points(objs); knobs, refused = discover(pts)
    protected = {p["name"].lower() for p in refused if p["reason"].startswith("protected")}
    for k in knobs: k.points = [p for p in k.points if p.lower() not in protected]
    knobs = [k for k in knobs if k.points]
    loads = {o[5].lower() for o in objs if o[0].lower() in ("electricequipment", "lights", "people") and len(o) > 5}
    loads |= {o[i].lower() for o in objs for i in (3,) if o[0].lower() in ("electricequipment", "lights", "people")}
    want = {p.lower() for k in knobs for p in k.points} | loads
    keep = []
    for o in objs:
        t = o[0].lower()
        if t.startswith("output") or t.startswith("sizingperiod") or t == "runperiodcontrol:daylightsavingtime": continue
        if t == "simulationcontrol": o = o[:4] + ["No", "Yes"]      # skip design-day runs, run the weather year
        if t == "runperiod": continue
        keep.append(o)
        if t.startswith("schedule:") and t in ("schedule:compact", "schedule:constant", "schedule:year") and o[1].lower() in want:
            names[o[1].lower()] = (o[1], o[0]); keep.append([o[0], o[1] + "__base"] + o[2:])
    keep.append(["RunPeriod", "year", "1", "1", "", "12", "31", "", "Sunday", "No", "No", "No", "Yes", "Yes"])
    cold, hot = extreme_days(epw)
    for n, (m, d), typ in (("cold", cold, "WinterDesignDay"), ("hot", hot, "SummerDesignDay")):
        keep.append(["SizingPeriod:WeatherFileDays", n, str(m), str(d), str(m), str(d), typ, "No", "No"])
    keep.append(["Meter:Custom", "SITE_ELECTRICITY", "Electricity", "", "Electricity:Facility"])
    open(out, "w").write("\n".join(",\n  ".join(o) + ";" for o in keep))
    zones = [o[1] for o in objs if o[0].lower() == "zone"]
    return dict(knobs=knobs, refused=refused, schedules=names, loads=sorted(loads & set(names)), zones=zones)


def neglected_values(objs) -> dict:
    """What each schedule would hold if someone had switched off its timer: occupied values day and night."""
    out = {}
    for o in objs:
        if o[0].lower() == "schedule:compact":
            v = [float(o[i + 1]) for i, f in enumerate(o[:-1]) if re.match(r"until", f, re.I) and re.match(r"^-?[\d.]+$", o[i + 1])]
            if v: out[o[1].lower()] = v
    return out


def run(idf, epw, controller, change=None, workdir=None, neglect=False, hours=None):
    """Simulate one year. controller(day) -> on/off list; controller may also have .record.

    change: (day, factor) multiplies people, lights and equipment from that day on,
    like a tenant moving in or out. Returns the daily log.
    neglect: fans and room setpoints run at daytime values around the clock, a common fault.
    hours: busy_hours() table, needed by the knobs that act when the building is empty.
    """
    from pyenergyplus.api import EnergyPlusAPI
    tmp = tempfile.TemporaryDirectory(dir=workdir); w = tmp.name
    info = prepare(idf, epw, os.path.join(w, "in.idf")); knobs: list[Knob] = info["knobs"]
    if hasattr(controller, "begin"): controller.begin(knobs)
    api = EnergyPlusAPI(); st = api.state_manager.new_state(); ex, rt = api.exchange, api.runtime
    rt.set_console_output_status(st, False)
    kind_of = {p.lower(): k.kind for k in knobs for p in k.points if k.kind != "setback"}
    point = {p.lower(): p for k in knobs for p in k.points}; vals = neglected_values(parse(idf))
    stuck = {}
    for low, kind in kind_of.items() if neglect else ():
        if low in vals and kind in ("fan_schedule", "zone_heating_setpoint"): stuck[low] = max(vals[low])
        elif low in vals and kind == "zone_cooling_setpoint": stuck[low] = min(vals[low])
    for low, (n, _) in info["schedules"].items(): ex.request_variable(st, "Schedule Value", n + "__base")
    for v in SITE: ex.request_variable(st, v, "Environment")
    for z in info["zones"]:
        ex.request_variable(st, "Zone Mean Air Temperature", z); ex.request_variable(st, "Zone People Occupant Count", z)
    H, log = {}, []; cur = {"day": None}
    J = 3.6e6

    def setup(s):
        H["act"] = []
        for low, (n, typ) in info["schedules"].items():
            a = ex.get_actuator_handle(s, typ, "Schedule Value", n); b = ex.get_variable_handle(s, "Schedule Value", n + "__base")
            if a < 0 or b < 0: raise RuntimeError(f"no handle for {n}")
            H["act"].append((low, a, b))
        H["t"], H["dew"], H["sun"] = (ex.get_variable_handle(s, v, "Environment") for v in SITE)
        H["z"] = []
        for z in info["zones"]:
            a, b = (ex.get_variable_handle(s, v, z) for v in ("Zone Mean Air Temperature", "Zone People Occupant Count"))
            if a >= 0 and b >= 0 and not NEVER_ROOM(z): H["z"].append((a, b))
        H["e"] = ex.get_meter_handle(s, "SITE_ELECTRICITY"); H["g"] = ex.get_meter_handle(s, "NaturalGas:Facility")
        H["n"] = ex.num_time_steps_in_hour(s)
        if H["e"] < 0: raise RuntimeError("no electricity meter")

    def guard(f):
        def g(s):
            if "err" in H: return
            try: f(s)
            except Exception as e: H["err"] = e; rt.stop_simulation(s)
        return g

    def before(s):
        if not ex.api_data_fully_ready(s) or ex.warmup_flag(s) or ex.kind_of_sim(s) != 3: return
        if "act" not in H: setup(s)
        d = ex.day_of_year(s) - 1
        if cur["day"] != d:
            cur.update(day=d, on=controller(d), e=0.0, g=0.0, t=[], dew=0.0, sun=0.0, bad=0.0, occ=0.0, wd=(ex.day_of_week(s) + 5) % 7, trip=False, ppl=[],
                       hol=ex.holiday_index(s) in (1, 2) or ex.day_of_week(s) == 8)
            assert len(cur["on"]) == len(knobs)
        t = daytype(cur["wd"], cur["hol"]); busy = hours is None or hours[t][min(ex.hour(s), 23)]
        for low, a, b in H["act"]:
            v = stuck.get(low, None)
            if v is None: v = ex.get_variable_value(s, b)
            if low in point and any(cur["on"]) and not cur["trip"]: v = write_value(knobs, cur["on"], point[low], v, busy)
            if change and low in info["loads"] and d >= change[0]: v *= change[1]
            ex.set_actuator_value(s, a, v)

    def after(s):
        if cur["day"] is None or ex.warmup_flag(s) or ex.kind_of_sim(s) != 3: return
        cur["e"] += ex.get_meter_value(s, H["e"]) / J
        if H["g"] >= 0: cur["g"] += ex.get_meter_value(s, H["g"]) / J
        cur["t"].append(ex.get_variable_value(s, H["t"]))
        cur["dew"] += ex.get_variable_value(s, H["dew"]); cur["sun"] += ex.get_variable_value(s, H["sun"])
        if len(cur["t"]) % H["n"] == 0:      # rooms are read once an hour, as building systems usually log them
            worst = 0; cur["ppl"].append(sum(ex.get_variable_value(s, b) for _, b in H["z"]))
            for a, b in H["z"]:
                if ex.get_variable_value(s, b) > 0.05:
                    T = ex.get_variable_value(s, a); cur["occ"] += 1
                    if not BAND[0] <= T <= BAND[1]: cur["bad"] += 1
                    if T > BAND[1] + 1.5 or T < BAND[0] - 1.5: worst += 1
            # Safety trip: a quarter of rooms far outside the band puts the old settings back at once.
            if H["z"] and worst > 0.25 * len(H["z"]): cur["trip"] = True
        if len(cur["t"]) == 24 * H["n"]:
            r = dict(day=cur["day"], weekday=cur["wd"], on=list(cur["on"]), elec=cur["e"], gas=cur["g"],
                     cost=cur["e"] * PRICE["elec"] + cur["g"] * PRICE["gas"], co2=cur["e"] * CARBON["elec"] + cur["g"] * CARBON["gas"],
                     temp=sum(cur["t"]) / len(cur["t"]), dew=cur["dew"] / len(cur["t"]), sun=cur["sun"] / len(cur["t"]),
                     holiday=cur["hol"], people=cur["ppl"], discomfort=100 * cur["bad"] / cur["occ"] if cur["occ"] else None,
                     tripped=cur["trip"])
            r["type"] = daytype(r["weekday"], r["holiday"])
            log.append(r)
            if hasattr(controller, "record"): controller.record(r)

    rt.callback_begin_zone_timestep_before_init_heat_balance(st, guard(before))
    rt.callback_end_zone_timestep_after_zone_reporting(st, guard(after))
    rc = rt.run_energyplus(st, ["-w", epw, "-d", os.path.join(w, "o"), os.path.join(w, "in.idf")])
    err = os.path.join(w, "o", "eplusout.err"); tail = open(err).read()[-3000:] if os.path.exists(err) else ""
    api.state_manager.delete_state(st); tmp.cleanup()
    if "err" in H: raise H["err"]
    if rc or len(log) < 365: raise RuntimeError(f"simulation failed rc={rc} days={len(log)} {tail}")
    return dict(days=log, knobs=[k.kind for k in knobs], refused=info["refused"])


def NEVER_ROOM(z): return bool(re.search(r"plenum|attic|data.?cent|server|mech|elev|freez|cooler", z, re.I))


class Fixed:
    """Old settings all year (all=0) or every knob on all year (all=1)."""
    def __init__(self, all=0): self.all, self.n = all, 0
    def begin(self, knobs): self.n = len(knobs)
    def __call__(self, day): return [self.all] * self.n


class Piloted:
    """Connects the simulated building to the autopilot."""
    def __init__(self, seed=1, limits=None, history=None): self.seed, self.limits, self.history, self.pilot = seed, limits, history, None
    def begin(self, knobs):
        self.pilot = Autopilot(knobs, self.seed, self.limits, self.history)
    def __call__(self, day): return self.pilot.settings(day)
    def record(self, r):
        self.pilot.record(r["day"], cost=r["cost"], co2=r["co2"], discomfort=r["discomfort"], temp=r["temp"],
                          weekday=r["weekday"], holiday=r["holiday"], dew=r["dew"], sun=r["sun"], tripped=r["tripped"])
