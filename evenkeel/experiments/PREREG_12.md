# Test 12: the batched rival, given our planner's bets

Why: Test 11 favoured us by 3 to 14 points on two sets, but we found a flaw in the rival after seeing that. It used one bet size for every kind of work, while our planner
sets one per kind. Test 12 adds bets fitted per kind by our own planner, at three strengths, on top of everything in Test 11. Practised on TPC-H, where our lead shrank.
**This is the fair comparison; Test 11 is not to be quoted as evidence for our rule.**

Same cells, 200 runs, new seeds.

- C1. Ours beats 'tenths' in at least 9 of 12 cells.
- C2. At 3,000 and 10,000 requests our lead over 'tenths' is under 3 points in all six cells.
- C3. At 3,000 and 10,000 requests ours and 'whole' are within 1 point in at least 5 of 6 cells.
- C4. No floor is broken in more than 6.5% of runs.

```
3683b931758d7a0117a8e2099bb1222b3896277f37f7a799aff031104abc529b  experiments/proof/batch.py
1c60421d836c792ad1c8868544e50cca3a80d3464f8c371d47626275eba2e1f2  experiments/proof/compare.py
bc2a3084cfb6b1d538d81dd4e0407d6f3c1eb1b6c3bfb0894fe75e37192daee6  evenkeel/exact.py
```
