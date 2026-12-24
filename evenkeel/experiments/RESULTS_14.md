# Test 14 results: visits needed to prove India's cuts (rules and predictions: promises/PREREG_14.md, commit 400f378)

Published methods only (draws in proportion to possible shortfall, Kaplan-Markov floor, 0.75 bet, 95% confidence). 262 plants; targets, baselines and output are real, plants' true emissions are invented. Goal: prove half the claimed cut when every report is true.

| | Year one | Year two |
|---|---|---|
| Promised cut | 3.39 Mt (0.91%) | 12.55 Mt (3.38%) |
| Plants visited, ceiling 2% / 5% / 10% above baseline | 20 / 39 / 62 | 10 / 16 / 26 |
| Plants visited to prove 80%, ceiling 5% | 77 | 38 |
| Same, half the cut, steady inspection error 0.25% / 0.5% / 1% / 1.5% / 2% | 70 / cannot / cannot / cannot / cannot | 19 / 23 / 36 / 81 / cannot |
| Some cut still proven if 20% / 50% of plants did nothing | 100% / 63% of runs | 99.9% / 73% of runs |

- E1 met. Year two needs fewer visits at every ceiling.
- E2 met. A steady 1% error makes year one unprovable at any number of visits; year two needs 36 plants.
- **E3 failed in part.** Year two held up as predicted, but so did year one (100%, predicted under 90%).
- E4 met, but it is a weak check here: the floor was never too high in 20,000 runs per year, because no plant was put at the ceiling. Test 10 did that harder case.
- Draft steel targets, apart: 255 plants, 20.03 Mt (5.59%), 11 plants visited at a 5% ceiling.

## Limit set by steady error (derived after the run, not a prediction)
If true emissions can all be up to e above what inspectors measure, perfect knowledge of every measurement proves at most 1 + e - e/c of a cut of share c. So nothing is provable once c <= e/(1+e). At the 2% legal tolerance: India year one nothing, year two 43%. An error shared by the baseline would partly cancel, which this ignores.
