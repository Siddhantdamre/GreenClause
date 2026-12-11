# DEVIATIONS_02: stop and scoring plan (written before the scorer is run)

Stop: pool exhausted at 2026-12-11 ~11:40 UTC (before the 06:00 UTC
12-12 deadline). Every near bond used its full 4 step-B lookups.

Step B yield: 1 of 6 near bonds determinable (HIME/Saur, Tier 2 issuer
statement). No noteholder, trustee, paying-agent or listing-venue notice
carried an outcome. The only bond notice found (Pandora, 7 Feb 2024)
announced a baseline Recalculation Event, and it is paywalled.

Consequences fixed now:
- H8 (McNemar) and H9 (headline error CI) are run on n=1 as the prereg
  says, but they cannot be informative. They are reported, not
  interpreted.
- H10 (>= half determinable) is tested: 1/6.
- The pooled effect (S26 + F2 + enriched + near) is reported as exploratory.
- Exploratory, not in the prereg: we count near bonds whose KPI basis or
  baseline moved between the pre-observation and observation reports
  (Pandora recalculation; Woolworths rebase FY15 location -> F23 market;
  HIME definition drift; Forvia 'neutral' vs % reduction; Maire new
  framework). This is a descriptive count from the step-B notes, with no test.
