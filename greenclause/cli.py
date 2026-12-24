"""Command line: list, check, reproduce, validate."""
from __future__ import annotations

import argparse
import json
import sys

from . import data, lookup
from .basis import check_with_basis, resolve
from .headline import headline_verdict
from .money import price
from .reproduce import run
from .schema import validate


def _print_verdict(spec: dict, baseline: str | None) -> None:
    v, warnings = check_with_basis(spec, baseline)
    h = headline_verdict(spec)
    print(f"\n{spec['id']}  {spec['issuer']}  ({spec.get('instrument', '')})")
    print("=" * 78)
    for step in v.evidence_chain:
        print(f"[{step['step']}] {step['what']}")
        detail = step["detail"]
        for line in (detail if isinstance(detail, list) else [detail]):
            print(f"    {line}")
        for s in step["sources"]:
            if s.get("quote"):
                print(f"    cite {s['clause']}: \"{s['quote'][:160]}\"")
                if s.get("url"):
                    print(f"         {s['url']}")
    print("-" * 78)
    print(f"VERDICT: {v.verdict}  (direction {v.direction})")
    for w in warnings:
        print(f"WARNING: {w}")
    print(f"Headline reading would say: {h['direction']}")
    gold = (spec.get("gold") or {}).get("verdict")
    if gold:
        print(f"Issuer/verifier gold label: {gold}")
    for n in spec.get("notes", []):
        print(f"note: {n}")


def main(argv=None) -> int:
    try:
        return _run(argv)
    except lookup.SpecNotFound as e:
        print(f"greenclause: {e}", file=sys.stderr)
        return 1


def _run(argv=None) -> int:
    p = argparse.ArgumentParser(prog="greenclause", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list bundled instruments")
    c = sub.add_parser("check", help="check one instrument (bundled id or path to a spec JSON)")
    c.add_argument("target")
    c.add_argument("--baseline", help="baseline version to use (what-if), e.g. original")
    c.add_argument("--json", action="store_true")
    r = sub.add_parser("reproduce", help="reproduce the paper's 26-instrument outcome-blind result")
    r.add_argument("--json", action="store_true")
    pr = sub.add_parser("price", help="verdict as money: cash owed, payee, range, headline error")
    pr.add_argument("target")
    pr.add_argument("--discount", type=float, default=0.03)
    pr.add_argument("--json", action="store_true")
    pf = sub.add_parser("portfolio", help="every bundled bond: verdict, payee, cash owed or at stake, headline error")
    pf.add_argument("--json", action="store_true")
    v = sub.add_parser("validate", help="validate a spec file against the instrument schema")
    v.add_argument("path")
    a = p.parse_args(argv)

    if a.cmd == "list":
        for s in lookup.bundled():
            print(f"{s['id']:5} {s['issuer'][:34]:34} gold={s['gold']['verdict']:10} {s['frame'][:40]}")
        return 0
    if a.cmd == "check":
        spec = lookup.get(a.target)
        versions = sorted({n for s in spec["spts"] for n in s.get("baseline_versions", {})})
        if a.baseline and versions and a.baseline not in versions:
            print(f"greenclause: {spec['id']} has no baseline version '{a.baseline}'. Use one of: {', '.join(versions)}.",
                  file=sys.stderr)
            return 1
        if a.json:
            v, warnings = check_with_basis(spec, a.baseline)
            print(json.dumps({**v.to_dict(), "warnings": warnings}, indent=2, ensure_ascii=False))
        else:
            _print_verdict(spec, a.baseline)
        return 0
    if a.cmd == "reproduce":
        res = run()
        if a.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0
        print(f"{'id':5} {'issuer':32} {'gold':10} {'checker':22} {'headline':10}")
        for row in res["rows"]:
            flag = "" if row["headline_ok"] or row["headline"] == "UNDETERMINABLE" else "  <- headline differs"
            print(f"{row['id']:5} {row['issuer'][:32]:32} {row['gold']:10} {row['checker_label']:22} {row['headline']:10}{flag}")
        print("-" * 78)
        print(f"Checker correct: {res['checker_correct']}/{res['n']}  Wilson 95% {res['checker_wilson']}  "
              f"undeterminable: {', '.join(res['checker_undeterminable'])}")
        print(f"Headline rule correct: {res['headline_correct']}/{res['n']}; differs from outcome on "
              f"{res['headline_differ']}/{res['headline_determinable']} determinable ({', '.join(res['headline_differ_ids'])}), "
              f"Wilson 95% {res['headline_differ_wilson']}")
        print(f"Agreement with the paper's recorded arm verdicts: checker vs field-instructed arm "
              f"{res['matches_paper_B']}/{res['n']}, headline vs headline arm {res['matches_paper_H']}/{res['n']}")
        return 0
    if a.cmd == "price":
        spec = data.with_economics(resolve(lookup.get(a.target))[0])
        p = price(spec, a.discount)
        if a.json:
            print(json.dumps(p.to_dict(), indent=2, ensure_ascii=False))
            return 0
        c = p.cash
        print(f"\n{spec['id']}  {spec['issuer']}  ({spec.get('instrument', '')})")
        print(f"verdict: {p.verdict}   headline reading: {p.headline}")
        print(f"consequence: {c['basis'] or spec['consequence']['description']}  -> paid to {c['payee']}")
        if c["per_100"] is not None:
            print(f"if triggered: {c['per_100']:.4f} per 100 face"
                  + (f", {c['currency']} {c['total']:,.0f} in total" if c["total"] is not None else "")
                  + (f"; PV at {a.discount:.0%}: {c['pv_per_100']:.4f} per 100" if c["pv_per_100"] is not None else ""))
        elif c["per_100_per_year"] is not None:
            print(f"if triggered: {c['per_100_per_year']} per 100 face per year (term not known)")
        if c["if_called_per_100"] is not None:
            print(f"if called at the first call date: {c['if_called_per_100']:.4f} per 100")
        lo, hi = p.owed_total if p.owed_total[1] is not None else p.owed_per_100
        unit = c["currency"] if p.owed_total[1] is not None else "per 100"
        if hi is None:
            print("owed: not computable from the terms on file")
        elif lo == hi:
            print(f"owed under the contract: {unit} {lo:,.2f}")
        else:
            print(f"owed under the contract: between {unit} {lo:,.2f} and {hi:,.2f} ({p.note})")
        if p.headline_error_total:
            print(f"headline reading misassigns: {c['currency']} {p.headline_error_total:,.0f}")
        elif p.headline_error_total_per_year:
            print(f"headline reading misassigns: {c['currency']} {p.headline_error_total_per_year:,.0f} a year")
        if c["missing"]:
            print(f"missing to settle the money: {', '.join(c['missing'])}")
        return 0
    if a.cmd == "portfolio":
        rows = []
        for s0 in data.outcome_blind() + data.case_series():
            p = price(data.with_economics(s0))
            rows.append(p)
        if a.json:
            print(json.dumps([r.to_dict() for r in rows], indent=2, ensure_ascii=False))
            return 0
        print(f"{'id':5} {'verdict':22} {'headline':10} {'payee':12} {'owed':>22} {'headline error':>18}")
        for p in rows:
            cur = p.cash["currency"]
            lo, hi = p.owed_total
            owed = "?" if hi is None else (f"{cur} {lo:,.0f}" if lo == hi else f"{cur} {lo:,.0f}-{hi:,.0f}")
            he = (f"{cur} {p.headline_error_total:,.0f}" if p.headline_error_total
                  else f"{cur} {p.headline_error_total_per_year:,.0f}/yr" if p.headline_error_total_per_year else "")
            print(f"{p.instrument_id:5} {p.verdict:22} {p.headline:10} {p.cash['payee']:12} {owed:>22} {he:>18}")
        print("'?' = cash terms not yet on file (data/economics.json); the verdict still stands.")
        return 0
    if a.cmd == "validate":
        errs = validate(lookup.get(a.path) if a.path.lower().endswith(".json") else data.load_spec(a.path))
        print("valid" if not errs else "\n".join(errs))
        return 1 if errs else 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
