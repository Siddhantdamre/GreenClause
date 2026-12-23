# Test 7: the same hard test with cheaper checks

**Test 6 was stopped after two minutes and has no results.** One PostgreSQL run crashed because a public query
divides by zero for some dates. No output of any of its runs had been read. While it ran we found a cheaper
check: on most checks the old way now serves the request *instead of* being run as well (`proof.py`). So the
code changed and test 6 is replaced, not repaired. Its runs and workloads are kept, with new seeds.

**What changed**: swap checks; the old cost is guessed from the kind's own history only, because the coin now
comes before the work; a request that also fails the old way is answered with that failure; the test compares
the floor with the old cost actually seen when it was seen, and with the sealed copy otherwise.

**Practice since test 6** (TPC-H, Wikipedia): DuckDB true -4.4%, text model at 350 requests -3.7%. The two
PostgreSQL practice runs of this version were lost when the machine stopped, so it is NOT practised on PostgreSQL.

**Runs**: PostgreSQL TPC-DS, 12,000 requests, seeds 31 and 32. DuckDB TPC-DS, 12,000, seed 31. DistilGPT-2 on
film reviews, 32 tokens, 1,500 requests, seed 31. Everything else as in test 6.

**Predictions**
- P1. The floor is never above the exact true saving by more than 0.5% of the old cost, at any reading, in all
  four runs. (Half a percent allows for the sealed copy's own timing noise.) If this fails, the method failed.
- P2. PostgreSQL: a saving above zero is proven in both runs.
- P3. The true saving is above zero on the text model.
- P4. No run loses more than 6% of the old cost.
- P5. At most 1 served answer in 1,000 differs from the old way's, in every run.

```
9ba36d59efc329f226025f4ac8df6f745bcb1223ccb3e10591a42f94d7ed3105  evenkeel/proof.py
b0a9d516ff11fe17f422bd02cdfb40ab0ae8b843788f446731a1a27de7972019  evenkeel/steer.py
2ec8d9e9300fc1df5a19734b73040c2352d6633add845a1cc3fe317f593664f9  experiments/hard/engines.py
e03eccb2d722b1c6487b0b160c3aa4b377e5154c636649ee473bd43659e2e2e2  experiments/hard/lm.py
a1ba866556b7733dec625cb92f96c96aae13d3a7f82b840ecae0b15887644afd  experiments/hard/run.py
16d53ae38a4b573c8f1848ecdcc6a3fb09617656c6d4f4c0ffc7eda340d5092d  experiments/hard/runlm.py
```
