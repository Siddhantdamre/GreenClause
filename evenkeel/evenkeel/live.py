"""The same loop as the building autopilot, for work that a computer repeats.

Give it a function, a way to compare two answers, and any number of proposed replacements, from a
settings search, an engineer or an AI that writes code. It does not trust any of them.

  try     run the old way, serve its answer, and run a proposal beside it out of sight
  switch  serve the best proposal that is cheaper and gave no unacceptable answer
  check   on a random share of requests run the old way too, and compare
  retreat go back at once if a check finds an unacceptable answer or no saving
  bill    a share of the proven floor on total savings, with the cost of trying and checking taken off
"""
from __future__ import annotations

import inspect
import math
import random
import time
import typing
from dataclasses import dataclass, field

from .ledger import Ledger
from .meter import Meter


def discover(fn, now=None) -> dict[str, list]:
    """Read a function's own signature for settings worth trying. Only arguments with defaults count.
    now: values already chosen, to search around instead of the defaults."""
    hints, out = typing.get_type_hints(fn), {}
    for name, p in inspect.signature(fn).parameters.items():
        d = p.default
        if d is inspect.Parameter.empty: continue
        d = (now or {}).get(name, d)
        lit = typing.get_args(hints[name]) if typing.get_origin(hints.get(name)) is typing.Literal else None
        if lit: out[name] = [v for v in lit if v != d]
        elif isinstance(d, bool): out[name] = [not d]
        elif isinstance(d, int): out[name] = sorted({max(d // 2, 1), d * 2} - {d})
        elif isinstance(d, float): out[name] = [d / 2, d * 2]
    return out


@dataclass
class Option:
    name: str
    fn: object
    args: dict = field(default_factory=dict)
    source: str = "settings"
    old: list = field(default_factory=list); new: list = field(default_factory=list); harm: list = field(default_factory=list)
    state: str = "waiting"; why: str = ""

    def ratio(self): return sum(self.new) / max(sum(self.old), 1e-12)
    def z(self):
        d = [o - n for o, n in zip(self.old, self.new)]; k = len(d)
        if k < 2: return 0.0
        m = sum(d) / k; s = math.sqrt(sum((x - m) ** 2 for x in d) / (k - 1) / k)
        return m / s if s else (math.inf if m > 0 else 0.0)


class LiveAutopilot:
    TRIAL_SHARE, CHECK_SHARE, FIRST_PAIRS, PAIRS = 0.25, 0.05, 4, 16

    def __init__(self, fn, harm, proposals=(), size=lambda x: 1.0, tolerance=0.0, seed=1, warmup=50, clock=time.thread_time):
        self.fn, self.harm_of, self.size, self.tol, self.clock = fn, harm, size, tolerance, clock
        self.rng = random.Random(seed); self.space = discover(fn); self.warmup = warmup
        self.options = [Option(f"{k}={v}", fn, {k: v}) for k, vs in self.space.items() for v in vs]
        self.options += [Option(n, f, {}, "rewrite") for n, f in proposals]
        self.rng.shuffle(self.options)
        self.live: Option | None = None; self.meter: Meter | None = None
        self.first: list[float] = []; self.n = 0; self.ledger = Ledger()
        self.by = {"size": [0.0, 0.0, 0.0], "cost": [0.0, 0.0, 0.0]}    # per guesser: sum of old cost, sum of its input, past error
        self.recent: list[tuple[float, float]] = []

    # ---- running and timing ----------------------------------------------------
    def _run(self, fn, x, args=None):
        t = self.clock()
        try: out, ok = fn(x, **(args or {})), True
        except Exception as e: out, ok = e, False
        return out, self.clock() - t, ok

    def _harm(self, right, got):
        try: return min(1.0, max(0.0, float(self.harm_of(right, got))))
        except Exception: return 1.0

    # ---- guessing what the old way would have cost -------------------------------
    def _guess(self, size, cost):
        g = {k: v[0] / v[1] * u if v[1] > 0 else None for (k, v), u in zip(self.by.items(), (size, cost))}
        ok = {k: v for k, v in g.items() if v is not None}
        best = ok[min(ok, key=lambda k: self.by[k][2])] if ok else self.scale
        # Any guess is fair, but a wild one costs proof for good. When a cheap change now and then does
        # expensive work, its own cost is a poor guide, so size keeps the guess within bounds.
        return min(best, 3 * (g["size"] or self.scale)), g
    def _learn(self, old, size, cost, g=None):
        for k, u in (("size", size), ("cost", cost)):
            v = self.by[k]
            if u is None: continue
            if g and g.get(k) is not None: v[2] = 0.98 * v[2] + (old - g[k]) ** 2
            v[0] = 0.98 * v[0] + old; v[1] = 0.98 * v[1] + u

    # ---- one request -------------------------------------------------------------
    def __call__(self, x):
        self.n += 1; size = self.size(x)
        if self.meter is None:                                            # learn the usual cost first
            out, c, ok = self._run(self.fn, x)
            if not ok: raise out
            self.first.append(c); self._learn(c, size, None)
            if len(self.first) >= self.warmup:
                self.scale = sum(self.first) / len(self.first); self.meter = Meter(self.scale)
                self.ledger.add("start", scale=self.scale, options=[o.name for o in self.options], check=self.CHECK_SHARE)
            return out
        trial = self._next() if self.rng.random() < self.TRIAL_SHARE else None
        if trial:
            right, c0, ok = self._run(self.fn, x)
            if not ok: raise right
            got, c1, ran = self._run(trial.fn, x, trial.args)
            trial.old.append(c0); trial.new.append(c1); trial.harm.append(self._harm(right, got) if ran else 1.0)
            self.meter.add(c0 + c1, c0, 1.0, c0, 0.0); self._learn(c0, size, None)
            self._weigh(trial); return right
        if self.live is None:
            out, c, ok = self._run(self.fn, x)
            if not ok: raise out
            self.meter.add(c, c, 1.0, c, 0.0); self._learn(c, size, None); return out
        o = self.live; out, c, ran = self._run(o.fn, x, o.args)
        if not ran:                                                       # it broke: serve the old way, and stop using it
            right, c0, ok = self._run(self.fn, x)
            self.meter.add(c + c0, c0, 1.0, c0, 0.0); self._retreat("failed on a real request")
            if not ok: raise right
            return right
        guess, g = self._guess(size, c); check = self.rng.random() < self.CHECK_SHARE   # coin after the work and the guess
        if not check: self.meter.add(c, guess, self.CHECK_SHARE); return out
        right, c0, ok = self._run(self.fn, x)
        h = self._harm(right, out) if ok else 0.0
        self.meter.add(c + c0, guess, self.CHECK_SHARE, c0, h); self._learn(c0, size, c, g)
        self.recent = (self.recent + [(c0 - c, h)])[-20:]
        self.ledger.add("check", request=self.n, old=c0, new=c, harm=h, low=self.meter.saved_low)
        if h > self.tol: self._retreat("a check found an unacceptable answer")
        elif len(self.recent) >= 10 and sum(d for d, _ in self.recent) < 0: self._retreat("no longer saves")
        return right if h > self.tol else out

    # ---- choosing --------------------------------------------------------------------
    def _next(self):
        for state in ("trying", "waiting"):
            c = [o for o in self.options if o.state == state]
            if c: o = min(c, key=lambda o: len(o.new)); o.state = "trying"; return o
        return None

    def _weigh(self, o: Option):
        k = len(o.new)
        if max(o.harm) > self.tol: return self._drop(o, "unacceptable answer in trial")
        if k == self.FIRST_PAIRS and o.ratio() > 1.0: return self._drop(o, "not cheaper")
        if k >= self.PAIRS:
            # A change has to save more than checking it will cost.
            if o.z() < 2 or o.ratio() > 1 - self.CHECK_SHARE or (self.live and o.ratio() > 0.98 * self.live.ratio()): return self._drop(o, "not better")
            if self.live: self.live.state, self.live.why = "replaced", o.name
            o.state = "live"; self.live = o; self.recent = []; self.by["cost"] = [0.0, 0.0, 0.0]
            self.ledger.add("switch", request=self.n, to=o.name, ratio=o.ratio())
            self._mutate(o)

    def _mutate(self, o: Option):
        """Build on what worked: combine it with every other setting not yet tried with it."""
        space = discover(o.fn, o.args); seen = {(id(p.fn), tuple(sorted(p.args.items(), key=str))) for p in self.options}
        for k, vs in space.items():
            for v in vs:
                a = {**o.args, k: v}
                if (id(o.fn), tuple(sorted(a.items(), key=str))) not in seen:
                    label = ", ".join(f"{i}={j}" for i, j in a.items())
                    self.options.append(Option(f"{o.fn.__name__}({label})" if o.source == "rewrite" else label, o.fn, a, o.source))

    def _drop(self, o, why): o.state, o.why = "dropped", why; self.ledger.add("drop", request=self.n, option=o.name, why=why)

    def _retreat(self, why):
        o = self.live; self._drop(o, why); self.live = None; self.recent = []; self.by["cost"] = [0.0, 0.0, 0.0]
        back = [p for p in self.options if p.state == "replaced"]
        for p in back: p.state = "trying" if len(p.new) < self.PAIRS else "replaced"
        if back:                                                          # the best earlier choice earns its place again
            p = min(back, key=Option.ratio); p.state = "trying"; p.old, p.new, p.harm = [], [], []

    def statement(self) -> dict:
        m = self.meter
        if m is None: return dict(requests=self.n, spent=0.0, estimate=0.0, low=0.0, billable=0.0, harm_high=1.0, live=None, tried=0, ledger_ok=True)
        return dict(requests=self.n, spent=m.spent, estimate=m.estimate, low=m.saved_low, billable=max(m.saved_low, 0.0), harm_high=m.harm_high,
                    live=self.live.name if self.live else None, tried=sum(bool(o.new) for o in self.options), ledger_ok=self.ledger.verify())
