// The hard test: real clauses, real documents, each question asked twice.
//   node eval/real.mjs score [seconds]           run the engine on every question (saved, resumable)
//   node eval/real.mjs fit                       fit the weights on the tuning specifications
//   node eval/real.mjs report [show]             choose the claim limit on the tuning specifications, then score the others
// "present": the document is complete. "removed": the clause that answers is deleted, so claiming an answer is an error, unless another clause gives it too.
// "wrong": the same question put to a different specification.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { all, readPdf } from "../specs/read.mjs";
import { loadModels, Reader } from "../docs/answer.mjs";
import { SpecSearch, shown } from "../docs/search.mjs";

export const flat = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
/** Usable questions: the answer really is in the passage, and the question does not contain it. */
export function questions() {
  const seen = new Set(), read = (f) => JSON.parse(readFileSync(f, "utf8"));
  return [...read("eval/site_questions.json").map((q) => ({ ...q, site: true })), ...read("eval/real_questions.json")].filter((q) => {
    const a = flat(q.answer), ok = q.question.length > 15 && a && flat(q.passage).includes(a) && !flat(q.question).includes(a) && !seen.has(q.question);
    seen.add(q.question); return ok;
  });
}
const tokens = (s) => new Set(flat(s).split(" "));
const overlap = (a, b) => { const A = tokens(a), B = tokens(b); let n = 0; for (const t of A) if (B.has(t)) n++; return n / Math.min(A.size, B.size); };

export async function corpora() {
  const out = {};
  await Promise.all(all().map(async (f) => { const { spec } = await readPdf(f); for (const p of spec.passages) p.source = spec.name; out[spec.name] = spec.passages; }));
  return Object.fromEntries(Object.entries(out).sort());
}

// Every other specification, in number order, is for choosing limits. The rest are only ever scored.
export const isTuning = (specs, name) => specs.indexOf(name) % 2 === 0;
const FILE = "eval/cache/scores.json";

if (process.argv[2] === "score") {
  mkdirSync("eval/cache", { recursive: true });
  const models = await loadModels(await import("@huggingface/transformers"));
  // Each passage is judged once per question, and each specification is indexed once.
  const memo = new Map(), once = (name) => async (question, texts) => { const k = (t) => `${name}|${question}|${t}`, need = texts.filter((t) => !memo.has(k(t))); if (need.length) (await models[name](question, need)).forEach((v, i) => memo.set(k(need[i]), v)); return texts.map((t) => memo.get(k(t))); };
  const cached = { ...models, relevance: once("relevance"), read: async (q, t) => { const k = `read|${q}|${t}`; if (!memo.has(k)) memo.set(k, await models.read(q, t)); return memo.get(k); } };
  const docs = await corpora(), specs = Object.keys(docs), readers = {};
  const reader = async (name) => { if (!readers[name]) { readers[name] = new Reader(cached, docs[name]); await readers[name].index(); } return readers[name]; };
  const done = existsSync(FILE) ? JSON.parse(readFileSync(FILE, "utf8")) : {}, until = Date.now() + 1000 * (process.argv[3] ?? 1e6);
  for (const q of questions()) {
    if (done[q.key] || Date.now() > until) continue;
    const s = await reader(q.spec), other = specs[(specs.indexOf(q.spec) + 6) % specs.length];
    const right = (p) => p.clause.number === q.clause || (flat(p.text).includes(flat(q.answer)) && overlap(p.text, q.passage) > 0.7);
    const o = await reader(other); memo.clear();
    const keep = (s, list) => list.map((c) => ({ ...c, right: s !== o && right(s.passages[c.i]), note: !!s.passages[c.i].note, clause: s.passages[c.i].clause.number, text: s.passages[c.i].text.slice(0, 260) }));
    done[q.key] = { present: keep(s, await s.ask(q.question)), removed: keep(s, await s.ask(q.question, { skip: right })), other, wrong: keep(o, await o.ask(q.question)) };
    if (Object.keys(done).length % 5 === 0) writeFileSync(FILE, JSON.stringify(done));
  }
  writeFileSync(FILE, JSON.stringify(done)); console.log(FILE, Object.keys(done).length);
}

if (process.argv[2] === "report" || process.argv[2] === "fit") {
  const { SpecIndex } = await import("../docs/engine.mjs"), engine = await import("../docs/search.mjs");
  const cache = JSON.parse(readFileSync(FILE, "utf8")), docs = await corpora(), specs = Object.keys(docs);
  // Claims made with the source clause removed, read by hand: does the cited clause answer the question anyway?
  const judged = existsSync("eval/judged.json") ? JSON.parse(readFileSync("eval/judged.json", "utf8")) : {};
  const old = (list) => new SpecIndex(list.map((p) => ({ title: p.clause.title, text: p.text, p })));
  const oldFull = Object.fromEntries(specs.map((s) => [s, old(docs[s])]));
  const rows = questions().filter((q) => cache[q.key]).map((q) => {
    const c = cache[q.key], right = (p) => p.clause.number === q.clause || (flat(p.text).includes(flat(q.answer)) && overlap(p.text, q.passage) > 0.7);
    const a = oldFull[q.spec].query(q.question), b = old(docs[q.spec].filter((p) => !right(p))).query(q.question), w = oldFull[c.other].query(q.question);
    const raw = [c.present, c.removed, c.wrong].map((l) => l.filter((x) => x.qa !== undefined));
    const present = engine.order(raw[0]), removed = engine.order(raw[1])[0], wrong = engine.order(raw[2])[0];
    return { q, raw, tuning: isTuning(specs, q.spec), present, removed, wrong, words: [...c.present].sort((x, y) => y.bm - x.bm),
      old: { first: !!a.doc && right(a.doc.p), claim: a.verdict === "ANSWER", silent: a.verdict === "SILENCE", wrongSilent: w.verdict === "SILENCE", removed: b.verdict === "ANSWER", wrong: w.verdict === "ANSWER" } };
  });
  const tune = rows.filter((r) => r.tuning), held = rows.filter((r) => !r.tuning);
  const also = (r, c = r.removed) => judged[r.q.key]?.[c?.clause] === true;
  // The claim limit: the lowest that keeps false claims at or under 5% on the tuning half.
  const levels = [...new Set(tune.flatMap((r) => [r.removed?.score, r.wrong?.score]))].filter((x) => x !== undefined).sort((a, b) => a - b);
  const bad = (t) => tune.filter((r) => r.removed?.score > t && !also(r)).length + tune.filter((r) => r.wrong?.score > t).length;
  const limit = levels.find((t) => bad(t) <= tune.length * 2 * 0.05);
  const table = (name, set) => {
    const pct = (f) => { const k = set.filter(f).length; return `${k}/${set.length} (${Math.round(100 * k / set.length)}%)`; }, claims = (c) => c?.score > limit;
    console.log(`\n${name}`);
    for (const [k, a, b] of [
      ["right clause first", (r) => r.old.first, (r) => r.present[0]?.right],
      ["  by the new word search alone", null, (r) => r.words[0]?.right],
      ["right clause in the first 5", null, (r) => r.present.some((c) => c.right)],
      ["says it has the answer, right clause", (r) => r.old.claim && r.old.first, (r) => claims(r.present[0]) && r.present[0].right],
      ["says it has the answer, wrong clause", (r) => r.old.claim && !r.old.first, (r) => claims(r.present[0]) && !r.present[0].right],
      ["  and that clause does not answer it", null, (r) => claims(r.present[0]) && !r.present[0].right && !also(r, r.present[0])],
      ["clause removed, still claims", (r) => r.old.removed, (r) => claims(r.removed)],
      ["  and that clause does not answer it", null, (r) => claims(r.removed) && !also(r)],
      ["right clause first, but stays silent", (r) => r.old.first && r.old.silent, (r) => r.present[0]?.right && r.present[0].score < close],
      ["other specification, silent", (r) => r.old.wrongSilent, (r) => !(r.wrong?.score >= close)],
      ["other specification, claims", (r) => r.old.wrong, (r) => claims(r.wrong)]]) console.log(`  ${k.padEnd(38)} old ${(a ? pct(a) : "").padEnd(16)} new ${pct(b)}`);
  };
  // "It does not seem to say": low enough to hide at most 2% of the right clauses on the tuning half.
  const seen = tune.filter((r) => r.present[0]?.right).map((r) => r.present[0].score).sort((a, b) => a - b), close = seen[Math.floor(seen.length * 0.02)] - 0.01;
  console.log("silence limit", close.toFixed(3));
  console.log("claim limit", limit?.toFixed(3)); for (const [n, set] of [["Tuning", tune], ["Held-out", held]]) for (const site of [true, false]) table(`${n} specifications, ${site ? "questions in site language" : "questions written by a language model"}`, set.filter((r) => !!r.q.site === site));
  if (process.argv[3] === "show") for (const r of rows) for (const [k, c] of [["present", r.present[0]], ["removed", r.removed]]) if (c?.score > limit && !(k === "present" && c.right) && judged[r.q.key]?.[c.clause] === undefined) console.log(`UNREAD [${k}${r.tuning ? "" : " held-out"}] ${r.q.key}\n   Q ${r.q.question}\n   source ${r.q.clause} "${r.q.answer}"\n   cited ${c.clause} "${c.words}": ${c.text}`);
  if (process.argv[2] === "fit") {       // tuning half only; prints WEIGHTS for docs/search.mjs
    const x = (c) => [c.re / 5, c.qa / 10, c.bm, c.cos, c.cov, 1], heavy = (r) => (r.q.site ? tune.filter((t) => !t.q.site).length / tune.filter((t) => t.q.site).length : 1), dot = (w, f) => f.reduce((s, v, k) => s + v * w[k], 0);
    // Both kinds of question count equally, though there are fewer in site language.
    const total = tune.reduce((s, r) => s + heavy(r), 0);
    let w = [0, 0, 0, 0, 0, 0];
    for (let t = 0; t < 3000; t++) {
      const g = [0, 0, 0, 0, 0, 0];
      for (const r of tune) { const e = r.raw[0].map((c) => Math.exp(dot(w, x(c)))), all = e.reduce((a, b) => a + b, 0), good = r.raw[0].reduce((a, c, k) => a + (c.right ? e[k] : 0), 0); if (good) r.raw[0].forEach((c, k) => { const d = (c.right ? e[k] / good : 0) - e[k] / all; [0, 1, 2, 3].forEach((j) => { g[j] += heavy(r) * d * x(c)[j]; }); }); }
      w = w.map((v, k) => (k < 4 ? v + 0.3 * (g[k] / total - 0.01 * v) : 0));
    }
    const first = (list) => [...list].sort((a, b) => dot(w, x(b)) - dot(w, x(a)))[0], set = [];
    for (const r of tune) for (const [k, list] of r.raw.entries()) { const c = first(list); if (c) set.push([x(c), +((k === 0 && c.right) || (k < 2 && judged[r.q.key]?.[c.clause] === true)), heavy(r)]); }
    let v = [0, 0, 0, 0, 0, 0];
    for (let t = 0; t < 8000; t++) { const g = [0, 0, 0, 0, 0, 0]; for (const [f, y, h] of set) { const e = h * (1 / (1 + Math.exp(-dot(v, f))) - y); f.forEach((a, k) => { g[k] += e * a; }); } v = v.map((a, k) => a - 0.6 * (g[k] / (3 * total) + (k < 5 ? 0.002 * a : 0))); }
    const two = (l) => `[${l.map((n) => +n.toFixed(2)).join(", ")}]`; console.log(`\nWEIGHTS = { rank: ${two(w)}, trust: ${two(v)} }`);
  }
}
