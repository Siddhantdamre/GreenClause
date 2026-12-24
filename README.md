# GreenClause

**Ask a construction specification a question. Get the exact lines on the page, or an honest "it doesn't seem to say".**

**[Open it](https://siddhantdamre.github.io/GreenClause/)** and drop in your own PDF. The file is read in your browser and never uploaded.

- **Reads real documents.** A 659-page tender opens in about 8 seconds on a laptop and becomes 780 numbered clauses.
- **Shows its evidence.** Every answer comes with its clause number, page and highlighted lines.
- **Warns when the document itself is unfinished.** Real specifications are full of values nobody has chosen, like `[75][65][_____] dB`, and notes meant only for the designer. A plain search presents both as requirements. GreenClause labels them, and lists every undecided value so it can be fixed.
- **Drafts the formal question (RFI)** when the answer is missing or undecided.

## Results on real specifications

24 real US government specifications, 14,780 passages. Weights and limits were chosen on 12 of them. These are the results on the other 12, against this project's first engine:

| Held-out specifications | First engine | Now |
|---|--:|--:|
| **Questions in site language (29)** | | |
| Right clause ranked first | 4 | **14** |
| Right clause in the first five | not measured | **21** |
| Says it has the answer | 0 | 2 (1 wrong) |
| **Questions written by a language model (111)** | | |
| Right clause ranked first | 60 | **96** |
| Right clause in the first five | not measured | **110** |
| Says it has the answer, right clause | 39 | **68** |
| Says it has the answer, different clause | 9 | 10 (5 of them do not answer the question) |
| Still claims an answer after the right clause is deleted | 12 | 19 (at least 7 do answer it) |
| Stays silent when asked about the wrong specification | 0 | **88** |

**Site language is the honest test, and it is not solved.** "Can we rest the barrow planks on the rebar?" shares no key word with "Do not support runways on reinforcement". On such questions the right clause comes first about half the time, and the page nearly always says "this may not answer it" instead of claiming an answer. Read the first five clauses.

The site-language questions were written by the AI assistant that helped build this, from randomly drawn clauses. The others were written by Qwen2.5 7B and share more words with the clause, which makes them easier. The same assistant judged by reading whether a different clause also answered. The held-out questions were scored more than once during development, and early failures on the three sample documents, all held-out specifications, prompted the search by meaning. Full output: [`eval/real_results.txt`](eval/real_results.txt).

## How it works

1. **Read** ([`docs/spec.mjs`](docs/spec.mjs)). PDF text becomes numbered clauses and paragraphs with their position on the page. On the 24 US specifications, every heading in the contents lists is found, with none added.
2. **Find** ([`docs/search.mjs`](docs/search.mjs)). Word search, plus a small model that matches by meaning, picks about 30 passages.
3. **Judge** ([`docs/answer.mjs`](docs/answer.mjs)). A second model scores whether each passage is about the question. A third looks for the exact words that answer it, or reports none.
4. **Decide.** The scores are combined into one of five verdicts: answered, not decided yet, only a designer's note, may not answer it, doesn't seem to say.

The models total about 130 MB, download once, and run on your own computer. If they cannot load, the page falls back to word search and says so.

```bash
npm ci
python -m http.server -d docs 8000     # the app, at http://localhost:8000
npm test
node specs/fetch.mjs                   # download the 24 test specifications
node eval/real.mjs score               # run every question (about an hour on a laptop)
node eval/real.mjs report              # the tables above
```

## Limits

- **Scans do not work.** The page says so and asks for a text version.
- **Tables are read as plain lines**, so a value can be separated from its column heading.
- **Other layouts are less tested.** Indian tenders and US city and university specifications were checked by eye, not scored.
- **It cites; it does not interpret.** Read the clause before you build to it.

The specifications are [Unified Facilities Guide Specifications](https://www.wbdg.org/dod/ufgs), which their publisher describes as not proprietary and available at no cost. Three are included in `docs/samples` so the page can be tried at once.

# Where it started: ten clauses and a word check

The first version, built for ET AI Hackathon 2026 (Problem 4, data centre project delivery), answered from ten synthetic clauses. It also checks contractor submittals against seven requirement types. It is kept here with its tests, and its page is at [`word-check.html`](https://siddhantdamre.github.io/GreenClause/word-check.html).

## Headline: "citation or silence" failed on the questions that matter, so there is now a third verdict

The original tests only asked off-topic questions ("Who won the cricket match?"), and those are easy to stay silent on. The dangerous question is the **near-miss**: on-topic, in the spec's own vocabulary, but not answered by any clause. One example is *"What percentage of fly ash may replace cement?"* when the spec only covers GGBS. On 20 such questions (`eval/stress_set.py`, written before any engine change), TF-IDF cited a clause with full confidence 19 times. No silence threshold fixes this. The top score separates right answers from near-misses with ROC AUC 0.86 only. On the dev half, the threshold that silences 9 of 10 near-misses (0.40) also silences 4 of the 9 correctly answered paraphrases.

The non-obvious part: the evidence that a question cannot be answered sits in the words TF-IDF throws away. "Fly", "ash", "CCTV", "eco mode" never occur in the corpus, so they get IDF 0 and drop out of the score entirely. The engine now checks the cited clause against every content word of the question. Words the corpus never uses get the highest weight, not zero. If more than 30% of the question's weight is missing from the clause, the verdict is **PARTIAL**: the clause is still cited, together with the exact words it fails to cover.

| held-out half (threshold chosen on the dev half only) | before | after |
|---|---|---|
| near-miss questions cited with full confidence | 10 / 10 | **1 / 10** (9 flagged PARTIAL) |
| off-topic questions cited with full confidence | 1 / 5 | **0 / 5** (1 flagged) |
| paraphrases: right clause, unflagged | 9 / 10 | 5 / 10 (+4 right clause but flagged) |
| paraphrases: wrong clause cited with full confidence | 1 / 10 | **0 / 10** (1 flagged) |

Confident wrong answers on the held-out questions fell from 12/25 to 1/25. The cost: 4 of the 10 paraphrases that were answered correctly now come with a warning a reviewer has to read. All numbers are from `python eval/qa_stress.py` (`eval/baseline.json` before the change, `eval/results.json` after; CI checks they reproduce).

```
$ python qa_engine.py "What percentage of fly ash may replace cement?"
  -> PARTIAL [Section 03 30 00 - GGBS Cement Replacement in Structural Concrete] ...
     ... it never mentions: percentage, fly, ash, replace (83% of the question).
```

**Limits.** All questions and the corpus come from the same author, and 40 questions is small. The suffix stripper is crude: "fence"/"fencing" and "percent"/"percentage" do not match, which caused some of the flagged paraphrases. The one near-miss still answered with full confidence ("hold time for the *battery room*") misses only one word. A word-level check cannot catch a question that uses the clause's own words to ask something else.

## Does a language model need the word check? Yes, and the word check needs the model

The same 50 questions, with all 10 clauses in the prompt, asked of two local models (`eval/llm_baseline.py`, Ollama, Q4_K_M):

| Policy | Right clause, no warning | Right clause, flagged | Confident wrong answers |
|---|--:|--:|--:|
| Word check (no model) | 12/20 | 7/20 | 1/50 |
| qwen2.5:1.5b | 14/20 | 0/20 | 11/50 |
| qwen2.5:1.5b + quote | 14/20 | 0/20 | 11/50 |
| qwen2.5:1.5b + both | 8/20 | 6/20 | 0/50 |
| qwen2.5:7b | 19/20 | 0/20 | 1/50 |
| qwen2.5:7b + quote | 19/20 | 0/20 | 1/50 |
| qwen2.5:7b + both | 12/20 | 7/20 | 0/50 |

- **The 7B model alone is the better reader:** 19 of 20 answerable questions, against 12 for the word check, with one confident wrong answer each.
- **Checking the model's quote caught nothing here.** The "+ quote" rows match the rows above them: a genuine quote can still fail to answer the question.
- **Requiring both checks left no confident wrong answer in either model.** The cost with 7B is that 7 right answers carry a warning.

These are 50 questions by the same author as the corpus and one greedy run per quantized model. The word check's threshold was chosen on half of them; on the held-out half the combined policy also has 0 of 25 confident wrong answers. Zero in 50 does not mean zero in general. The LLM prompt was written once and not tuned. Mechanical quote checking is an existing idea (see [Verifiable by Design](https://arxiv.org/abs/2404.03862) for related work).

**[Browser demo of this version](https://siddhantdamre.github.io/GreenClause/word-check.html)** (no keys): ask a question, edit the clauses, or browse all 50 results.

```bash
python -m http.server -d docs 8000      # then open http://localhost:8000
python eval/compare.py                  # the table above, from stored model outputs
python eval/llm_baseline.py --help      # rerun the models (needs Ollama)
```

## Quickstart

Python 3.10+, standard library only.

```bash
python test_deviation_checker.py && python test_qa_engine.py && python test_grounding.py
python qa_engine.py "your question here"
python eval/qa_stress.py
```

## Status — first working build (2026-07-26)

Nothing existed on disk before today despite planning documents describing
this as partially built (see "Honesty note" below). This is a from-scratch,
tested, working MVP of the two capabilities those documents described:

- [x] Deterministic spec-vs-submittal deviation checker, 7 requirement types:
      UPS runtime, UPS efficiency, WUE, condenser water cycles of
      concentration, waste-heat recovery, generator load, GGBS cement
      replacement. Every threshold is a real engineering figure with a stated
      reason (`spec_registry.py`), not an arbitrary number.
- [x] Three-way verdict per requirement: COMPLIANT / DEVIATION /
      CANNOT_VERIFY. A missing or unparseable submittal value is never
      assumed compliant — same "don't guess" principle as DhvaniShield's
      no-safe-output gate and Holup's abstain option.
- [x] TF-IDF citation-or-silence Q&A over spec documents (`qa_engine.py`),
      pure Python, no ML dependency. Retrieval only — it points at the exact
      clause, it does not compose a free-text answer, and it declines rather
      than stretches a weak match.
- [x] Real synthetic test sets with hand-labeled ground truth, both engines:
      `test_deviation_checker.py` → 23/23 checks pass, precision/recall
      computed as 1.000/1.000 over 33 labeled + 2 cannot-verify instances
      (this is a deterministic rule engine, so any FP/FN would mean a real
      bug, not calibration noise — say so, don't just report the number).
      `test_qa_engine.py` → 10/10 in-corpus retrieval accuracy, 4/4
      out-of-corpus silence accuracy, on a 10-document synthetic corpus.
- [ ] Not built yet: schedule risk prediction, supply chain/shipment
      tracking, commissioning workflow support, reading submittals from
      real documents (they are Python dicts right now), expanding
      the requirement registry beyond these 7 types to ~40 real requirements
      from public sources (UFGS, Indian DC tenders, CPCB, ECBC).

## Honesty note

Two of this portfolio's own planning documents (`weekly_schedule.md`,
`hackathon_rubric.md`) describe GreenClause as already having "a
deterministic deviation engine live... 100% recall/precision on its own
planted-deviation test set" — but no code, folder, or file for GreenClause
existed anywhere in the connected workspace before this session. That
description was aspirational, not actual. This README's checklist reflects
what was actually built and tested today, not what earlier documents assumed.

## Run it

```
python3 deviation_checker.py     # demo: one site, mixed verdicts
python3 test_deviation_checker.py
python3 qa_engine.py             # demo: 2 answerable + 1 silence
python3 test_qa_engine.py
```

Zero external dependencies — stdlib only.

## Why this scope first

Per `hackathon_rubric.md`'s own evaluation-focus notes, schedule risk
prediction is the higher-leverage gap for Innovation/Scalability scoring than
deepening the deviation engine further. That's still true — but with zero
code existing before today, there was no foundation to build schedule risk
prediction on top of. This session's job was making the core deviation +
Q&A capability real and tested first; schedule risk prediction is the next
session's target, not deprioritized, just sequenced after having something
that actually runs.

## Files

```
spec_registry.py          7 requirement definitions + real engineering rationale
deviation_checker.py      core engine: submittal values -> verdicts
qa_engine.py               TF-IDF citation-or-silence retrieval
data/submittals.py         5 synthetic sites, hand-labeled ground truth
data/spec_documents.py     10-document synthetic spec corpus (7 in-scope + 3 adjacent)
test_deviation_checker.py  23 checks: confusion matrix, boundaries, malformed input
test_qa_engine.py          17 checks: retrieval accuracy, silence accuracy, degenerate input
```
