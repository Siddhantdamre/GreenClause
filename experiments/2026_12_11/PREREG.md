# PREREG EXP-2026-12-11-VALUE-SUITE

Written 2026-12-11 10:30 UTC, before any experiment below is run and before
any new frame (F2) list is opened. Hashed (SHA-256) and stamped with
OpenTimestamps before the first scorer runs. Any change after that is a new
file named DEVIATIONS_*.md, written before the affected step.

Frozen code (no edits until all scoring below is done):

| file | sha256 |
|---|---|
| greenclause/checker.py | 2009e316128f42c30532a716438aa529c927b83919bc1b10b2d5bdc4fb069b72 |
| greenclause/headline.py | da872ad519834dd4117ff729a91dc60295da245f491752c684d788fb5d20de7b |
| greenclause/stats.py | 40dac4a004bfd79cb845f902dcc6d02f9bc540b049d50f480c41bcd480b85fef |

Repository commit at freeze: 664773239244a7961a51245ed11201d29e44f6a4.

Data: the 26 outcome-blind instruments in data/outcome_blind/ ("S26"),
6 breaches, frozen 2026-12-09.

Direction labels: BREACH, COMPLIANT, UNDETERMINABLE. A prediction is
correct only if it equals the gold direction; UNDETERMINABLE is never correct.

---

## V1. Verdict masking (does the checker need the issuer's own verdict?)

Problem: in 14 of 26 rows the 12-09 scorers read an issuer sentence that
states the outcome. The checker computes from structured figures, but some
of those figures are themselves issuer marks.

Masking rule M (mechanical, applied by code):
- M1. Every SPT of type `boolean` gets `observed = null` (an achieved /
  not-achieved mark is an issuer verdict, even when the fact behind it is
  public).
- M2. `observed_text` fields are dropped.
- M3. For the headline reader, `headline.categorical` is set to null (no
  issuer "achieved / not achieved" override).
- Numeric figures (observed values, observed reductions, ratings) are kept:
  they are measurements, not verdicts.

Outputs: checker direction on masked S26; headline direction on masked S26.

Prediction (stated before running): checker on masked S26 = 21 correct,
5 UNDETERMINABLE (HO05, HO06, HO08, NF01, NF05), 0 wrong.
Primary claim tested: **0 wrong verdicts under masking** (any wrong verdict
falsifies "the checker never needs the issuer's verdict to avoid an error").

V1b. Issuer-claim audit: for every row with an issuer categorical statement,
compare it with the masked checker's direction. Report every disagreement.

## V2. Baseline panel on S26 (and on F2 when it exists)

Baselines, all deterministic, implemented in experiments/2026_12_11/baselines.py:
- B0 majority: always COMPLIANT.
- B1 issuer-claim reader: direction from the issuer categorical statement
  only (`achieved` -> COMPLIANT, `not_achieved` -> BREACH), else
  UNDETERMINABLE. Stands for a data feed that copies issuer self-reports.
- B2 headline rule R1-R6 (frozen greenclause/headline.py).
- B3 KPI any-miss: uses the contract's own SPT figures, but ignores the
  binding flag and the trigger aggregation (any missed SPT -> BREACH).
  Isolates the value of reading the consequence clause.
- B4 checker on masked specs (V1).
- B5 checker, full.
- Recorded LLM arms from 12-09 (general-purpose LLM reading the documents,
  plain = A, five-field = B), reported from the frozen results, not re-run.

Metrics: correct / n, coverage (decidable / n), breach recall, false
breach count, exact McNemar (two-sided) of B5 against each baseline.
No pass bar; all numbers reported.

## V3. Fresh outcome-blind frame F2 and pooled significance test

Problem: S26 gives 2 discordant pairs (checker right, headline wrong) and
p = 0.5. Exact two-sided McNemar needs at least 6 discordant pairs, all in
one direction, for p < 0.05. At the observed 8.3% divergence that needs
roughly 50 more decidable instruments.

Frame priority (first one that is readable with the available fetch tools
and lists at least 30 sustainability-linked bonds issued on or before
2022-06-30):
1. ICMA Sustainable Bonds Database (sustainability-linked bond entries).
2. Luxembourg Green Exchange, sustainability-linked securities.
3. Nasdaq Sustainable Bond Network, sustainability-linked bonds.
4. Any other public third-party SLB list, chosen and named in a
   DEVIATIONS file before it is opened.

Order: rows by issue date ascending (oldest first), ties in frame order.
Exclusions: issuers in S26, in the forward register of 2026-12-09, in the
held-out pool, or in the earlier ledger (A2A, AEON MALL, Accor, Ahold
Delhaize, Air France-KLM, Ampol, Axpo, Coca-Cola FEMSA, Enbridge, Enel, Eni,
Indorama Ventures, Johnson Controls, Klabin, Mizuho Leasing, Nokian Tyres,
PPC, Pilgrim's Pride, Snam, Sunny Optical, Suzano, Towngas Smart Energy);
loans; rows whose first SPT observation date is after 2026-06-30 (recorded
as FUTURE, no outcome search).

Per row: (1) terms T: KPI, SPT threshold, observation date, binding flags,
trigger rule, consequence; (2) report R: figures only, into a spec in the
repository schema, plus headline readings under R1-R6; (3) outcome O: the
issuer, trustee or verifier statement of whether the SPT was met or the
consequence applied, written to F2_GOLD.json. Tier 1 = explicit statement
referring to the bond or framework SPT; Tier 2 = value printed next to the
target only. Each spec records `outcome_text_seen_before_extraction`.

All specs and the gold file are hashed into a manifest before the scorer
runs. The scorer runs once.

Stop rule: 40 eligible rows, or 2026-12-12 06:00 UTC, whichever comes first.
Rows attempted but not finished are listed. No look at accuracy before stop.

Analyses (run once, after stop):
- V3-primary: exact two-sided McNemar, checker (B5) vs headline (B2), on
  S26 + F2 pooled. Significance at p < 0.05.
- V3-secondary: F2 alone: divergence rate of headline vs gold among
  headline-decidable rows, Wilson 95% CI; whether that CI contains 8.3%
  (replication of the S26 rate).
- All V2 baselines on F2 and on the pool.
- Masked analysis (V1 rule) on F2 and on the pool.

Known weakness, stated in advance: the same agent locates documents,
extracts specs and records gold. Blinding protection is that the scoring
code is frozen and hashed before collection, so verdicts cannot be tuned;
extraction leakage is reported per row through
`outcome_text_seen_before_extraction`.

## V4. Throughput and cost

- Checker time per instrument: wall clock to check 100,000 specs generated
  by perturbing S26 values (median of 5 runs, one CPU core).
- Extraction time per instrument in V3, from the collection timestamps.
- Reported as measured; no analyst-time figure is invented. Any external
  benchmark is cited with its source or omitted.

## V5. Metamorphic robustness (engineering verification, not accuracy)

On variants generated from S26, check properties that must hold for any
contract-bound reader:
- P1 monotonicity: moving an observed value further past its threshold in
  the passing direction never turns MET into a miss, and vice versa.
- P2 aggregation: for k-of-n triggers, verdict is TRIGGERED iff missed >= k
  (with unknowns giving UNDETERMINABLE exactly when they could decide).
- P3 permutation invariance: reordering SPTs never changes the verdict.
- P4 non-binding SPTs never change the verdict.
- P5 baseline-version what-if: switching baseline version changes the
  verdict only through the recomputed reduction.
Ground truth is defined by the contract semantics, so the checker should
pass by construction; the same variants also measure how often B2 and B3
give a different direction, broken down by mechanism (aggregation,
non-binding SPT, internal target, value near threshold). Reported as a
fragility profile of the baselines, not as an accuracy result.
