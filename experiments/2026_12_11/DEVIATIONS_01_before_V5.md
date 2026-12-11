# DEVIATIONS 01 (written 2026-12-11 ~10:45 UTC, before V1-V5 are run)

V5 detail fixed here because PREREG left it open: how a perturbed contract
figure reaches the headline reader (B2).

- Each numeric SPT has a latent measure x (observed value for `threshold`,
  reduction % for `reduction`). A headline reading is "aligned" with an SPT
  when its printed figure equals x within 0.5 units (value match), or, for
  boolean and rating SPTs, by position when the counts match. Aligned
  readings receive the perturbed x (1/0 for booleans; target plus notch
  difference for ratings). Unaligned readings keep their recorded value:
  they stand for a headline that prints a different figure or scope.
- The categorical issuer statement is dropped in all variants (rule M3),
  because a recorded statement would not describe a perturbed outcome.
- Perturbation: x = target * (1 + d) with d ~ Uniform(-0.3, 0.3) in the
  passing direction of the comparator; booleans True with p = 0.8; ratings
  drawn uniformly within 2 notches of the minimum. Seed 20261211.
- Mechanism tags per instrument are assigned by code from the spec
  (k-of-n trigger; non-binding SPT; aligned reading whose target differs
  from the contract threshold = internal target; unaligned reading =
  different figure), not by hand.
- HO06 and HO08 (no observed values) are excluded from V5.
