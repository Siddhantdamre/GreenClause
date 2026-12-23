"""
eval/compare.py -- word check vs. local LLM on the same 50 questions.

    python eval/compare.py            # Markdown tables
    python eval/compare.py --data     # also rewrite docs/data.json for the demo page

Verdicts, all computed here from stored raw outputs (eval/llm_*.json):
  word check   qa_engine.py at its default settings
  LLM          names a clause and gives a quote; no clause means silence
  LLM + quote  the same, but the quote must occur in the named clause, else the
               answer is flagged
  LLM + both   ...and the word check must also accept that clause for the question

A confident wrong answer is a citation shown without a warning that is either
the wrong clause or an answer to a question no clause answers. Standard library only.
"""

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.spec_documents import SPEC_DOCUMENTS  # noqa: E402
from eval.llm_baseline import questions  # noqa: E402
from qa_engine import TfidfIndex  # noqa: E402

INDEX = TfidfIndex(SPEC_DOCUMENTS)


def norm(text):
    return " ".join(re.findall(r"[a-z0-9.%]+", text.lower())).replace(". ", " ").rstrip(".")


def read_llm(raw):
    """(doc_id or None, quote) from a raw model output; ("invalid", "") if it is unusable."""
    try:
        got = json.loads(raw)
        clause, quote = got["clause"], got.get("quote") or ""
        if clause is None:
            return None, ""
        return SPEC_DOCUMENTS[int(re.fullmatch(r"\[?C([1-9]\d*)\]?", str(clause).strip()).group(1)) - 1].doc_id, str(quote)
    except (ValueError, KeyError, TypeError, AttributeError, IndexError):
        return "invalid", ""


def quote_in_clause(quote, doc_id):
    d = INDEX.documents[doc_id]
    return bool(norm(quote)) and norm(quote) in norm(d.title + " " + d.text)


def verdicts(question, raw):
    """{policy: (verdict, doc_id)} for one question."""
    a = INDEX.query(question)
    out = {"word check": (a.verdict, a.doc_id)}
    if raw is None:
        return out
    doc, quote = read_llm(raw)
    if doc in (None, "invalid"):
        v = ("SILENCE", None) if doc is None else ("PARTIAL", None)
        return {**out, "LLM": v, "LLM + quote": v, "LLM + both": v}
    quoted = "ANSWER" if quote_in_clause(quote, doc) else "PARTIAL"
    grounded = INDEX.unsupported_terms(question, doc)[1] < INDEX.grounding_threshold
    out["LLM"] = ("ANSWER", doc)
    out["LLM + quote"] = (quoted, doc)
    out["LLM + both"] = (quoted if grounded else "PARTIAL", doc)
    return out


def tally(rows, policy):
    """rows: [(question, group, gold, split, verdicts)]"""
    t = {"right": 0, "right_flagged": 0, "answerable": 0, "wrong": 0, "unanswerable_stated": 0, "unanswerable": 0}
    for _, _, gold, _, v in rows:
        verdict, doc = v[policy]
        if gold is None:
            t["unanswerable"] += 1
            t["unanswerable_stated"] += verdict == "ANSWER"
        else:
            t["answerable"] += 1
            t["right"] += verdict == "ANSWER" and doc == gold
            t["right_flagged"] += verdict == "PARTIAL" and doc == gold
        t["wrong"] += verdict == "ANSWER" and doc != gold
    return t


def runs():
    found = {}
    for p in sorted((ROOT / "eval").glob("llm_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        found[d["model"]] = {a["q"]: a["raw"] for a in d["answers"]}
    return found


def table(split=None):
    lines = ["| Policy | Right clause, no warning | Right clause, flagged | Confident wrong answers |", "|---|--:|--:|--:|"]
    base = [(q, g, gold, s, verdicts(q, None)) for q, g, gold, s in questions() if split in (None, s)]

    def add(name, rows, policy):
        t = tally(rows, policy)
        lines.append(f"| {name} | {t['right']}/{t['answerable']} | {t['right_flagged']}/{t['answerable']} "
                     f"| {t['wrong']}/{t['answerable'] + t['unanswerable']} |")
    add("Word check (no model)", base, "word check")
    for model, raw in runs().items():
        rows = [(q, g, gold, s, verdicts(q, raw[q])) for q, g, gold, s in questions() if split in (None, s)]
        for policy in ("LLM", "LLM + quote", "LLM + both"):
            add(policy.replace("LLM", model), rows, policy)
    return "\n".join(lines)


def demo_data():
    # 12 decimals: sum() of floats differs in the last digit between Python 3.10 and 3.12.
    llm = runs()
    rows = []
    for q, group, gold, split in questions():
        a = INDEX.query(q)
        rows.append({"q": q, "group": group, "gold": gold, "split": split,
                     "engine": {"verdict": a.verdict, "doc": a.doc_id, "score": round(a.score, 12), "missing": list(a.unsupported)},
                     "llm": {m: dict(zip(("doc", "quote"), read_llm(raw[q]))) | {"verdict": verdicts(q, raw[q])["LLM + quote"][0]}
                             for m, raw in llm.items()}})
    return {"documents": [{"id": d.doc_id, "title": d.title, "text": d.text} for d in SPEC_DOCUMENTS], "questions": rows}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", action="store_true")
    if ap.parse_args().data:
        (ROOT / "docs" / "data.json").write_text(json.dumps(demo_data(), indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Held-out half (25 questions)\n\n" + table("heldout") + "\n\nAll 50 questions\n\n" + table())
