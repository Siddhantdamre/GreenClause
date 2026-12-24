# GreenClause

**Checks a sustainability-linked bond against its own contract, and shows the clause behind every verdict.**

Sustainability-linked bonds (SLBs) tie the coupon to a target: miss the Sustainability Performance Target (SPT) and the issuer pays more, usually a 25bp step-up. Whether a target was "missed" is usually read off the issuer's headline figure. But the bond's own defined terms decide the answer: which target binds, which baseline version, which measurement window, and how many misses it takes before anything is owed. GreenClause encodes those terms and computes a verdict from them, with an evidence chain that cites each clause.

![Demo: the ANA Holdings bond, one of four targets missed, no consequence](docs/demo_screenshot.png)

## Results

On the 26 bonds drawn *outcome-blind* from two pre-specified lists (the paper's Section 6.10), with outcomes hidden until scoring:

| | Result | Wilson 95% |
|---|---|---|
| Contract-bound verdict matches the issuer/verifier outcome | **24 / 26** (92.3%) | 75.9–97.9% |
| Undeterminable (no bond terms or report could be found) | 2 (HO06 BTS, HO08 Shenzhen Airport) | |
| Headline reading differs from the outcome | **2 / 24** determinable (8.3%) | 2.3–25.8% |
| Bonds where a consequence was actually triggered | 6 | |
| Model calls or API keys needed for a verdict | 0 | |

The two headline errors are the two mechanisms the method was built for:

- **ANA Holdings (NF05), consequence aggregation.** One of four SPTs (MSCI index membership) was missed at 31 March 2023. The bond's donation applies only if *two or more* are missed. A headline reader sees a miss and calls a breach; the contract says nothing is owed.
- **Shui On Land (HO15), which target binds.** The report prints a 2030 science-based target (62.4%) next to the 51.3% reduction achieved. The bond's SPT was 25% by 2024, which was met.

`python -m greenclause reproduce` re-runs this table, and the tests check it row by row against the frozen gold and results files (byte-identical copies in `data/frozen/`, SHA-256 verified).

> Scope: these are the paper's numbers, reproduced by the checker from specs encoded from the field-instructed extraction arm. They are a consistency check on a case series, not a measured market rate or a claim about automated extraction. See [Limits](#limits).

## What the verdict is worth: money, payee, and what an outsider cannot check

`python -m greenclause price <id>` turns a verdict into cash: what the consequence pays per 100 of face and in total, when, to whom (bondholders or a third party), its present value, and, when the public record cannot settle the verdict, the range from nothing to the full amount, with the missing inputs named. `python -m greenclause portfolio` does it for every bundled bond. Cash terms live in `data/economics.json`, each field with its quote and source.

A preregistered study ([experiments/2026_12_20_money/REPORT.md](experiments/2026_12_20_money/REPORT.md)) asked the buyer's question on the Euronext SLB list:

| | Result |
|---|---|
| Due EUR nominal an outsider could not verify within the search budget | **EUR 10.6bn of 14.5bn, 73.0%** (bootstrap 95% CI 51.9–93.1%) |
| Same, counting bonds | 29 of 37, 78.4% (Wilson 62.8–88.6%); larger bonds are not more verifiable (p = 0.58) |
| Annual contingent coupon on the unverifiable bonds | about EUR 26m at the pool's median 0.25% step-up (EUR 11–40m across 0.10–0.375%) |
| Judged bonds whose consequence goes to a third party, not bondholders | 5 of 38, all in the Japan MoE frame |
| Headline-reading error, priced | ANA: a JPY 60m donation the contract does not owe; Shui On: a USD 1.0m/yr step-up not triggered |

The CI is wide and one venue's list is not the market; the threats are in the report.

## Quick start

Python 3.10+, standard library only.

```bash
git clone https://github.com/Siddhantdamre/greenclause && cd greenclause
python -m greenclause reproduce          # the 26-bond table above
python -m greenclause check NF05         # ANA: verdict with clause-cited evidence chain
python -m greenclause check CS07 --baseline original   # Nokian what-if: baseline version flips SPT2
python -m greenclause price NF05         # the same verdict in money: JPY 60m the headline reading misassigns
python -m greenclause portfolio          # every bundled bond: verdict, payee, cash owed
python -m greenclause list
python -m pytest -q                      # or: python -m unittest discover tests
```

Open `demo/index.html` in a browser for the interactive demo (no server, no network). Pick a bond, change a reported figure or the trigger rule, and watch the verdict and the evidence chain update.

Example output (abridged):

```
NF05  ANA Holdings  (ANA Holdings 42nd bond (SLB) 2021-06, JPY20bn)
[3] Observed figure against each SPT
    SPT1: MET   SPT2: MET   SPT3: MISSED (report: ×)   SPT4: MET (rating A >= A-)
[4] Consequence aggregation
    rule: 2 or more of 4 binding SPTs missed; missed 1; trigger not satisfied: no consequence.
    cite consequence (F5): "2項目以上が未達成の場合 ... 社債発行額の0.1% × 3年 ..."
VERDICT: MISSED_NO_CONSEQUENCE  (direction COMPLIANT)
Headline reading would say: BREACH
```

## How it works

![Architecture](docs/architecture.png)

1. **Instrument spec.** Each bond is a JSON file (`greenclause/instrument.schema.json`) holding the five fields the paper's field list requires: F1 defined term of each KPI, F2 observation window, F3 the binding threshold, F4 baseline value and version (with restatement), F5 the consequence and its aggregation rule, plus the observed figure. Each field keeps its verbatim quote and source URL.
2. **Checker** (`greenclause/checker.py`). Evaluates each SPT (threshold, percentage reduction from a named baseline version, boolean, or rating scale), then applies the contract's trigger rule (any miss, k-of-n, all) with three-valued logic, so a missing value only makes the verdict undeterminable when it could change the outcome.
3. **Verdict.** `MET`, `MISSED_NO_CONSEQUENCE`, `CONSEQUENCE_TRIGGERED` or `UNDETERMINABLE`, with a four-step evidence chain (defined term, window and baseline, observed figure, consequence) citing the clause at each step.
4. **Accounting basis** (`greenclause/basis.py`). A Scope 2 target can be met on the market-based figure and missed on the location-based one. If a spec records both readings and the contract names neither, the tool declines and shows both margins. If a Scope 2 spec records no basis, the verdict stands with a warning. Try `python -m greenclause check CS08` (Worley).
5. **Headline reader** (`greenclause/headline.py`). The comparison baseline: the paper's frozen rule R1–R6 (issuer's figure vs the target printed next to it, any miss is a breach, contract structure ignored).
6. **Optional extraction hook** (`greenclause/extract.py`). Pass any `complete(prompt) -> str` function to draft a spec from document text; the result is schema-validated and flagged for human review. The core never calls a model.

The demo page runs a JavaScript port of the same checker; `tests/test_js_parity.py` runs it under Node and checks it agrees with Python on every bundled bond.

## Repository layout

```
greenclause/        checker, headline reader, schema, stats, CLI, optional extraction hook
data/outcome_blind/ 26 instrument specs (16 AFII 2024 frame, 10 Japan MoE frame)
data/case_series/   Nokian Tyres worked case (baseline-version mechanism)
data/worked/        Worley worked case (unstated Scope 2 basis); not part of any reported count
data/frozen/        byte-identical gold, results and analysis files from the paper, with SHA256SUMS
demo/               template.html + checker.js -> index.html (built by scripts/build_demo.py)
tests/              paper reproduction, worked cases, engine units, JS parity
docs/               architecture diagram, case study, walkthrough
prototype_datacentre_2026_07/  the earlier data-centre EPC build this project grew from
```

## Where it came from

GreenClause started in July 2026 as a data-centre EPC submittal checker (kept in `prototype_datacentre_2026_07/`). The core question stayed the same: do reported figures match the binding text's own definitions? It moved to sustainability-linked bonds because there both the binding covenant and the reported outcome are public, and the consequence is priced.

## Limits

- The checker is deterministic, so its agreement with the outcomes depends on the specs being right. The specs were encoded from the paper's field-instructed extraction arm, which used the issuer's outcome statement on some rows; agreement with that arm is 26/26 by design.
- 26 bonds from two lists is a case series. No prevalence or market rate follows from it.
- Gold labels come from issuer or verifier statements; four held-out golds are marked unconfirmed in the frozen file.
- 7 of the 26 outcome-blind specs, and 13 of the 37 pooled ones, cover Scope 2 without recording which accounting basis the contract uses. They now print a warning; their contracts have not been re-read for it.
- The basis rule was added on 24 December 2026, after the results were known. The reported results are the frozen checker's (35/37 against 33/37). With the rule and both Worley readings, the tool is right on 34, declines 3 and is wrong on none (`experiments/2026_12_24_basis/`).
- Some inputs carry caveats recorded in each spec's `notes` (for example Okamura's binding SPT is inferred; Huhtamaki's 40% figure does not state its scope).
- For Nokian Tyres the paper states that the original-baseline outcome cannot be computed on a comparable basis; the `--baseline original` run illustrates the mechanism only.
- Not investment, legal or assurance advice.

## Paper

S. Damre, D. Sharma, U. G. *Checking Sustainability-Linked Covenants Against Their Own Defined Terms.* Manuscript in preparation for *Artificial Intelligence and Law*, 2027. SRM Institute of Science and Technology, major project 21CSP401L/402L. A frozen register of 18 Japanese SLBs with predictions made before their outcomes existed is timestamped on the Bitcoin blockchain via OpenTimestamps (11 December 2026); it is not part of this repository.
