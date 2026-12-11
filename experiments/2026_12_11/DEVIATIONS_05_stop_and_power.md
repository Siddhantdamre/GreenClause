# DEVIATIONS_05: stop, yield and power (written before the F2 scorer exists)

Written after collection ended and before any F2 scoring code was written
or run. Nobody has looked at checker or headline output on F2.

1. Stop rule. The frame was exhausted: all 74 TO_ATTEMPT issuers were
   attempted before the 2026-12-12 06:00 UTC deadline. Outcomes:
   7 ELIGIBLE, 26 FUTURE, 40 NOT_DETERMINED, 1 misclassified by the
   frame (Proximus BE0002830116 is a green bond on the issuer's page).
   The 40-eligible target was not reached.

2. Power. With 7 F2 rows the pooled set is 33 instruments (31
   determinable). The PREREG V3-primary test is still run and reported
   exactly as written, but it is now known in advance to be underpowered:
   even if the checker beats the headline on every new row, the pool can
   reach significance only if at least 4 of the 7 F2 rows are discordant
   in the checker's favour. This is stated now so a null result cannot be
   explained away afterwards.

3. Effect sizes. In addition to the prereg tests, the scorer reports
   (labelled exploratory, not confirmatory) the paired accuracy
   difference checker minus headline with a Wilson-score interval on
   each reader, and the discordant-pair counts b and c. No new
   hypothesis is tested.

4. Timestamps. Some collection_log rows carry hand-typed UTC times that
   are wrong (e.g. 14:13 written while the system clock read about
   10:50). The row order in the file is the true order. V4 extraction
   time per instrument is therefore reported only as the total wall time
   of collection divided by rows attempted, not per row.

5. Gold leakage. Every F2 spec has outcome_text_seen_before_extraction =
   true: issuer outcome statements and the figures came from the same
   documents. This is the main threat to validity for F2 and is reported
   as such.
