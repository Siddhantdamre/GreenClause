"""
test_grounding.py -- checks for the PARTIAL verdict (run: python test_grounding.py).

A citation is downgraded to PARTIAL when the question asks about something the
cited clause never mentions. These cases pin the behaviour; the measured effect
on 40 harder questions is in eval/results.json (python eval/qa_stress.py).
"""

import sys

from data.spec_documents import SPEC_DOCUMENTS
from qa_engine import TfidfIndex, stem, tokenize

failed = 0


def check(cond, msg):
    global failed
    if not cond:
        failed += 1
        print(f"  FAIL: {msg}")


index = TfidfIndex(SPEC_DOCUMENTS)

# The question the clause answers word for word: full answer.
a = index.query("What percentage of GGBS cement replacement is required in structural concrete?")
check(a.verdict == "ANSWER" and a.doc_id == "ggbs", f"GGBS question: {a.verdict} {a.doc_id}")

# Same vocabulary, different material: TF-IDF alone cites the GGBS clause with confidence.
a = index.query("What percentage of fly ash may replace cement?")
check(a.verdict == "PARTIAL" and a.doc_id == "ggbs", f"fly ash: {a.verdict} {a.doc_id}")
check({"fly", "ash"} <= set(a.unsupported), f"fly ash unsupported terms: {a.unsupported}")
check("fly" in a.reason and "ash" in a.reason, "reason names the missing words")

# PARTIAL still cites (answered=True): the reviewer gets the closest clause plus a warning.
check(a.answered and a.excerpt, "PARTIAL keeps the citation")

# Turning the check off restores the original two-way behaviour.
plain = TfidfIndex(SPEC_DOCUMENTS, grounding_threshold=None)
a = plain.query("What percentage of fly ash may replace cement?")
check(a.verdict == "ANSWER" and a.doc_id == "ggbs", f"grounding off: {a.verdict}")

# Words the corpus never uses carry the most weight, not zero.
check(index._weight("cctv") > index._weight("ups"), "out-of-vocabulary word outweighs a corpus word")

# Silence still wins over PARTIAL for unrelated questions.
a = index.query("Who won the cricket match last night?")
check(a.verdict == "SILENCE" and not a.answered, f"off-topic: {a.verdict}")

# Stemming.
check(stem("batteries") == stem("battery") == "battery", "batteries/battery")
check(stem("tested") == stem("test") == "test", "tested/test")
check(tokenize("The UPS modules") == ["ups", "module"], "tokenize drops stopwords and stems")

print(f"{'all passed' if not failed else str(failed) + ' failed'}")
sys.exit(1 if failed else 0)
