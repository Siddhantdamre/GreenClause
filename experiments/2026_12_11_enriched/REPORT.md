# EXP-2026-12-11-ENRICHED: report

Preregistered in PREREG.md (sha256 f70525b8…, OpenTimestamps proof
committed) before any candidate was opened. Changes: DEVIATIONS_01
(frame extended before opening), DEVIATIONS_02 (stop and power, before
scoring). Scored once by score_enriched.py after the hash manifest.

## Question
Does the headline rule fail more often on bonds whose contract terms
contain risky features (internal target, k-of-n trigger, non-binding SPT,
definition difference, baseline recalculation), chosen from terms before
outcomes are seen?

## What happened

| Stage | Count |
|---|---|
| SPO documents in the fixed search frame, after exclusions | 27 |
| Met "SPT observed by 2025" and had at least one coded feature | 11 |
| No bond found under that framework | 2 (Deutsche Telekom, JBS) |
| Bond found, but outcome not determinable in 6 lookups | 6 |
| Determinable and scored | 3 (Constellium, Worley, Orbia) |

## Results (H5–H7)

| Test | Result |
|---|---|
| H5 checker vs headline, enriched | 3/3 vs 3/3, discordant 0/0, p = 1.0 (uninformative at n = 3, stated before scoring) |
| H6 headline error, enriched | 0/3 (95% CI 0–56%): not falsified, not supported |
| H7 headline right where checker wrong | 0 (holds) |
| Pool S26 + F2 + enriched | checker 34/36 (82–99%), headline 32/36 (75–96%), +5.6 pts, discordant 2/0, p = 0.5 |
| Issuer statement alone vs checker, pool | 11 to 0, p = 0.001 |

Note on the pool: 26 of its 36 bonds (S26) were run through both
readers before today's preregistrations, and both discordant pairs come
from that set. The 10 new instruments (F2 7, enriched 3) are 10 ties,
so they add no evidence either way.

The checker has still never been beaten on any real bond (36) or
perturbed variant (48,000).

## What we learned

1. **Risky terms are not enough for the headline to fail.** All three
   scored bonds beat their targets by wide margins (Orbia SOx 174 t vs
   544 t; Constellium 0.57 vs 0.615; Worley 31,009 t vs 57,166 t), so
   the feature never decided the verdict. A headline error needs a risky
   feature *and* a result close enough to the line for it to matter.
2. **Where the features matter, the evidence disappears.** Of the 9 bonds
   actually issued, 6 (67%) had no determinable public outcome. The two
   cases where a contract definition would plausibly change the verdict
   are both in this group or flagged:
   - *Worley*: the SPT does not say market- or location-based Scope 2.
     On the market basis the bond passes by 26,157 t; on the location
     basis it would miss by 552 t. The contract wording, not the
     arithmetic, decides it.
   - *Woolworths*: the reported KPI moved from location-based against an
     FY15 adjusted baseline (FY24 assurance) to market-based against an
     F23 baseline (FY26 assurance). The FY25 test result for the 6-year
     notes could not be found.
   - *Grupo Vasconia*: a 2024 interest-rate increase notice exists but
     the issuer was in payment default, so a sustainability step-up and a
     default term cannot be told apart from public titles.
3. **The opacity finding replicates.** The Euronext frame had 54% of
   due bonds undeterminable; this frame had 67%. Public evidence is
   thinnest exactly where a contract-level check is needed.

## Threats to validity
Same agent coded features, collected and labelled (quotes stored for
audit). Feature coding uses SPO summaries for ISS documents. Worley gold
is Tier 2 and rests on the market-based reading. The frame is a search
engine's output, saved verbatim. n = 3 makes every interval wide.

## Next design (not run)
Select on two things known before outcomes: a risky feature in the
terms, and a pre-observation trajectory within 10% of the threshold
(from the last report before the observation date). Source outcomes
from trustee or paying-agent notices, which exist even when issuers
are silent, and have a second person code report presentation with
the outcome sentence redacted.
