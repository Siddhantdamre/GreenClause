"""plants.py CCTS_FOLDER SEED   how many surprise inspections prove a carbon market's first-year cut?

India's first-year targets (2025-26, plants in force). Every plant reports that it met its target. An inspector who visits a
plant without warning learns its true emissions. A plant not visited is only assumed to emit no more than (1+h) x baseline.
Below that ceiling c = ceiling - true emissions >= 0, and the report gives the guess m = ceiling - reported emissions, so the
certificate gives a floor under the true total cut: sum of c, less h x baseline. A coin decides each visit."""
import json, math, sys
from pathlib import Path
import numpy as np
D = Path(sys.argv[1]); sys.path.insert(0, str(D)); from score import load
rng = np.random.default_rng(int(sys.argv[2])); L = math.log(20); RUNS = 4000
seen, held, _, _ = load(); rows = [x for x in seen + [x for x in held if x['code'][:3] not in ('REF', 'TXT')] if x.get('t1') and not x['code'].startswith('REF')]
B = np.array([x['base'] * x['output'] for x in rows]) / 1e6; R = np.array([x['t1'] * x['output'] for x in rows]) / 1e6; claim = (B - R).sum()
print(f'{len(B)} plants, {B.sum():.0f} Mt baseline, claimed cut {claim:.2f} Mt, 2% audit tolerance {.02 * R.sum():.2f} Mt; largest 20 plants hold {np.sort(B)[-20:].sum() / B.sum():.0%}')

def floors(k, p, m, c, show, rule):
    if rule == 'ours':
        km = np.minimum(k * m, -np.log1p(-p)); left = -np.expm1(np.log1p(-p) + km - k * c)
        with np.errstate(divide='ignore'): s = np.where(show, k * c + np.log(np.maximum(left, 0) / p), km)
    else:                                                                    # Mineiro 2022 on the same visits
        y = m + np.where(show, (c - m) / p, 0); 
        with np.errstate(divide='ignore', invalid='ignore'): s = np.where(1 + k * (y) > 0, np.log(np.maximum(1 + k * y, 1e-300)), -np.inf)
    return (s.sum(1) - L) / k

def visits(k, m): return 1 - np.exp(-k * m)
def solve(want, m):                                                          # least k whose allowance log(20)/k leaves `want` proven
    return L / (claim - want)

for h in (0, .02, .05, .10):
    ceil = B * (1 + h); m = ceil - R; line = []
    for share in (.5, .8):
        k = solve(share * claim, m); p = visits(k, m); line.append(f'{share:.0%} of the cut: {p.sum():5.1f} visits')
    print(f'ceiling {h:4.0%} above baseline, all reports true:  ' + '   '.join(line))
h = .05; ceil = B * (1 + h); m = ceil - R; k = solve(.5 * claim, m); p = visits(k, m)
print(f'\nWith the {p.sum():.0f}-visit plan at a 5% ceiling, {RUNS} runs each. True cut, median floor, how often the floor is above the truth (5% allowed):')
for name, frac, over in (('all reports true', 0, 0), ('5% of plants did nothing', .05, 0), ('20% of plants did nothing', .2, 0), ('all did nothing', 1, 0), ('10% emit 4% over baseline', .1, .04), ('the 10 likeliest to escape emit 5% over', 'esc', .05)):
    T = np.repeat(R[None], RUNS, 0)
    if frac == 'esc': T[:, np.argsort(p)[:10]] = (B * 1.05)[np.argsort(p)[:10]]
    elif frac: bad = rng.random(T.shape) < frac; T = np.where(bad, B * (1 + over), T)
    c = np.maximum(ceil - T, 0); show = rng.random(T.shape) < p; true = B.sum() - T.sum(1)
    out = []
    for rule in ('ours', 'Mineiro'):
        kk = k if rule == 'ours' else k * .9
        f = floors(kk, p, m, c, show, rule) - h * B.sum(); out.append(f'{rule}: floor {np.median(np.maximum(f, -99)):6.2f} above truth {np.mean(f > true + 1e-9):5.2%}')
    print(f'  {name:40} true {true.mean():5.2f} Mt   ' + '   '.join(out))
