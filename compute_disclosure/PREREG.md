# Pre-registration: do AI training-compute disclosures survive their own definitions?

Written and committed before the checker was run on any model. Git commit
time is the timestamp. Honest caveat: the author already knew, from general
reading, the rough size of some public figures (e.g. that Llama 3.1 405B
reports about 3.8e25 FLOP). The hypotheses, thresholds and decision rule
below were fixed before any figure was entered into the checker.

## Question

The EU AI Act presumes systemic risk for a general-purpose model trained with
more than 1e25 FLOP (Art. 51), and Annex XI asks providers to document
training compute and "known or estimated energy consumption". Providers
choose how to count. GreenClause showed that sustainability-linked covenant
targets can disagree with their own defined terms; this asks whether AI
compute disclosures have the same weakness.

## Definitions the checker compares (fixed now)

For each model, every estimate the public disclosure allows:

- D1 reported: a FLOP figure the provider states, if any.
- D2 architecture, active: 6 x active parameters x training tokens.
- D3 architecture, total: 6 x total parameters x training tokens
  (identical to D2 for dense models; differs only for mixture-of-experts).
- D4 hardware: reported GPU-hours x peak dense throughput of the stated chip
  at the stated training precision x utilisation u, with u = 0.40 as the
  point value and [0.30, 0.50] as the sensitivity range.

Peak dense throughputs used (vendor spec sheets, no sparsity):
A100 BF16 312 TFLOP/s; H100/H800 SXM BF16 989 TFLOP/s; H100/H800 FP8
1979 TFLOP/s.

## Hypotheses

- H1 (spread): for at least one model, max/min across available
  definitions is >= 2.0.
- H2 (threshold flip): for at least one model, at least one definition
  puts it above 1e25 FLOP and another below.
- H0: every model's spread is < 2.0 and no classification flips.

## Controls

- Positive control: a dense model with a reported FLOP figure (Llama 3.1
  405B). D1, D2 and D4 should agree within 2x. If they do not, the checker
  or the constants are wrong and no other result is reported until fixed.
- Dense models generally: D2 == D3 by construction, so any flip on a dense
  model must come from D1 or D4, not the MoE question.

## Decision rule

H1 and H2 are supported only if both hold on at least one model whose
inputs are all quoted from a primary source (model card, official README,
or technical report), with the quote stored in the dataset. Models with a
missing input get CANNOT_VERIFY for the affected definition, never a guess.

## Threats to validity (stated in advance)

- 6ND ignores attention FLOPs and is a convention, not a measurement.
- GPU-hours may include or exclude ablations, failed runs and post-training;
  the disclosure's own wording decides which, and is recorded.
- The Commission may already specify which convention applies; if official
  guidance resolves a spread, the finding is reported as "estimator
  disagreement that guidance resolves", not as a loophole.
- Small, non-random sample of open-weight models that disclose anything.
