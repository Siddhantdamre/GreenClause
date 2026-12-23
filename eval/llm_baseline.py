"""
eval/llm_baseline.py -- the same 50 questions, answered by a local LLM.

    ollama pull qwen2.5:7b
    python eval/llm_baseline.py --model qwen2.5:7b     # writes eval/llm_<model>.json
    python eval/compare.py                             # the comparison table

The model gets an easier job than the TF-IDF engine: all ten clauses are in the
prompt, so it cannot miss the right one through retrieval. It must name a clause
and copy the words that state the answer, or return null. The prompt says that
many questions have no answer. It was written once and not tuned on either half
of the question set.

Greedy decoding, standard library only. Raw outputs are stored, and every
verdict is computed from them in compare.py.
"""

import argparse
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.spec_documents import SPEC_DOCUMENTS  # noqa: E402
from eval.stress_set import NEAR_MISS, OFF_TOPIC, PARAPHRASE  # noqa: E402

OPTIONS = {"temperature": 0, "seed": 17, "num_predict": 120, "num_ctx": 2048}
SYSTEM = (
    "You answer questions about a construction specification, using only the clauses below.\n\n"
    + "\n\n".join(f"[C{i + 1}] {d.title}\n{d.text}" for i, d in enumerate(SPEC_DOCUMENTS))
    + "\n\nMany questions cannot be answered from these clauses. A clause can cover the topic without "
      "stating what was asked; that is not an answer.\n"
      "Return JSON only: {\"clause\": \"C1\", \"quote\": \"the exact words copied from that clause that state the answer\"}\n"
      "If no clause states the answer, return {\"clause\": null, \"quote\": null}."
)


def questions():
    """(question, group, gold doc_id or None, split), in a fixed order."""
    rows = [(q, "paraphrase", gold) for q, gold in PARAPHRASE]
    rows += [(q, "near_miss", None) for q in NEAR_MISS] + [(q, "off_topic", None) for q in OFF_TOPIC]
    seen = {}
    out = []
    for q, group, gold in rows:
        i = seen.get(group, 0)
        seen[group] = i + 1
        out.append((q, group, gold, "dev" if i % 2 == 0 else "heldout"))
    return out


def call(host, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(host + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.loads(resp.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--host", default="http://localhost:11434")
    args = ap.parse_args()
    entry = next((m for m in call(args.host, "/api/tags")["models"] if m["name"] == args.model), None)
    if entry is None:
        raise SystemExit(f"{args.model} is not installed. Run: ollama pull {args.model}")
    answers = []
    for q, *_ in questions():
        resp = call(args.host, "/api/chat", {
            "model": args.model, "stream": False, "format": "json", "keep_alive": "5m", "options": OPTIONS,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}],
        })
        answers.append({"q": q, "raw": resp["message"]["content"].strip()})
    out = ROOT / "eval" / f"llm_{re.sub(r'[^A-Za-z0-9.]+', '-', args.model)}.json"
    out.write_text(json.dumps({
        "model": args.model, "quantization": entry["details"].get("quantization_level"),
        "ollama_digest": entry["digest"], "ollama_version": call(args.host, "/api/version")["version"],
        "options": OPTIONS, "answers": answers,
    }, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out.name}")


if __name__ == "__main__":
    main()
