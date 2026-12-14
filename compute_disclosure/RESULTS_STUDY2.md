# Results, study 2: do public disclosures decide the classification?

Pre-registration: `PREREG_STUDY2.md` (committed before any study-2 data).
Data: `disclosures.json` (11 pilot models) + `disclosures_study2.json`
(23 models from the frozen list), so 34 models in total, every input quoted
from a primary source. Reproduce: `python3 study2.py`, then
`python3 -m unittest test_study2 test_checker`.

## Pre-registered test

| | Near the line | Indeterminate | Share | Wilson 95% CI |
|---|---|---|---|---|
| 1e23 (GPAI indicative criterion) | 20 | 4 | 20% | 8–42% |
| 1e25 (systemic-risk presumption) | 23 | 8 | 35% | 19–55% |
| **Pooled (pre-registered H3)** | **43 pairs** | **12** | **28%** | **17–43%** |

**H3 is not supported.** The pooled share is 28%, below the 30% bar, and the
interval covers both sides of it. The 1e25 row alone is above 30%, but that
split was not pre-registered, so it is not claimed as a confirmed result.

Positive controls pass: OLMo 2 7B, 13B and 32B and Llama 3.1 405B all report
FLOP figures, and each agrees with 6PD within 10%.

## Sensitivity (each pre-registered assumption tightened)

| Assumption set | Indeterminate pairs |
|---|---|
| As pre-registered | 12 / 43 (28%) |
| No 30% margin | 9 / 40 (22%) |
| Utilisation fixed at 0.40 | 11 / 43 (26%) |
| BF16 peak only | 12 / 41 (29%) |
| All three tightened | 5 / 38 (13%) |

## The result that survives everything

With every assumption tightened, five classifications stay open. **Four of
them are every mixture-of-experts model near 1e25 in the sample: Llama 4
Scout, Llama 4 Maverick, DeepSeek-V3 and Qwen3-235B-A22B.** The cause is
textual. The final guidelines give C ≈ 6·P·D "for dense" models, "where P
refers to the total number of model parameters", and say nothing about
sparse models. The consultation draft had said "active per forward pass".
For these four models the choice moves the estimate by 6x to 23x. For
DeepSeek-V3 it is the difference between 3.3e24 and 6.0e25 FLOP, i.e.
between no systemic-risk presumption and one six times over the line.

This is a narrow, checkable claim. It does not say any provider has
misreported. It says the published rule, applied to the published numbers,
does not give one answer for this class of model.

The fifth case is dense: Llama 3.2 1B, where the hardware estimate is about
8x the 6PD estimate. The card says 1B and 3B were trained with logits from
Llama 3.1 8B and 70B, and its "Logit Generation Time" column is left as "–".

## Secondary measures (descriptive)

Out of 34 public disclosures:

- 4 state a FLOP figure (Llama 3.1 405B via its paper, OLMo 2 ×3).
- 20 state GPU-hours, or GPUs and days.
- 2 state energy in energy units (OLMo 2 7B and 13B, via their paper).

Note that Annex XI documentation goes to the AI Office and is not required
to be public. These counts measure what an outside checker can see, not
whether providers comply.

## Cross-channel contradiction (exploratory)

The Llama 3.3 70B card exists in two official places, and they disagree:

- GitHub (meta-llama/llama-models): `| Llama 3.3 70B | 7.0M | 700 | 12.9 | 0 |`
- Hugging Face (meta-llama/Llama-3.3-70B-Instruct): `| Llama 3.3 70B | 7.0M | 700 | 2,040 | 0 |`

Both versions also say training used "a cumulative of 39.3M GPU hours ... per
the table below", while the table shows 7.0M. 39.3M is the total for the
whole Llama 3.1 family. The Hugging Face row matches Llama 3.1 70B exactly,
and the GitHub figure implies 2.6 gCO2/kWh. The most likely reading is that
figures were copied from the 3.1 card and only one channel was edited. The
public record cannot say which figure is right.

## Threats to validity

- Selection by disclosure: these are the transparent end of the market.
- Utilisation and precision ranges are conventions; the sensitivity table
  shows how much depends on them.
- The guideline text came from a full-text mirror (headlesslaw.com), not
  the official PDF; paragraph numbers may differ from the official copy.
- "Up to"/"over" token counts (Llama 3/3.2, Qwen2.5) were taken at face
  value.
- gpt-oss-20b hours are a lower bound ("almost 10x fewer" than 2.1M).
- BLOOM's duration uses the card's "Estimated end" date.
