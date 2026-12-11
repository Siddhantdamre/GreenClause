# DEVIATIONS 04 (written 2026-12-11 ~11:55 UTC, after 4 rows, before row 5)

Per-row budget: from row 5 on, each issuer gets at most 5 web calls
(searches plus fetches; screenshots of an already-found PDF do not count).
If terms (SPT, observation date, trigger) and an outcome statement are not
both found within the budget, the row is NOT_DETERMINED and the reason is
logged. Reason: the shared fetch budget (~100/hour) would otherwise let a
few hard rows consume the whole collection window. The rule does not depend
on any outcome. Rows 1-4 (Veritas, Kerry, Pusterla, H&M) used 1-7 calls.
