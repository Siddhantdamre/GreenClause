# Test 13: the planner does not beat a simple published recipe

Predictions: PREREG_13.md, commit 16c3b6a, before the scored runs. 200 runs a cell, ten batches. Per-cell numbers: `runs13/`.

- **D1 met, against us.** Size-proportional rates or Neyman rates, with a standard bet from 20 samples, were within 1 point of our planner's rates and bets in 11 of 12 cells
  (exception: TPC-DS at 300 requests, 1.7 points behind). By our own rule, **the planner's rates and bets are not a contribution**.
- D2 met. The self-adjusting bet (aGRAPA) was worse than the recipe in 12 of 12 cells, by 4 to 20 points. We applied it per batch and kind, which may not suit it.
- D3 met. The planner's own level, without hindsight, was within 1.5 points of the best level in 11 of 12 cells. On TPC-DS at 300 requests it was 14.7 points off.
- **D4 failed.** Always checking 5% lost 2 points or more to the planner's own level in 4 of 12 cells, not 8. All four had 1,000 requests or fewer.
- D5 met: at most 4 of 200 floors broken.

**Where this leaves the work (Tests 9 to 13).** The exact rule beats Mineiro and empirical Bernstein used request by request, by little on long runs. Classic audit betting is as good on
fixed lists, and nearly as good on streams from 3,000 requests, with a simple published recipe. What is left as ours is theory (complete class, limits, cost laws), not a stronger method.
