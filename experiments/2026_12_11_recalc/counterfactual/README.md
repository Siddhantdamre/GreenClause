# H11 follow-up: what moved, and did it move the bond toward the line?

**Status: exploratory, not preregistered.** It was requested after the H11
result was known. The SPT values were printed while the analysis was
being designed. Everything below was computed by `counterfactual.py`
(plus two short checks whose code and output are quoted in this
README) from the frozen H11 results and the specs. Treat it as
hypothesis-generating.

## 1. Which SPT made the bond "near", and was it the one that changed?
In 5 of 6 near bonds coded YES, the SPT closest to its target was NOT
the SPT whose baseline or definition changed.

| Bond | Closest SPT (margin) | SPT that changed |
|---|---|---|
| L'Oréal | KPI2 packaging 50.14 vs 50 (0.3%) | KPI1b |
| FEMSA | SPT2.1 renewables 65.2 vs 65 (0.3%) | SPT1.1 (waste definition) |
| Legrand | KPI4 women 30.5 vs 30 (1.7%) | KPI3a/3b (perimeter) |
| H&M | KPI1 recycled 32 vs 30 (6.7%) | KPI2, KPI3 (baselines) |
| Eramet | SPT2 suppliers 72 vs 67 (7.5%) | SPT1 (baseline) |
| Graanul | SPT (1.9%) | SPT (same) |

At the SPT level, 1 of 9 changed SPTs sits within 10% of its target,
against 10 of 33 unchanged SPTs. Changed SPTs are not the ones near the
line.

## 2. Where both baselines are known, did the change help the issuer?
| SPT | Original baseline | Binding (changed) | Verdict flips? |
|---|---|---|---|
| H&M KPI2 | 30.3% cut vs 20% | 35.2% | no (met both); favourable +4.9 pts |
| H&M KPI3 | 65.9% cut vs 10% | 15.2% | no (met both); UNfavourable −50.7 pts |
| Eramet SPT1 | 26.5% cut vs 35% | 23.9% | no (missed both); UNfavourable −2.5 pts |
| L'Oréal KPI1b | 5% cut vs 14% (spec note) | 10% | no (missed both); favourable +5 pts |
So 0 of 4 changes flipped a verdict: 2 favoured the issuer and 2 did not.
This is no sign of rebasing to pass. Legrand, FEMSA, Graanul and
Worley could not be recomputed because their original-basis values
were not published.

## 3. A confounder: the number of SPTs
A bond with more SPTs has more chances to be near (closeness is the
minimum over its SPTs). It also has more KPIs that can be recalculated:
R = YES for 2 of 20 single-SPT bonds, 2 of 5 two-SPT bonds and 3 of 4
three-SPT bonds.
- Single-SPT bonds: near 1/5 vs far 1/15, Fisher p = 0.45 (no effect seen).
- Multi-SPT bonds: near 5/5 vs far 0/4, p = 0.008.
- Permutation stratified by SPT count (1 vs 2+): p = 0.011 (broad), and
  p = 0.050 (strict).

## What this does to H11
The preregistered association survives stratification by SPT count, but
it is smaller and rests on 9 multi-SPT bonds. The mechanism H11 was
built to suggest ("the yardstick moved where the bond was near") is
**not supported**: the changed SPTs are rarely the near ones, and the
known changes did not systematically favour issuers. The better-
supported reading is issuer-level. Issuers with several, finely
calibrated SPTs also adjust KPIs, or document more. That is still
material for a checker, because these bonds combine a near-line SPT
with a moved baseline elsewhere in the same contract. But it is a
weaker and different claim from "rebasing near the line".
