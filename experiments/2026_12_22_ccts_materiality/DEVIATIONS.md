# Deviations and notes

1. After the first run the tonnage sums were changed to leave out refineries.
   Their intensity is per unit of throughput x NRGF, so baseline x output is not
   tonnes. This changed the 2026-27 and January-version tonnage figures only. No
   share, and no in-force 2025-26 tonnage, changed.
2. The held-out table turned out to be weaker than planned. Its 2025-26 targets
   were pro-rated to January-March 2026, so they are small by construction, and
   G.S.R. 794(E) (Sept 2026) later removed them for all refineries and textiles.
   Under the preregistered "later row wins" rule only 14 held-out plants remain.
3. The held-out rows were first read through a web reader from gazettetracker.com.
   They were later checked against the official PDFs (`check_gazette.py`): all 488
   plants match, apart from one decimal point misprinted in the gazette.
4. Textile 2026-27 targets were missing from the first run of H2 (1 of 32). They
   were then added from the official January gazette, giving 11 of 208. The
   verdict did not change.
5. G.S.R. 794(E) was later read on the official gazette site. It prints 0.3658 for
   TXTOE095DN where January printed 0.2409. The later value is now used
   (`data/sept2026_t2_corrections.txt`). Held-out 2026-27 required cut moves from
   1.925 to 1.897 Mt; no count, share or verdict changed. It also prints output
   28118 for TXTOE064RJ against 28117 in January; this was left as it is.
6. W1 was first reported as 4 of 4. Completing the frame gives 4 of 6. CORSIA is
   kept apart because it has no yearly tightening; with it the count is 5 of 7.
