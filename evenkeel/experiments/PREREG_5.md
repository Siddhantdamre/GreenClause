# Confirmation after one fix, written before these runs

The 50 runs in `RESULTS_4.json` met all five predictions but showed a weakness: in some runs one wild
guess of the old cost wiped out a proof already earned (`model answers` seed 4: true saving 78 %,
floor -22 %). That never overbills, but it bills nothing for real savings. Fix: a guess may be at most
three times what request size alone suggests. The floor's guarantee does not depend on the guess.

30 fresh streams, seeds 6 to 8 of all ten jobs, otherwise as in PREREG_4.md.
1. The floor is above the true saving at any moment in at most 2 of 30 runs.
2. Of runs with a true saving of 20 % or more, at least 90 % end with a floor above zero.
