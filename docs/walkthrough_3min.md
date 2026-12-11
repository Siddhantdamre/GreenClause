# Explain it yourself: ANA Holdings in 3 minutes

Open the demo (it opens on ANA), or run `python -m greenclause check NF05`.

**0:00 The problem (30 s).** "A sustainability-linked bond pays a penalty if the company misses its sustainability target. People usually check that by looking at the company's headline numbers. We check it against the bond's own contract, because the contract decides what counts as a miss and what it costs."

**0:30 The bond (30 s).** "This is ANA Holdings' 20 billion yen bond from 2021. It has four targets, all external ESG ratings: membership of DJSI, FTSE4Good and the MSCI Japan ESG Select Leaders index, and a CDP climate score of A- or better. The test date is 31 March 2023." Point at the four target rows.

**1:00 What happened (30 s).** "ANA's own results table shows three circles and one cross. It missed the MSCI index." Point at SPT3 in red. "A headline reader stops here: a target was missed, so it's a breach." Point at the Headline reading box, which says BREACH.

**1:30 What the contract says (45 s).** Scroll to "Does the contract's trigger fire?" "But the clause says the penalty, a donation of 0.1% of the bond amount a year for three years, applies only if two or more targets are missed. One lamp is red, the clause needs two, so the trigger does not fire." Point at the evidence chain, step 4: "That is the quote from ANA's page, 2項目以上が未達成の場合, 'if two or more items are unmet'. Our verdict is 'target missed, no consequence', and it matches ANA's own statement."

**2:15 Prove it is the rule, not luck (25 s).** Change SPT2 to "Not achieved". "Now two are missed, and the verdict flips to consequence triggered." Or change the trigger rule to "Any 1 miss": "If the contract had said any miss, it would be a breach. The aggregation field decides." Press Reset.

**2:40 The result (20 s).** "Across 26 bonds picked before we saw any outcome, the contract-bound verdict matched the official outcome on 24. The other two had no documents, so we say undeterminable instead of guessing. The headline reading was wrong on 2, ANA and Shui On Land, and those are exactly the two mechanisms we built the method for."

## Likely questions

- **Is this AI?** "The checker is deterministic code, no model calls, so every verdict can be traced. An optional hook lets a language model draft the inputs, but a person checks them against the quotes."
- **Is 24 of 26 a performance claim?** "No. It's a case series. It shows that the contract terms change verdicts in real cases, not a market-wide error rate. The specs come from our extractions, so the 24 shows the encoded terms give the official answer."
- **What's new?** "Prior tools read the headline or the framework. We bind the verdict to the bond's defined terms, baseline version and consequence rule. We also froze predictions for 18 bonds before their outcomes existed and timestamped them on the Bitcoin blockchain."
- **Shui On Land?** "The report printed a 2030 target of 62.4% beside a 51.3% result, so a headline reading says missed. The bond's target was 25% by 2024, so it was met."
