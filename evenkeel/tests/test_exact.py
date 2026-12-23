import math
import random

import pytest

from evenkeel.exact import Certificate, design


def test_one_step_is_exactly_fair():
    rng = random.Random(1)
    for _ in range(500):
        p, k, c = rng.uniform(.01, .99), rng.uniform(.1, 3), rng.choice([0.0, rng.expovariate(1)]); m = rng.uniform(0, 2)
        hid, shown = Certificate(k, spread=(1,), weights=(1,)), Certificate(k, spread=(1,), weights=(1,)); hid.add(p, m); shown.add(p, m, c)
        assert (1 - p) * math.exp(hid.score[0]) + p * math.exp(shown.score[0]) == pytest.approx(math.exp(k * c), rel=1e-9)


def test_right_guesses_reach_the_least_possible_gap():
    p = 0.3; k = -math.log1p(-p); f = Certificate(k * (1 - 1e-12), spread=(1,), weights=(1,)); rng = random.Random(2)
    for _ in range(400): f.add(p, 1.0, 1.0 if rng.random() < p else None)
    assert 400 - f.low() == pytest.approx(math.log(20) / k, rel=1e-6)


def test_always_checked_leaves_no_doubt_about_new_requests():
    a, b = Certificate(1.0), Certificate(1.0)
    for f in (a, b): [f.add(0.5, 1.0, 1.0) for _ in range(20)]
    [b.add(1.0, 0.0, 3.0) for _ in range(50)]
    assert b.low() - a.low() == pytest.approx(150, rel=1e-6)


def test_floor_holds_and_costs_what_the_plan_says():
    k, how, loss = design([(1, 1, .2, .1, .19)], 800); assert how[0][0] == "swap"; p = how[0][1]; rng = random.Random(3); broken = 0; got = []
    for _ in range(80):
        f = Certificate(k); C = paid = 0.0; bad = False
        for t in range(800):
            c = max(0.0, rng.gauss(1, .2)); hit = rng.random() < p; f.add(p, 1.0, c if hit else None); C += c; paid += .1 * c * hit
            if t % 40 == 0: bad |= f.low() > C
        broken += bad; got.append((paid + C - f.low()) / C)
    assert broken <= 8 and sum(got) / 80 == pytest.approx(loss, rel=.15)


def test_plan_runs_twice_only_when_the_new_cost_explains_the_old():
    mode = lambda saving, left: design([(1, 1, .3, saving, left)], 20000)[1][0][0]
    assert mode(.5, .05) == "rerun" and mode(.5, .29) == "swap" and mode(.05, .1) == "swap"


def test_bad_input_is_refused():
    f = Certificate(1.0)
    for a in ((0, 1), (1.2, 1), (.5, -1), (.5, 1, -1), (1, 1)):
        with pytest.raises(ValueError): f.add(*a)
