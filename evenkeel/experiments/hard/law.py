"""How much work before a saving of a given size can be proven? Three ways to check, same requests, simulated costs."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from evenkeel.meter import Floor as Old
from evenkeel.proof import Floor, plan, limit

def share(T, S, sd, how, rng):
    """share of the true gross saving that is left after checking and the gap to the floor"""
    cost = 1.0 if how != 'swap' else S
    if how == 'fixed': f, r = Old(1.0), .05
    else: r, _, aim = plan(T, 1, 1, sd * sd, check_cost=cost); r = min(r, 1); f = Floor(1 / r, aim=aim)
    C = lost = 0.0
    for _ in range(T):
        c = max(0.0, rng.gauss(1, sd)); hit = rng.random() < r; f.add(1.0, r, c if hit else None); C += c; lost += c * hit * cost
    return (S * C - lost - (C - f.low())) / (S * C)

if __name__ == '__main__':
    rng = random.Random(6)
    print('requests saving noise | share of the saving proven: fixed 5% re-runs, planned re-runs, planned swaps | best possible with swaps')
    for S in (.1, .03):
        for sd in (.05, .3):
            for T in (3000, 30000, 300000):
                n = max(2, 60000 // T)
                v = [sum(max(0, share(T, S, sd, h, rng)) for _ in range(n)) / n for h in ('fixed', 'rerun', 'swap')]
                print(f'{T:>8} {S:6} {sd:5} | ' + ' '.join(f'{x:6.1%}' for x in v) + f' | {max(0, 1 - limit(T, sd, check_cost=S) / S):6.1%}', flush=True)
