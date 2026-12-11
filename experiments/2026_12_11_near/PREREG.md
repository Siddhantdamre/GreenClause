# EXP-2026-12-11-NEAR: close-to-target bonds, outcomes from notices

Written and hashed before any step-A or step-B lookup for this experiment.

## Question
When a bond was close to its target just before the test date, does the
headline reading go wrong more often than the contract-bound checker?
And can outcomes be found when the issuer is silent, by using trustee,
paying-agent, listing-venue and verifier notices?

## Hypotheses
- H8. On near-threshold bonds, B5 (checker) is right more often than B2
  (headline). Exact two-sided McNemar, p < 0.05.
- H9. Headline error rate on near-threshold bonds, Wilson 95% CI. If the
  V5 result transfers, about 15% (V5 near-threshold B2 error 14.5%).
- H10. Notice-first search yields a determinable outcome for at least
  half of the near-threshold bonds (Wilson CI reported).
- H7 carried over: no bond with B2 right and B5 wrong.
Power: with n <= 10 near-threshold bonds and a 15-40% headline error,
p < 0.05 is unlikely; stated in advance. H10 is the better-powered aim.

## Pool (fixed now, in this order)
Bonds already in our logs whose terms (SPT and observation year <= 2025)
are known and whose observation-year outcome text has NOT been seen:
P01 Kerry Group XS2414830963 (S1+2 -49% by 2025)
P02 HIME/Saur XS2385390724 (2023 SPTs: water 177.62 m3/subscriber,
    carbon 76.0 t/MEUR, women execs 28%)
P03 Forvia XS2405483301 (S1+2 CO2 neutral by 2025)
P04 OVS XS2393520734 (S1+2 -21%, S3 -21%, Higg by 2024)
P05 Maire Tecnimont XS2668070662 (SPT1 S1+2 -35%, SPT2 S3 PG&S
    intensity -9%, both 2025)
P06 GEK Terna GRC145121CD2 (CO2 intensity -25% vs 2021 by end-2025)
P07 Valeo FR001400EA16 (2025 objective)
P08 Pandora XS2596599147, SPT1 only (S1+2 -90% by 2025; per-SPT step-up)
P09 Woolworths 6-year SLB 2021 (S1+2 path to -63% by 2030 vs 2015,
    tested end F25; implied about -42%)
P10 Volaris VOLARCB 21L (annual gCO2/RPK targets)
Excluded because an outcome-year value or statement was already seen:
Verallia, Norsk Hydro, Rikshem, General Mills, Pandora SPT3.

## Step A (closeness), at most 2 lookups per bond
Read only the last report BEFORE the observation year. Progress ratio
r = achieved change / required change (or level ratio for thresholds).
Near if 0.75 <= r <= 1.25. Disclosure: pre-observation values for two
pool members were seen before this window was chosen (Maire SPT2
r = 0.78; Woolworths r = 0.89). Pre-observation values are not
outcomes, but the window choice could favour their inclusion.
Not near or not found: stop, record.

## Step B (outcome), at most 4 lookups per bond, notices first
Order: (1) notices to noteholders / paying-agent or trustee notices /
listing-venue notices (Euronext, LuxSE, Borsa Italiana, BMV, ASX);
(2) verifier or assurance report on the SPT; (3) issuer SLB progress
report; (4) annual report. Gold tiers as before. Record the source type.

## Stop rule and analysis
Pool exhausted or 2026-12-12 06:00 UTC. Manifest, then score once:
H8, H9, H7 on near-threshold determinable bonds; H10 on near-threshold
bonds; pooled S26 + F2 + enriched + near effect size (exploratory).
Frozen code: checker.py 2009e316…, headline.py da872ad5…, stats.py
40dac4a0…, baselines.py d853b25a… (unchanged).
