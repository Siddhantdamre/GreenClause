"""test_compare.py -- checks for eval/compare.py and the demo data (run: python test_compare.py)."""

import json
import sys

from eval import compare
from eval.llm_baseline import questions

failed = 0


def check(cond, msg):
    global failed
    if not cond:
        failed += 1
        print(f"  FAIL: {msg}")


Q = "What percentage of fly ash may replace cement?"
GGBS = "What percentage of GGBS cement replacement is required in structural concrete?"


def llm(clause, quote):
    return json.dumps({"clause": clause, "quote": quote})


# A quote is checked against the named clause, ignoring case and punctuation only.
check(compare.quote_in_clause("30 to 50 percent, by mass", "ggbs"), "real quote accepted")
check(not compare.quote_in_clause("30 to 60 percent by mass", "ggbs"), "altered number rejected")
check(not compare.quote_in_clause("30 to 50 percent by mass", "wue"), "quote from another clause rejected")
check(not compare.quote_in_clause("", "ggbs"), "empty quote rejected")

# Reading raw outputs.
check(compare.read_llm(llm(None, None)) == (None, ""), "null means silence")
check(compare.read_llm(llm("C7", "x"))[0] == "ggbs", "C7 is the GGBS clause")
for bad in ("not json", "[]", llm("C99", "x"), llm("C0", "x"), llm("Section 03", "x"), "{}"):
    got = compare.read_llm(bad)
    check(got == ("invalid", ""), f"unusable output {bad!r}: {got}")

# A real quote that does not answer the question passes the quote check; the word check stops it.
v = compare.verdicts(Q, llm("C7", "30 to 50 percent by mass"))
check(v["LLM"] == v["LLM + quote"] == ("ANSWER", "ggbs"), f"fly ash, quote only: {v}")
check(v["LLM + both"] == ("PARTIAL", "ggbs"), f"fly ash, both checks: {v}")
check(compare.verdicts(GGBS, llm("C7", "30 to 50 percent by mass"))["LLM + both"][0] == "ANSWER", "GGBS question passes both")
check(compare.verdicts(Q, llm("C7", "20 percent"))["LLM + quote"][0] == "PARTIAL", "invented quote is flagged")

# Stored runs cover exactly the question set, and the demo page shows current numbers.
for model, raw in compare.runs().items():
    check(list(raw) == [q for q, *_ in questions()], f"{model}: question set")
with open("docs/data.json", encoding="utf-8") as fh:
    check(json.load(fh) == compare.demo_data(), "docs/data.json is stale: python eval/compare.py --data")
if compare.runs():
    with open("README.md", encoding="utf-8") as fh:
        check(compare.table() in fh.read(), "README table is stale: python eval/compare.py")

print(f"{'all passed' if not failed else str(failed) + ' failed'}")
sys.exit(1 if failed else 0)
