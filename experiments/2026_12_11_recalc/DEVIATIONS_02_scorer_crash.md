# DEVIATIONS_02: scorer crash on first run

The committed scorer crashed with KeyError 'near' in the stratified
permutation test. It printed nothing and wrote no results file, so no
closeness value or result was seen. The fix sets near = closeness <= 0.10,
the preregistered band, for the stratified test. No other line changed.
It is committed together with this note before the second (only
complete) run.
