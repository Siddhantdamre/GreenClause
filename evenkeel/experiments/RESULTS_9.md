# Test 9 results: our exact certificate against published ones

Predictions: PREREG_9.md, committed as 1bd8ff9 before any of these runs. All four were met.

Share of the possible saving left and proven, average of 200 runs. "Rival" columns are tuned in hindsight for each cell; ours is planned from 20 samples per kind.

| Data | Requests | Ours | Ours, one settlement | Mineiro 2022 | Empirical Bernstein | Flat 5% holdout |
|---|---|---|---|---|---|---|
| Compression | 300 | 64.3 | 69.7 | 60.2 | 50.0 | below 0 |
| | 1,000 | 76.8 | 79.6 | 75.8 | 69.5 | 49.5 |
| | 3,000 | 83.8 | 86.2 | 83.4 | 79.3 | 73.8 |
| | 10,000 | 89.3 | 90.8 | 88.9 | 86.9 | 86.1 |
| PostgreSQL TPC-DS | 300 | 61.6 | 67.6 | 57.4 | 46.4 | below 0 |
| | 1,000 | 75.4 | 78.5 | 74.3 | 67.8 | 55.8 |
| | 3,000 | 83.7 | 85.9 | 83.3 | 79.3 | 77.4 |
| | 10,000 | 89.1 | 90.6 | **89.3** | 86.8 | 86.7 |
| Text model | 300 | 67.2 | 72.5 | 65.1 | 61.5 | 27.0 |
| | 1,000 | 81.3 | 84.2 | 80.4 | 77.8 | 71.8 |
| | 3,000 | 88.5 | 90.1 | 88.1 | 85.8 | 85.3 |
| | 10,000 | 93.3 | 94.4 | 93.0 | 91.2 | 90.9 |

- R1 met, 11 of 12 cells. Lost to Mineiro on TPC-DS at 10,000 requests. The lead is 2 to 4 points at 300 requests and under 1 point from 3,000.
- R2 met, 12 of 12. R3 met, 12 of 12 (largest miss 1.5 points). R4 met: worst opponent 4.3% (PREREG_9 limit 6%, guarantee 5%).
- A large-sample sequence, valid only in the limit, beat our always-valid version in 5 of 12 cells. It has no guarantee at these sizes.
- Requests are resampled from few recordings (text model: 321 pairs, 3 kinds; TPC-DS: 5 kinds that save), so these are not 12 independent tests.

# Tests 6 and 8
Neither gave a result. Test 6 stopped on a crash two minutes in, before any figure was read, and Test 7 replaced it. Test 8 crashed at the start and was withdrawn.

# Test 7 (settings autopilot, frozen first)
Four of five predictions met. The text model saved 21.6%, of which 19.6% was proven, with no wrong answers. **PostgreSQL TPC-DS failed**: it lost 1.5% and 2.2% on two seeds
because searching cost more than it found; nothing was billed. DuckDB TPC-DS lost 3.7%. The floor was never above the truth.
