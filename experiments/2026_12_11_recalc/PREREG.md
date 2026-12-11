# EXP-2026-12-11-RECALC (H11): is the yardstick moved more often near the target?

Written, hashed and timestamped before any recalculation coding and before
any closeness value is computed for this sample.

## Origin and exclusion
The idea came from the near-target experiment (EXP-2026-12-11-NEAR). That
sample had 6 bonds; 2 had a documented recalculation of the KPI baseline
and 3 a definition or reporting change. Those 6 bonds (HIME/Saur,
Pandora, Woolworths, Forvia, OVS, Maire) produced the hypothesis, so
they are EXCLUDED here. Testing a hypothesis on the data that suggested
it is circular.

## Hypothesis
H11. Among sustainability-linked bonds tested on a numeric KPI, those
whose observed value ended close to the binding target more often had a
documented recalculation, restatement or rebasing of the bond KPI's
baseline or definition than bonds that ended far from it.
Falsified as stated if the near rate is <= the far rate.
This is associative only. A recalculation can cause closeness (a rebased
baseline moves the yardstick) or be caused by it. The design cannot
separate these, and the report will say so.

## Sample (fixed now, all bonds the lab has scored with numeric KPI values)
Every bond in S26 (repo data/outcome_blind), F2 (2026_12_11/f2) and
the enriched set (2026_12_11_enriched) with at least one threshold or
reduction SPT that has a numeric observed value and a numeric target.
The list is written by `make_frame.py` to `frame.jsonl` (id, issuer,
instrument, ISIN, observation date, evidence URLs, KPI class). It
contains NO observed values or margins. This is the maximum the data
allows today. No bond is added or dropped after this point.

## Outcome R (coded FIRST, blind to closeness by procedure)
R = YES if a document states that the bond KPI's baseline or KPI
definition was recalculated, restated, rebased or adjusted (M&A,
methodology, emission factors, perimeter, a "Recalculation Event")
between issue and the observation date, or in the report used for the
test. R = NO otherwise. Mechanical YES: the spec has `baseline_versions`
with more than one version.
Procedure per bond, at most 3 lookups:
1. WebSearch: "<issuer> sustainability-linked baseline recalculated OR
   restated OR recalculation".
2. WebFetch of the spec's observed-value evidence URL. The prompt asks
   ONLY about recalculation or restatement, never about values.
3. One WebFetch of the most relevant hit from step 1, if any.
The coder sees `frame.jsonl` only. Codes are written to `R_codes.jsonl`
with a quote and URL, then hashed and stamped. Only after that does
`closeness.py` compute closeness from the specs.

## Closeness (computed SECOND, by frozen script)
For each numeric SPT, the relative margin:
- threshold: m = (threshold - observed)/|threshold| for "<=", and the
  sign is flipped for ">=";
- reduction: m = (observed_reduction - required)/required.
A bond's closeness is min |m| over its numeric SPTs (the closest SPT,
as in NEAR/DEVIATIONS_01). NEAR if min|m| <= 0.10. Sensitivity bands
are 0.05 and 0.20. Undeterminable observed values are excluded from m.

## Analysis (run once)
- Primary: Fisher exact, two-sided, near vs far by R. Report the risk
  difference with a Newcombe 95% CI and the odds ratio.
- Secondary: an exact conditional permutation test stratified by KPI
  class (GHG vs other), which matches near and far within class
  (20,000 permutations, seed 11). Plus the two sensitivity bands.
- Power (power_sim.py, Fisher at alpha 0.05): about 30-60% for plausible
  splits (6-10 near of about 28) and rates (near 0.4-0.6, far 0.1-0.15).
  Underpowered. The CI on the risk difference is the main deliverable.
  A null will be reported as "not shown", with the CI bounding the
  effect.

## Threats declared now
- The coder has seen the outcomes and margins of some bonds in earlier
  experiments (e.g. Worley, Constellium, Orbia, Shui On). Blinding is by
  procedure only. A blinded second coder is the fix; it is not available
  today.
- "Not found in 3 lookups" is coded NO, so R undercounts. The search
  effort is equal per bond, but it may not be equal in yield across
  regions and languages (Japanese issuers).
- Small n, many ties, one coder.
Stop: frame exhausted, or 2026-12-12 06:00 UTC (codes not reached = NO,
reported separately).
Frozen code: checker.py 2009e316…, stats.py 40dac4a0….
