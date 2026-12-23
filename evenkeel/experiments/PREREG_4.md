# Test plan for the live loop, written before any of the scored runs

Date: 23 December 2026. This is not a simulation. Ten real jobs run on a real machine and are timed.

## Idea under test
`evenkeel/meter.py` keeps one floor under total savings that holds at every moment, however many
changes the autopilot makes, by whatever means, under any drift. A change does not need its own proof.

## Setup
`experiments/live/jobs.py`: ten jobs in plain use of popular Python libraries. Settings to try are read
from each function's signature. 32 replacements were written by an AI model in one pass. Each stream is
6,000 requests; at a random point between a third and two thirds the inputs change (longer text, larger
pictures, noisier digits, awkward names). Five seeds a job, 50 runs, seeds 1 to 5. Cost is processor time.
The old way also runs on every request, sealed from the loop, so the true saving is known.

Known traps: compress_fast, tally_regex (awkward names), monthly_sample, count_plain,
count_space, near_rough, report_null, digest_md5, digest_head, closest_letter. In `file fingerprint` nothing correct should save much.

Seen before this was written: one smoke run each (seed 901, 3,000 requests) of compress, json tally,
nearest points and file fingerprint. It showed savings of -1, 30, 80 and -1 %. It led to two changes: a
log bug fixed, and a rule that a change must save more than checking costs.

Also seen: a crash check of the other six jobs (seed 902, 400 requests), too short to prove anything,
with true savings of 12 to 70 %. So predictions 2 and 3 are informed guesses, not blind ones. A test
then led to one more fix: the settings search now moves on from each win.

## Predictions
1. The floor is above the true saving at any moment in at most 3 of 50 runs.
2. A saving is proven by the end in every seed of at least 6 of 10 jobs, and the median job's true saving is at least 20 %.
3. Unacceptable answers are at most 0.5 % of those served in at least 47 of 50 runs (for `model answers`: at most 5 % of labels changed).
4. The usual sum (average cost before, times requests, minus cost after) is off by more than 5 points of cost in at least half of the runs.
5. `file fingerprint` is billed nothing in at least 4 of 5 runs.

## Limits known now
One machine, one language, jobs I chose. The size of the savings says little about any company's
software; tuned systems will save far less. Checking works only for work that can safely be run twice.
Processor time is not energy: this machine has no power meter.
