"""An autopilot for software that exposes its own settings, such as a database.

Nobody writes the options. The software lists them. Each kind of request gets its own settings, because
what helps one kind hurts another (known from Bao and AutoSteer, which learn this offline). Five things
keep it cheap and safe on live work:
  * the software is first asked whether a setting would change its plan at all (AutoSteer's "query span");
  * a trial serves the request, so it costs only the difference, and it is stopped if it runs long;
  * a setting's answers are compared with the old way's before it is trusted, and at each promotion;
  * everything lost to searching is capped at a small share of the work (RISK), so a dead end stays cheap;
  * the proof uses the cheapest rate of re-runs for the size of the period (proof.py).

engine needs: options() -> [(name, value)], run(x, settings, limit) -> (answer, cost, finished),
optionally probe(x, settings) -> (fingerprint of the plan, cost)
"""
from __future__ import annotations

import math
import random

from .ledger import Ledger
from .proof import Floor, plan


class Kind:
    def __init__(self): self.old = []; self.base = frozenset(); self.arms = {}; self.banned = set(); self.verify = False; self.mean = 0.0; self.fails = 0; self.skip = set(); self.plans = {}


class Pilot:
    VET, PROMOTE, LIMIT, EXPLORE, UNSURE, RISK = 2, 5, 1.5, 0.35, 0.4, 0.03

    def __init__(self, engine, kind, same, period: int, seed=1, warmup=0.08, alpha=0.05):
        self.e, self.kind, self.same, self.period = engine, kind, same, period
        self.rng = random.Random(seed); self.options = engine.options(); self.kinds: dict[str, Kind] = {}
        self.effect = {o: [0.0, 0.0] for o in self.options}; self.vetted = {o: 0 for o in self.options}; self.strikes = {o: 0 for o in self.options}
        self.n = 0; self.warm = int(period * warmup); self.alpha = alpha; self.floor = None; self.spent = self.known = self.lost = 0.0
        self.err = {g: 0.0 for g in (0.0, 0.5, 1.0)}; self.ledger = Ledger(); self.count = dict(old=0, new=0, trial=0, stopped=0, check=0, harm=0, probe=0)
        self.rate = None; self.price = None

    @staticmethod
    def _cfg(opts):
        out = {}
        for k, v in sorted(opts): out[k] = out[k] + "," + v if k in out and k == "disabled_optimizers" else v
        return out

    def _with(self, base, o): return frozenset({b for b in base if b[0] != o[0] or o[0] == "disabled_optimizers"} | {o})

    # ---- one request ---------------------------------------------------------------
    def __call__(self, x):
        self.n += 1; k = self.kinds.setdefault(self.kind(x), Kind())
        if self.floor is None and self.n > self.warm: self._start()
        if self.floor is None or len(k.old) < 3: return self._old(x, k)
        o = None; usual = self.spent / self.n
        # what searching may lose: a fixed share of the period, available early, plus half of what it has already saved
        purse = self.RISK * usual * min(self.period, 4 * self.n) + 0.5 * max(0.0, self.known + self.floor.est - self.spent)
        if self.lost < purse and self.rng.random() < self.EXPLORE * min(2.0, k.mean / usual): o = self._choose(x, k)
        opts = self._with(k.base, o) if o else k.base
        if not opts: return self._old(x, k)
        lim = self.LIMIT * self._usual(k) + 0.002 if o else None
        out, c, ok = self.e.run(x, self._cfg(opts), lim); self.count["trial" if o else "new"] += 1
        if not ok:                                                         # too slow or broken: the old way answers
            self.count["stopped"] += 1; right, c0, good = self.e.run(x, {}, None)
            self.spent += c + c0; self.floor.add(0, 1, c0); self._saw(k, c0)
            if o and c < 0.5 * lim: self.strikes[o] = 2                    # it failed rather than ran long: not usable here
            if o: self.lost += c; self._score(k, o, opts, max(c, lim) * 1.5)
            else:
                k.fails += 1
                if k.fails > 1: k.base = frozenset()
            if not good: raise RuntimeError(right)
            return right
        guess, all_g = self._guess(k, opts, c)
        must = (o and self.vetted[o] < self.VET) or (not o and k.verify)
        p = 1.0 if must else min(1.0, self.rate * guess); check = must or self.rng.random() < p       # the coin comes after the work and the guess
        self.spent += c
        if o: self.lost += c - self._usual(k); self._score(k, o, opts, c)
        else: a = k.arms[opts]; a[0] += 1; a[1] += c; a[2] += math.log(c / k.mean); a[3] += math.log(c / k.mean) ** 2
        if not check: self.floor.add(guess, p); return out
        right, c0, good = self.e.run(x, {}, None); self.count["check"] += 1
        self.spent += c0; self.floor.add(guess, p, c0); self._saw(k, c0)
        if must: self.lost += c0
        for g, m in all_g.items(): self.err[g] = 0.99 * self.err[g] + math.log(c0 / m) ** 2
        harm = self.same(right, out) if good else 0.0
        if harm:
            self.count["harm"] += 1; k.banned.add(opts)
            if o: self.strikes[o] += 1
            if opts == k.base: k.base = frozenset()
        elif o: self.vetted[o] += 1
        else: k.verify = False; self._still_good(k)
        self.ledger.add("check", request=self.n, old=c0, new=c, harm=harm)
        return right

    def _old(self, x, k):
        out, c, ok = self.e.run(x, {}, None); self.count["old"] += 1; self.spent += c
        if self.floor is None: self.known += c
        else: self.floor.add(0, 1, c)
        self._saw(k, c); 
        if not ok: raise RuntimeError(out)
        return out

    def _saw(self, k, c): k.old = (k.old + [c])[-40:]; k.mean = sum(k.old) / len(k.old)

    def _start(self):
        """Set the rate of checks once, from the warm-up: how much work, how big, how predictable."""
        c, r = [], []
        for k in self.kinds.values():
            for i, v in enumerate(k.old):
                rest = k.old[:i] + k.old[i + 1:]
                if rest: m = sum(rest) / len(rest); c.append(m); r.append((v - m) ** 2 / m)
        n = len(c); self.rate, self.price, aim = plan(self.UNSURE * (self.period - self.n), sum(c) / n, sum(x * x for x in c) / n, sum(r) / n, self.alpha)
        self.floor = Floor(1 / self.rate, self.alpha, aim); self.ledger.add("start", options=len(self.options), rate=self.rate, price=self.price)

    # ---- guessing the old cost: the kind's usual cost, nudged by how this request compared with its siblings ----
    def _guess(self, k, opts, c):
        a = k.arms.get(opts); rel = c / (a[1] / a[0]) if a and a[0] >= 3 else 1.0
        g = {e: k.mean * min(3.0, max(1 / 3, rel ** e)) for e in self.err}
        return g[min(self.err, key=self.err.get)], g

    def _usual(self, k): a = k.arms.get(k.base) if k.base else None; return a[1] / a[0] if a else k.mean

    def _choose(self, x, k):
        """Pick an option worth a trial. If the software can say what it would do, options that change nothing are skipped."""
        for _ in range(4):
            o = self._pick(k)
            if o is None or not hasattr(self.e, "probe") or o in k.plans.values(): return o
            if not k.plans: f, c = self.e.probe(x, self._cfg(k.base)); self.spent += c; self.lost += c; k.plans[f] = None
            f, c = self.e.probe(x, self._cfg(self._with(k.base, o))); self.spent += c; self.lost += c; self.count["probe"] += 1
            if f is not None and f not in k.plans: k.plans[f] = o; return o
            k.skip.add(o); self.effect[o][1] += 0.5
        return None

    # ---- choosing ------------------------------------------------------------------------------------------------
    def _pick(self, k):
        best, pick = 0.0, None
        for o in self.options:
            if o in k.base or o in k.skip or self.strikes[o] >= 2: continue
            opts = self._with(k.base, o)
            if opts in k.banned: continue
            s, n = self.effect[o]; mu = s / (n + 3); sd = 0.35 / math.sqrt(1 + n / 6) + 0.04   # what it did for other kinds
            a = k.arms.get(opts)
            if a and a[0]:
                here = a[2] / a[0] - self._now(k); w = a[0] / (a[0] + 1.0); mu, sd = w * here + (1 - w) * mu, 0.2 / math.sqrt(a[0])
            d = self.rng.gauss(mu, sd)
            if d < best: best, pick = d, o
        return pick

    def _now(self, k): a = k.arms.get(k.base); return a[2] / a[0] if k.base and a and a[0] else 0.0

    def _score(self, k, o, opts, c):
        y = math.log(max(c, 1e-6) / k.mean); a = k.arms.setdefault(opts, [0, 0.0, 0.0, 0.0])
        a[0] += 1; a[1] += c; a[2] += y; a[3] += y * y; e = self.effect[o]; e[0] += max(-1.0, min(1.0, y - self._now(k))); e[1] += 1
        if a[0] < self.PROMOTE: return
        m = a[2] / a[0]; se = math.sqrt(max(a[3] / a[0] - m * m, 1e-4) / a[0]); b = k.arms.get(k.base) if k.base else None
        now = b[1] / b[0] if b else k.mean
        if m + 1.5 * se < self._now(k) - 0.01 and a[1] / a[0] < 0.98 * now:
            k.base = opts; k.verify = True; k.fails = 0; k.skip = set(); k.plans = {}; self.ledger.add("switch", request=self.n, to=sorted(opts), ratio=a[1] / a[0] / k.mean)

    def _still_good(self, k):
        a = k.arms[k.base]
        if a[0] >= 8 and a[1] / a[0] > 0.99 * k.mean: k.base = frozenset()

    def statement(self):
        f = self.floor; live = sum(bool(k.base) for k in self.kinds.values())
        est = self.known + (f.est if f else 0) - self.spent; low = self.known + (f.low() if f else 0) - self.spent
        return dict(requests=self.n, spent=self.spent, estimate=est, low=low, billable=max(low, 0.0), kinds=len(self.kinds), steered=live, rate=self.rate, price=self.price, search_cost=self.lost, **self.count, ledger_ok=self.ledger.verify())
