"""One running proof for everything an autopilot does, however many changes it makes.

What the customer would have spent on the old way, summed over every request, is unknown.
What was really spent is known. So the only thing to prove is a floor under the first number.

On each request, after the work is done, a coin with a published chance p decides whether the
old way is run too, so its true cost is seen. With a guess m made before the coin is tossed,
    x = m + (cost - m) / p  if the coin says check,  else  m
is right on average whatever the guess, the workload or the autopilot did. Costs are never
negative, so x - m >= -m/p, which is all the inequality below needs. No assumption is made about
the shape of the costs, about drift, or about how changes were picked.

For y >= -b and 0 < k*b < 1:  exp(k*y - v*y*y) <= 1 + k*y,  v = (-log(1 - k*b) - k*b) / b^2
(Fan, Grama and Liu 2015; Howard, Ramdas et al. 2021; Waudby-Smith et al. 2022 for the
off-policy setting). Multiplying over requests gives a supermartingale, and Ville's inequality
makes the floor hold at all times at once, so it may be read, and billed on, at any moment.
"""
from __future__ import annotations

import math


class Floor:
    """Running lower limit on a sum of non-negative amounts seen only at random."""
    def __init__(self, scale: float, alpha: float = 0.05, steps: int = 29):
        self.k = [1.0 / (scale * 2 ** (1 + i / 2)) for i in range(steps)]
        self.pen = [0.0] * steps; self.alive = [True] * steps
        self.toll = math.log(steps / alpha); self.est = 0.0

    def add(self, guess: float, p: float, seen: float | None):
        if not 0 < p <= 1 or guess < 0: raise ValueError("need 0 < p <= 1 and guess >= 0")
        if p == 1:                                       # always checked: nothing is uncertain
            self.est += seen; return
        b = guess / p; y = 0.0 if seen is None else (seen - guess) / p
        self.est += guess + y
        for i, k in enumerate(self.k):
            kb = k * b
            if kb >= 1: self.alive[i] = False            # this k is not allowed for a guess this large
            elif y:
                v = (-math.log1p(-kb) - kb) / b ** 2 if kb > 1e-6 else k * k / 2
                self.pen[i] += v * y * y

    def low(self) -> float:
        return max([self.est - (self.toll + q) / k for k, q, a in zip(self.k, self.pen, self.alive) if a] + [0.0])


class Meter:
    """Savings floor and harm ceiling for a whole stream of work."""
    def __init__(self, scale: float, alpha: float = 0.05):
        self.old, self.fine = Floor(scale, alpha), Floor(1.0, alpha)
        self.spent = 0.0; self.n = 0; self.best = 0.0

    def add(self, spent: float, guess: float, p: float, old_cost: float | None = None, harm: float | None = None):
        """spent: everything run for this request, checks and trials included. harm: 0 to 1, seen when checked."""
        self.n += 1; self.spent += spent
        self.old.add(guess, p, old_cost)
        self.fine.add(1.0, p, None if harm is None else 1.0 - harm)

    @property
    def estimate(self): return self.old.est - self.spent
    @property
    def saved_low(self): return self.old.low() - self.spent
    @property
    def harm_high(self): return min(1.0, 1.0 - self.fine.low() / self.n) if self.n else 1.0
