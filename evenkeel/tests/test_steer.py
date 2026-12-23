"""The cheap proof and the settings autopilot, on a pretend engine with known costs."""
import math
import random

import pytest

from evenkeel.proof import Floor, limit, plan
from evenkeel.steer import Pilot


def test_floor_holds_and_costs_little():
    rng = random.Random(1); T = 2000; rate, price, aim = plan(T, 1, 1, 0.01); broken = 0; gaps = []
    for _ in range(60):
        f = Floor(1 / rate, aim=aim); c0 = redo = 0.0; bad = False
        for t in range(T):
            c = max(0.0, rng.gauss(1, 0.1)); hit = rng.random() < rate; f.add(1.0, rate, c if hit else None); c0 += c; redo += c * hit
            if t % 100 == 99: bad |= f.low() > c0
        broken += bad; gaps.append((redo + c0 - f.low()) / c0)
    assert broken <= 6 and sum(gaps) / len(gaps) < 1.25 * price


def test_price_falls_with_volume_and_respects_the_limit():
    got = [plan(T, 1, 1, 0.0)[1] for T in (1e4, 1e6, 1e8)]
    assert got[0] > 9 * got[1] > 80 * got[2]
    for T, g in zip((1e4, 1e6, 1e8), got): assert limit(T) < g < 1.25 * limit(T)


def test_floor_refuses_a_broken_promise():
    with pytest.raises(ValueError): Floor(10.0).add(5.0, 0.1)


class Fake:
    """Three kinds of work. 'good' helps kind a, hurts b. 'wrong' is fast but gives wrong answers. 'crash' fails. 'slow' hangs."""
    def __init__(self, helps=True, seed=0): self.rng = random.Random(seed); self.helps = helps
    def options(self): return [("good", "1"), ("wrong", "1"), ("crash", "1"), ("slow", "1"), ("inert", "1")]
    def run(self, x, cfg, limit=None):
        c = {"a": 3.0, "b": 1.0, "c": 1.0}[x] * self.rng.uniform(0.9, 1.1); ans = x
        if "crash" in cfg: return "boom", 0.01, False
        if "good" in cfg and self.helps: c *= 0.5 if x == "a" else 1.4
        if "wrong" in cfg: c *= 0.2; ans = "?"
        if "slow" in cfg: c *= 50
        if limit and c > limit: return "stopped", limit, False
        return ans, c, True


def drive(helps, n=6000, seed=3):
    e = Fake(helps); truth = Fake(helps, 9); p = Pilot(e, lambda x: x, lambda a, b: float(a != b), n, seed=seed); rng = random.Random(seed); old = wrong = 0
    for _ in range(n): x = rng.choice("abc"); wrong += p(x) != x; old += truth.run(x, {})[1]
    return p, old, wrong


def test_finds_the_saving_per_kind_and_never_serves_the_wrong_answer():
    p, old, wrong = drive(True); s = p.statement()
    assert wrong == 0 and s["ledger_ok"]
    assert ("good", "1") in p.kinds["a"].base and not p.kinds["b"].base
    assert 0.1 * old < s["low"] <= old - s["spent"] + 0.02 * old


def test_a_dead_end_is_cheap_and_bills_nothing():
    p, old, wrong = drive(False); s = p.statement()
    assert wrong == 0 and s["billable"] == 0 and s["spent"] < 1.06 * old


def test_a_second_period_starts_from_what_was_learned_but_proves_it_again():
    first, _, _ = drive(True); e = Fake(True, 5); p = Pilot(e, lambda x: x, lambda a, b: float(a != b), 3000, seed=8)
    p.carry({k: sorted(v.base) for k, v in first.kinds.items()}); rng = random.Random(8); wrong = sum(p(x) != x for x in rng.choices("abc", k=3000)); s = p.statement()
    assert wrong == 0 and s["low"] > 0.12 * (s["spent"] + s["estimate"]) and s["check"] >= 1
