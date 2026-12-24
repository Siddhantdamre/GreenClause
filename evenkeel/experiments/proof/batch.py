"""batch.py PAIRS.json T REPS SEED [OUT]   classic audit betting, applied batch by batch to arriving work, against ours.

Rival: each kind of work is cut into batches. In a batch of N requests, n are drawn without replacement, and the hypothesis "this
batch cost at most x" is bet against (theta = 1 is Kaplan-Markov's bet, here without replacement). A total X is ruled out only if every way of
sharing X among the batches is; by duality the floor is the best over k of (sum over batches of min_x [score(x) + k x] - log 20)/k,
and k may be picked after seeing the data. Batches: 'blocks' (one draw in every 1/p requests), 'tenths' of the run, or the 'whole' run.
Rates: our planner's, times a scale. Scale, theta and batch size are chosen in hindsight. Every draw is charged the cheaper swap price.
Test 12 adds 'fit' bets: theta set for each kind to what our own planner would bet there, min(1, F*k*mean/rate), F in FIT. In Test 11 one theta
served every kind, which held the rival back when some kinds are much noisier than others."""
import json, math, sys
import numpy as np
from compare import L, SPREAD, design, exact, load, solve
SCALES, TH, FIT = (.6, .8, 1, 1.3, 1.7), (1, .75, .5, .25), (.6, 1, 1.6)

def floor(c, rest, known, batch, n, s, full, kind, theta):
    """per draw: cost, items left before it, cost already seen in its batch, batch number; per batch: draws, cost seen, all seen?"""
    theta = np.broadcast_to(theta, kind.max() + 1)[kind][batch]; B = len(n); a = theta * c * rest; sure = s[full].sum(); live = ~full[batch]; a, known, batch, theta = a[live], known[live], batch[live], theta[live]
    if not live.any(): return sure
    def A(k):
        lo, hi = np.zeros(B), n / k
        for _ in range(26):
            z = (lo + hi) / 2; d = (z + s)[batch] - known; g = np.bincount(batch, a / (d * ((1 - theta) * d + a)), B); up = g > k; lo = np.where(up, z, lo); hi = np.where(up, hi, z)
        d = (lo + s)[batch] - known + 1e-300; z = np.bincount(batch, np.log1p(-theta + a / d), B) + k * (lo + s); return z[~full].sum()
    f = lambda t: (A(math.exp(t)) - L) / math.exp(t)
    x, y = math.log(L / (3 * (a / theta).sum() + 1e-9)), math.log(3e3 * L / ((a / theta).sum() + 1e-9)); r = (math.sqrt(5) - 1) / 2; p, q = y - r * (y - x), x + r * (y - x); fp, fq = f(p), f(q)
    for _ in range(20):
        if fp > fq: y, q, fq = q, p, fp; p = y - r * (y - x); fp = f(p)
        else: x, p, fp = p, q, fq; q = x + r * (y - x); fq = f(q)
    return sure + max(fp, fq, 0)

def draws(j, p, c, size, rng):
    out = []; ns = []; ss = []; full = []; kd = []; hit = np.zeros(len(j), bool)
    for a in range(len(p)):
        at = np.flatnonzero(j == a); q = min(1, p[a]); N = max(1, round(1 / q)) if size == 'blocks' else max(1, math.ceil(len(at) / (10 if size == 'tenths' else 1)))
        for i in range(0, len(at), N):
            b = at[i:i + N]; n = min(len(b), max(1, round(q * len(b)))); pick = rng.choice(b, n, replace=False); hit[pick] = True; seen = np.cumsum(c[pick])
            out.append((c[pick], len(b) - np.arange(n), seen - c[pick], np.full(n, len(ns)))); ns.append(n); ss.append(seen[-1]); full.append(n == len(b)); kd.append(a)
    return [np.concatenate(z) for z in zip(*out)] + [np.array(ns), np.array(ss), np.array(full), np.array(kd)], hit

def main(f, T, reps, seed):
    rng = np.random.default_rng(seed); K = load(f); names = sorted(K); w = np.array([len(K[i]) for i in names], float); w /= w.sum(); res = {}; ours = []; broke = 0; bad = {}
    for r in range(reps):
        j = rng.choice(len(names), T, p=w); pairs = np.array([K[names[a]][b] for a, b in zip(j, (rng.random(T) * [len(K[names[a]]) for a in j]).astype(int))]); c, new = pairs[:, 0], pairs[:, 1]; C = c.sum(); gross = (c - new).sum()
        kinds = []; line = []; mu = []; nu = []
        for a, i in enumerate(names):
            x = K[i][rng.integers(0, len(K[i]), 20)]; o, v = x.mean(0); B = np.cov(x.T); slope = B[0, 1] / B[1, 1]; e = x[:, 0] - o - slope * (x[:, 1] - v)
            kinds.append((w[a], o, x[:, 0].std(ddof=1), 1 - v / o, math.sqrt((e ** 2).sum() / 18))); line.append(slope); mu.append(o); nu.append(v)
        k, how, _ = design(kinds, T); p = np.array([h[1] for h in how]); twice = np.array([h[0] == 'rerun' for h in how])[j]; mu, nu, line = map(np.array, (mu, nu, line))
        hit = rng.random(T) < p[j]; g = np.where(twice, np.maximum(0, mu[j] + line[j] * (new - nu[j])), mu[j]); ks = np.array(SPREAD) * k; low = solve(exact(c, g, p[j], hit, ks), ks)
        ours.append((gross - np.where(hit, np.where(twice, c, c - new), 0).sum() - (C - low)) / gross); broke += low > C
        for size in ('blocks', 'tenths', 'whole'):
            for s in SCALES:
                D, hit = draws(j, s * p, c, size, rng); paid = (c - new)[hit].sum()
                for th in TH + tuple(f'fit {f}' for f in FIT):
                    low = floor(*D, th if th in TH else np.clip(float(th[4:]) * k * mu / np.minimum(1, s * p), 1e-4, 1)); key = f'{size} x{s} bet {th}'; res.setdefault(key, []).append((gross - paid - (C - low)) / gross); bad[key] = bad.get(key, 0) + int(low > C * (1 + 1e-9))
    ms = lambda v: [float(np.mean(v)), float(np.std(v) / math.sqrt(len(v)))]
    return dict(file=f.split('/')[-1], T=T, reps=reps, seed=seed, ours=ms(ours), broke=int(broke), rivals={k: ms(v) + [bad[k]] for k, v in res.items()}, paired={k: ms(np.array(v) - ours) for k, v in res.items()})

if __name__ == '__main__':
    o = main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    if len(sys.argv) > 5: json.dump(o, open(sys.argv[5], 'w'), indent=1)
    line = f"{o['file']:12} T={o['T']:<6} ours {o['ours'][0]:6.1%}"
    for size in ('blocks', 'tenths', 'whole'):
        k = max((k for k in o['rivals'] if k.startswith(size)), key=lambda k: o['rivals'][k][0]); d = o['paired'][k]; line += f" | {size} {o['rivals'][k][0]:6.1%} ({d[0]:+.1%} +- {d[1]:.1%}; {k[len(size) + 1:]})"
    print(line + f" | broken ours {o['broke']}, rivals at most {max(v[2] for v in o['rivals'].values())} of {o['reps']}")
