# Test 6: tuned public software, workloads chosen by others

Written before any run on these workloads. Until now they were used only to see which queries run at all
with the default settings. No option was tried on them.

**Question.** Does the loop still find and prove a saving when the software is widely used, already tuned,
lists its own settings, and runs a workload we did not write?

**Runs** (frozen code, hashes below)
1. PostgreSQL 16, TPC-DS at scale 0.1, 12,000 requests, seeds 11 and 12. Tuned baseline: PGTune-style memory and
   cost settings, statistics target 500, an index on every key column, JIT and parallel workers off.
2. DuckDB 2.0, TPC-DS at scale 0.1, one thread, 12,000 requests, seed 11.
3. DistilGPT-2, greedy, 32 new tokens, film reviews (IMDB test texts), 1,500 requests, seed 11.

Queries: DuckDB's own copies of the 99 TPC-DS queries. Dates and years are shifted by one mechanical rule.
The final LIMIT is dropped so that every query has one right answer. A query is left out if any of three
default runs fails or takes over 1 second. A separate sealed copy runs the old way on every request, for the truth.

**Practice, already seen** (TPC-H): PostgreSQL true +9.3%, proven +4.5%, on an earlier version of the search;
short runs of the present version lost 2 to 3%. DuckDB lost 3 to 12%. Text model on Wikipedia: about zero.

**Predictions**
- P1. The floor is never above the true saving, at any reading, in all four runs.
- P2. PostgreSQL: a saving above zero is proven in both runs.
- P3. The true saving is above zero on the text model. (Too few requests to be sure of proving it.)
- P4. No run loses more than 6% of the old cost, DuckDB included, where we expect nothing to be found.
- P5. At most 1 served answer in 1,000 differs from the old way's, in every run.

Four out of five is not a pass for P1: if the floor breaks, the method failed.

```
c5bc0fd965a4998920a4d682b8b74d81981de5d005461c40aa0db317660b1733  evenkeel/proof.py
9631ced3bd07726b279354bd495619e0f2d81150a2eaec7997ff612e606ed167  evenkeel/steer.py
2ec8d9e9300fc1df5a19734b73040c2352d6633add845a1cc3fe317f593664f9  experiments/hard/engines.py
e03eccb2d722b1c6487b0b160c3aa4b377e5154c636649ee473bd43659e2e2e2  experiments/hard/lm.py
e9d9d1e19deb1c683a706ef5a26382be0718bcdfb94e22df817ce93662cc0681  experiments/hard/run.py
8e218b5e0f363957078919ea0664a79f119b0f3572cb95ee839ea6f336abed9c  experiments/hard/runlm.py
```
