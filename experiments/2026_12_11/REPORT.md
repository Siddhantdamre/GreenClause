# EXP-2026-12-11 value suite: report

Status: complete. Every test below was preregistered (PREREG.md, sha256
6d2544d0…, OpenTimestamps proof committed) before it was scored. Changes
of plan are in DEVIATIONS_01 to _05, each committed before the step it
affects. Null results are reported as nulls.

## 1. Research question and hypotheses

**Question.** When a sustainability-linked bond (SLB) reports its key
performance indicator, does reading the result against the bond's own
contract terms give a different, and more correct, breach verdict than
the way results are usually read (the issuer's headline figure against
the target printed next to it)?

**Hypotheses, fixed in advance:**

- **H1 (accuracy).** The contract-bound checker (B5) is more often
  right than the headline rule (B2) on outcome-blind instruments.
  Falsified if B2 is right as often as or more often than B5.
- **H2 (independence from issuer wording).** The checker's verdicts
  come from figures and terms, not from the issuer's own "achieved / not
  achieved" sentence. Falsified if masking that sentence makes the
  checker give wrong verdicts (not just "undeterminable").
- **H3 (robustness).** The checker obeys five metamorphic properties
  (P1–P5) on perturbed inputs. Falsified by any violation.
- **H4 (replication).** The headline rule's error rate on a fresh frame
  is compatible with the 8.3% (2/24) seen on the original 26.

## 2. Design

- **Instruments.** S26: the 26 frozen outcome-blind instruments.
  F2: a new frame, the Euronext ESG Bonds list filtered to
  sustainability-linked bonds (164 rows, 74 issuers after the
  preregistered exclusions, one bond per issuer, oldest listing first).
- **Readers (baselines).** B0 always "compliant" (majority class);
  B1 the issuer's own categorical statement only; B2 the headline rule
  R1–R6; B3 "any KPI missed means breach", which ignores binding flags
  and trigger rules; B4 the checker with issuer wording masked; B5 the
  checker. Two LLM arms recorded on 2026-12-09 are included for S26 only.
- **Tests.** Exact two-sided McNemar on paired verdicts; Wilson 95%
  intervals on every proportion; accuracy difference in percentage
  points as the effect size (exploratory, declared in DEVIATIONS_05).
- **Freezes.** The checker, headline rule and stats code were hashed
  before collection (checker.py sha256 2009e316…). F2 specs, gold and
  the collection log were hashed into f2/MANIFEST.sha256 and timestamped
  before the scorer was written. The scorer refuses to run if any hash
  differs, and it was run once.

## 3. Results

### H1: accuracy (supported in direction, not significant)

| Set | n determinable | Checker (B5) | Headline (B2) | Difference | Discordant pairs (B5 only right / B2 only right) | McNemar p |
|---|---|---|---|---|---|---|
| S26 | 26 | 24 (92%) | 22 (85%) | +7.7 pts | 2 / 0 | 0.50 |
| F2 | 7 | 7 (95% CI 65–100%) | 7 (65–100%) | 0 pts | 0 / 0 | 1.00 |
| Pool | 33 | 31 (94%, CI 80–98%) | 29 (88%, CI 73–95%) | +6.1 pts | 2 / 0 | 0.50 |

All discordant pairs favour the checker, and no instrument anywhere has
the headline right and the checker wrong. But the preregistered primary
test is **not significant** (p = 0.50). H1 is not falsified, and it is
not confirmed either. Both discordant pairs (HO15, NF05) are in S26, which both readers
had been run on before this preregistration. The 7 new F2 instruments
are 7 ties.

Other baselines on the pool: issuer statement alone (B1) is right on
21/33 and loses to the checker 10 to 0 (p = 0.002, the one significant
contrast; it fails mainly by saying nothing). Majority class (B0) 26/33
with breach recall 0 of 7. Any-miss (B3) 30/33. LLM arms on S26: 24/26
each, the same as the checker (p = 1.0).

### H2: independence from issuer wording (supported)

With the issuer's verdict sentence, boolean answers and headline
categorical removed (rule M), the checker gave 21 right, 5
undeterminable and **0 wrong** on S26, exactly the preregistered
prediction, and 7/7 right on F2. Masking never turned a correct verdict
into a wrong one. In the 13 S26 cases where the issuer made a categorical
claim and the figures were enough to decide, the checker agreed with the
issuer 13 times out of 13: no issuer misstatement was found.

### H3: robustness (supported)

48,000 perturbed variants, 0 violations of P2–P4; 1,586 monotonicity
grid points, 0 violations of P1. P5 (baseline restatement) behaves as
designed: on the Nokian case the verdict flips from triggered to met
when the recalculated baseline is the binding one.

Where the headline rule fails, by mechanism, on perturbed S26 variants
(share of variants the reader gets wrong):

| Mechanism (instruments) | Headline wrong | Any-miss wrong |
|---|---|---|
| plain (15) | 0.7% | 0% |
| non-binding SPT (1) | 0% | 49.5% |
| internal target ≠ contract target (4) | 36.2% | 0% |
| headline uses a different figure (2) | 49.1% | 0% |
| k-of-n trigger (2) | 42.2% | 42.2% |

This is the main mechanistic finding: the headline rule is almost never
wrong on plain bonds and wrong about 36–49% of the time once one of
three specific contract features is present.

### H4: replication of the 8.3% headline error rate (inconclusive)

On F2 the headline was wrong on 0 of 7 (95% CI 0–35%). The interval
contains 8.3%, so the rate is not contradicted, but 7 rows cannot
estimate it. All 7 F2 rows were "plain" by the mechanism table above,
which is the case where the headline rule is expected to work.

### Frame yield: how many listed SLBs can be checked from public sources

| Outcome for 74 issuers | Count | Share (95% CI) |
|---|---|---|
| Judgeable now (terms + figures + outcome public) | 7 | 9.5% (4.7–18.3%) |
| Not yet due (observation date after mid-2026) | 26 | 35% (25–47%) |
| Due or unclear, but terms or outcome not found in ≤5 lookups | 40 | 54% (43–65%) |
| Misclassified by the list (a green bond) | 1 | |

One judgeable bond (Eramet, FR001400HZE3) is a real breach: SPT1
missed (0.267 against 0.228), coupon up 0.25% to 7.25% from 22 May 2026.
Every reader except the majority baseline got it right.

### Throughput

The checker scores about 109,000 instruments per second (9.2 µs each,
median of 5 runs on 100,000 specs). The limiting cost is finding the
documents, not computing the verdict: collection used at most 5 web
lookups per issuer by rule (DEVIATIONS_04).

## 4. What this means

1. The checker is never worse than any baseline on any instrument
   tested (33 real, 48,000 perturbed), and it does not lean on issuer
   wording. That is a strong safety property for a compliance tool.
2. The advantage over the headline rule is concentrated in three
   identifiable contract features. On plain bonds the two agree. A
   significant accuracy difference will need either many more bonds or
   a sample enriched for those features, chosen before outcomes are seen.
3. The bigger practical gap is transparency, not arithmetic: for over
   half of the listed SLBs whose terms or results should be checkable,
   the terms or the outcome could not be found in five public lookups.

## 5. Threats to validity

- **Same-agent collection.** One agent found documents, extracted
  specs and recorded gold. Mitigation: scoring code frozen and hashed
  before collection. Not mitigated: extraction leakage. Every F2 spec
  has `outcome_text_seen_before_extraction = true`.
- **Summaries, not bytes.** Most sources were read through a fetch tool
  that returns summaries. One image-only PDF (Veritas) was read by
  screenshot. Quotes in F2_GOLD.json are marked with how they were read.
- **Selection.** F2 rows that survived are those with easy public
  outcome statements. Complex bonds may be over-represented among the
  40 undeterminable rows, which would bias F2 toward plain cases and
  toward agreement.
- **Order key.** Euronext listing dates mix DD/MM and MM/DD formats. The
  order was frozen before any outcome was read, so it is not
  outcome-dependent, but "oldest first" is approximate.
- **Search budget.** "Not determined" means not found within 5 lookups,
  not "does not exist".
- **Timestamps.** Some log rows carry wrong hand-typed times
  (DEVIATIONS_05). Row order is correct; per-row timing is not reported.
- **Small n.** All interval widths above follow from n = 7 to 33.

## 6. Prior work this builds on

- ICMA, *Sustainability-Linked Bond Principles* (2020; updated June
  2024): KPI, SPT, observation date and consequence structure used in
  the schema.
- Berrada, Engelhardt, Gibson and Krueger, "The Economics of
  Sustainability Linked Bonds" (Swiss Finance Institute working paper,
  2022): incentive design and low step-ups.
- Kölbel and Lambillon, "Who Pays for Sustainability? An Analysis of
  Sustainability-Linked Bonds" (SSRN working paper, 2022): pricing and
  issuer optionality.
- Latham & Watkins, "Sustainability-Linked Bond Issuers Miss
  Sustainability Targets: 10 Takeaways" (client note): practitioner
  evidence that misses happen and are disclosed unevenly.
- McNemar (1947) for paired proportions; Wilson (1927) score intervals;
  Chen, Cheung and Yiu (1998) and Segura et al. (IEEE TSE, 2016) for
  metamorphic testing.

These citations are given from memory and a web search, and should be
checked against the originals before reuse.

## 7. Next experiment (recommended, not run)

Pre-register an **enriched sample**: select SLBs whose terms contain
an internal target, a k-of-n trigger, a non-binding SPT, or a baseline
restatement, using only the terms (before any outcome is read). The
mechanism table predicts a headline error rate of about 40% there, so
about 15 such bonds would give 6 or more discordant pairs, which is
enough for a significant exact McNemar test if the prediction holds.
Score the 18-bond forward register as outcomes publish (first due
2026-12-31).

## Files

- PREREG.md, PREREG.sha256, PREREG.md.ots: the plan.
- DEVIATIONS_01…05: changes, each before the step it affects.
- baselines.py, run_offline.py, RESULTS_offline.json: V1, V2, V4, V5.
- f2/: frame, order, collection log (74 rows), specs, F2_GOLD.json,
  MANIFEST.sha256 (+ .ots).
- score_f2.py, RESULTS_F2.json: V3, run once.
