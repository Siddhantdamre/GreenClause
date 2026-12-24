# Test 13: does the planner beat methods that set themselves?

After Test 12 the paper's lead claim is the planner. Practised on TPC-H pairs only, where a simple published recipe did as well as our planner. The first practice had only
aGRAPA as the rival; it did badly, so we added the recipe before freezing. The other three sets have not been run through this comparison.

Everything is classic betting without replacement in ten batches (scored) or one (reported). Parts are defined in adapt.py. Rivals' checking level is chosen in hindsight.
Cells: compression, TPC-DS, text model x 300, 1,000, 3,000, 10,000 requests, 200 runs each.

- D1. The best fully published combination (size or Neyman rates; recipe or self-adjusting bets) comes within 1 point of our planner's rates and bets, both at their best level,
  or beats it, in at least 10 of 12 cells. **If so, the planner's rates and bets are not a contribution.**
- D2. The self-adjusting bet (aGRAPA) is worse than the recipe in at least 9 of 12 cells.
- D3. Our planner's own level, chosen without hindsight, is within 1.5 points of the best level in at least 9 of 12 cells.
- D4. The habit of checking 5% (with size rates and the recipe) is at least 2 points worse than our planner's own level in at least 8 of 12 cells.
- D5. No floor is broken in more than 6.5% of runs.

```
142d613b0496c3739bf07411ddf0b54be9f5602f30474be386fab13923d552c4  experiments/proof/adapt.py
3683b931758d7a0117a8e2099bb1222b3896277f37f7a799aff031104abc529b  experiments/proof/batch.py
1c60421d836c792ad1c8868544e50cca3a80d3464f8c371d47626275eba2e1f2  experiments/proof/compare.py
bc2a3084cfb6b1d538d81dd4e0407d6f3c1eb1b6c3bfb0894fe75e37192daee6  evenkeel/exact.py
```
