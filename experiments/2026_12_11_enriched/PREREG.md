# EXP-2026-12-11-ENRICHED: does the headline rule fail where the contract is complicated?

Written and hashed before any candidate document is opened.
Builds on EXP-2026-12-11-VALUE-SUITE (../2026_12_11/REPORT.md).

## Motivation (from the prior run, not from new data)
On 48,000 perturbed variants of the 26 frozen instruments the headline rule
(B2) was wrong on 0.7% of plain bonds but 36.2-49.1% of bonds with an
internal target, a different reported figure, or a k-of-n trigger. On
real bonds the pooled test was null (2 vs 0 discordant, p = 0.5) because
real samples are mostly plain. This experiment samples bonds that have
those features, chosen from contract terms only, before outcomes are read.

## Hypotheses
- H5 (primary). On an enriched sample, the checker (B5) is right more
  often than the headline rule (B2). Test: exact two-sided McNemar,
  p < 0.05. Falsified if discordant pairs favour B2 or are balanced.
- H6. The headline error rate on the enriched sample is at least 20%.
  Reported as k/n with a Wilson 95% interval. Falsified if the upper
  bound of the interval is below 20%.
- H7 (no-harm). There is no bond on which B2 is right and B5 is wrong.
  Falsified by one such bond.
Power note: if the true B2 error rate is 40% and B5 makes no errors, 15
determinable bonds give an expected 6 discordant pairs, the minimum for
p < 0.05 when all go one way. The test is therefore only just powered;
a null is plausible even if the effect is real, and will be reported.

## Frame
Second-party opinions (SPOs) on sustainability-linked bond frameworks
published by Sustainalytics, as returned by these fixed web searches,
run once, in this order, with results saved verbatim to frame_raw.md
before any result is opened:
  Q1 "sustainability-linked bond framework second party opinion 2021" site sustainalytics.com
  Q2 "sustainability-linked bond framework second party opinion 2020" site sustainalytics.com
  Q3 "sustainability-linked financing framework second party opinion 2021" site sustainalytics.com
  Q4 same three queries restricted to mstar-sustops-cdn-mainwebsite-s3.s3.amazonaws.com
Order: Q1 results in returned order, then Q2, Q3, Q4; duplicates (same
issuer) keep the first. SPOs are pre-issuance documents and contain terms,
not outcomes.

Exclusions: issuers in S26, the 2026-12-09 forward register, the held-out
pool, the earlier ledger (list in ../2026_12_11/PREREG.md), all 74 F2
issuers, every issuer on the Japan MoE domestic SLB list, loans only.

## Eligibility, coded from the SPO and bond terms only
E1 the framework covers bonds and a bond was issued under it (confirmed
   from a pricing release, final terms or listing page; outcome text met
   on the way is logged as leakage);
E2 at least one SPT of that bond has an observation date on or before
   2025-12-31;
E3 at least one feature, coded from terms:
   F-INT the SPO states a company target for the same KPI with a
         different value or year than the bond SPT;
   F-KN  the consequence needs a combination of SPTs other than "any
         one missed" (e.g. 2 of 3, all, weighted);
   F-NB  the framework or bond lists SPTs or KPIs that carry no
         consequence for that bond;
   F-DEF the KPI is defined differently from the company's headline
         metric (intensity vs absolute, boundary or scope exclusion,
         market vs location based, different base year);
   F-BL  the terms foresee or record a baseline recalculation.
Features are coded before any progress report is opened and written to
features.jsonl with the quote they rest on.

## Per bond (after features are frozen)
Spec in the repository schema from the issuer report figures; headline
readings under R1-R6 as in the prior run; gold from an issuer, trustee or
verifier statement (Tier 1) or value against contract target (Tier 2).
Each spec records outcome_text_seen_before_extraction.
Budget: at most 6 web calls per bond after the SPO; otherwise
NOT_DETERMINED.

## Stop rule
15 determinable bonds, or 2026-12-12 06:00 UTC, or frame exhausted,
whichever is first. No look at reader output before stop.

## Analyses (run once, after a hash manifest of specs, gold and features)
- H5: exact two-sided McNemar B5 vs B2 on the enriched sample.
- H6: B2 error rate, Wilson 95% CI.
- H7: count of B2-right-B5-wrong bonds.
- All V2 baselines (B0-B5) and the masked checker on the enriched
  sample and on the pool S26 + F2 + enriched.
- Exploratory: B2 error rate by coded feature.

## Frozen code
greenclause/checker.py sha256 2009e316128f42c30532a716438aa529c927b83919bc1b10b2d5bdc4fb069b72
greenclause/headline.py sha256 da872ad519834dd4117ff729a91dc60295da245f491752c684d788fb5d20de7b
greenclause/stats.py sha256 40dac4a004bfd79cb845f902dcc6d02f9bc540b049d50f480c41bcd480b85fef
experiments/2026_12_11/baselines.py sha256 d853b25ade25ee4d8001c1a5e39b61386d262fd15ae569628d95c50e76b61544

## Known weaknesses, stated now
Same agent finds, codes, extracts and labels. Feature coding is a
judgement; quotes are stored so it can be audited. The frame is a search
engine's output, not a registry, so it is reproducible only as saved.
