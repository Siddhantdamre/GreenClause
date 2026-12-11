"""
eval/qa_stress.py -- measure the Q&A engine on eval/stress_set.py.

    python eval/qa_stress.py                 # print the report
    python eval/qa_stress.py --json out.json # also write the numbers

For each split it reports, at the engine's default settings:
  paraphrase: cited the right clause / cited a wrong clause / flagged / silent
  near-miss and off-topic: silent / flagged / cited (a confident wrong answer)
"flagged" exists only if the engine returns a PARTIAL verdict (a citation the
reviewer is told not to trust as a full answer).

It also sweeps the silence threshold to show whether ANY threshold separates
answerable paraphrases from near-miss questions, and the ROC AUC of the top
retrieval score for that separation.
"""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from data.spec_documents import SPEC_DOCUMENTS  # noqa: E402
from eval.stress_set import NEAR_MISS, OFF_TOPIC, PARAPHRASE, split  # noqa: E402
from qa_engine import TfidfIndex  # noqa: E402


def verdict(ans):
    v = getattr(ans, "verdict", None)
    if v:
        return v
    return "ANSWER" if ans.answered else "SILENCE"


def evaluate(index, part):
    para = split(PARAPHRASE, part)
    near = split(NEAR_MISS, part)
    off = split(OFF_TOPIC, part)
    out = {"paraphrase": {"n": len(para), "correct": 0, "wrong_clause": 0, "flagged": 0, "silent": 0},
           "near_miss": {"n": len(near), "silent": 0, "flagged": 0, "cited": 0},
           "off_topic": {"n": len(off), "silent": 0, "flagged": 0, "cited": 0},
           "confident_wrong": []}
    for q, gold in para:
        a = index.query(q)
        v = verdict(a)
        if v == "SILENCE":
            out["paraphrase"]["silent"] += 1
        elif a.doc_id != gold:
            out["paraphrase"]["wrong_clause"] += 1
            if v == "ANSWER":
                out["confident_wrong"].append({"q": q, "cited": a.doc_id, "gold": gold})
        elif v == "PARTIAL":
            out["paraphrase"]["flagged"] += 1
        else:
            out["paraphrase"]["correct"] += 1
    for name, qs in (("near_miss", near), ("off_topic", off)):
        for q in qs:
            a = index.query(q)
            v = verdict(a)
            key = {"SILENCE": "silent", "PARTIAL": "flagged", "ANSWER": "cited"}[v]
            out[name][key] += 1
            if v == "ANSWER":
                out["confident_wrong"].append({"q": q, "cited": a.doc_id, "gold": None})
    return out


def top_scores(index, qs):
    return [index.query(q).score for q in qs]


def auroc(pos, neg):
    """P(score of a random positive > score of a random negative), ties count half."""
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def threshold_sweep(part):
    rows = []
    for t in [0.0, 0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.40]:
        idx = TfidfIndex(SPEC_DOCUMENTS, silence_threshold=t)
        r = evaluate(idx, part)
        rows.append({"threshold": t,
                     "paraphrase_correct": r["paraphrase"]["correct"] / r["paraphrase"]["n"],
                     "near_miss_cited": r["near_miss"]["cited"] / r["near_miss"]["n"]})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    args = ap.parse_args()
    index = TfidfIndex(SPEC_DOCUMENTS)
    report = {"default_threshold": index.silence_threshold}
    for part in ("dev", "heldout"):
        report[part] = evaluate(index, part)
        report[part]["sweep"] = threshold_sweep(part)
    # Score separation on all questions: correctly retrieved paraphrases vs near-misses.
    base = TfidfIndex(SPEC_DOCUMENTS, silence_threshold=0.0)
    pos = [base.query(q).score for q, gold in PARAPHRASE if base.query(q).doc_id == gold]
    neg = top_scores(base, NEAR_MISS)
    report["auroc_paraphrase_vs_near_miss"] = round(auroc(pos, neg), 3)

    for part in ("dev", "heldout"):
        r = report[part]
        p, nm, ot = r["paraphrase"], r["near_miss"], r["off_topic"]
        print(f"[{part}] paraphrase: {p['correct']}/{p['n']} right clause, {p['flagged']} flagged, "
              f"{p['wrong_clause']} wrong clause, {p['silent']} silent")
        print(f"[{part}] near-miss : {nm['cited']}/{nm['n']} cited with confidence, {nm['flagged']} flagged, {nm['silent']} silent")
        print(f"[{part}] off-topic : {ot['cited']}/{ot['n']} cited with confidence, {ot['flagged']} flagged, {ot['silent']} silent")
    print(f"ROC AUC of top score, correct paraphrase vs near-miss: {report['auroc_paraphrase_vs_near_miss']}")
    print("threshold sweep (dev): " + ", ".join(
        f"t={s['threshold']:.2f}: {s['paraphrase_correct']:.0%} right / {s['near_miss_cited']:.0%} near-miss cited"
        for s in report["dev"]["sweep"]))
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
