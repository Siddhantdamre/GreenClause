"""audit.py LIST RUNS SEED [OUT.json]   our rule against classic audit bounds on a fixed list, when some claims are false.

Item i claims m_i; its true value c_i >= 0 is known only if checked. Everyone samples in proportion to m, makes the same expected
number of distinct checks V, and gives a 95% floor under sum(c). Score: the floor less the sum of claims, as a share of what is at
stake (0 = the whole claim proven; higher is better).
  km    Kaplan-Markov: draws with replacement, score prod (1-taint)/(1-mu).
  wor   betting without replacement (the bet of Waudby-Smith & Ramdas / Shekhar et al. on size-weighted draws), which uses each result at once.
  ours  one coin per item, p = 1-exp(-a m), exact rule of exact.py with k = theta*a.
theta is the size of the bet, 1 = the largest allowed, as Kaplan-Markov always uses. mix = equal mixture of the four sizes."""
import json, math, sys
from pathlib import Path
import numpy as np
L = math.log(20); TH = (1, .75, .5, .25); H = Path(__file__).resolve().parents[2]

def lists(name, rng):
    if name == 'practice': m = rng.lognormal(0, 1, 200); return m, 1.0 * m.sum() * .5, {'no errors': m, 'one in five short by 30%': np.where(rng.random(200) < .2, .7 * m, m), 'noisy': np.maximum(0, m * rng.normal(1, .3, 200)), 'five worth nothing': np.where(np.arange(200) % 40 == 0, 0, m)}
    D = json.load(open(H / 'demo/promise/data.json'))
    if name == 'india':
        B = np.array([p[2] for p in D['plants']], float); R = np.array([p[3] for p in D['plants']], float); u = B * 1.05; cut = (B - R).sum(); n = len(B); pick = lambda s: rng.permutation(n) < round(s * n)
        T = {'no errors': R, '5% did nothing': np.where(pick(.05), B, R), '20% did nothing': np.where(pick(.2), B, R), '50% did nothing': np.where(pick(.5), B, R), 'nobody cut': B, '10% rose 4%': np.where(pick(.1), B * 1.04, R), '5 plants at the ceiling': np.where(rng.permutation(n) < 5, u, R)}
        return u - R, cut, {k: u - t for k, t in T.items()}
    if name == 'lm': m = np.array([D['lm']['guess'][str(r[0])][0] for r in D['lm']['rows']]); return m, sum(m) - sum(r[2] for r in D['lm']['rows']), {'measured': np.array([r[1] for r in D['lm']['rows']])}
    kinds = {}; m = []; c = []; new = 0
    for k, o, w in json.load(open(sys.argv[5])):
        v = kinds.setdefault(str(k), [])
        if len(v) < 20: v.append(o)
        elif len(c) < 1000: m.append(np.mean(v)); c.append(o); new += w
    return np.array(m), sum(m) - new, {'measured': np.array(c)}

def solve(f, lo, hi):                                                        # largest x with f(x) >= L, elementwise; f falls in x
    for _ in range(45): mid = (lo + hi) / 2; ok = f(mid) >= L; lo = np.where(ok, mid, lo); hi = np.where(ok, hi, mid)
    return lo

def mixlog(a): return np.logaddexp.reduce(a, 0) - math.log(len(a))

def run(name, runs, seed):
    rng = np.random.default_rng(seed); m, stake, truths = lists(name, rng); M = m.sum(); N = len(m); out = []
    for V in (max(8, round(.06 * N)), round(.12 * N), round(.25 * N)):
        lo, hi = 0, 1e3 / m.mean()
        for _ in range(80): a = (lo + hi) / 2; lo, hi = (a, hi) if (1 - np.exp(-a * m)).sum() < V else (lo, a)
        p = 1 - np.exp(-a * m); n = 1
        while (1 - (1 - m / M) ** n).sum() < V: n += 1
        for what, c in truths.items():
            C = c.sum(); t = c / m; res = {}
            with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
                # floors for C: every test asks "is the total at most x?" and is refused once its score passes 20
                w = t[rng.choice(N, (runs, n), p=m / M)]                       # (1-taint); average C/M
                big = float(np.max(c.sum() + M)) * 3
                f = lambda th: lambda x: np.log(np.maximum(1 + th * (w / np.maximum(x, 1e-12)[:, None] * M - 1), 0)).sum(1)
                z = lambda g: solve(g, np.zeros(runs), np.full(runs, big))
                for th in TH: res['km' if th == 1 else f'km bet {th}'] = z(f(th))
                res['km mix'] = z(lambda x: mixlog(np.array([f(th)(x) for th in TH])))
                keys = np.log(rng.random((runs, N))) / m; order = np.argsort(-keys, 1)[:, :V]    # successive size-weighted draws without replacement
                mo, co = m[order], c[order]; left = M - np.cumsum(mo, 1) + mo; known = np.cumsum(co, 1) - co; y = known + co / mo * left
                def g(th):
                    def h(x):                                                # average of y is C whatever came before; y >= known
                        X = x[:, None]; b = np.where(X > known, th / np.maximum(X - known, 1e-300), 0); s = np.log(np.maximum(1 + b * (y - X), 0)).sum(1); return np.where((known + co).max(1) > x, np.inf, s)
                    return h
                for th in TH: res['wor' if th == 1 else f'wor bet {th}'] = z(g(th))
                res['wor mix'] = z(lambda x: mixlog(np.array([g(th)(x) for th in TH])))
                show = rng.random((runs, N)) < p; S = []
                for th in TH:
                    k = th * a; inner = 1 - (1 - p) * np.exp(k * (m - c)); s = np.where(show, k * c + np.log(np.maximum(inner, 0) / p), k * m).sum(1); S.append((s, k)); res['ours' if th == 1 else f'ours bet {th}'] = (s - L) / k
                res['ours mix'] = z(lambda x: mixlog(np.array([s - k * x for s, k in S])))
            row = {k: [float(np.mean(np.maximum(v - M, -10 * stake)) / stake), float(np.mean(v > C + 1e-9 * M))] for k, v in res.items()}
            out.append(dict(list=name, checks=V, case=what, truth=(C - M) / stake, res=row))
            best = lambda s: max((k for k in row if k.startswith(s) and 'mix' not in k), key=lambda k: row[k][0])
            print(f"{name:8} {V:4d} checks  {what:24} truth {out[-1]['truth']:6.2f} | " + ' | '.join(f"{s}: max bet {row[s][0]:6.2f} mix {row[s + ' mix'][0]:6.2f} best {row[best(s)][0]:6.2f} ({best(s)[8 if s == 'ours' else 7:] or '1'.strip()})" for s in ('km', 'wor', 'ours')) + f" | broken worst {max(v[1] for v in row.values()):.1%} ours {max(v[1] for k, v in row.items() if k.startswith('ours')):.1%}", flush=True)
    return out

if __name__ == '__main__':
    r = run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    if len(sys.argv) > 4: json.dump(r, open(sys.argv[4], 'w'), indent=1)
