# EXP-2026-12-20-MONEY: how much money can an outsider not verify?

PREREG sha256 b519c7d7… (OpenTimestamps) was committed before the
scorer existed. MANIFEST.sha256 (scorer, money engine, checker,
economics file, frame inputs) was frozen and stamped before the run.
The first run crashed before printing anything on an empty nominal in
the Euronext frame (DEVIATIONS_01); the fix applies the PREREG's own
missing-nominal rule, the manifest was re-frozen, and the second run is
the only one with results. All numbers below are from
`RESULTS_MONEY.json`, written by `score_money.py`.

## Bottom line

- **About three quarters of the money in this list's due SLBs could not
  be verified by an outsider.** Of EUR 14.5bn nominal across 27 due EUR
  bonds on the Euronext SLB list, EUR 10.6bn sits in the 21 bonds whose
  outcome could not be judged from public documents within the search
  budget: **S_w = 73.0%, bootstrap 95% CI 51.9–93.1%**. The CI's lower
  bound is above 50%, so the preregistered headline sentence is allowed,
  only just.
- **H12 holds: size does not buy verifiability.** The count share is
  29 of 37 (78.4%, Wilson 62.8–88.6%). The money share (73.0%) is well
  above the falsification bar (63.4%). Judgeable bonds are, if anything,
  slightly larger (mean log nominal +0.28), but that is noise
  (permutation p = 0.58).
- **That is about EUR 26m a year of coupon nobody outside can check.**
  At the pool's median step-up of 0.25% p.a. (range 0.10–0.375% across
  13 parsed bonds), the unverifiable EUR 10.6bn carries EUR 26.4m a year
  of contingent coupon (EUR 10.6m to 39.6m across that range). This is
  a scale estimate under an assumed rate, not each bond's own term.
- **Not every consequence pays the bondholder.** Across the 38 judged
  bonds, 28 route the consequence to bondholders (74%, CI 58–85%) and 5
  to a third party (13%, CI 6–27%). All 5 third-party cases are in the
  Japan MoE frame (5 of 10 there, 0 of 28 elsewhere). The types were
  seen before the PREREG, so this is descriptive, with no test.
- **Seven triggered consequences, priced.** Legrand EUR 3.5m, L'Oréal
  EUR 3.1m, Eramet EUR 2.5m, BEWI EUR 1.2m, L&Q GBP 2.8m (all to
  bondholders), and Orico JPY 10m + JPY 20m (to a charity, not to
  anyone holding the bonds).
- **What a headline reading gets wrong, in money.** For ANA the
  headline reading assigns a JPY 60m donation the contract does not
  owe (one SPT missed; the clause needs two). For Shui On it assigns a
  0.25% step-up worth USD 1.0m a year on USD 400m that the bond's own
  25%-by-2024 target does not trigger.

## Part A: the Euronext frame, money-weighted

| Set | Bonds | Not judgeable | Count share (Wilson 95%) | EUR bonds with nominal | Money share, EUR only (bootstrap 95%) | Money share, all currencies |
|---|---|---|---|---|---|---|
| Primary (no "likely FUTURE") | 37 | 29 | 78.4% (62.8–88.6) | 27 (EUR 14.5bn) | **73.0% (51.9–93.1)** | 73.5% (53.1–92.4), 34 bonds |
| S1 (all not determined) | 46 | 38 | 82.6% (69.3–90.9) | 32 (EUR 16.4bn) | 76.2% (56.4–93.7) | 79.4% (62.0–94.5), 43 bonds |

Three bonds have no nominal in the frame and are counted but not
weighted: H&M F202 (ISIN not in the frame's rows), Reno de Medici and
twma (no ISIN in the log).

The primary set is smaller than the 47 in FINDINGS Finding 2 for two
declared reasons: 8 bonds whose note reads "likely FUTURE" may not have
reached their test date, and CAP Holding's last status is FUTURE.
Including them (S1) moves every share up, not down, so the primary
choice is the conservative one.

## Part B: who gets paid, and how much

| Payee (from `consequence.type`) | All 38 | Japan MoE frame (10) | Other frames (28) |
|---|---|---|---|
| Bondholders | 28 | 4 | 24 |
| Third party (donation, credits) | 5 | 5 | 0 |
| Either (step-up or donation) | 1 | 1 | 0 |
| Other (mandatory redemption, unspecified) | 4 | 0 | 4 |

Triggered consequences (M4). Cash per 100 of face, undiscounted, and
present value at the step-up start at 0%, 3% and 6%.

| Bond | Payee | Rule | Per 100 | PV 3% | PV 6% | Total |
|---|---|---|---|---|---|---|
| HO01 Legrand | bondholders | 0.125% p.a., 29 May 2025 to 2029 | 0.500 | 0.479 | 0.459 | EUR 3.50m |
| HO02 L&Q | bondholders | 0.125% p.a., 30 Sep 2024 to Mar 2032 | 0.937 | 0.841 | 0.760 | GBP 2.81m |
| HO03 BEWI | bondholders | redemption at 100.75 on 3 Sep 2026 | 0.750 | 0.750 | 0.750 | EUR 1.20m |
| HO11 L'Oréal | bondholders | tiered premium, 2 of 3 SPTs missed | 0.250 | 0.250 | 0.250 | EUR 3.13m |
| F207 Eramet | bondholders | 0.25% p.a., 22 May 2026 to 2028 | 0.500 | 0.493 | 0.486 | EUR 2.50m |
| NF33 Orico 33rd | third party | 0.10% of issue, 29 Sep 2025 | 0.100 | 0.100 | 0.100 | JPY 10m |
| NF40 Orico 35th | third party | 0.10% of issue, 29 Sep 2025 | 0.100 | 0.100 | 0.100 | JPY 20m |

The largest penalty per 100 of face is under one point. The L&Q
step-up is worth almost twice Legrand's per 100 because it runs for 7.5
years from an early start, which is the IFC's point that the penalty
depends on when it starts as much as on its size.

## Threats to validity

- "Not judgeable" means not found within a fixed public-search budget
  (5 or 6 lookups). A trustee, paying agent or paid data feed may hold
  the answer. M1 measures outsider verifiability under that budget, not
  whether the information exists.
- One venue's list, mostly European and EUR; 27 bonds in the primary
  money analysis. The bootstrap CI is wide (51.9–93.1%), and the
  headline sentence clears its bar by 1.9 points.
- M2 applies one assumed rate to every bond. The rate comes from the
  pool, not from these bonds' own terms.
- Cash terms were read through WebFetch summaries for some fields (the
  L'Oréal tiers, the BEWI notional); each source is in
  `data/economics.json`. BEWI's notional is the first-issue amount and
  ignores possible taps. L&Q's payment frequency is not stated; the
  total does not depend on it. Shui On's notional comes from search
  result titles only, so only a yearly figure is reported.
- Part B's payee shares were computed from types the author had seen;
  they describe this case series and give no market rate.
- The L'Oréal gold label is marked unconfirmed in the frozen gold file.

## What this means for a buyer

A bond investor holding this list's due SLBs could check the coupon
it is owed on about a quarter of the money. The rest, roughly EUR 26m a
year of contingent coupon on these bonds alone, depends on documents an
outsider cannot find. GreenClause's contribution is to make that
explicit per bond: the verdict, the cash at stake, who receives it, and
which input is missing when the verdict cannot be settled
(`python -m greenclause price <id>`, `python -m greenclause portfolio`).
