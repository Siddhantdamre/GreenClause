"""adapt.py PAIRS.json T REPS SEED [OUT]   does a method that tunes itself need our planner?

Everything is classic betting without replacement in batches (see batch.py). Two parts are swapped in and out:
  how often each kind is checked   plan = our planner; size = in proportion to its mean cost; neyman = in proportion to sd/sqrt(price), the
                                   textbook allocation for unequal costs. Means and sds come from the same 20 earlier samples. The overall level is chosen in hindsight.
  how much each check bets         plan = our planner's fixed bet per kind; self = aGRAPA (Waudby-Smith & Ramdas 2024): for every hypothesis the bet is
                                   (mean - null)/(var + (mean - null)^2), from what that kind has shown so far, capped at a share of the largest legal bet (cap in hindsight).
                                   recipe = the known-length bet sqrt(2 log(1/alpha)/variance) (as in Waudby-Smith & Ramdas' plug-in rule), with the variance of the
                                   whole estimate worked out once from the 20 samples, and capped at the largest legal bet.
size or neyman with self or recipe uses nothing of ours. 'five' = size at an average rate of 5%, the common habit, with no level tuning."""
import json, math, sys
import numpy as np
from compare import L, SPREAD, design, exact, load, solve
from batch import draws, floor
LEVEL, CAPS = (.4, .6, .8, 1, 1.3, 1.7, 2.3), (.5, .75, .99); G = np.concatenate([-np.geomspace(1, 1e-5, 230), [0], np.geomspace(1e-5, .6, 40)])

def selfbet(D, warm, caps):
    c, rest, known, batch, n, s, full, kd = D; kind = kd[batch]; est = np.zeros(len(c)); var = np.zeros(len(c))
    for a in np.unique(kind):                                               # running mean and variance of the kind, before each draw
        i = np.flatnonzero(kind == a); x = np.concatenate([warm[a], c[i]]); t = np.arange(1, len(x) + 1); m = np.cumsum(x) / t; v = np.maximum(np.cumsum(x * x) / t - m * m, 0) + 1e-9 * m * m
        w = len(warm[a]); est[i] = m[w - 1:-1]; var[i] = v[w - 1:-1]
    first = np.concatenate([[0], np.cumsum(n)[:-1]]); mid = s / n * (rest[first]); X = np.maximum(mid[:, None] * (1 + G), s[:, None]); out = []
    null = (X[batch] - known[:, None]) / rest[:, None]; gap = np.maximum(est[:, None] - null, 0); kelly = gap / (var[:, None] + gap ** 2)
    for cap in caps:
        lam = np.minimum(kelly, cap / np.maximum(null, 1e-300)); S = np.add.reduceat(np.log1p(lam * (c[:, None] - null)), first, 0); S[full] = 0; Y = np.where(full[:, None], s[:, None], X)
        f = lambda t: ((S + math.exp(t) * Y).min(1).sum() - L) / math.exp(t)
        tot = mid.sum(); x, y = math.log(L / (3 * tot)), math.log(3e3 * L / tot); r = (math.sqrt(5) - 1) / 2; p, q = y - r * (y - x), x + r * (y - x); fp, fq = f(p), f(q)
        for _ in range(20):
            if fp > fq: y, q, fq = q, p, fp; p = y - r * (y - x); fp = f(p)
            else: x, p, fp = p, q, fq; q = x + r * (y - x); fq = f(q)
        out.append(max(fp, fq, s.sum()))
    return out

def main(f, T, reps, seed):
    rng = np.random.default_rng(seed); K = load(f); names = sorted(K); w = np.array([len(K[i]) for i in names], float); w /= w.sum(); res = {}; bad = {}; ours = []; broke = 0
    for r in range(reps):
        j = rng.choice(len(names), T, p=w); pairs = np.array([K[names[a]][b] for a, b in zip(j, (rng.random(T) * [len(K[names[a]]) for a in j]).astype(int))]); c, new = pairs[:, 0], pairs[:, 1]; C = c.sum(); gross = (c - new).sum()
        warm = [K[i][rng.integers(0, len(K[i]), 20)] for i in names]; kinds = []; line = []
        for a, x in enumerate(warm):
            o, v = x.mean(0); B = np.cov(x.T); slope = B[0, 1] / B[1, 1]; e = x[:, 0] - o - slope * (x[:, 1] - v); kinds.append((w[a], o, x[:, 0].std(ddof=1), 1 - v / o, math.sqrt((e ** 2).sum() / 18))); line.append(slope)
        k, how, _ = design(kinds, T); p = np.array([h[1] for h in how]); twice = np.array([h[0] == 'rerun' for h in how])[j]; mu = np.array([z[1] for z in kinds]); sd = np.array([z[2] for z in kinds]); save = np.maximum(.02, [z[3] for z in kinds]); nu = np.array([x[:, 1].mean() for x in warm]); line = np.array(line)
        hit = rng.random(T) < p[j]; g = np.where(twice, np.maximum(0, mu[j] + line[j] * (new - nu[j])), mu[j]); ks = np.array(SPREAD) * k; low = solve(exact(c, g, p[j], hit, ks), ks)
        ours.append((gross - np.where(hit, np.where(twice, c, c - new), 0).sum() - (C - low)) / gross); broke += low > C
        pay = (w * p * mu * save).sum(); shapes = dict(plan=p, size=mu, neyman=sd / np.sqrt(mu * save), five=mu)
        for shape, q in shapes.items():
            q = q * pay / (w * q * mu * save).sum()                          # same expected price as our plan at level 1
            if shape == 'five': q = .05 * mu / (w * mu).sum()
            for level in (1,) if shape == 'five' else LEVEL:
                for size in ('tenths', 'whole'):
                    D, hit = draws(j, np.clip(level * q, 1e-4, 1), c, size, rng); paid = (c - new)[hit].sum()
                    got = dict(zip([f'self {z}' for z in CAPS], selfbet(D, [x[:, 0] for x in warm], CAPS))); got['plan'] = floor(*D, np.clip(k * mu / np.clip(level * q, 1e-4, 1), 1e-4, 1))
                    q1 = np.clip(level * q, 1e-4, 1); kr = math.sqrt(2 * L / max(1e-12, (T * w * sd ** 2 * (1 - q1) / q1).sum())); got['recipe'] = floor(*D, np.clip(kr * mu / q1, 1e-4, 1))
                    for b, low in got.items(): key = f'{size}|{shape}|{b}|x{level}'; res.setdefault(key, []).append((gross - paid - (C - low)) / gross); bad[key] = bad.get(key, 0) + int(low > C * (1 + 1e-9))
    ms = lambda v: [float(np.mean(v)), float(np.std(v) / math.sqrt(len(v)))]
    return dict(file=f.split('/')[-1], T=T, reps=reps, seed=seed, ours=ms(ours), broke=int(broke), res={k: ms(v) + [bad[k]] for k, v in res.items()})

def best(o, size, shape, bet): return max(((v[0], v[1], k.split('|', 2)[2]) for k, v in o['res'].items() if k.startswith(f'{size}|{shape}|{bet}')), key=lambda z: z[0])

if __name__ == '__main__':
    o = main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    if len(sys.argv) > 5: json.dump(o, open(sys.argv[5], 'w'), indent=1)
    for size in ('tenths', 'whole'):
        print(f"{o['file']:12} T={o['T']:<6} {size:6} | " + ' | '.join(f'{s}+{b} {best(o, size, s, b)[0]:6.1%} ({best(o, size, s, b)[2]})' for s in ('plan', 'size', 'neyman') for b in ('plan', 'recipe', 'self')) + f" | ours {o['ours'][0]:.1%} | broken {o['broke']}, at most {max(v[2] for v in o['res'].values())} of {o['reps']}")
