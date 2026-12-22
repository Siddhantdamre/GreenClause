# Test plan for version 2, written before any of its held-out results were seen

Date: 22 December 2026. Version 1's held-out runs were part-way through when this was
written. Their first rows showed accurate claims but small savings (about 1 % in hotels
and supermarkets, near 0 in the hospital). Version 2 responds to that.

## What changed
- Stronger steps: rooms 1.5 K instead of 1 K, supply air 3 K instead of 2 K.
- Two measures for empty buildings: fans run only when people are in plus one hour before,
  and rooms drift between 16 and 28 degC when nobody is in.
- The saving may vary with temperature and expected use, not just be one average.
- A season in which comfort was not protected is never billed.

Tuned on the same practice offices as version 1 (Large and Medium Office in Golden, New
York, Phoenix). One known flaw from practice: in badly run buildings its estimate came out
low, by about a tenth of the saving. Low favours the customer, but it means the range may
miss the truth more often than it should.

## Sites
24 new sites in `sites2.py`: four building types never run before, and four large types in
climates none of them had been run in. Large Office itself was a practice building. All 48
runs include a change in use of 10 to 30 % on a random day. Two conditions:
- `change`: the building's timers work as designed.
- `neglected`: someone has left fans and room setpoints at daytime values around the clock.
  This is a common real fault, but how common is not measured here.

## Predictions
1. Claims: Evenkeel's mean absolute error is below before-and-after's in both conditions
   (paired bootstrap over sites, 95 % range excludes 0).
2. No overbilling: the bill tops the true saving in at most 4 of 48 runs.
3. Neglected buildings: median true whole-year saving at least 8 % of energy cost.
4. Well-run buildings: median true whole-year saving at least 2 %.
5. Comfort: discomfort rises by at most 2 percentage points in at least 43 of 48 runs.

Coverage of the 95 % range is reported without a pass mark, because of the flaw above.
