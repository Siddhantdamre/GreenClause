// Browser port of qa_engine.py. docs/engine.test.mjs checks that it gives the
// Python verdict, clause, score and missing words on all 50 benchmark questions.

const STOPWORDS = new Set(("a an the is are was were be been being to of in on for and or at by with this that it as " +
  "what which does do must should can will shall has have had").split(" "));
const QUESTION_SCAFFOLD = new Set(("how many much long often who whom where when why need needs needed require required " +
  "requires may might would could get there any their they them its our we you your i my s").split(" "));

export function stem(t) {
  if (t.length > 4 && t.endsWith("ies")) return t.slice(0, -3) + "y";
  if (t.length > 5 && t.endsWith("ing")) return t.slice(0, -3);
  if (t.length > 4 && t.endsWith("ed")) return t.slice(0, -2);
  if (t.length > 3 && t.endsWith("s") && !t.endsWith("ss")) return t.slice(0, -1);
  return t;
}

export const words = (text) => text.toLowerCase().match(/[a-z0-9]+/g) ?? [];
export const tokenize = (text) => words(text).filter((t) => !STOPWORDS.has(t)).map(stem);

function vector(tokens, idf) {
  const tf = new Map();
  for (const t of tokens) tf.set(t, (tf.get(t) ?? 0) + 1);
  const v = new Map([...tf].map(([t, c]) => [t, (c / tokens.length) * idf(t)]));
  const len = Math.sqrt([...v.values()].reduce((s, x) => s + x * x, 0)) || 1;
  for (const [t, x] of v) v.set(t, x / len);
  return v;
}

export class SpecIndex {
  constructor(documents, { silence = 0.12, grounding = 0.3 } = {}) {
    Object.assign(this, { documents, silence, grounding });
    this.terms = documents.map((d) => new Set(tokenize(`${d.title} ${d.text}`)));
    const tokens = documents.map((d) => tokenize(d.text));
    this.df = new Map();
    for (const doc of tokens) for (const t of new Set(doc)) this.df.set(t, (this.df.get(t) ?? 0) + 1);
    this.vectors = tokens.map((t) => vector(t, (x) => this.idf(x)));
  }

  idf(t) {
    const df = this.df.get(t);
    return df ? Math.log((1 + this.documents.length) / (1 + df)) + 1 : 0;
  }

  missing(question, i) {
    const terms = [...new Set(tokenize(question))].filter((t) => !QUESTION_SCAFFOLD.has(t));
    const weight = (t) => this.idf(t) || Math.log(1 + this.documents.length) + 1;
    const sum = (list) => list.reduce((s, t) => s + weight(t), 0);
    const absent = terms.filter((t) => !this.terms[i].has(t));
    return { absent, share: terms.length ? sum(absent) / sum(terms) : 0 };
  }

  query(question) {
    const tokens = tokenize(question);
    const none = { verdict: "SILENCE", doc: null, score: 0, missing: [], share: 0 };
    if (!tokens.length || !this.documents.length) return none;
    const q = vector(tokens, (x) => this.idf(x));
    const scores = this.vectors.map((d) => [...q].reduce((s, [t, x]) => s + x * (d.get(t) ?? 0), 0));
    const best = scores.reduce((b, s, i) => (s > scores[b] ? i : b), 0);
    if (scores[best] < this.silence) return { ...none, score: scores[best] };
    const { absent, share } = this.missing(question, best);
    const verdict = absent.length && share >= this.grounding ? "PARTIAL" : "ANSWER";
    return { verdict, doc: this.documents[best], score: scores[best], missing: absent, share };
  }
}

/** Clauses separated by blank lines; the first line of each is its title. */
export function parseClauses(text) {
  return text.split(/\r?\n\s*\r?\n/).map((b) => b.trim()).filter(Boolean).map((block, i) => {
    const [title, ...rest] = block.split(/\r?\n/);
    return rest.length ? { id: `c${i + 1}`, title, text: rest.join(" ") } : { id: `c${i + 1}`, title: `Clause ${i + 1}`, text: title };
  });
}
