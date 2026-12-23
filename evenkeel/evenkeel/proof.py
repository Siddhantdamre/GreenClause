"""The cheapest proof of a total saving, and what "cheapest" means.

Checking is work too. A floor under the old cost loses money twice: on the re-runs, and on the gap
between the floor and the truth. Checking less saves the first and widens the second.

A limit nobody can beat. Say every request would have cost 1 the old way, and every guess is right.
Whatever the method, if n re-runs have all come back as expected, it is still possible that a share d of
the requests would have cost nothing, as long as (1-d)^n > alpha. An honest floor must allow for that,
so it sits about T*log(1/alpha)/n below the truth, and the total loss is at least
    n + T*log(1/alpha)/n  >=  2*sqrt(T*log(1/alpha)),
a share 2*sqrt(log(1/alpha)/T) of the spend (up to lower-order terms, for a floor that is nearly always that high).

Swap, don't repeat. A re-run costs a whole request. If the old way serves the request *instead*, which is an
ordinary random holdout, a check costs only the saving it gives up. With a saving of share S the limit becomes
    2*sqrt(S*log(1/alpha)/T),
so a saving can be proven once T is past about 4*log(1/alpha)/S requests, or 12/S at 95%. It also covers work
that must not be done twice. The coin must then come before the work, and answers are not compared, so a few
re-runs are kept for that.

When the old cost can't be guessed better than to a relative
error s, telling two averages apart adds a second limit, about 3*S^(1/3)*(z*s/2)^(2/3) * T^(-1/3)
(S = 1 for re-runs).
Both shares go to zero as work grows. A fixed share of checks, which is what we used before, never does.

The plan below checks a request with chance proportional to its guessed cost, which keeps every single
surprise bounded, and picks the rate by minimising the two losses together. Sampling in proportion to
size is old audit practice (see Shekhar, Xu, Lipton, Liang and Ramdas 2023 for confidence sequences).
"""
from __future__ import annotations

import math

KB = [.9, .75, .6, .45, .33, .24, .17, .12, .08, .055, .037, .025, .016, .01]
AIM = 0.6                                                              # weight on the k the plan expects to need


class Floor:
    """Running lower limit on a sum of non-negative amounts, valid at all times at once.

    bound: a ceiling on guess/p, promised before the first request. Several values of k are averaged, not
    tried one by one, which costs less evidence: the average of supermartingales is a supermartingale.
    aim: index of the k expected to work best. Most weight goes there, some to all the others in case the plan is wrong."""
    def __init__(self, bound: float, alpha: float = 0.05, aim: int = 0):
        self.lw = [math.log((1 - AIM) / (len(KB) - 1) if i != aim else AIM) for i in range(len(KB))]
        self.bound, self.need, self.est, self.sq = bound, math.log(1 / alpha), 0.0, 0.0
        self.k = [x / bound for x in KB]; self.v = [(-math.log1p(-x) - x) / bound ** 2 for x in KB]

    def add(self, guess: float, p: float, seen: float | None = None):
        if p >= 1: self.est += seen; return                              # always checked: nothing is uncertain
        if not p > 0 or guess < 0 or guess > p * self.bound * (1 + 1e-9): raise ValueError("guess/p is above the promised bound")
        y = 0.0 if seen is None else (seen - guess) / p
        self.est += guess + y; self.sq += y * y

    def low(self) -> float:
        a = [w - v * self.sq for w, v in zip(self.lw, self.v)]
        lo, hi = 0.0, min((self.need - x) / k for x, k in zip(a, self.k))
        for _ in range(60):
            mid = (lo + hi) / 2; z = [x + k * mid for x, k in zip(a, self.k)]; m = max(z)
            if m + math.log(sum(math.exp(q - m) for q in z)) < self.need: lo = mid
            else: hi = mid
        return max(0.0, self.est - hi)


def plan(requests: float, mean: float, mean_sq: float, noise: float, alpha: float = 0.05, check_cost: float = 1.0) -> tuple[float, float, int]:
    """Best rate r, to check with chance r*guess, the expected price of proof as a share of old spend, and the aim.
    mean, mean_sq: of the guesses. noise: mean of (old - guess)^2 / guess.
    check_cost: 1 for a re-run, the expected share saved for a swap."""
    best = (1 / mean, math.inf, 0)
    for i in range(241):
        r = 10 ** (-5 + i / 48) / mean; f = Floor(1 / r, alpha); sq = requests * noise / r
        gap, aim = min(((f.need - math.log(AIM) + v * sq) / k, j) for j, (k, v) in enumerate(zip(f.k, f.v)))
        cost = check_cost * r * requests * mean_sq + gap
        if cost < best[1]: best = (r, cost, aim)
    return best[0], best[1] / (requests * mean), best[2]


def limit(requests: float, noise: float = 0.0, alpha: float = 0.05, check_cost: float = 1.0) -> float:
    """The share of spend that no method built on random checks can get below (equal-sized requests)."""
    z = 1.6449 if alpha == 0.05 else math.sqrt(2 * math.log(1 / alpha))
    return max(2 * math.sqrt(check_cost * math.log(1 / alpha) / requests), 3 * check_cost ** (1 / 3) * (z * noise / 2) ** (2 / 3) * requests ** (-1 / 3))
