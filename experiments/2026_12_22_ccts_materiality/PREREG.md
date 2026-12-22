# EXP-2026-12-22-CCTS-MATERIALITY: is the legal carbon cut bigger than the error the audit allows?

Written 2026-12-22, before any value in the held-out table was read or computed.

## Problem
India's Carbon Credit Trading Scheme (CCTS) gives each obligated plant a legal
emission-intensity target. A verified report decides whether it earns or must
buy certificates. The verifier may give a clean opinion if misstatements stay
within a materiality threshold of 2% of total reported emissions (BEE, Detailed
Procedure for Compliance Mechanism, v1.0, July 2024, section 6 clause 12). If
the required cut is smaller than that, a clean verified report cannot by itself
show that the plant cut anything.

## Definitions
B = baseline intensity, T1 / T2 = 2025-26 / 2026-27 targets, P = baseline
output, m = 0.02. A plant that changed nothing has intensity B. The lowest
figure it can report with a misstatement no larger than m of REPORTED emissions
is B / (1 + m). It therefore reaches its target inside the threshold iff

    B / T - 1 <= m        ("inside the audit threshold")

## Data
- Seen set (EXPLORATORY): 280 plants, G.S.R. 739(E), Oct 2025, in
  exp_2026_10_23_ccts_thin_margin.json. Its required cuts were already known
  (median 0.87%; 89.5% need <= 2.0%), so nothing on it is a test.
- Held-out set (CONFIRMATORY): plants in the Jan 2026 notification
  (secondary aluminium, refinery, petrochemicals, textiles; PIB says 208).
  No target value from it has been seen. If a later final notification
  replaces a row, the later row is used and the change is reported.
- Steel (255, draft) has no 2025-26 target: H2-type description only.

## Hypotheses (held-out set)
- H1 (primary): more than half of the plants with a 2025-26 target are inside
  the audit threshold. Supported iff the Wilson 95% lower bound exceeds 50%.
  Falsified if the point share is below 50%. Otherwise inconclusive.
- H2: under the 2026-27 target the share is below 25%. (If so, judging the
  two-year cut instead of the first-year cut repairs most of the problem.)
- H3: summed over plants, m x B x P exceeds the legally required 2025-26 cut
  (B - T1) x P.

## Also reported (descriptive)
- Pooled and per-sector shares with Wilson intervals.
- Sensitivity at m = 1% and m = 5%, and share with T1 = B.
- False-pass probability for a do-nothing plant under independent normal error
  with sd = 1% (2% read as a 95% bound), and the largest m at which 95% of
  plants would be outside the threshold.

## Rules
Rows with T > B or missing values are listed, not dropped silently. Parsed row
count is compared with 208. No threshold changes after this file is stamped.

## Threats declared in advance
- Materiality is the auditor's tolerance, not a measured error rate. This tests
  what a clean opinion can prove, not whether any plant misreports.
- Errors shared by baseline and compliance year can cancel; the criterion is a
  worst case. Verifiers should have known errors corrected even when small.
- Baseline output stands in for compliance-year output in tonnes.
