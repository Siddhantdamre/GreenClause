// Finds the passage that answers a question, and says how far to trust it.
// Step 1, word search (BM25) over every passage. Step 2, a small language model reads the best candidates.
import { stem as cut } from "./engine.mjs";

// One spelling per word: British to American, then the same ending for guarantee, guaranteed and guaranteeing.
const SPELL = { colour: "color", aluminium: "aluminum", metre: "meter", centre: "center", fibre: "fiber", grey: "gray", mould: "mold", vapour: "vapor", draught: "draft", sulphur: "sulfur", programme: "program", storey: "story", litre: "liter", tonne: "ton", odour: "odor" };
export const stem = (w) => { const s = w.replace(/s$/, ""); return cut(SPELL[s] ?? w).replace(/e+$/, "").replace(/([b-df-hj-np-tv-z])\1$/, "$1"); };

const STOP = new Set(("a an the is are was were be been being to of in on for and or at by with this that it as what which does do " +
  "must should can will shall has have had how many much who whom where when why there any their they them its our we you your i my s if from into").split(" "));
// Trade words and site words that mean the same thing. One line per meaning.
const SAME = ["earth ground bond", "gap clearance space distance separation", "genset generator engine", "breaker circuitbreaker", "fence fencing", "percent percentage",
  "warranty guarantee", "deep depth", "thick thickness", "high height", "wide width", "long length duration", "hot heat temperature", "cold temperature", "loud noise sound",
  "pipe piping", "wire wiring cable conductor", "drawing shop", "check inspect inspection test testing", "paint coating", "often frequency interval", "allowed permitted acceptable",
  "minimum least", "maximum exceed most", "install installation", "screw fastener bolt", "rebar reinforcement reinforcing", "weather temperature rain", "supplier manufacturer vendor",
  "strength psi mpa", "notify notice", "fix repair", "swap replace replacement", "battery batteries", "speed velocity", "big size", "weld welding welder"];
const synonyms = new Map();
for (const line of SAME) { const set = [...new Set(line.split(" ").map(stem))]; for (const w of set) synonyms.set(w, [...(synonyms.get(w) ?? []), ...set.filter((x) => x !== w)]); }

const words = (t) => (t.toLowerCase().match(/\d+(?:[.,/]\d+)*|[a-z]+/g) ?? []).filter((w) => !STOP.has(w)).map(stem);
export const context = (p) => [...p.clause.path, p.clause.title].join(" > ");

export class SpecSearch {
  constructor(passages) {
    this.passages = passages;
    this.docs = passages.map((p) => {
      const tf = new Map(), add = (t, w) => { for (const x of words(t)) tf.set(x, (tf.get(x) ?? 0) + w); };
      add(p.text, 1); add(p.clause.title, 1.5); add(p.clause.path.join(" "), 0.5); if (p.lead) add(p.lead, 0.5); if (p.source) add(p.source, 0.5);
      let len = 0; for (const v of tf.values()) len += v;
      return { tf, len };
    });
    this.mean = this.docs.reduce((s, d) => s + d.len, 0) / (this.docs.length || 1);
    this.post = new Map();
    this.docs.forEach((d, i) => { for (const [t, v] of d.tf) { if (!this.post.has(t)) this.post.set(t, []); this.post.get(t).push([i, v]); } });
  }

  idf(t) { const n = this.post.get(t)?.length ?? 0; return Math.log(1 + (this.docs.length - n + 0.5) / (n + 0.5)); }

  terms(question) { return [...new Set(words(question))]; }

  /** How much of the question, weighted by rarity, the passage and its headings mention: 0 to 1. */
  coverage(question, i) {
    const gone = new Set(this.missing(question, i)); let all = 0, met = 0;
    for (const t of this.terms(question)) { const w = this.idf(t); all += w; if (!gone.has(t)) met += w; }
    return all ? met / all : 0;
  }

  /** Best passages by words alone: [{ i, score }]. `skip(passage)` leaves passages out. */
  words(question, limit = 30, skip = () => false) {
    const score = new Map(), add = (t, w) => {
      const idf = this.idf(t);
      for (const [i, tf] of this.post.get(t) ?? []) score.set(i, (score.get(i) ?? 0) + w * idf * (tf * 2.2) / (tf + 1.2 * (0.4 + 0.6 * this.docs[i].len / this.mean)));
    };
    for (const t of new Set(words(question))) { add(t, 1); for (const s of synonyms.get(t) ?? []) add(s, 0.35); }
    return [...score].map(([i, s]) => ({ i, score: this.passages[i].note ? s * 0.8 : s })).filter(({ i }) => !skip(this.passages[i])).sort((a, b) => b.score - a.score).slice(0, limit);
  }

  /** Words of the question that the passage and its headings never use. */
  missing(question, i) { return [...new Set(words(question))].filter((t) => !this.docs[i].tf.has(t) && !(synonyms.get(t) ?? []).some((s) => this.docs[i].tf.has(s))); }
}


// Weights and limits are fitted on 12 of the 24 test specifications by `node eval/real.mjs fit`, never on the other 12.
// Signals: re (is it about the question?), qa (does it hold answering words?), bm (word search), cos (same meaning?), cov (share of the question it mentions).
const sum = (w) => (r) => w[0] * r.re / 5 + w[1] * r.qa / 10 + w[2] * r.bm + w[3] * r.cos + w[4] * r.cov + w[5];
export const WEIGHTS = { rank: [1.75, 0.76, 1.75, 1.03, 0, 0], trust: [1.14, 0.68, 0.22, 0.55, 0.48, -1.84] };
export const rank = sum(WEIGHTS.rank), trust = sum(WEIGHTS.trust);
/** The models' first five, in the order the page shows them, each with its trust score. */
export const order = (ranked) => ranked.filter((r) => r.qa !== undefined).map((r) => ({ ...r, order: rank(r), score: trust(r) })).sort((a, b) => b.order - a.order);
export const LIMITS = { answer: 0.484, close: -2.44, note: 1.5 };

/** ranked: [{ i, re, qa, words, bm, cos, cov }] from the models, or re: null when they could not run. */
export function verdict(passages, ranked, limits = LIMITS) {
  if (!ranked.length) return { kind: "none", ranked };
  if (ranked[0].re === null) return { kind: "check", best: ranked[0], ranked };
  ranked = [...order(ranked), ...ranked.filter((r) => r.qa === undefined)];
  let best = ranked[0];
  // A note explains the requirement beside it. When both fit, cite the requirement.
  if (passages[best.i].note) best = ranked.find((r) => !passages[r.i].note && passages[r.i].clause === passages[best.i].clause && r.score > best.score - limits.note) ?? best;
  const p = passages[best.i], kind = best.score < limits.close ? "none" : best.score <= limits.answer ? "check" : p.note ? "note" : p.open.some((o) => o.kind === "choose") ? "open" : "answer";
  return { kind, best, ranked };
}

/** What the models are shown for a passage. */
export const shown = (p) => `${context(p)}. ${p.lead ? p.lead + " " : ""}${p.text}`.slice(0, 1500);
