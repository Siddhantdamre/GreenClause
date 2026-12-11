# GreenClause: case study

**Problem.** Sustainability-linked bonds tie the issuer's coupon to a sustainability target, usually a 25bp step-up if the target is missed. Investors price these bonds on the chance of a miss (Feldhütter, Halskov and Krebbers 2024 infer 14–39% from 75 SLBs). Yet a "miss" is usually read from the issuer's headline figure. The bond's own contract decides: which target binds, which baseline version, which window, and how many misses it takes before anything is owed. When those differ from the headline, a verdict can be wrong and the money consequence misstated.

**Approach.** I turned the contract into data. Each bond becomes a spec with five fields (defined term, observation window, binding threshold, baseline version, consequence and its aggregation rule), and each field keeps its verbatim quote and source URL. A deterministic checker evaluates every target, applies the contract's trigger rule with three-valued logic, and returns one of four verdicts (met; missed with no consequence; consequence triggered; undeterminable) with a four-step evidence chain. A second module applies a frozen "headline reader" rule as the baseline. No model or API key is needed. An optional hook lets any language model draft a spec, which is then schema-checked and reviewed. The test suite reproduces the paper's results row by row against hash-checked frozen files, and a JavaScript port powers a browser demo, parity-tested against Python.

**Results.** On 26 bonds drawn outcome-blind from two pre-specified lists (16 from the AFII 2024 summary, 10 from Japan's Ministry of the Environment SLB list):
- The contract-bound verdict matched the issuer or verifier outcome on **24 of 26** (92.3%, Wilson 95% 75.9–97.9%). The other two had no findable bond terms or report and are reported as undeterminable, not guessed.
- A headline reading differed from the outcome on **2 of 24** determinable bonds (8.3%, 2.3–25.8%), and both are the mechanisms the method targets. ANA Holdings missed 1 of 4 targets, but its donation applies only at 2 or more misses. Shui On Land's report printed a 2030 target beside a 2024 figure, while the bond's own 25% target was met.
- 6 of the 26 bonds actually triggered a consequence (step-up, redemption premium, premium at maturity or donation).
- The checker also handles restated baselines. For Nokian Tyres the recalculated baseline binds, and both targets are met (50.0% and 19.2% reductions against 25% and 7%).

**Impact.** The verdict a lender, investor or verifier relies on can now be audited back to the clause, which is the requirement ICMA's 2026 guidance sets for verification at trigger events. The work is the SRM major project and a manuscript for *Artificial Intelligence and Law*. It also includes a register of 18 bonds whose outcomes did not yet exist when it was frozen, timestamped on the Bitcoin blockchain on 11 December 2026, so the method can be scored on outcomes no one could have seen. Honest scope: this is a case series, so it gives no market-wide rate and no claim about automated extraction.

---

## CV / LinkedIn bullets

- Built GreenClause, a rule-based checker that verifies sustainability-linked bond covenants against their own contract terms with clause-cited evidence. It matched issuer and verifier outcomes on 24 of 26 bonds sampled outcome-blind, with no model or API calls.
- Showed that headline readings misjudge covenants where the contract's structure matters (2 of 24 bonds, e.g. a 1-of-4 target miss that triggers nothing under a 2-miss clause), and encoded the five fields that prevent it into a JSON Schema.
- Engineered a reproducible pipeline: 25 automated tests reproduce the paper's results row by row against SHA-256-verified frozen files, and a parity-tested JavaScript port powers an interactive browser demo.
- Designed a prospective test: froze predictions for 18 bonds before their outcomes were published and anchored the register to the Bitcoin blockchain via OpenTimestamps. Writing it up for *Artificial Intelligence and Law* (Springer).
