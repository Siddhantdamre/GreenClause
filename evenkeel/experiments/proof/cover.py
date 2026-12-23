"""cover.py CASE RUNS SEED   how often is the floor ever above the truth? Costs are set by an opponent who sees the past, the chance and the guess."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from evenkeel.exact import Certificate, design
case, runs, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); rng = random.Random(seed); T = 600; bad = once = 0
k, how, _ = design([(1, 1, .2, .15, .1)], T); p0 = how[0][1]
for _ in range(runs):
    f = Certificate(k); C = 0.0; hit = False; worst = -1e9; phase = rng.random()
    for t in range(T):
        p = p0; m = 1.0
        if case == 'random rates': p = rng.uniform(.01, .9)
        if case == 'zeros until seen': c = 0.0 if not hit else 1.0
        elif case == 'zero share': c = 0.0 if rng.random() < 3 / (p0 * T) else 1.0
        elif case == 'chase the edge': c = 0.0 if f.est - C < 1.5 / k else 1.0
        elif case == 'jump down': c = 1.0 if t < 200 * phase * 3 else .3
        elif case == 'huge now and then': c = rng.paretovariate(1.2) * .2
        elif case == 'random rates': c = max(0.0, rng.gauss(1, .5))
        show = rng.random() < p; f.add(p, m, c if show else None); C += c; hit |= show and c < .5
        if t % 10 == 9: worst = max(worst, f.low() - C)
    bad += worst > 1e-9; once += f.settle(1 - rng.random()) > C + 1e-9
print(f'{case:18} any reading {bad}/{runs} = {bad/runs:.2%}   one settlement {once}/{runs} = {once/runs:.2%}', flush=True)
