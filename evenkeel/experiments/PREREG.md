# Test plan, written before any held-out result was seen

Date: 22 December 2026.

## Question
Can software change a building's settings by itself, save energy at nearly the same
comfort, and bill only for savings that are real, including in years when the
building's use changes?

## Setting
US Department of Energy reference buildings and ASHRAE 90.1-2019 prototype buildings
run in EnergyPlus (PyPI `pyenergyplus-lbnl` 26.1.0). This is simulation, not a real
building. Its use here is that the same year can be run twice, with and without the
changes, so the true saving is known exactly.

**Used while building (not scored):** reference Large Office and Medium Office, in
Golden, New York and Phoenix.

**Held out (scored):** 8 building types x 3 climates each = 24 sites, listed in
`sites.py`. Before writing this plan, one untouched year (old settings only) was run
at 8 of the 24 to check that the models start. That exposed two setup faults, both
fixed: part-year run periods, and points already driven by a building's own optimiser
(now left alone). No setting change was run at any held-out site.

**Two scenarios per site, 48 runs:** `stable`, and `change`, in which people, lights and
equipment move up or down by 10 to 30 % from a random day (day 60 to 300).

## Methods compared
- **Evenkeel**: as committed. One year.
- **Before and after** (the usual method, IPMVP option C style): learn last year's use
  against weather and day type, turn every change on for the whole year, claim
  predicted minus actual. It uses the *same* weather model as Evenkeel. It is not told
  about the change in use. A careful engineer may notice such a change and adjust by
  hand, so this is the unadjusted method, not the best a person can do.

Truth for each method is the untouched year minus that method's own year, on the days
its claim covers. All errors are in percent of the site's yearly energy cost.

## Predictions
1. **Honest claims.** In `change`, Evenkeel's mean absolute error is smaller than
   before-and-after's (paired bootstrap over sites, 95 % range of the difference
   excludes 0). In `stable`, no advantage is predicted.
2. **Ranges that mean something.** Evenkeel's 95 % range contains the truth in at least
   41 of 48 runs (85 %).
3. **No overbilling.** The bill is above the true saving in at most 4 of 48 runs.
   "True saving" below zero with a bill above zero counts as overbilling.
4. **Worth having.** Median true whole-year saving is at least 3 % of energy cost, and
   average discomfort rises by no more than 2 percentage points at 90 % of runs or more.
5. **Nothing from nothing.** Fed days on which nothing was changed, with a pretend
   schedule, Evenkeel issues a bill in at most 5 % of 2,400 tries.

Also reported whatever it shows: how much of the all-changes-on saving Evenkeel gives
up for trying and for its old-setting days, CO2, and results by site.

## Rules
A run that crashes is reported as crashed. If a fault in the code is found after this
point, it goes in DEVIATIONS.md with results before and after.
