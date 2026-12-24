# Test 10: our rule against classic audit bounds on fixed lists, when claims are false

Practised on one invented list only, where our rule was slightly behind. The three real lists have not been run through this comparison.
Known already: with no errors on the India list, Kaplan-Markov and our rule need about the same number of visits.

**Lists**: India's 262 plants (targets real, seven invented truths), the text model's 261 requests (measured), 1,000 compression requests (measured).
Three check budgets each: 6%, 12% and 25% of items. That makes 27 cells, 2,000 runs each. Rivals: Kaplan-Markov, and betting without replacement.
Every method gets the same expected number of distinct checks, and is compared at its best of four bet sizes.

**Predictions**
- A1. Betting without replacement is at least as good as our rule in at least 21 of 27 cells. In other words, **we expect to lose on fixed lists**.
- A2. At 12% and 25% budgets the difference is under 0.10 of the stake in at least 15 of 18 cells.
- A3. When five plants sit at the ceiling, the largest bet is worse than a 0.75 bet for all three methods at every budget.
- A4. No method at any bet size breaks its floor in more than 6.5% of runs.

```
cccbdb2c32bd4b9dbfca5b724e7f8ecdef9803cf6fe53e47515346f0e7970453  experiments/proof/audit.py
11013dac671e3b54289667aa03c5194f88cdcca45bf17d68b1cc5fc5598cfc90  demo/promise/data.json
```
