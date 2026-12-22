# Can a carbon market prove its own targets were met?

22 December 2026. Rules were frozen and timestamped before scoring:
`PREREG.md` (India) and `PREREG_2_world.md` (other countries). Changes are in
`DEVIATIONS.md`.

## The finding

India's first legally binding carbon targets are mostly smaller than the error
the official audit is allowed to pass. A plant's verifier may give a clean
opinion when misstatements stay within 2% of reported emissions
([BEE procedure v1.0, section 6 clause 12](https://beeindia.gov.in/WriteReadData/RTF1984/RTF-PDF-d9cc8e301df47417_1776057016.pdf), page 30).
Clause 18 then says that with a positive opinion the Bureau "shall deem" all
compliance requirements met.
The median cut required for 2025-26 is 0.86%.

- **232 of the 262 plants with a 2025-26 target (89%)** could have cut nothing
  and still reached the target inside that 2%. For cement it is 127 of 127.
- In tonnes, the audit tolerance is **7.4 Mt CO2, 2.2 times the 3.4 Mt** cut the
  law requires.
- So for those plants a clean verified report cannot, on its own, tell a real
  cut from no cut. This does not say any plant misreported.

## The fix, tested on the same data

Judge the two-year cut instead of the first-year cut. By 2026-27 the share of
plants inside the tolerance falls to **7% (36 of 488)**, and to 0 of 255 in the
draft steel schedule. The alternative is a tighter audit: a tolerance near 0.5%
would put 95% of plants outside it in year one.

`prove.py` applies this to one plant. It answers PROVEN MET, PROVEN MISSED or
CANNOT TELL, and gives the figure a plant must report for its claim to be proof.

## Is it only India?

No, though the evidence is thinner. Eleven programmes were fixed in advance. Both
numbers were found for four, and in all four one year's tightening is within the
audit tolerance for at least one size of plant.

| Programme | One year's tightening | Audit tolerance | Within it? |
|---|---|---|---|
| India CCTS | 0.86% (median, first year) | 2% | Yes |
| [Canada federal OBPS](https://gazette.gc.ca/rp-pr/p2/2023/2023-11-22/html/sor-dors240-eng.html) | 0 to 2% by activity | 5%; 2% from 500 kt | Yes |
| Alberta TIER ([rate](https://www.ieta.org/uploads/wp-content/2025/09/IETA-Business-brief-Alberta-19Sept.pdf), [tolerance](https://open.alberta.ca/dataset/26b45734-4765-41cf-965c-ec945a6e4581/resource/c7aebb2e-b865-4f25-9b09-764f486169f1/download/epa-tier-standard-validation-verification-and-audit-version-5-2.pdf)) | 2% | 5%; 2% from 500 kt | Yes |
| EU ETS ([rate](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A52025DC0735), [tolerance](https://www.legislation.gov.uk/eur/2018/2067/article/23/data.pdf)) | Cap 4.3%; benchmarks 0.3 to 2.5% | 5%; 2% for the largest | Yes for small and mid-size plants |

Incomplete: Australia (4.9% a year, but its audit rule sets no number),
California (5% tolerance, yearly decline not found), UK (same tolerance rule,
yearly decline not found), China, Korea, CORSIA and New Zealand (tolerance not
found). The EU caps total emissions, so an error there costs allowances in
proportion instead of flipping a pass or fail. The gap matters most in intensity
schemes like those of India and Canada.

**The general rule: a climate promise can be proven only if the promised change
is bigger than the error its audit allows.** It needs two numbers, so it can be
applied to any country's scheme, a company target or a sustainability-linked bond.

## Preregistered tests

| Test | Result | Verdict |
|---|---|---|
| H1: over half of unseen plants inside the tolerance | 14 of 14 in force (CI 78 to 100%); 173 of 175 as first notified | Supported, but a weak test |
| H2: under 25% inside by 2026-27 | 11 of 208 (5%, CI 3.0 to 9.2%) | Supported; this is the strong held-out test |
| H3: tolerance exceeds the required cut in tonnes | 0.41 Mt against 0.10 Mt, unseen in-force plants | Supported |
| W1: at least half of programmes affected | 4 of 4 with both numbers; 7 incomplete | Supported, not blind |

H1 is weak because the unseen targets were pro-rated to three months, which
makes them small by design. The 89% comes mainly from 248 plants whose cuts were
already known before the rule was written. It is a full count of the plants with
a target, not a prediction.

## Attempts to break it

- **Tolerance of 1%:** still 161 of 262 (61%).
- **Rounding of the printed figures:** moves the count only between 231 and 234.
- **Random error instead of worst case:** if errors are random with a 1%
  standard deviation, a do-nothing plant passes 18% of the time on average.
- **Plants with no required cut:** 8 of the 232. Without them it is 224 of 254 (88%).

## What could still overturn it

- The tolerance is what an auditor may accept, not how wrong reports are. Known
  errors should be corrected even when small, and an error shared with the
  baseline can cancel.
- Section 7 clause 3 gives the Bureau an optional second check, which must find
  that errors do not affect the result achieved. Where it is used, it closes the
  gap for that plant. It starts only on a complaint or by the Bureau's choice.
- All 488 baselines and 2025-26 targets were checked against the official gazette
  files. One differs, by a decimal point misprinted in the gazette
  (TXTOE127MH, .94244 for 9.4244); it has no 2025-26 target in force.
- The September 2026 notification, G.S.R. 794(E), was not opened. The removal of
  2025-26 targets and the refinery 2026-27 targets come from secondary sites, and
  the textile 2026-27 targets are the January ones.
- The foreign rules were read through a web reader, not from the original files.
- No earlier publication of this comparison turned up in the searches. That is
  not proof that none exists.
- Tonnes use baseline-year output.
