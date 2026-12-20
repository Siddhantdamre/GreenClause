# Who would pay for GreenClause, and for what

A one-page case, grounded in what the repository has measured. Every
number is from `experiments/2026_12_20_money/REPORT.md` or the earlier
reports, unless a source is linked.

## The problem buyers have

Sustainability-linked bonds (SLBs) pay a penalty, usually a coupon
step-up, when the issuer misses its target. More than 250 SLBs faced a
target date in 2025 alone, against about 24 the year before
([Bloomberg Tax, citing the Anthropocene Fixed Income Institute](https://news.bloombergtax.com/financial-accounting/hundreds-of-companies-have-to-meet-esg-goals-this-year-or-pay-up)).
Investors learn the outcome from the issuer, and the data vendors' feeds
lag, which can cause a second repricing
([IPE](https://www.ipe.com/news/missed-slb-targets-offers-investors-reality-check-on-transition/10133116.article)).
Penalties often start late in a bond's life, and callable SLBs usually
have a first call within six months of the target date
([IFC](https://www.ifc.org/en/insights-reports/2023/making-sustainability-linked-bonds-more-impactful)).

What GreenClause measured adds three facts a buyer cannot get today:

1. **Most of the money cannot be checked from outside.** On the
   Euronext SLB list, 73% of due EUR nominal (EUR 10.6bn of 14.5bn,
   CI 52–93%) sits in bonds whose outcome an informed outsider could
   not find. Bigger issues are no more checkable.
2. **The headline is wrong in the cases that matter, and the error has
   a price.** ANA: a JPY 60m donation the contract does not owe. Shui
   On: a USD 1.0m-a-year step-up that its own target does not trigger.
   Worley: the verdict flips on an accounting basis the framework never
   names.
3. **The penalty does not always reach the investor.** 5 of 38 judged
   bonds (all Japanese) pay a charity or buy credits instead.

## Who pays, and for what

| Buyer | The question they pay to answer | What GreenClause gives today |
|---|---|---|
| Fixed-income PMs and analysts holding SLBs | Am I owed a step-up, how much, and when? Is the price right before the vendor feed updates? | Per-bond verdict, cash per 100 and in total, payee, PV, clause citations (`price`, `portfolio`) |
| Trustees, paying agents, fund administrators | Has a Step-Up Event occurred under the terms, and is the evidence on file? | The four-step evidence chain, and the list of inputs still missing |
| Second-party-opinion and verification firms | Are the reported figures consistent with the bond's own defined terms (baseline version, window, k-of-n)? | A checker that refuses to guess, with metamorphic tests (48k variants, 0 violations) |
| ESG data vendors | Outcome fields for every SLB, with provenance | A schema with a quote and URL per field, and a transparency flag per bond |
| Issuers' treasury teams | Will we trigger, and what will it cost? | Margin to the target and the cash at stake |

## What is not proven yet

- The extraction is manual. The specs were encoded by hand from public
  documents; there is no automated reading of prospectuses (no model
  key, by design). Scale needs either that or a data partnership.
- The money study is one venue's list and 27 bonds in its primary
  analysis; the CI is wide.
- Checker vs headline accuracy is not significant (pooled 35 vs 33 of
  37, p = 0.5): the value is in the few structured cases and in pricing
  the error, not in a better hit rate on plain bonds.
- No price data: whether markets misprice the unverifiable bonds is
  untested.

## The next three steps that would make it sellable

1. **Forward register as a track record.** The 18 Japanese SLBs whose
   predictions were timestamped on 11 Dec 2026 resolve from 31 Dec 2026
   onward. Scoring them in public is the proof a buyer asks for.
2. **Price test.** With bond prices around outcome announcements (a
   TRACE or vendor feed), test whether bonds the checker settles early
   reprice later, which is the buyer's money question.
3. **Pilot with one holder.** Run `portfolio` on one fund's SLB
   holdings and report the cash at stake and the unverifiable share.
