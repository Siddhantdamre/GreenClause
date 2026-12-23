import random
from typing import Literal
import pytest
from evenkeel.live import LiveAutopilot, discover
from evenkeel.meter import Floor, Meter


class Clock:
    t = 0.0
    def __call__(self): return self.t
CLOCK = Clock()
def work(cost, answer): CLOCK.t += cost; return answer
def old(x, level: int = 8, mode: Literal["a", "b"] = "a", safe: bool = True): return work(level * x / 8, x)
def better(x): return work(0.3 * x, x)
def wrong(x): return work(0.01 * x, x + 1)
def wrong_later(x): return work(0.1 * x, x if x < 5 else -1)
def breaks_later(x):
    if x > 5: raise ValueError
    return work(0.1 * x, x)
exact = lambda a, b: float(a != b)

def stream(props, n=4000, seed=1, late=9e9, fn=old):
    r = random.Random(seed); A = LiveAutopilot(fn, exact, props, lambda x: x, seed=seed, clock=CLOCK); bad = 0; true = 0; over = False
    for i in range(n):
        x = r.uniform(1, 4) if i < late else r.uniform(1, 9)
        bad += A(x) != x
        if A.meter and i >= A.warmup: true += x; over |= A.meter.saved_low > true - A.meter.spent + 1e-6
    return A, bad, true, over

def test_floor_holds_at_every_moment():
    broken = 0
    for seed in range(200):
        r = random.Random(seed); f = Floor(1.0); true = 0; bad = False
        for t in range(600):
            c = 0.4 * r.paretovariate(1.6) * (1 if t < 300 else 0.3); true += c
            f.add(1.0, 0.1, c if r.random() < 0.1 else None); bad |= f.low() > true
        broken += bad
    assert broken <= 18                          # 5 % allowed: 10 expected at worst, above 18 has chance 0.6 %

def test_floor_needs_a_real_chance():
    with pytest.raises(ValueError): Floor(1.0).add(1.0, 0.0, None)

def test_reads_settings_from_a_signature():
    assert discover(old) == {"level": [4, 16], "mode": ["b"], "safe": [False]}

def test_finds_the_best_and_never_overstates():
    A, bad, true, over = stream([("better", better), ("wrong", wrong)], fn=lambda x: work(x, x))
    s = A.statement()
    assert s["live"] == "better" and bad == 0 and not over and s["ledger_ok"]
    assert 0.4 * true < s["low"] < true - s["spent"]

def test_builds_on_its_own_finds():
    A, *_ = stream([]); assert A.live.args["level"] <= 2

def test_goes_back_when_a_change_turns_wrong():
    A, bad, _, over = stream([("wrong_later", wrong_later)], late=2000, fn=lambda x: work(x, x))
    assert A.live is None and 0 < bad < 200 and not over
    assert any(e["kind"] == "drop" and "check" in e["why"] for e in A.ledger.entries)

def test_a_crash_is_served_by_the_old_way():
    A, bad, _, over = stream([("breaks_later", breaks_later)], late=2000, fn=lambda x: work(x, x))
    assert A.live is None and bad == 0 and not over

def test_no_bill_when_nothing_saves():
    for seed in range(20): assert stream([("same", lambda x: work(x, x))], 1500, seed, fn=lambda x: work(x, x))[0].statement()["billable"] == 0
