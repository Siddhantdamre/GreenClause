# Test 15: real measurements in place of invented inspections

US coal power plants have their CO2 worked out from fuel burned (EIA-923) and separately read by stack monitors (EPA CEMS). The fuel figure plays the plant's report; the stack reading plays the surprise visit. Data: PUDL release v2026.9.0. Plants with at least 95% of fuel heat from coal in both years.
The claimed yearly cut is the fall in the fuel figure. "One year": the visit reads this year only. "Both years": it also reads last year's monitor record, so a lasting gap cancels. Neither measurement is assumed perfect; "broken" means the floor exceeds the cut worked out from all stack readings.
Practice: 2015 to 2016 only (seen: 255 plants, 28% agree within 2%, steady gap +1.3% one year and +0.4% both years). Scored: the ten other pairs from 2013 to 2024. Two of them share a year with the practice pair.
Main setting: ceiling 25% above the report, 50 draws, 4,000 runs. Others are reported as well.

- F1. The floor is broken in at most 5% of runs in all ten pairs, for both kinds of visit.
- F2. Fewer than 40% of plants agree within 2% in at least 9 of 10 pairs.
- F3. Reading both years gives the smaller steady gap in at least 7 of 10 pairs.
- F4. Reading both years: where the stack cut is 5% or more, some cut is proven in at least 95% of runs; where it is 1% or less, in at most 5%.
```
eb01ba6a3e58bc919c966e854b4e06c4f8e76b4f191e17eb83380c2b01272d35  plants.py
f92017a5298f9faeb14de3ae48ded4ccac48cbb2f7c5774db8b2b965bb716c98  plants_data.py
6fa28d3397d4f400d472986e7ca17ab6eec9d7a1f394424426d7ef4c09421fe5  fuel.csv
1e85d8c2e5f56b33156fb1e73d085e2ad38a49780c17e28b59ac216a11371c97  stack.csv
```
