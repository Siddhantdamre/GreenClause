// Writes one question per sampled clause with a local model (Ollama). Resumes if interrupted.
//   node eval/make_questions.mjs
// The model sees one passage and asks what an engineer on site would ask. It never sees the search engine.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { all, readPdf } from "../specs/read.mjs";

const OUT = "eval/real_questions.json", PER_SPEC = 10, MODEL = "qwen2.5:7b";
let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const done = existsSync(OUT) ? JSON.parse(readFileSync(OUT, "utf8")) : [];
const have = new Set(done.map((d) => d.key));

const prompt = (p) => `You are a site engineer. Below is one passage of a construction specification.
Section: ${p.clause.path.concat(p.clause.title).join(" > ")}
Passage: ${p.lead ? p.lead + " " : ""}${p.text}

Write ONE question you might ask a colleague whose answer is stated in this passage. Rules:
- Use your own everyday words. Do not copy phrases from the passage.
- Say which equipment, material or activity you mean, so the question makes sense without the passage.
- Do not mention the passage, the section or its number, and do not give away the answer.
Return JSON: {"question": "...", "answer": "the shortest exact words copied from the passage that answer it"}`;

const plans = [];
for (const f of all()) {
  const { spec } = await readPdf(f);
  const pool = spec.passages.map((p, i) => ({ p, i })).filter(({ p }) => !p.note && p.clause.number && p.text.length >= 70 && p.text.length <= 700
    && /\b(must|shall|provide|minimum|maximum|not less|at least|within|install|do not|submit)\b/i.test(p.text) && !/^(ASTM|IEEE|NFPA|UL|ANSI)\b/.test(p.text) && !/^\(?\d{4}/.test(p.text) && !/REFERENCES|SUBMITTALS/.test(p.clause.title));
  const picked = new Set(), clauses = new Set();
  while (picked.size < PER_SPEC && picked.size < pool.length && clauses.size < 500) {
    const c = pool[Math.floor(rnd() * pool.length)];
    if (clauses.has(c.p.clause.number)) { if (rnd() < 0.02) clauses.add(rnd()); continue; }
    clauses.add(c.p.clause.number); picked.add(c);
  }
  plans.push([...picked].map((c) => ({ spec: spec.name, ...c })));
}
// Round-robin over specifications, so that stopping early still covers all of them.
for (let k = 0; k < PER_SPEC; k++) for (const plan of plans) {
  const c = plan[k]; if (!c) continue;
  const key = `${c.spec}#${c.p.clause.number}#${c.p.text.slice(0, 40)}`; if (have.has(key)) continue;
  const r = await fetch("http://localhost:11434/api/generate", { method: "POST", body: JSON.stringify({ model: MODEL, prompt: prompt(c.p), stream: false, format: "json", options: { temperature: 0.7, seed: 11, num_predict: 120, num_ctx: 1536 } }) });
  let q; try { q = JSON.parse((await r.json()).response); } catch { q = {}; }
  done.push({ key, spec: c.spec, clause: c.p.clause.number, page: c.p.page, passage: c.p.text, question: q.question ?? "", answer: q.answer ?? "" });
  writeFileSync(OUT, JSON.stringify(done, null, 1) + "\n"); console.log(done.length, q.question);
}
