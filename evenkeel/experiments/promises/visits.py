"""visits.py CCTS_FOLDER [OUT.json]   surprise visits needed to prove India's carbon cuts (rules: PREREG_14.md)"""
import json, math, sys
import numpy as np
sys.path.insert(0, sys.argv[1]); from score import load
L, BET, RUNS = math.log(20), .75, 4000; rng = np.random.default_rng(14)
seen, held, _, steel = load(); NAMES = dict(CMT='Cement', ALM='Aluminium', CNA='Chlor-alkali', PNP='Pulp and paper', PCO='Petrochemicals', TXT='Textiles', CGU='Coal gas, CGU code')
rows = [x for x in seen + [x for x in held if x['code'][:3] not in ('REF', 'TXT')] if x.get('t1') and x.get('t2') and not x['code'].startswith('REF')]

def draws(M, stake, goal):                                                   # all reports true: every draw multiplies the score by 1 + BET*(M/x - 1)
    return math.ceil(L / math.log1p(BET * (M / (M - (1 - goal) * stake) - 1)))
def distinct(m, n): return float((1 - (1 - m / m.sum()) ** n).sum())
def floors(w, M):                                                            # w = true share of each draw's claim; largest total refused
    lo, hi = np.zeros(len(w)), np.full(len(w), 3 * M)
    for _ in range(45): x = (lo + hi) / 2; ok = np.log1p(BET * (w * M / x[:, None] - 1)).sum(1) >= L; lo = np.where(ok, x, lo); hi = np.where(ok, hi, x)
    return lo
def year(rows, t):
    B = np.array([x['base'] * x['output'] for x in rows]) / 1e6; R = np.array([x[t] * x['output'] for x in rows]) / 1e6; cut = (B - R).sum()
    out = dict(plants=len(B), baseline=B.sum(), cut=cut, cut_share=cut / B.sum(), tolerance=.02 * R.sum(), wipeout_error=B.sum() / R.sum() - 1, need={}, error={}, truth={})
    for h in (.02, .05, .1):
        m = B * (1 + h) - R
        for goal in (.5, .8): n = draws(m.sum(), cut, goal); out['need'][f'ceiling {h:.0%}, goal {goal:.0%}'] = [n, distinct(m, n)]
    m = B * 1.05 - R; M = m.sum()
    for e in (0, .0025, .005, .01, .015, .02):                               # true = measured x (1+e) at worst: cut >= (1+e) F - e B
        want = (.5 * cut + e * B.sum()) / (1 + e); out['error'][f'{e:.2%}'] = None if want >= cut * (1 - 1e-9) else distinct(m, draws(M, cut, want / cut))
    n = draws(M, cut, .5)
    for s in (0, .05, .2, .5, 1):
        T = np.where(np.argsort(rng.random((RUNS, len(B))), 1) < round(s * len(B)), B, R); i = rng.choice(len(B), (RUNS, n), p=m / M); w = np.take_along_axis(B * 1.05 - T, i, 1) / m[i]
        f = floors(w, M) - .05 * B.sum(); true = B.sum() - T.sum(1); out['truth'][f'{s:.0%} did nothing'] = dict(true=float(true.mean() / cut), floor=float(np.median(f) / cut), some_proven=float((f > 0).mean()), broken=float((f > true + 1e-9).mean()))
    return out
o = dict(year1=year(rows, 't1'), year2=year(rows, 't2'), steel_draft_year2=year([x for x in steel if x.get('t2')], 't2')); sec = {}
for c in sorted({x['code'][:3] for x in rows}):
    r = [x for x in rows if x['code'].startswith(c)]; sec[c] = [len(r)] + [100 * (1 - sum(x[t] * x['output'] for x in r) / sum(x['base'] * x['output'] for x in r)) for t in ('t1', 't2')]
o['sectors'] = sec
if len(sys.argv) > 2: json.dump(o, open(sys.argv[2], 'w'), indent=1)
for k, y in o.items():
    if k == 'sectors': print(k, {c: [round(v, 2) for v in x] for c, x in y.items()}); continue
    print(f"\n{k}: {y['plants']} plants, {y['baseline']:.0f} Mt, cut {y['cut']:.2f} Mt ({y['cut_share']:.2%}), 2% tolerance {y['tolerance']:.2f} Mt, steady error that hides it all {y['wipeout_error']:.2%}")
    print('  visits', {a: f'{b[0]} draws, {b[1]:.0f} plants' for a, b in y['need'].items()}); print('  steady error, ceiling 5%, half the cut:', {a: None if b is None else round(b) for a, b in y['error'].items()})
    for a, b in y['truth'].items(): print(f"  {a:18} true {b['true']:.2f} median floor {b['floor']:.2f} some cut proven {b['some_proven']:.1%} floor too high {b['broken']:.2%}")
