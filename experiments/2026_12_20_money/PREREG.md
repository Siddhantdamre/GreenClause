# EXP-2026-12-20-MONEY: how much money can an outsider not verify?

Written 2026-12-20 before any of the computations below were run.
Hashed and timestamped (OpenTimestamps) before the scorer exists.

## Why

Earlier runs measured verdict accuracy and a count-based transparency
gap (45 of 56 due bonds not judgeable, FINDINGS_2026_12_11 Finding 2).
A buyer (a bond investor, trustee, verifier or data vendor) asks a
different question: how much money rides on verdicts nobody outside the
issuer can check, and who receives it when a consequence triggers?
This experiment answers that question with the data already collected,
plus the cash terms of the bonds whose consequence was triggered.

## What the author has and has not seen

Seen before writing this: the per-bond statuses in
`experiments/2026_12_11/f2/collection_log.jsonl` (and so the counts 7
judgeable and about 40 not determined); the Euronext frame with nominal
amounts (`frame_raw.txt`), but the two were never joined; every pool
spec's consequence type (Part B is therefore descriptive, not a
confirmatory test). Not computed before this file: any nominal-weighted
share, any cash figure, any payee share.

## Part A: the Euronext frame (F2), money-weighted

**Unit.** One F2 bond attempted in the 2026-12-11 value suite. The
status of a bond is its last row in `collection_log.jsonl` (CAP Holding
has two rows; the later one, FUTURE, wins). HIME/Saur (XS2385390724) is
re-coded judgeable, because EXP-NEAR later judged it (NEAR_GOLD.json).

**Due set (primary).** Status ELIGIBLE, plus status NOT_DETERMINED
whose note does not contain the words "likely FUTURE". Bonds noted
"likely FUTURE" may not have reached their test date, so counting them
as unverifiable would overstate the gap. **Due set (sensitivity S1).**
All ELIGIBLE and NOT_DETERMINED rows, as in FINDINGS Finding 2.
FUTURE and NOT_ELIGIBLE_MISCLASSIFIED are out of both sets.

**Nominal.** From `frame_raw.txt`, matched by ISIN (the F20x ids are
matched through each spec's `identifier`). A bond with no ISIN match
has no nominal; it stays in the count analysis and is reported as
dropped from the money analysis. **Primary currency rule:** EUR bonds
only, so no FX assumption enters the primary number. **Sensitivity S2:**
all currencies, converted with these fixed rates (EUR per unit, rounded
ECB-level rates, December 2026 not looked up): GBP 1.18, USD 0.92,
NOK 0.085, SEK 0.088, CHF 1.05, JPY 0.0061.

**M1 (primary).** Money-weighted unverifiable share
S_w = sum(nominal of not-judgeable due bonds) / sum(nominal of all due
bonds). 95% CI by percentile bootstrap over bonds, 10,000 resamples,
`random.Random(20261220)`. The count share S_n (not judgeable / due) is
reported beside it with a Wilson interval.

**H12 (size does not buy verifiability).** Prediction: S_w is no more
than 15 percentage points below S_n. Falsified if S_w < S_n - 15 pp.
Also reported, not used for the decision: the two-sided permutation p
(10,000 permutations, same seed) for the difference in mean log nominal
between judgeable and not-judgeable bonds.

**Decision rule for the headline sentence.** If the bootstrap lower
bound of S_w is above 50%, the report may say "most of the money in
this list's due SLBs could not be verified by an outsider within the
search budget". Otherwise it may only report the point estimate and CI.

**M2 (descriptive).** Annual contingent coupon at stake in the
not-judgeable due bonds: sum(nominal x r). r is the median per-annum
coupon step-up across all pool specs (Part B set) whose consequence type
is `coupon_step_up` and whose description states a percentage; the
script parses it. Sensitivity: r at the minimum and maximum of that
same list. This is a scale estimate under an assumed rate, and the
report must say so.

## Part B: who gets paid, and how much (pool)

**Set.** Every judged spec in the repository: data/outcome_blind (26),
data/case_series (1), experiments/2026_12_11/f2/specs (7),
experiments/2026_12_11_enriched/specs (3),
experiments/2026_12_11_near/specs (1).

**M3 (descriptive).** Payee of the contractual consequence, from the
spec's `consequence.type`, with this fixed map:
bondholders = coupon_step_up, redemption_premium, premium_at_maturity,
coupon_step_down_forgone, coupon_grid; third party = donation,
credit_purchase; either = coupon_step_up_or_donation; other =
mandatory_redemption, unspecified_adjustment and anything not listed.
Reported as counts and Wilson CIs, overall and by frame (Japan MoE
frame vs the rest). Because the types were already seen, any difference
by frame is descriptive and gets no p-value in the headline.

**M4 (descriptive).** Cash owed in every bond whose gold or checker
verdict is a triggered consequence (BREACH). For each one the
`economics` block (notional, step-up or premium, start date, maturity,
coupon frequency, payee, each with a quoted source) is collected after
this file is frozen, and the money engine computes the nominal cash
and its present value at a 3% flat discount rate (sensitivity 0% and
6%) as of the step-up start date. Cash per 100 of face is reported so
bonds of different size compare.

**M5 (descriptive).** For the two bonds where the headline reading
differs from the contract (NF05 ANA, HO15 Shui On), the cash the
headline reading would wrongly assign, computed the same way.

## Stopping and budget

Term collection for M4 and M5: at most 3 fetches per bond. A field not
found within budget is left empty, and the engine reports a cash
interval instead of a point. No fetch looks for any bond outside the
sets above.

## Threats declared in advance

- The not-judgeable status came from a fixed search budget, not an
  exhaustive search; a paid data feed or the trustee might hold the
  answer. M1 measures outsider verifiability under that budget.
- F2 is one listing venue's SLB list (mostly European, mostly EUR).
- M2 uses an assumed rate, not each bond's own step-up.
- The pool is a case series. No market rate follows from Part B.
