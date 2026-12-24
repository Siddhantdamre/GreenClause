# Tests 11 and 12: classic audit methods in batches, on arriving work

**Test 11 (PREREG_11, bc16055).** B1 (12/12), B2 (11/12), B4 and B5 met; B3 failed (1 of 3 sets). It put us 3 to 14 points ahead on two sets. **Do not quote it**: the rival
used one bet size for every kind of work, which we noticed because the lead looked too large.

**Test 12 (PREREG_12, 8aed431), the fair version**, with the rival given our planner's bet per kind. Ours less the rival's best, in points (standard error at most 0.7):

| Data | Requests | Request by request | Ten batches | One batch at the end |
|---|---|---|---|---|
| Compression | 300 | +3.0 | +5.6 | -1.1 |
| | 1,000 | +1.8 | +1.2 | -1.1 |
| | 3,000 | +1.0 | -0.0 | -1.3 |
| | 10,000 | +1.3 | +0.3 | +0.5 |
| TPC-DS | 300 | +5.1 | +9.4 | -0.6 |
| | 1,000 | +2.5 | +1.8 | -1.4 |
| | 3,000 | +1.5 | -0.1 | -0.8 |
| | 10,000 | +0.7 | -0.2 | -0.2 |
| Text model | 300 | +2.1 | +2.1 | -0.8 |
| | 1,000 | +1.6 | +0.2 | -0.6 |
| | 3,000 | +1.1 | -0.1 | -0.4 |
| | 10,000 | +0.5 | -0.1 | +1.4 |

- C1 **failed**: ahead of ten batches in 7 of 12, not 9. C3 **failed**: within 1 point of one batch in 4 of 6, not 5.
- C2 met (at most 0.3 points from 3,000 requests). C4 met (at most 4 of 200 broken).
- Planned bets lift the ten-batch method from 76.3% to 89.1% on TPC-DS and 81.1% to 89.2% on compression at 10,000 requests. They add nothing on the text model.

**Conclusion.** The exact rule does not prove clearly more than a well-planned classic method. It works request by request without batches or known totals. The planner and the cost laws
are the main contribution. Untested: published adaptive bets (Waudby-Smith and Ramdas) in place of our planner's.
