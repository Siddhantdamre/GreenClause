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

No, but it is not everywhere either. Eleven programmes were fixed in advance.
Both numbers were found for six where the measure applies. **Four of the six have
the gap** for at least one size of plant. The UK and California do not, because
their caps fall faster than their audit tolerance.

| Programme | One year's tightening | Audit tolerance | Within it? |
|---|---|---|---|
| India CCTS | 0.86% (median, first year) | 2% | Yes |
| [Canada federal OBPS](https://gazette.gc.ca/rp-pr/p2/2023/2023-11-22/html/sor-dors240-eng.html) | 0 to 2% by activity | 5%; 2% from 500 kt | Yes |
| Alberta TIER ([rate](https://www.ieta.org/uploads/wp-content/2025/09/IETA-Business-brief-Alberta-19Sept.pdf), [tolerance](https://open.alberta.ca/dataset/26b45734-4765-41cf-965c-ec945a6e4581/resource/c7aebb2e-b865-4f25-9b09-764f486169f1/download/epa-tier-standard-validation-verification-and-audit-version-5-2.pdf)) | 2% | 5%; 2% from 500 kt | Yes |
| EU ETS ([rate](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A52025DC0735), [tolerance](https://www.legislation.gov.uk/eur/2018/2067/article/23/data.pdf)) | Cap 4.3%; benchmarks 0.3 to 2.5% | 5%; 2% for the largest | Yes for small and mid-size plants |
| California (17 CCR 95102 and budget table) | 5.3% (2026 to 2027); about 11% after the 2026 amendments | 5% | No |
| UK ETS (tolerance as EU, Article 23) | about 9% a year (average 2026 to 2030) | 5%; 2% for the largest | No |

- **Does not fit:** CORSIA (aviation). Tolerance is 5%, or 2% above 500 kt (UK SI
  2021/534, Schedule 6), but its baseline is fixed at 85% of 2019, so there is no
  yearly tightening to compare. Counting it as zero would make the score 5 of 7.
- **Missing after two searches:** Australia (4.9% a year; its audit rule gives no
  percentage), China (power benchmarks fall about 0.1 to 1.0%; no tolerance
  found), Korea and New Zealand (neither number confirmed). If none of these four
  had the gap, the score would be 4 of 10 and prediction W1 would fail.
- **Pattern, seen afterwards:** the schemes that set a target per unit of output
  (India, Canada, Alberta) all have the gap. Of the three with a total cap only
  the EU does, and there an error costs allowances in proportion instead of
  flipping a pass or fail. The gap is a problem of intensity schemes.

The numbers are in `data/world_programmes.csv`. The California amendment and the
UK yearly rate come from secondary or averaged figures.

**The general rule: a climate promise can be proven only if the promised change
is bigger than the error its audit allows.** It needs two numbers, so it can be
applied to any country's scheme, a company target or a sustainability-linked bond.

## Preregistered tests

| Test | Result | Verdict |
|---|---|---|
| H1: over half of unseen plants inside the tolerance | 14 of 14 in force (CI 78 to 100%); 173 of 175 as first notified | Supported, but a weak test |
| H2: under 25% inside by 2026-27 | 11 of 208 (5%, CI 3.0 to 9.2%) | Supported; this is the strong held-out test |
| H3: tolerance exceeds the required cut in tonnes | 0.41 Mt against 0.10 Mt, unseen in-force plants | Supported |
| W1: at least half of programmes affected | 4 of 6 with both numbers (5 of 7 with CORSIA); 4 missing | Supported so far, not blind; the missing four could overturn it |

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

## What is new and what is not

**The general idea is not new.** Jonas, Nilsson and colleagues at IIASA asked in
the 2000s whether countries' Kyoto cuts were larger than the uncertainty of their
inventories. They called the point where the change outgrows the uncertainty the
"verification time"
([Jonas et al. 2009](https://rcin.org.pl/ibsys//Content/109533/PDF/RB-2009-34.pdf);
Jonas and Nilsson 2007, doi:10.1007/s11267-006-9113-7, cited from that report and
not opened). [Dineen, Lupton and Allen 2026](https://www.emerald.com/sampj/article/17/7/26/1357587/Firms-largely-ignore-uncertainty-when-disclosing)
note that small yearly cuts claimed by firms may sit inside unreported uncertainty.

**In energy efficiency it is already a working rule.** The IPMVP protocol asks for
savings of at least twice their standard error
([NSW guide, section 1.2.6](https://www.energy.nsw.gov.au/sites/default/files/2023-09/Measurement_and_Verification_Guide_Module2_Aug_2023.pdf)).

**What appears to be new** is the use of the *legal audit tolerance* instead of
scientific uncertainty, plant by plant, in a market with binding targets, plus a
tool that gives the figure a plant must report. The searches found no earlier
work doing this. That is not proof that none exists.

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
- The September 2026 notification,
  [G.S.R. 794(E)](https://egazette.gov.in/WriteReadData/2026/276352.pdf), was read
  on the gazette site through a web reader, not from a downloaded file. It
  confirms that no refinery or textile plant has a 2025-26 target. It changes one
  textile 2026-27 target (TXTOE095DN, 0.2409 to 0.3658); no share changed.
- The foreign rules were read through a web reader, not from the original files.
- Tonnes use baseline-year output.

## Similar tools

Searched on 22 December 2026, after the checker was built. Close relatives exist:

- [Ekodama's soil-carbon calculator](https://www.ekodama.pro/insights/soil-carbon-detection-limits)
  is the closest. It compares a claimed gain with the minimum detectable
  difference and gives the years or samples needed to clear it.
- [US EPA Tech Note 7](https://www.epa.gov/sites/default/files/2016-05/documents/tech_notes_7_dec_2013_mdc.pdf)
  sets out "minimum detectable change" for water monitoring, and asks whether a
  plan can detect the change expected. It gives formulas, not a tool.
- [Seqana's calculator](https://www.seqana.com/resources/mdd-sample-size-calculator)
  gives the soil samples needed for a chosen detectable difference.
- Energy-savings software reports the uncertainty of savings
  ([nmecr](https://rdrr.io/github/kW-Labs/nmecr/man/calculate_savings_and_uncertainty.html), seen in search results only).

All of these start from sampling or model noise. None found starts from the
error an audit rule allows, or works across fields. So the checker is a new
combination of known parts, not a new kind of calculator. The search was in
English, through a search engine, and could have missed tools.

A public checker built from this rule is in `promise_check/index.html`. The test
of that rule outside carbon markets is in `REPORT_3_other_domains.md`.
