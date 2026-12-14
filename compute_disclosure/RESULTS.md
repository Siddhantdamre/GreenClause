# Results: compute-disclosure pilot (11 Dec 2026)

> **Amended later on 11 Dec, before study 2's data were added.** This pilot relied on the consultation draft, which counts active parameters. The final guidelines, C(2025) 7719, define P as total parameters for dense models and say nothing about MoE. The claim below that guidance resolves the MoE flips is therefore withdrawn, and H1/H2 stand as an open guidance gap. See `PREREG_STUDY2.md` and `RESULTS_STUDY2.md`.

Pre-registration: `PREREG.md` (committed before any model was entered).
Data: `disclosures.json`, 11 models, every input quoted from a primary
source. Reproduce: `python3 checker.py` and `python3 -m unittest test_checker`.

## Training-compute estimates (FLOP)

D2 = 6 x active params x tokens, D3 = 6 x total params x tokens,
D4 = GPU-hours x peak x utilisation 0.40. D4 band = utilisation 0.30 to 0.50,
and both BF16 and FP8 peak where the card does not state precision.

| Model | Reported | D2 active | D3 total | D4 hardware | D4 band |
|---|---|---|---|---|---|
| Llama 2 7B | – | 8.4e22 | 8.4e22 | 8.3e22 | 6.2e22 – 1.0e23 |
| Llama 2 13B | – | 1.6e23 | 1.6e23 | 1.7e23 | 1.2e23 – 2.1e23 |
| Llama 2 70B | – | 8.4e23 | 8.4e23 | 7.7e23 | 5.8e23 – 9.7e23 |
| Llama 3.1 8B | – | 7.2e23 | 7.2e23 | 2.1e24 | 1.6e24 – 2.6e24 |
| Llama 3.1 70B | – | 6.3e24 | 6.3e24 | 1.0e25 | **7.5e24 – 1.25e25** |
| Llama 3.1 405B (control) | 3.8e25 | 3.8e25 | 3.8e25 | 4.4e25 | 3.3e25 – 5.5e25 |
| Llama 3.3 70B | – | 6.3e24 | 6.3e24 | 1.0e25 | **7.5e24 – 2.5e25** |
| Llama 4 Scout (MoE) | – | 4.1e24 | **2.6e25** | 7.1e24 | **5.3e24 – 1.8e25** |
| Llama 4 Maverick (MoE) | – | 2.2e24 | **5.3e25** | 3.4e24 | 2.5e24 – 8.5e24 |
| DeepSeek-V3 (MoE) | – | 3.3e24 | **5.96e25** | 7.9e24 (FP8) | 6.0e24 – 9.9e24 |
| Qwen3-235B-A22B (MoE) | – | 4.8e24 | **5.1e25** | cannot verify | cannot verify |

Bold = above the EU AI Act 1e25 FLOP line.

## Pre-registered tests

- **Positive control passed.** Llama 3.1 405B: reported 3.8e25, 6ND 3.8e25,
  hardware 4.4e25. Spread 1.16x, so the constants are sane.
- **H1 (spread >= 2x) and H2 (threshold flip) are supported as written**:
  all four MoE models flip, with spreads from 6.4x to 23.5x.
- **But the pre-registered caveat applies.** The Commission's consultation
  draft on GPAI guidelines defines P as parameters "active per forward
  pass", so the total-parameter reading is not an admissible estimate.
  Under the admissible estimates (reported, 6ND-active, hardware) **no model
  flips at the point estimate.** The honest headline is therefore not "a
  loophole" but the three findings below.

## What the pilot actually found

1. **The disclosures do not determine the classification.** For Llama 3.1
   70B, Llama 3.3 70B and Llama 4 Scout, the hardware method, which the
   guidance also allows, lands on either side of 1e25 depending on
   utilisation, and for Llama 4 on a training precision the card never
   states. The card alone cannot tell a regulator which side they are on.
2. **Distillation compute can decide it.** Llama 4 Maverick was
   "codistilled ... from Llama 4 Behemoth" (288B active), with teacher
   forward passes over "most of the training data". If those passes count
   as cumulative compute, as synthetic-data generation does in the draft
   guidance, Maverick crosses 1e25 once they cover 61% or more of its
   ~22T tokens. "Most" means more than 50%. The fraction is not disclosed.
3. **One disclosure contradicts itself (exploratory, not pre-registered).**
   The Llama 3.3 70B card lists 7.0M H100-hours at 700 W and 12.9 t CO2eq.
   That implies 2.6 gCO2/kWh. Every other Meta row implies 387–424 g/kWh.
   The same card says training used "a cumulative of 39.3M GPU hours ... per
   the table below", but the table shows 7.0M. The likely reading is that the
   hours were copied from the 3.1 card while the emissions cover only 3.3's
   post-training. Either way, the card's numbers do not agree with each
   other, which is the same kind of failure GreenClause catches in bond
   covenants.

Also notable: on dense Llama 3.1 8B, the two admissible methods disagree by
2.9x, far outside the ±30% tolerance reported for the final guidance. This
does not matter for classification (8B is far below the line) but shows
that a fixed 40% utilisation is not a safe default.

## Threats to validity

- 11 open-weight models from 3 providers; not a random sample.
- Utilisation and precision are assumptions where cards are silent. That is
  the point of finding 1, but it also limits every hardware figure.
- The admissibility rule is from the consultation draft; the final text
  (July 2025) was only seen through a secondary summary. Checking the final
  annex is the first follow-up.
- GPU-hour scopes differ (pre-training only vs "full training").
- Finding 3 is a single case found while checking, not a tested hypothesis.

## Next step

Extend to every model with a public compute or energy disclosure. Add the
final guidance's admissibility rules as machine-checkable terms, and send each
self-contradiction to the provider for comment before publishing.
