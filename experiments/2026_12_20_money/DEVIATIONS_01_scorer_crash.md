# Deviation 01: scorer crash on an empty nominal (before any result)

The single frozen run stopped at the first line that parses
`frame_raw.txt`: one or more Euronext rows have an empty nominal field,
and `float('')` raised. No result was computed or printed.

Fix: an empty nominal is read as "no nominal". PREREG already says what
happens then: the bond stays in the count analysis and is listed as
dropped from the money analysis. Nothing else in the scorer changed.
MANIFEST.sha256 is re-frozen with the new scorer hash and stamped again
before the second (and final) run.
