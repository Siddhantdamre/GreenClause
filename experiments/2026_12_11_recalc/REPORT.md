# EXP-2026-12-11-RECALC (H11): near the target, the yardstick moves

> **Update after two checks.** (1) Exploratory counterfactual margins:
> the changed SPT was rarely the near one, and SPT count confounds the
> result (counterfactual/README.md). (2) A preregistered blind AI recode
> (blind/REPORT.md): kappa 0.73, but on the blind codes the primary
> test is p = 0.083 and p = 0.34 after SPT-count stratification. By the
> preregistered rule, **H11 is coder-dependent and does not replicate.**
> The original result below stands as run, but it should not be cited
> as a finding.

The PREREG (sha 2a9aa80a…, OTS) was committed before any coding (b622cd6).
The recalculation codes were frozen and pushed before any closeness value
existed (R_CODES.sha256 7d5cf7b7…, OTS). The scorer was committed before
it ran. Its first run crashed without output (DEVIATIONS_02). One
complete run followed.

## Result
Among 29 sustainability-linked bonds tested on numeric KPIs, those that
ended within 10% of their binding target had a documented recalculation
or adjustment of the bond KPI's baseline or definition far more often
than bonds that ended further away.

| | Recalculation documented | Rate (Wilson 95%) |
|---|---|---|
| Near (min relative margin <= 10%) | 6 of 10 | 60% (31–83%) |
| Far | 1 of 19 | 5% (1–25%) |

- Primary result: Fisher exact two-sided p = 0.0026. Risk difference
  +54.7 points (Newcombe 95% CI 20.1–78.3). Odds ratio 17.8 (Haldane).
- Stratified within KPI class (GHG vs other), exact permutation:
  6 observed vs 2.4 expected, p = 0.0024.
- H11 holds as preregistered. The preregistered power was 30–60%, so
  the effect is large. The interval is wide, so its size is uncertain;
  its sign is not.

## Robustness (declared in PREREG or in DEVIATIONS_01 before scoring)
| Variant | Near | Far | p | Risk difference (95% CI) |
|---|---|---|---|---|
| Band 5% | 4/5 | 3/24 | 0.007 | +67.5 (21–86) |
| Band 20% | 6/15 | 1/14 | 0.080 | +32.9 (1–58) |
| Strict code (explicit restatement only) | 4/10 | 0/19 | 0.009 | +40.0 (11–69) |
| Strict, stratified | 4 vs 1.4 exp. | | 0.010 | |
| L&Q KPI-update RNS recoded YES | 6/10 | 2/19 | 0.009 | +49.5 (14–74) |

The effect is concentrated in the 5–10% band. It weakens at 20%, where
the p-value is no longer below 0.05. All variants point the same way.

## The near bonds
| Bond | Margin | Code | What was documented |
|---|---|---|---|
| L'Oréal (HO11) | 0.3% | YES | KPI 1b "relative to the restated 2021 baseline", a methodological adjustment |
| FEMSA (F203) | 0.3% | YES | KPI 1 "no longer considers hazardous waste" since 2022 |
| HBIS (HO07) | 0.4% | no | 2022 baseline stated as fixed |
| Legrand (HO01) | 1.7% | YES (broad) | acquired companies' suppliers excluded from KPI 3 |
| Graanul (HO16) | 1.9% | YES (broad) | Scope 3 coverage widened in the test year |
| Wallenius (F206) | 5.4% | no | "no changes to the baseline year 2019" |
| Takamatsu (NF04) | 6.6% | no | none found |
| H&M (F202) | 6.7% | YES | "revision of the 2017 baseline for KPI 2 and 3" |
| Constellium (E05) | 7.3% | no | none found |
| Eramet (F207) | 7.5% | YES | baseline recalculated after a divestment (notice 7 Jun 2024) |

The only far bond with a change was Worley (E17, 46%): India diesel was
reclassified from Scope 1 to Scope 3 (broad code only).

## What this does and does not show
- **It is an association, not a mechanism.** The direction cannot be
  separated here, and three readings fit:
  1. A recalculation moves a bond toward its threshold, so the
     yardstick moved and the bond landed close.
  2. Issuers close to a threshold have a stronger reason to use a
     recalculation clause.
  3. Detection: issuers near the line document more.
  Eramet shows a recalculation does not always rescue a bond: it was
  recalculated and still breached.
- **Why it matters for checking.** Bonds near the line are exactly
  where a verdict flips. In this sample, they are also where the
  baseline or definition most often changed. A reader who uses the
  original baseline, or the headline figure, is most likely to be
  measuring against the wrong yardstick exactly where it matters most.
  The checker's `baseline_versions` / `binding_baseline` field (already
  used for Nokian) is built for this.

## Threats to validity
- **Blinding was by procedure only.** One coder had seen some margins
  in earlier experiments (Constellium near; Worley, Orbia, Shui On,
  L&Q far). Of these, the known-near bond was coded NO and a known-far
  bond was coded YES, the opposite of a biased pattern. A blinded second
  coder is still needed.
- **"Not found" was coded NO.** Yield may differ by region: all 11
  Japanese, Chinese and Hong Kong bonds were coded NO, and 3 of them
  are near. A stratified analysis by region was not preregistered. As
  an exploratory check, dropping those 11 leaves near 6/8 vs far 1/10
  (Fisher p = 0.013), so the effect is not produced by the region
  mix. Note that it is also not tested in Asia.
- **Unequal effort.** The search used 1 to 3 lookups per bond. Some
  fetched documents were truncated.
- **Selection.** The frame contains bonds whose outcome the lab could
  score, which means transparent issuers. Bonds that cannot be judged
  (80% of due bonds, Finding 2) are not represented.
- **Closeness is measured after the fact,** at the observation date.
  If a recalculation moved the margin, closeness is partly caused by
  the exposure. This is reading 1 above, and it cannot be separated
  from the others in this design.
- n = 29, one coder, one day. This needs replication on a fresh frame.

## Follow-up (exploratory, after the result): see counterfactual/README.md
- In 5 of 6 near YES bonds, the SPT that made the bond near is not the
  SPT that changed. At SPT level, 1 of 9 changed SPTs is near the line,
  against 10 of 33 unchanged SPTs.
- Where both baselines are known, 0 of 4 changes flipped a verdict: 2
  favoured the issuer and 2 did not.
- The number of SPTs confounds closeness and R. Stratified by SPT
  count, p = 0.011 (strict 0.050). Single-SPT bonds alone show no
  effect (1/5 vs 1/15).
- Net: the association survives but is smaller. The "yardstick moved at
  the line" mechanism is not supported. The issuer-level reading (bonds
  with several finely calibrated SPTs also get adjusted) fits better.

## Next (preregister before any lookup)
1. **Counterfactual margins.** For each YES bond, recompute the margin
   under the original baseline or definition. Did the change move the
   bond toward the line, or across it? This separates reading 1 from
   readings 2 and 3, and it is the most valuable next step.
2. Replicate on a fresh outcome-blind frame (Japan MoE CSV, Euronext
   rows not yet used), with a blinded second coder and Cohen's kappa.
3. A timing test: was the recalculation announced before or after the
   last pre-test value showed the bond near the line?
