"""Command line: list, check, reproduce, validate."""
from __future__ import annotations

import argparse
import json
import sys

from . import data
from .checker import check
from .headline import headline_verdict
from .reproduce import run
from .schema import validate


def _print_verdict(spec: dict, baseline: str | None) -> None:
    v = check(spec, baseline)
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
    print(f"Headline reading would say: {h['direction']}")
    gold = (spec.get("gold") or {}).get("verdict")
    if gold:
        print(f"Issuer/verifier gold label: {gold}")
    for n in spec.get("notes", []):
        print(f"note: {n}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="greenclause", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list bundled instruments")
    c = sub.add_parser("check", help="check one instrument (bundled id or path to a spec JSON)")
    c.add_argument("target")
    c.add_argument("--baseline", help="baseline version to use (what-if), e.g. original")
    c.add_argument("--json", action="store_true")
    r = sub.add_parser("reproduce", help="reproduce the paper's 26-instrument outcome-blind result")
    r.add_argument("--json", action="store_true")
    v = sub.add_parser("validate", help="validate a spec file against the instrument schema")
    v.add_argument("path")
    a = p.parse_args(argv)

    if a.cmd == "list":
        for s in data.outcome_blind() + data.case_series():
            print(f"{s['id']:5} {s['issuer'][:34]:34} gold={s['gold']['verdict']:10} {s['frame'][:40]}")
        return 0
    if a.cmd == "check":
        spec = data.load_spec(a.target) if a.target.endswith(".json") else data.find(a.target)
        if a.json:
            print(json.dumps(check(spec, a.baseline).to_dict(), indent=2, ensure_ascii=False))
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
    if a.cmd == "validate":
        errs = validate(data.load_spec(a.path))
        print("valid" if not errs else "\n".join(errs))
        return 1 if errs else 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
