# Test 14: how many surprise visits prove India's cuts, in year one and year two

Method: published only. Visits are drawn with replacement in proportion to (ceiling less reported emissions); the floor is the Kaplan-Markov test with a 0.75 bet (chosen in Test 10 as safer than the full bet).
Targets, baselines and output are real; what plants really emitted is invented. Refineries are left out (their unit does not convert to tonnes) and so is steel (its targets are a draft; reported apart).
Known already: year one needs about 32 to 39 visits for half the cut at a 5% ceiling with the full bet, and the total year-one cut is about 0.9% of emissions. Year two has not been computed.

Same plants in both years. Goal: prove at least half the claimed cut when all reports are true, ceiling 5% above baseline.

- E1. Year two needs fewer distinct visits than year one, at ceilings of 2%, 5% and 10%.
- E2. A steady inspection error of 1% makes the year-one cut unprovable by any number of visits, and leaves year two provable.
- E3. If 20% of plants did nothing, the year-two plan still proves some cut (floor above zero) in at least 90% of 4,000 runs; the year-one plan does so in under 90%.
- E4. The floor is above the truth in at most 6.5% of runs in every case.

```
b9623019be2c4c4022a506722e2c8adb5c34892cfe1fbea3a39153da39ef7b42  experiments/promises/visits.py
```
