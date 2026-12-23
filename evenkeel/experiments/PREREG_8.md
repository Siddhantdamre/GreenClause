# Test 8: a second billing period on PostgreSQL TPC-DS

Written while test 7 was still running, at about 7,300 of 12,000 requests. By then both PostgreSQL runs were still
4 to 5% behind, paying back their search, and the text model was ahead. So this is a follow-up, not a fresh test:
the same database and queries, with new dates.

**Question.** Once the settings are learned, what does the next period look like?

**Run**: test 7's final choices are carried over (`Pilot.carry`), each compared with the old way once more. The proof
starts from zero. 12,000 new requests per run, seeds 41 and 42. Further searching may lose 1% instead of 3%.

**Predictions**
- Q1. The floor is never above the exact true saving by more than 0.5% of the old cost, at any reading.
- Q2. A saving above zero is proven in both runs.
- Q3. The true saving is at least 3% in both runs.
- Q4. At most 1 served answer in 1,000 differs from the old way's.

```
9ba36d59efc329f226025f4ac8df6f745bcb1223ccb3e10591a42f94d7ed3105  evenkeel/proof.py
528fa38587346ca57378c73c02ff890606b0be3d5daade38ca4149981069f56f  evenkeel/steer.py
2ec8d9e9300fc1df5a19734b73040c2352d6633add845a1cc3fe317f593664f9  experiments/hard/engines.py
dfa065b9cc0de121d3315cc4d82b4eefdc8cebc9d6b12596bcf6497aa6b05a34  experiments/hard/second.py
```
