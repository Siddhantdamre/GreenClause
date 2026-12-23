"""An exact certificate for a total that is seen only when a coin of ours says so.

Costs c_1, c_2, ... >= 0 are fixed one at a time, each before its own coin, by anyone, knowing everything so far.
Coin t shows c_t with a chance p_t that we choose. We want a floor under C = c_1 + ... + c_n, good at every n at once.

Fix k > 0. After each coin multiply a score by h0 if c is hidden and by h1(c) if it is shown. The score divided
by exp(k*C) can never grow on average, whatever the costs, exactly when
        (1-p) h0 + p h1(c)  <=  exp(k c)      for every c >= 0.                                         (1)
For a given h0 the largest h1 makes (1) an equality:  h1(c) = (exp(k c) - (1-p) h0) / p,  and h1 >= 0 needs
h0 <= 1/(1-p). So ONE number per request describes every such score worth using, and it is a guess m of the cost:
        h0 = exp(k m),   m <= -log(1-p)/k.
Ville's inequality then gives, with chance 1-alpha, for all n at once:  C >= (log score - log(1/alpha)) / k.

Earlier rules use only the average of the coin (empirical Bernstein: Howard et al. 2021; log(1+ky): Mineiro 2022).
They satisfy (1) with slack, so each is beaten by the rule above for the same k, coins and guesses.
With right guesses and p = 1-exp(-k c) the gap is exactly log(1/alpha)/k, which no valid floor can beat more than
rarely (docs/PROOFS.md). Several k are averaged; a guess above the cap for some k is simply lowered to it.
"""
from __future__ import annotations

import math

SPREAD = (1.0, 0.25, 0.5, 2.0, 4.0)              # around the planned k
WEIGHTS = (0.8, 0.05, 0.05, 0.05, 0.05)


class Certificate:
    def __init__(self, k: float, alpha: float = 0.05, spread=SPREAD, weights=WEIGHTS):
        self.k = [k * s for s in spread]; self.lw = [math.log(w) for w in weights]; self.need = math.log(1 / alpha)
        self.score = [0.0] * len(self.k); self.est = 0.0

    def add(self, p: float, guess: float, seen: float | None = None):
        """p: chance of being shown, fixed before the coin. guess: fixed before the coin too. seen: the cost, if shown."""
        if not 0 < p <= 1 or guess < 0 or (seen is not None and seen < 0): raise ValueError("need 0 < p <= 1 and nothing negative")
        if p == 1:
            if seen is None: raise ValueError("a request that is always checked must be shown")
            self.est += seen; self.score = [s + k * seen for s, k in zip(self.score, self.k)]; return
        cap = -math.log1p(-p); self.est += guess + ((seen - guess) / p if seen is not None else 0.0)
        for i, k in enumerate(self.k):
            km = min(k * guess, cap)
            if seen is None: self.score[i] += km
            else:                                                          # log((e^{kc} - (1-p) e^{km}) / p), kept stable
                left = -math.expm1(math.log1p(-p) + km - k * seen)
                self.score[i] += k * seen + math.log(left / p) if left > 0 else -math.inf

    def settle(self, u: float) -> float:
        """The floor for ONE reading, at a time chosen without knowing u: a public random number in (0, 1], drawn after the
        last coin. It asks for log(u/alpha) of evidence in place of log(1/alpha), one unit less on average (the randomised
        Markov inequality, Ramdas and Manole 2023). Never read it twice."""
        if not 0 < u <= 1: raise ValueError("u must be in (0, 1]")
        return self.low(self.need + math.log(u))

    def low(self, need: float | None = None) -> float:
        """Smallest total C that the averaged score does not rule out."""
        need = self.need if need is None else need
        live = [(w + s, k) for w, s, k in zip(self.lw, self.score, self.k) if s > -math.inf]
        if not live: return 0.0
        lo = max((a - need) / k for a, k in live); hi = lo + math.log(len(live)) / min(k for _, k in live)
        for _ in range(60):
            mid = (lo + hi) / 2; z = [a - k * mid for a, k in live]; m = max(z)
            if m + math.log(sum(math.exp(x - m) for x in z)) > need: lo = mid
            else: hi = mid
        return max(0.0, lo)


def drag(p: float, k: float, mean: float, sd: float) -> float:
    """Average amount by which one request widens the gap, for a cost of mean +- sd guessed as its mean."""
    if p >= 1: return 0.0
    cap = -math.log1p(-p); km = min(k * mean, cap); out = k * mean - (1 - p) * km
    for c in (max(0.0, mean - sd), mean + sd):
        left = -math.expm1(math.log1p(-p) + km - k * c)
        if left <= 0: return math.inf
        out -= p / 2 * (k * c + math.log(left / p))
    return out / k


def design(kinds, requests: float, alpha: float = 0.05, once: bool = False):
    """How to check each kind of work. kinds: list of (share of requests, mean old cost, its sd, saving share, sd left
    once the new way's cost on the same request is known). Two ways to check:
        swap    the old way serves the request instead. Costs the saving it gives up; the guess must come first.
        re-run  the old way runs as well. Costs a whole request; the guess may use what the new way just cost.
    Re-running wins only when the new cost explains the old one well (roughly, when the unexplained part of the variance
    is below the saving share), and mixing the two for one kind never helps (docs/PROOFS.md).
    once: plan for a single settlement. Returns (k, [(mode, p)], expected loss as a share of old cost)."""
    total = sum(x[0] * x[1] for x in kinds); best = (math.inf, None, None)
    toll = max(0.5, math.log(1 / alpha) - math.log(WEIGHTS[0]) - (1 - alpha if once else 0))
    for i in range(61):
        k = 10 ** (-5 + i / 10) / total; loss = toll / k; how = []
        for f, m, sd, saving, left in kinds:
            base = -math.expm1(-k * m); tries = dict.fromkeys([min(1.0, max(1e-6, base * 1.35 ** j)) for j in range(-2, 24)] + [1.0])
            v, p, mode = min((price * m * p + drag(p, k, m, s), p, mode) for mode, price, s in (("swap", max(saving, 0.01), sd), ("rerun", 1.0, left)) for p in tries)
            loss += requests * f * v; how.append((mode, p))
        if loss < best[0]: best = (loss, k, how)
    return best[1], best[2], best[0] / (requests * total)
