# Pre-registration, study 2: do public disclosures determine the classification?

Committed before any study-2 model was added to the dataset. Study 1
(`PREREG.md`, 11 models) is the pilot; its data are reused, and new models
come only from the frozen candidate list below.

## Amendment to study 1 (dated 11 Dec 2026, before study 2 data)

Study 1's write-up relied on the consultation draft, which defines P as
parameters "active per forward pass". The final Commission guidelines,
C(2025) 7719 (19 Nov 2025), Annex A.2.2, instead give C ≈ 6·P·D "for dense"
transformer language models, "where P refers to the total number of model
parameters". They do not mention sparse or mixture-of-experts models. The
final text therefore does **not** resolve the MoE question, so study 1's
statement "resolved by guidance" is withdrawn. Study 1's pre-registered
H1/H2 result (supported) stands, and the MoE reading is now classed as an
open guidance gap. The final text also says "all operations should be
counted equally, independently of floating-point precision", but it does
not say at which precision the hardware method's peak FLOP/s is taken. It
excludes "compute used to train parent model(s) used in distillation" and
says nothing about teacher forward passes. Source: the full guideline text
as mirrored at headlesslaw.com (the official PDF was not reachable from the
environment); paragraph numbers are as shown there.

## Question

For each public open-weight model, and for each of the two compute lines
in the guidelines (1e23 FLOP, the indicative GPAI criterion, and 1e25 FLOP,
the systemic-risk presumption), does the public disclosure on its own
decide which side of the line the model is on?

## Admissible estimates (from the final guidelines)

- D1 reported FLOP, if stated, with the guidelines' ±30% margin.
- D3 = 6 × total params × tokens, ±30%.
- D2 = 6 × active params × tokens, ±30%. Included for MoE only, as the
  draft's reading, since the final text is silent on MoE.
- D4 = GPU-hours (or GPUs × days × 24) × peak dense FLOP/s × utilisation.
  Utilisation ranges over [0.30, 0.50]. If the training precision is
  unstated on H100/H800-class hardware, both the BF16 and FP8 peak are
  admissible.

A model's interval is the union of its admissible intervals.

## Outcome per model and threshold

ABOVE if the whole interval is above T; BELOW if the whole interval is
below T; INDETERMINATE if it straddles T; CANNOT_VERIFY if no estimate is
computable.

## Hypothesis

- H3: among models whose interval touches [T/10, 10T] for at least one T
  ("near a line"), at least 30% are INDETERMINATE for that T.
- H0: fewer than 30%.
- Reported with a Wilson 95% CI. With n ≈ 20–30 the CI will be wide;
  the point estimate is not over-read.

## Secondary measures (descriptive, not tested)

- Annex XI 2(d)/(e) completeness: the share of models whose public
  disclosure states (a) a FLOP figure, (b) training time or GPU-hours,
  and (c) energy.
- For each INDETERMINATE case, which single unknown is necessary for the
  straddle: utilisation, precision, or MoE parameter counting.

## Frozen candidate list (added only if a primary source gives inputs)

Llama 3 8B/70B; Llama 3.2 1B/3B; Phi-3-mini; Phi-3.5-MoE; Phi-4;
gpt-oss-20b/120b; OLMo 2 7B/13B/32B; Falcon 180B; BLOOM 176B; Granite 3.x
8B; SmolLM3 3B; Gemma 3 27B; Qwen2.5 72B; Nemotron-4 340B; Apertus 70B.

## Threats (stated in advance)

Selection is by disclosure, so the sample is the transparent end of the
market. Utilisation [0.30, 0.50] is a convention, not a measurement. The
guideline text came from a mirror rather than the official PDF.
