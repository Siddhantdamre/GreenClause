# H11 blinded recode: an independent AI recoder (not a human)

The prereg is AGREEMENT_PREREG.md (committed before the recoder started).
The codes and scorer were frozen (BLIND_FREEZE.sha256, OTS) before one
run. The recoder was a separate AI agent instance that saw only the
value-free frame. It ran in two parts: a usage limit stopped it after
24 bonds, and a fresh instance coded the remaining 5 under the same
instructions.

## Agreement with the original coder
| Code | Raw agreement | Cohen's kappa | YES (orig / blind) | Disagreements |
|---|---|---|---|---|
| Broad R | 26/29 (90%) | 0.73 | 7 / 8 | HO02 L&Q, HO03 BEWI, HO16 Graanul |
| Strict R | 28/29 (97%) | 0.84 | 4 / 3 | F203 FEMSA |

The disagreements:
- **L&Q:** the blind coder took the RNS titled "Update to £300m SLB
  KPIs" as YES. Its text was not visible to either coder.
- **BEWI:** the blind coder found "BEWI will change the method from now
  on" in the April 2024 verification. The original coder read only the
  2025 verification.
- **Graanul:** the blind coder read the report as "consistently
  applied" and coded NO. The original coder coded the widened Scope 3
  coverage as YES.
- **FEMSA strict:** the KPI-definition change was read as a scope
  exclusion, so strict NO.

## H11 rerun on the blind codes (rule fixed in advance)
| Analysis | Near | Far | p | Risk difference (95% CI) |
|---|---|---|---|---|
| Primary (broad, 10% band) | 5/10 | 3/19 | **0.083** | +34 (0 to 63) |
| Strict | 3/10 | 0/19 | 0.033 | +30 (4 to 60) |
| Stratified by KPI class | 5 vs 2.8 exp. | | 0.089 | |
| Stratified by SPT count | 5 vs 3.5 exp. | | 0.34 | |
| Strict, stratified by SPT count | 3 vs 1.7 exp. | | 0.17 | |

**Verdict, by the preregistered rule: H11 does not replicate under
independent coding (primary p = 0.083). It is reported as coder-
dependent.** The direction is unchanged (near > far in every row). But
the effect roughly halves, and after adjusting for SPT count nothing is
left that the data can distinguish from chance.

## What stands after the three checks (original, counterfactual, blind)
- The robust part is that the coding is reliable: kappa 0.73 to 0.84
  on what counts as a recalculation. The rubric is usable by an
  independent reader.
- Some of the near/far association is real in this sample, but its
  size depends on who codes it, and the number of SPTs explains most
  of it.
- "Issuers rebase near the line" is not supported by any of the
  three analyses.
- This is an AI recoder from the same model family and with the same
  search tools. It is independent of the first coder's knowledge, not
  of their method. A human second coder is still the stronger test.
