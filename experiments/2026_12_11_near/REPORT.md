# EXP-2026-12-11-NEAR: near-target bonds, notice-first outcome search

PREREG sha256 e3a48565… (OpenTimestamps), DEVIATIONS_01 (step-A
interpretation) and DEVIATIONS_02 (stop) were written before the steps
they affect. MANIFEST.sha256 (67669031…, stamped) was frozen before
`score_near.py`, which ran once. The checker code was unchanged
(checker.py 2009e316…, headline.py da872ad5…).

## Bottom line
- **H10 fails.** Searching notices first found an outcome for 1 of 6
  near-target bonds (17%, 95% CI 3–56%). The preregistered bar was at
  least half. No noteholder, trustee, paying-agent or listing-venue
  notice carried a test outcome. The single outcome came from an issuer
  report.
- **H8, H9 and H7 cannot inform anything (n = 1).** Both readers were
  right on the one determinable bond (HIME/Saur, COMPLIANT). McNemar
  p = 1.0. Headline error 0/1 (CI 0–79%). H7 had no violation. As
  declared in advance, these are reported and not interpreted.
- **The pooled result is unchanged in direction** (exploratory). Across
  S26, F2, enriched and near (37 determinable bonds), the checker got
  35 right (95%, CI 82–99%) and the headline reader got 33 (89%, CI
  75–96%). Discordant pairs split 2/0, p = 0.5, a difference of +5.4
  points. Issuer claim only got 24 of 37 against the checker's 35
  (11/0, p = 0.001).
- **What the pooled number is, plainly.** 26 of the 37 bonds (S26)
  had already been run through both readers before any of today's
  preregistrations (paper §6.10; 9 Dec). Both discordant pairs (Shui On
  HO15, ANA NF05) are from that set. Only 11 instruments are new today
  (F2 7, enriched 3, near 1), and both readers got all 11 right. Today's
  new data therefore add no evidence either way on checker vs
  headline. The pooled p = 0.5 is the old in-sample result plus 11
  ties.

## Step A (closeness), 10 pool bonds
| Bond | Pre-test value | r | Result |
|---|---|---|---|
| P08 Pandora SPT1 | 2023: 86% vs 90% | 0.96 | near |
| P02 HIME/Saur | 2022 women 27% vs 28% | 0.96 | near (via one SPT) |
| P04 OVS | 2023 Higg FEM 92%, FSLM 70% | 0.88–0.92 | near (via any SPT) |
| P09 Woolworths 6y | FY24 | 0.89 | near (seen before the window was set) |
| P03 Forvia | 2024 67% vs 80% | 0.84 | near (definition flag) |
| P05 Maire SPT2 | 2024 | 0.78 | near (seen before the window was set) |
| P06 GEK Terna | 2024 0.1485 vs 0.1368 t/MWh | 0.743 | not near (rule applied strictly) |
| P10 Volaris | 2021 | 0.69 | not near |
| P01 Kerry, P07 Valeo | none in 2 lookups | – | not found |

## Step B (outcome), 4 lookups each, notices first
| Bond | Outcome | Best source reached | Why not judgeable |
|---|---|---|---|
| HIME/Saur | COMPLIANT (Tier 2) | Integrated Report 2023 | – (water 177.19 ≤ 177.62; carbon 74.9 ≤ 76.0; women 29% ≥ 28%) |
| Pandora | – | Notice to noteholders, 7 Feb 2024 (paywalled) | "Recalculation Event" for the baseline; FY25 report shows only S1–3 totals |
| Woolworths | – | Deloitte FY25 SLB assurance | KPI rebased to market-based vs F23 (−22.9%); the bond's rebased target is not stated |
| Forvia | – | URD 2025 (−91% S1+2 vs 2019) | Bond SPT is "CO2 neutral"; the bond's definition was not read |
| OVS | – | 2024 sustainability report | Higg coverage 100%, but the S1+2 SPT is unreadable; the bond needs any-miss across all SPTs |
| Maire | – | 2025 sustainability statement | Reports against the new Oct-2025 framework; no result against the 2023 bond's baselines |

## What this adds
1. **Notices are not where outcomes live.** In this sample, the
   instruments the market relies on (trustee, paying-agent and venue
   notices) carried no test outcomes. The one bond notice found was a
   baseline recalculation. This failure of H10 is a real result: an
   outside reader cannot count on notices.
2. **The yardstick moves near the target** (exploratory; see
   FINDINGS_2026_12_11.md, Finding 3). 2 of 6 near bonds had a
   documented recalculation of the bond KPI baseline before the test.
   3 more had a definition or reporting change. The one judgeable bond
   met two targets by under 1.5%.
3. **Transparency gap, updated.** All three outcome-blind frames
   together, counting each bond once: 45 of 56 due bonds were not
   judgeable after this re-search (80%, CI 68–89%). The 6 near bonds
   are F2/SPO-frame bonds searched again, not new bonds. An earlier
   version said 51 of 62 (82%), which counted them twice.

## Threats to validity
- n is tiny. H8 and H9 have no power, and this was stated in advance.
- The near rule ("any SPT", DEVIATIONS_01) was chosen after seeing step-A
  values. A strict "all SPTs" rule would drop HIME, leaving 0 judgeable.
- Two pool values were seen before the window was set (disclosed).
- All fetches were WebFetch summaries of stored copies, not the original
  bytes. HIME's gold rests on one summary of the issuer's own report.
- One searcher, no blinded second coder. Paywalled notices (Pandora,
  marketscreener) were not read in full.
- The HIME step-A values (2022 carbon 114.3) and the 2023 report
  (3-year rolling 74.9) appear to use different definitions. The bond's
  own KPI definition was not read, so the COMPLIANT gold uses the
  issuer's reported basis.

## Next (to preregister before any lookup)
- H11: baseline recalculation or rebasing before the test date is more
  common among near-target bonds than among far-from-target bonds. Use
  a matched far group from the same frames.
- Blinded second coder for gold, with Cohen's kappa.
- Paid or trustee-portal access (Bloomberg/Refinitiv notices, LuxSE
  OAM) as a second arm, to separate "not public" from "not found".
