# Test 11: classic audit methods applied batch by batch to arriving work, against ours

Practised on the TPC-H pairs only (not scored). The other three sets are the ones of Test 9, where our own scores are already known (the draws here are new);
the batched rivals have never been run on them.

**Rival**: betting without replacement within batches, combined over batches as tightly as we know how, with free choice of k afterwards. Batch size kinds: 'blocks'
(one draw in every 1/p requests), 'tenths' of the run, and the 'whole' run as one batch, which gives nothing until the end and so is a fixed list. Its rate scale (5) and bet (4) are chosen
in hindsight for each cell, starting from our planner's rates. Ours is planned from 20 earlier samples per kind and usable at any moment.

**Cells**: compression, PostgreSQL TPC-DS, text model x 300, 1,000, 3,000, 10,000 requests; 200 runs each. Score as in Test 9.

**Predictions**
- B1. Ours beats 'blocks' in at least 11 of 12 cells.
- B2. Ours beats 'tenths' in at least 10 of 12 cells.
- B3. 'Whole' beats ours at 300 requests in all three sets.
- B4. At 3,000 and 10,000 requests, 'whole' is less than 1.5 points ahead of ours in all six cells.
- B5. No floor is broken in more than 6.5% of runs.

If B1 or B2 fails, the paper loses its claim of an advantage on arriving work.

```
6b01217e8157accc870a50c6802319382e87c7db0e137cb8f187955e629cecc3  experiments/proof/batch.py
1c60421d836c792ad1c8868544e50cca3a80d3464f8c371d47626275eba2e1f2  experiments/proof/compare.py
bc2a3084cfb6b1d538d81dd4e0407d6f3c1eb1b6c3bfb0894fe75e37192daee6  evenkeel/exact.py
```
