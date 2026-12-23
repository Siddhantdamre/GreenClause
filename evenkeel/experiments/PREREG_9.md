# Test 9: our exact certificate against published ones

The rule, planner and comparison code were developed on PostgreSQL TPC-H pairs only. The other three sets were not run
through the comparison before this file was committed. (The size of saving and the correlation per kind were printed for the first
81 text-model pairs. The first 400 rows of each TPC-DS file were counted, with too few per kind to show anything.)

**Data**: real processor time for the old and the new way on the same request, order random. (1) PostgreSQL TPC-DS, two
recordings joined; (2) DistilGPT-2 on film reviews; (3) film reviews compressed with zlib level 9 (old) and zstandard level 3 (new);
TPC-H is shown again for reference. Requests are resampled from these pairs, only from kinds where the new way saves over 5%.

**Rivals** get their sampling rate, shape (flat or by size) and tuning constant chosen in hindsight for each cell. Ours is planned from 20
earlier pairs per kind. The cost of those 20 pairs is not counted for anyone.

**Score**: share of the possible saving left and proven, average of 200 runs, for 300, 1,000, 3,000 and 10,000 requests (12 new cells).

**Predictions**
- R1. Ours is at least as good as each always-valid published rival (Mineiro 2022, empirical Bernstein) in at least 11 of 12 cells.
- R2. One settlement beats our always-valid version in at least 11 of 12 cells.
- R3. Our planner's forecast is within 5 points of what is reached in at least 10 of 12 cells.
- R4. Against six kinds of opponent, 2,000 runs each, the floor is broken in no more than 6% of runs, read at any time or settled once.

```
bc2a3084cfb6b1d538d81dd4e0407d6f3c1eb1b6c3bfb0894fe75e37192daee6  evenkeel/exact.py
1c60421d836c792ad1c8868544e50cca3a80d3464f8c371d47626275eba2e1f2  experiments/proof/compare.py
b05bcfdfd612e7bc0b31dce423a91ee596e7f1e1ec17eeb6c9adeeb4471da649  experiments/proof/cover.py
```
