"""The autopilot: try, choose, prove, bill.

Each season (13 weeks):
  try    3 weeks   every knob is switched on or off at random each day, all at once
  prove  10 weeks  the chosen package runs 5 days in 7; 2 random days a week go back
                   to the old settings, so there is always a fair comparison
Every knob on the list is a known energy-saving measure, so a knob stays unless the
trial points against it. Trying picks. While proving, a weekly comfort
check can drop a change but never add one. Proving uses new days only, so a lucky pick cannot prove itself.
The bill adds up every proving season, good or bad, and charges for the low end of
the range. If the low end is not above zero, there is no bill. A season in which
comfort was not protected is never charged for.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from statistics import NormalDist

import numpy as np

from .knobs import Knob
from .ledger import Ledger
from .stats import History, fit, total

TRY_DAYS, SEASON_DAYS = 21, 91
OFF_DAYS_PER_WEEK = 2
UNCOMFORTABLE = "saves, but comfort not protected"


@dataclass
class Limits:
    comfort_points: float = 2.0     # most extra discomfort allowed, percentage points of occupied room-hours
    drop_se: float = 0.5            # a knob is dropped if it seems to add cost by more than this many standard errors
    level: float = 0.95


def daytype(weekday: int, holiday: bool = False) -> str:
    """weekday: 0 = Monday. A holiday behaves like a Sunday."""
    if holiday: return "sun"
    return "sat" if weekday == 5 else "sun" if weekday == 6 else "week"


class Autopilot:
    def __init__(self, knobs: list[Knob], seed: int = 1, limits: Limits | None = None, history: list[dict] | None = None):
        self.knobs, self.limits = knobs, limits or Limits()
        self.rng = random.Random(seed)
        self.models = {k: History(history, k) for k in ("cost", "co2")} if history else {}
        self.days: list[dict] = []
        self.seasons: list[dict] = []
        self.ledger = Ledger()
        self.plan: list[list[int]] = []
        self.ledger.add("start", knobs=[k.kind for k in knobs], seed=seed)

    # ---- choosing what to run ------------------------------------------------
    def settings(self, day: int) -> list[int]:
        """1/0 per knob for this day (0-based). Fixed before the day starts."""
        while len(self.plan) <= day: self._extend(len(self.plan))
        return self.plan[day]

    def _extend(self, day: int):
        season, d = divmod(day, SEASON_DAYS)
        if d == 0:
            block = self._try_design()
            self.seasons.append({"season": season, "start": day, "package": None})
            phase = "try"
        else:
            if self.seasons[-1]["package"] is None: self._pick()
            block = self._prove_design(SEASON_DAYS - TRY_DAYS)
            phase = "prove"
        self.plan += block
        self.ledger.add("schedule", phase=phase, first_day=day, days=block)

    def _try_design(self):
        """Balanced random on/off table: best of 400 random draws by worst imbalance."""
        k, best, score = len(self.knobs), None, 9e9
        wk = np.array([1.0 if d % 7 >= 5 else 0.0 for d in range(TRY_DAYS)])
        half = [i % 2 for i in range(TRY_DAYS)]
        for _ in range(400):
            M = np.array([self.rng.sample(half, TRY_DAYS) for _ in range(k)], float).T.reshape(TRY_DAYS, k)
            C = np.corrcoef(np.column_stack([M, wk, np.arange(TRY_DAYS)]).T)
            s = np.abs(C - np.eye(len(C)))[:k].max() if k else 0
            if s < score: best, score = M, s
        return best.astype(int).tolist()

    def _prove_design(self, n):
        pkg, out = self.seasons[-1]["package"], []
        for w in range(0, n, 7):
            off = set(self.rng.sample(range(7), OFF_DAYS_PER_WEEK))
            out += [[0] * len(pkg) if i in off else list(pkg) for i in range(min(7, n - w))]
        return out

    # ---- learning ------------------------------------------------------------
    def record(self, day: int, *, cost: float, co2: float, discomfort: float, temp: float, weekday: int,
               holiday: bool = False, dew: float = 0.0, sun: float = 0.0, tripped: bool = False):
        """Meter and sensor readings for a finished day. discomfort: % of occupied room-hours, None if empty."""
        self.settings(day)
        assert day == len(self.days), "days must arrive in order"
        self.days.append(dict(day=day, cost=cost, co2=co2, discomfort=discomfort, temp=temp, dew=dew, sun=sun,
                              type=daytype(weekday, holiday), on=self.plan[day], tripped=tripped))
        self.ledger.add("day", **{k: v for k, v in self.days[-1].items()})
        d = day % SEASON_DAYS
        if d == SEASON_DAYS - 1: self._judge()
        elif d >= TRY_DAYS + 6 and (d - TRY_DAYS) % 7 == 6: self._guard()

    def _expected(self, rows, key):
        i = rows[0]["day"]; lead = self.days[i - 1:i] if i else []      # the day before, for the building's thermal memory
        return self.models[key].predict(lead + rows)[len(lead):]

    def _effect(self, rows, key, on, level=0.95):
        exp = self._expected(rows, key) if key in self.models else None
        return fit(self._arr(rows, key), on, self._arr(rows, "temp"), self._arr(rows, "type"), level, exp)

    def _arr(self, rows, key): return np.array([r[key] for r in rows])

    def _comfort(self, rows) -> np.ndarray:
        """Extra discomfort from each knob, in points. A building shut at weekends has only 15
        occupied days in a trial, so the model is small: level, outdoor temperature, one term per knob."""
        occ = [r for r in rows if r["discomfort"] is not None]
        if len(occ) < len(self.knobs) + 4: return np.full(len(self.knobs), np.inf)     # cannot tell: do not touch
        t = self._arr(occ, "temp")
        X = np.column_stack([np.ones(len(occ)), t - t.mean(), self._arr(occ, "on")])
        return np.linalg.lstsq(X, self._arr(occ, "discomfort"), rcond=None)[0][2:]

    def _guard(self):
        """Once a week while proving: if days on the new settings are less comfortable than the
        limit allows, drop the change that looked most uncomfortable, from tomorrow on."""
        s = self.seasons[-1]; rows = self.days[s["start"] + TRY_DAYS:]
        now = next((r["on"] for r in reversed(rows) if any(r["on"])), None)
        since = s.get("guard_from", 0)                      # judge the package that is running, not the one before it
        occ = [r for r in rows[since:] if r["discomfort"] is not None]
        new = [r["discomfort"] for r in occ if any(r["on"])]
        old = [r["discomfort"] for r in rows if r["discomfort"] is not None and not any(r["on"])]
        if now is None or len(new) < 3 or len(old) < 2: return
        extra = float(np.mean(new) - np.mean(old))
        if extra <= self.limits.comfort_points: return
        harm = {i: s["trial"][i]["discomfort"] for i, v in enumerate(now) if v}
        i = max(harm, key=harm.get); start = len(self.days)
        for d in range(start, len(self.plan)): self.plan[d] = [0 if j == i else v for j, v in enumerate(self.plan[d])]
        s["guard_from"] = len(rows); s.setdefault("dropped", []).append(self.knobs[i].kind)
        self.ledger.add("comfort", season=s["season"], from_day=start, dropped=self.knobs[i].kind, extra=extra)

    def _pick(self):
        s = self.seasons[-1]; rows = self.days[s["start"]:s["start"] + TRY_DAYS]
        k = len(self.knobs); pkg = [0] * k; report = []
        if k:
            on = self._arr(rows, "on")
            base = self._arr(rows, "cost").mean()
            c, g = self._effect(rows, "cost", on), self._effect(rows, "co2", on)
            q = self._comfort(rows)
            for i, kn in enumerate(self.knobs):
                saves = c["effect"][i] < self.limits.drop_se * c["se"][i] and g["effect"][i] < self.limits.drop_se * g["se"][i]
                pkg[i] = int(saves)
                report.append(dict(knob=kn.kind, cost_pct=100 * c["effect"][i] / base, se_pct=100 * c["se"][i] / base,
                                   discomfort=float(q[i]), picked=pkg[i],
                                   why="picked" if pkg[i] else "seems to add cost or carbon"))
            # Small harms add up, so the whole package has to fit in half the comfort limit.
            # The most uncomfortable change goes first.
            while sum(max(q[i], 0.0) for i in range(k) if pkg[i]) > self.limits.comfort_points / 2:
                i = max((i for i in range(k) if pkg[i]), key=lambda i: q[i])
                pkg[i] = 0; report[i].update(picked=0, why="comfort")
        s.update(package=pkg, trial=report)
        self.ledger.add("pick", season=s["season"], package=pkg, trial=report)

    def _judge(self):
        s = self.seasons[-1]; rows = self.days[s["start"] + TRY_DAYS:s["start"] + SEASON_DAYS]
        out = dict(status="nothing worth keeping", days_on=0, saved=0.0, low=0.0, high=0.0, se=0.0, co2_saved=0.0, co2_se=0.0)
        if any(s["package"]):
            on = np.array([int(any(r["on"])) for r in rows]); n = int(on.sum())
            t, dt = self._arr(rows, "temp"), self._arr(rows, "type")
            # A building remembers yesterday: walls and furniture stay warm or cool. A day on the old
            # settings after a day on the new ones pays part of the bill for it, so yesterday's
            # setting gets its own term and the saving counts both.
            before = self.days[rows[0]["day"] - 1]["on"]
            first = sum(b for b, p in zip(before, s["package"]) if p) / sum(s["package"])
            prev = np.r_[first, on[:-1]]
            # A change saves more on some days than others, so the saving may vary with temperature and
            # with expected use. Centring on the days it ran makes the first term their average.
            vary = [t] + ([self._expected(rows, "cost")] if self.models else [])
            both = np.column_stack([on, prev] + [on * (v - (v * on).sum() / n) for v in vary]); w = [n, prev.sum()] + [0] * len(vary)
            c, cse, clo, chi = total(self._effect(rows, "cost", both), w, self.limits.level)
            g, gse, _, _ = total(self._effect(rows, "co2", both), w, self.limits.level)
            saved, low, high = -c, -chi, -clo
            oi = [i for i, r in enumerate(rows) if r["discomfort"] is not None]
            q = fit([rows[i]["discomfort"] for i in oi], on[oi], t[oi], dt[oi], 0.90)
            old = self._arr(rows, "cost").sum() + saved
            proven = low > 0; comfy = q["hi"][0] <= self.limits.comfort_points
            status = ("proven" if comfy else UNCOMFORTABLE) if proven else \
                     "costs more" if high < 0 else "not proven"
            out = dict(status=status, days_on=n, saved=saved, low=low, high=high, old_cost=old,
                       saved_pct=100 * saved / old, se=cse,
                       co2_saved=-g, co2_se=gse, discomfort=float(q["effect"][0]), discomfort_hi=float(q["hi"][0]))
        s["result"] = {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in out.items()}
        self.ledger.add("verdict", season=s["season"], **s["result"])

    # ---- reporting -----------------------------------------------------------
    def statement(self) -> dict:
        """Savings to date. Every proving season counts, including ones that went badly."""
        r = [s["result"] for s in self.seasons if "result" in s]
        z = NormalDist().inv_cdf(0.5 + self.limits.level / 2)
        saved, se = sum(x["saved"] for x in r), sum(x["se"] ** 2 for x in r) ** 0.5
        co2, cse = sum(x["co2_saved"] for x in r), sum(x["co2_se"] ** 2 for x in r) ** 0.5
        # The bill leaves out savings from any season in which comfort was not protected.
        paid = [x for x in r if x["status"] != UNCOMFORTABLE]
        bill = sum(x["saved"] for x in paid) - z * sum(x["se"] ** 2 for x in paid) ** 0.5
        low = saved - z * se; days = sum(x["days_on"] for x in r)
        old = sum(x["old_cost"] for x in r if x["days_on"])
        return dict(seasons=len(r), season_verdicts=[x["status"] for x in r], days_on=days, saved=saved, low=low, high=saved + z * se,
                    old_cost=old, saved_pct=100 * saved / old if old else 0.0, billable=max(bill, 0.0), proven=bool(low > 0),
                    co2_saved=co2, co2_low=co2 - z * cse, spent=sum(d["cost"] for d in self.days), ledger_ok=self.ledger.verify())
