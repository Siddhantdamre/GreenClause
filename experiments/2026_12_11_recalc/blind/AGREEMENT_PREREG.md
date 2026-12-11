# H11 blinded recode: an independent AI recoder (not a human second coder)

This file is written and hashed before the recoder starts.

- Recoder: a separate AI agent instance. It has no access to this
  conversation, the repo, the specs, R_codes.jsonl or any results. Its
  input is only the value-free frame (frame.jsonl fields) and the
  PREREG rubric, which includes a strict variant. Its budget is at
  most 3 lookups per bond, with a recalculation-only prompt, as in the
  PREREG.
- Outputs: blind/R_codes_blind.jsonl (id, R, strict, quote, url).
- Analysis, run once by blind/score_blind.py:
  1. Agreement with the original coder: Cohen's kappa and raw
     agreement, for broad R and strict R. Every disagreement is listed.
  2. H11 rerun on the blind codes with the same scorer functions:
     Fisher exact (10% band), risk difference with Newcombe CI, and the
     KPI-class stratified and SPT-count stratified permutations.
- Interpretation fixed now: if the blind codes give near > far with
  Fisher p < 0.05, the association replicates under independent
  coding. If they do not, H11 is reported as coder-dependent.
- Limit: an AI recoder shares the same model family and search tools,
  so it is independent of this coder's knowledge, not of their
  method. It is not a human second coder.
