"""compare.py PAIRS.json T REPS SEED   head to head on real paired costs (kind, old, new), resampled in random order.

Every method sees the same requests, guesses the old cost by the same kind average (20 earlier samples), and pays the
saving it gives up whenever the old way serves. Score: share of the possible saving that is left and proven.
The published methods get their sampling rate AND their tuning constant chosen in hindsight, the best for this very
workload and length. Ours is planned from the 20 samples only."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from evenkeel.exact import SPREAD, WEIGHTS, design
L = math.log(20); LW = np.log(WEIGHTS)

def solve(A, k, L=L):
    ok = np.isfinite(A)
    if not ok.any(): return 0.0
    A, k, w = A[ok], k[ok], LW[ok]; lo = max((A + w - L) / k); hi = lo + 3 / min(k)
    for _ in range(50):
        C = (lo + hi) / 2; z = w + A - k * C; m = z.max()
        if m + math.log(np.exp(z - m).sum()) > L: lo = C
        else: hi = C
    return max(lo, 0.0)

def exact(c, m, p, hit, k):
    cap = -np.log1p(-np.minimum(p, 1 - 1e-15)); out = []; h = hit & (p < 1); full = p >= 1
    for kk in k:
        km = np.minimum(kk * m, cap); left = -np.expm1(np.log1p(-p[h]) + km[h] - kk * c[h])
        out.append(-np.inf if (left <= 0).any() else km[~hit].sum() + (kk * c[h] + np.log(left / p[h])).sum() + kk * c[full].sum())
    return np.array(out)

def growth(c, m, p, hit, k):                       # Mineiro 2022
    y = (c[hit] - m[hit]) / p[hit]; b = (m / p).max()
    return np.array([kk * m.sum() + np.log1p(kk * y).sum() if kk * b < 1 else -np.inf for kk in k])

def bern(c, m, p, hit, k):                         # empirical Bernstein, Howard et al. 2021
    y = (c[hit] - m[hit]) / p[hit]; b = (m / p).max()
    return np.array([kk * (m.sum() + y.sum()) - (-math.log1p(-kk * b) - kk * b) / b ** 2 * (y * y).sum() if kk * b < 1 else -np.inf for kk in k])

def clt(c, m, p, hit):
    y = (c[hit] - m[hit]) / p[hit]; return m.sum() + y.sum(), ((1 - p[hit]) * y * y).sum()

def load(f):
    d = [r for g in f.split(',') for r in json.load(open(g)) if r[1] > 0]; kinds = {}
    for i, o, n in d: kinds.setdefault(i, []).append((o, n))
    return {i: np.array(v) for i, v in kinds.items() if 1 - sum(b for _, b in v) / sum(a for a, _ in v) > .05 and len(v) >= 20}   # only where the new way helps

def main(f, T, reps, seed):
    rng = np.random.default_rng(seed); K = load(f); names = sorted(K); w = np.array([len(K[i]) for i in names], float); w /= w.sum()
    S = 1 - sum(w[j] * K[i][:, 1].mean() for j, i in enumerate(names)) / sum(w[j] * K[i][:, 0].mean() for j, i in enumerate(names))
    rates = np.unique(np.append(np.minimum(1, np.geomspace(max(5 / T, 1e-4), .6, 12)), .05)); res = {}; peek = []; ours = []; ours1 = []; abl = []; broke = broke1 = 0; plan_loss = []
    for r in range(reps):
        j = rng.choice(len(names), T, p=w); pairs = np.array([K[names[a]][b] for a, b in zip(j, (rng.random(T) * [len(K[names[a]]) for a in j]).astype(int))]); c, new = pairs[:, 0], pairs[:, 1]
        warm = [K[i][rng.integers(0, len(K[i]), 20)] for i in names]; mu = np.array([x[:, 0].mean() for x in warm]); sd = np.array([x[:, 0].std(ddof=1) for x in warm]); nu = np.array([x[:, 1].mean() for x in warm])
        m = mu[j]; gross = (c - new).sum(); U = rng.random(T); C = c.sum()
        share = lambda p, low: (gross - (np.where(U < p, c - new, 0)).sum() - (C - low)) / gross
        def run(once, cert):
            kinds = []; line = []
            for a, x in enumerate(warm):
                B = np.cov(x.T); slope = B[0, 1] / B[1, 1]; rest = x[:, 0] - mu[a] - slope * (x[:, 1] - nu[a]); line.append(slope)
                kinds.append((w[a], mu[a], sd[a], 1 - nu[a] / mu[a], math.sqrt((rest ** 2).sum() / 18)))
            k, how, loss = design(kinds, T, once=once); p = np.array([h[1] for h in how])[j]; twice = np.array([h[0] == 'rerun' for h in how])[j]
            hit = U < p; g = np.where(twice, np.maximum(0, m + np.array(line)[j] * (new - nu[j])), m); ks = np.array(SPREAD) * k
            if cert is growth: ks = np.minimum(ks, .99 / (g / p).max())
            low = solve(cert(c, g, p, hit, ks), ks, L + math.log(rng.random()) if once else L)
            paid = np.where(hit, np.where(twice, c, c - new), 0).sum(); return (gross - paid - (C - low)) / gross, low > C, loss
        v, b, l = run(False, exact); ours.append(v); broke += b; plan_loss.append(l)
        v, b, _ = run(True, exact); ours1.append(v); broke1 += b; abl.append(run(False, growth)[0])
        low = None
        for shape in ('flat', 'size'):
            for q in rates:
                p = np.full(T, q) if shape == 'flat' else np.minimum(1, q * m / (w * mu).sum()); hit = U < p; b = (m / p).max(); est, V = clt(c, m, p, hit)
                for kb in (.95, .85, .6, .35, .2, .1, .05, .025, .012):
                    k = np.array(SPREAD) * kb / b
                    res.setdefault(('Mineiro 2022', shape, q, kb), []).append(share(p, solve(growth(c, m, p, hit, k), k)))
                    res.setdefault(('Empirical Bernstein (Howard 2021)', shape, q, kb), []).append(share(p, solve(bern(c, m, p, hit, k), k)))
                for rho in (.3, 1, 3):
                    v = V + 1e-12; s = rho ** 2 / v; g = math.sqrt(2 * (v * s + 1) / s * math.log(1 + math.sqrt(v * s + 1) / .1))
                    res.setdefault(('Large-sample sequence (Waudby-Smith 2021)*', shape, q, rho), []).append(share(p, est - g))
                res.setdefault(('Plain 95% bound, one look only*', shape, q, 0), []).append(share(p, est - 1.645 * math.sqrt(V)))
    usual = max(float(np.mean(v)) for (n, sh, q, kb), v in res.items() if n.startswith('Emp') and sh == 'flat' and q == .05)
    best = {}
    for key, v in res.items():
        a = float(np.mean(v))
        if a > best.get(key[0], (-9,))[0]: best[key[0]] = (a, key[1:], float(np.std(v) / math.sqrt(reps)))
    out = dict(file=os.path.basename(f), T=T, reps=reps, seed=seed, saving=S, kinds=len(names), ours=[float(np.mean(ours)), float(np.std(ours) / math.sqrt(reps))], planned=1 - float(np.mean(plan_loss)) / S, broke=int(broke), once=[float(np.mean(ours1)), float(np.std(ours1) / math.sqrt(reps)), int(broke1)], usual_flat_5=usual, ours_design_old_rule=float(np.mean(abl)), others={k: [v[0], v[2], list(map(str, v[1]))] for k, v in best.items()})
    return out

if __name__ == '__main__':
    o = main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    if len(sys.argv) > 5: json.dump(o, open(sys.argv[5], 'w'))
    print(f"{o['file']} T={o['T']} saving {o['saving']:.1%} ({o['kinds']} kinds): OURS {o['ours'][0]:.1%} (planned {o['planned']:.1%}), broken {o['broke']}/{o['reps']} | one settlement {o['once'][0]:.1%}, broken {o['once'][2]} | our plan with Mineiro's rule {o['ours_design_old_rule']:.1%}")
    print(f"    {'Flat 5% holdout, Bernstein, best constant':45} {o['usual_flat_5']:7.1%}")
    for k, v in o['others'].items(): print(f"    {k:45} {v[0]:7.1%}  best {v[2]}")
