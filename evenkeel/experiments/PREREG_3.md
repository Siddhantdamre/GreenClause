# Test plan for version 3, written before any of its held-out runs were started

Date: 22 December 2026. Version 2 met four of five predictions and failed the comfort one:
discomfort rose by more than 2 points in 12 of 48 runs (`RESULTS_2.json`).

## Why it failed
All 12 were schools and offices. The comfort check on each setting needed 19 occupied days,
but a building shut at weekends has only 15 in a three-week trial, so the check was silently
skipped there. That was a bug.

## What changed
- The check now works with 15 occupied days. If it cannot run, the settings are not touched.
- The predicted extra discomfort of the whole package must fit in half the limit (1 point).
- Once a week while proving, if comfort is worse than the limit, one change is dropped.

Practice: eight runs on six version 2 sites, which are now used data. Extra discomfort fell from
3.5 to 7.3 points to 0.0 to 1.5. Yearly saving fell from 3.9 to 16.8 % to 3.0 to 13.7 %.

## Sites
15 sites in `sites3.py`, 30 runs: schools, offices and shops, in climates not run before for
that type. Medium Office was a practice building in other climates. The mix is chosen to
stress the failure, so it has no clinics or hotels. Those save little, and this test's median
saving must not be read as an average over all building types. Conditions and scoring as in version 2.

## Predictions
1. Claims: mean absolute error below before-and-after's in both conditions (95 % range excludes 0).
2. No overbilling: the bill tops the true saving in at most 3 of 30 runs.
3. Neglected buildings: median true whole-year saving at least 8 %.
4. Well-run buildings: median true whole-year saving at least 2 %.
5. Comfort: discomfort rises by at most 2 points in at least 27 of 30 runs.
