# Test 10 results: classic audit methods beat our rule on fixed lists

Predictions: PREREG_10.md, commit c807604. All four were met, and the first of them was that we would lose.
One deviation: the text-model list crashed on a number/text key before giving any figure; a one-word fix let it run with the same seed.

Share of India's promised cut proven (average of 2,000 runs, each method at its best of four bet sizes; negative = nothing proven):

| Checks | What was true | Truth | Kaplan-Markov | Betting without replacement | Ours |
|---|---|---|---|---|---|
| 31 | all claims true | 1.00 | 0.51 | 0.50 | 0.48 |
| 31 | 20% did nothing | 0.77 | 0.28 | 0.29 | 0.24 |
| 31 | 5 plants at the ceiling | 0.91 | 0.20 | 0.21 | 0.14 |
| 66 | all claims true | 1.00 | 0.81 | 0.81 | 0.81 |
| 66 | 20% did nothing | 0.77 | 0.58 | 0.58 | 0.57 |
| 66 | 5 plants at the ceiling | 0.91 | 0.59 | 0.60 | 0.59 |

- A1 met: betting without replacement was at least as good as ours in 26 of 27 cells (Kaplan-Markov in 22 of 27).
- A2 met: with 12% or 25% of items checked the difference was under 0.10 in 16 of 18 cells. With 6% checked it is larger (0.09 to 0.51 on India).
- A3 met: when five plants sit at the ceiling, the largest bet is far worse for all three methods.
- A4 met: no floor was broken in more than 1.6% of runs.

**What it means.** On a fixed list that can be drawn from freely, use a classic method with a moderate bet. Ours is for streams, where each item must be decided as it passes
and the total size is unknown (RESULTS_9.md). These classic methods cannot be applied there as they stand.

**What changed.** The page bet the maximum, so one checked item at the ceiling erased the proof. It now puts a fifth of the evidence on half the bet. That costs about two more visits on India (34, not 32).
