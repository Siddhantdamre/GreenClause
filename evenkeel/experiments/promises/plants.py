"""plants.py DATA_DIR practice|score [OUT.json]   US coal plants measured two ways: can surprise readings prove a real yearly cut? (rules: PREREG_15.md)
Report = CO2 worked out from fuel burned. Visit = CO2 read by the stack monitor. Both are real; only which plants get visited is random."""
import json, math, sys
import numpy as np, pandas as pd
D, MODE = sys.argv[1:3]; PAIRS = [(2015, 2016)] if MODE == 'practice' else [(y, y + 1) for y in range(2013, 2024) if y != 2015]
L, BET, RUNS = math.log(20), .75, 4000; COAL = ['BIT', 'SUB', 'LIG', 'RC', 'WC']
KG = dict(BIT=93.28, SUB=97.17, LIG=97.72, RC=93.28, WC=94.0, NG=53.06, DFO=73.96, RFO=75.10, PC=102.41, JF=72.22, KER=75.2, PG=61.71)          # EPA kg CO2 per mmBtu; refined coal as bituminous
f = pd.read_csv(D + '/fuel.csv'); f = f[f.fuel_consumed_mmbtu > 0]; f['t'] = f.fuel_consumed_mmbtu * f.energy_source_code.map(KG) / 1e9; f['coal'] = f.fuel_consumed_mmbtu.where(f.energy_source_code.isin(COAL), 0)
g = f.groupby(['plant_id_eia', 'year']).agg(fuel=('t', 'sum'), coal=('coal', 'sum'), heat=('fuel_consumed_mmbtu', 'sum'))
s = pd.read_csv(D + '/stack.csv').groupby(['plant_id_eia', 'year']).co2_mass_tons.sum() * .90718474 / 1e6
d = g[g.coal >= .95 * g.heat].join(s.rename('stk'), how='inner'); d = d[d.stk > 0]                                # million tonnes

def floors(w, M):
    lo, hi = np.zeros(len(w)), np.full(len(w), 5 * M)
    for _ in range(40): x = (lo + hi) / 2; ok = np.log1p(BET * (w * M / x[:, None] - 1)).sum(1) >= L; lo = np.where(ok, x, lo); hi = np.where(ok, hi, x)
    return lo
def pair(a, b, rng):
    x = d.xs(a, level=1).join(d.xs(b, level=1), how='inner', suffixes=('1', '2')); B, R, S1, S2 = (x[c].to_numpy() for c in ('fuel1', 'fuel2', 'stk1', 'stk2'))
    o = dict(plants=len(x), claimed=B.sum() - R.sum(), claimed_share=1 - R.sum() / B.sum(), level_gap=S2.sum() / R.sum() - 1, within2=float((abs(S2 / R - 1) <= .02).mean()), within5=float((abs(S2 / R - 1) <= .05).mean()))
    for name, T in (('one_year', S2), ('both_years', B * S2 / S1)):          # both_years: the visit also reads last year's monitor record, so a lasting gap cancels
        o[name] = dict(true_share=1 - T.sum() / B.sum(), steady=T.sum() / R.sum() - 1, over_ceiling={})
        for h in (.1, .25, .5):
            U = (1 + h) * R; m = U - R; M = m.sum(); wt = (U - T) / m; o[name]['over_ceiling'][str(h)] = float((T > U).mean())
            for n in (25, 50, 100):
                i = rng.choice(len(x), (RUNS, n), p=m / M); F = floors(np.maximum(wt[i], 0), M) - U.sum() + B.sum(); t = B.sum() - T.sum()
                o[name][f'h{h} n{n}'] = dict(floor_share=float(np.median(F) / B.sum()), proven=float((F > 0).mean()), broken=float((F > t + 1e-9).mean()))
    return o
if __name__ == '__main__':
    out = {}
    for a, b in PAIRS:
        o = out[f'{a}-{b}'] = pair(a, b, np.random.default_rng(a)); print(f"\n{a}-{b}: {o['plants']} plants, fuel says cut {o['claimed_share']:.1%} ({o['claimed']:.0f} Mt); stack above fuel by {o['level_gap']:+.1%}; plants agreeing within 2%: {o['within2']:.0%}, 5%: {o['within5']:.0%}")
        for k in ('one_year', 'both_years'):
            q = o[k]; print(f"  {k:10} stack says cut {q['true_share']:.1%}, steady gap {q['steady']:+.2%}, over ceiling {q['over_ceiling']}")
            for c in ([c for c in q if c[0] == 'h'] if MODE == 'practice' else ['h0.25 n50', 'h0.25 n100', 'h0.5 n50', 'h0.5 n100']): print(f"     {c:11} floor {q[c]['floor_share']:+.1%} proven {q[c]['proven']:.0%} broken {q[c]['broken']:.1%}")
    if len(sys.argv) > 3: json.dump(out, open(sys.argv[3], 'w'), indent=1)
