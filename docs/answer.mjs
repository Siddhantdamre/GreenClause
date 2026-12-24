// From a question to ranked passages. Shared by the page and the tests, so both run the same code.
//   meaning: finds passages that say it in other words     relevance: is this passage about the question?
//   reading: which exact words answer it, if any?
import { rank, shown, SpecSearch } from "./search.mjs";

export const MODELS = { meaning: "Xenova/all-MiniLM-L6-v2", relevance: "Xenova/ms-marco-MiniLM-L-6-v2", reading: "onnx-community/tinyroberta-squad2-ONNX" };

export async function loadModels({ AutoTokenizer, AutoModelForSequenceClassification, AutoModelForQuestionAnswering, pipeline }, options = {}) {
  const o = { dtype: "q8", ...options };
  const [rt, rm, qt, qm, meaning] = await Promise.all([AutoTokenizer.from_pretrained(MODELS.relevance, o), AutoModelForSequenceClassification.from_pretrained(MODELS.relevance, o),
    AutoTokenizer.from_pretrained(MODELS.reading, o), AutoModelForQuestionAnswering.from_pretrained(MODELS.reading, o), pipeline("feature-extraction", MODELS.meaning, o)]);
  return {
    /** One vector per text. */
    async vectors(texts) { const o = await meaning(texts, { pooling: "mean", normalize: true }), d = o.dims[1]; return texts.map((_, k) => o.data.slice(k * d, k * d + d)); },
    /** One relevance score per text. */
    async relevance(question, texts) {
      return [...(await rm(rt(texts.map(() => question), { text_pair: texts, padding: true, truncation: true, max_length: 320 }))).logits.data];
    },
    /** { score, words }: how much better the best words are than "no answer here". Above 0 leans towards an answer. */
    async read(question, text) {
      const x = qt(question, { text_pair: text, truncation: true, max_length: 384 }), out = await qm(x);
      const ids = [...x.input_ids.data].map(Number), s = out.start_logits.data, e = out.end_logits.data, end = ids.length - 1;
      let best = -Infinity, from = 0, to = 0;
      for (let i = ids.indexOf(ids[end], 1) + 1; i < end; i++) for (let j = i; j < Math.min(end, i + 30); j++) if (ids[i] !== ids[end] && s[i] + e[j] > best) { best = s[i] + e[j]; from = i; to = j; }
      return { score: best - s[0] - e[0], words: qt.decode(ids.slice(from, to + 1), { skip_special_tokens: true }).trim() };
    },
  };
}

const dot = (a, b) => { let s = 0; for (let k = 0; k < a.length; k++) s += a[k] * b[k]; return s; };
const BY_WORDS = 20, BY_MEANING = 10, READ = 5, BATCH = 8;
const brief = (p) => shown(p).slice(0, 600);

export class Reader {
  constructor(models, passages) { Object.assign(this, { models, passages, search: new SpecSearch(passages), vectors: new Array(passages.length) }); }

  /** Learn what every passage means. Slow for a big document, so it can be paused: `rest` runs between batches. Questions work before it ends. */
  async index(rest = async () => {}) {
    const todo = this.passages.map((_, i) => i).sort((a, b) => this.passages[a].text.length - this.passages[b].text.length);
    for (let k = 0; k < todo.length; k += BATCH) { await this.embed(todo.slice(k, k + BATCH)); if (await rest((k + BATCH) / todo.length) === false) return; }
  }
  async embed(list) {
    const need = list.filter((i) => !this.vectors[i]); if (!need.length) return;
    (await this.models.vectors(need.map((i) => brief(this.passages[i])))).forEach((v, k) => { this.vectors[need[k]] = v; });
  }

  /** Ranked passages: [{ i, bm, cov, cos, re, qa?, words? }]. The first few are read closely. `rest` may return false to give up. */
  async ask(question, { skip = () => false, rest = async () => {} } = {}) {
    const byWords = this.search.words(question, Infinity, skip), score = new Map(byWords.map((f) => [f.i, f.score])), top = byWords[0]?.score ?? 1;
    const [q] = await this.models.vectors([question]), ids = byWords.slice(0, BY_WORDS).map((f) => f.i), have = new Set(ids);
    await this.embed(ids);
    ids.push(...this.vectors.map((v, i) => (v && !have.has(i) && !skip(this.passages[i]) ? { i, s: dot(q, v) } : null)).filter(Boolean).sort((a, b) => b.s - a.s).slice(0, BY_MEANING).map((x) => x.i));
    const out = [];
    for (let k = 0; k < ids.length; k += 5) {
      const part = ids.slice(k, k + 5), re = await this.models.relevance(question, part.map((i) => shown(this.passages[i])));
      part.forEach((i, j) => out.push({ i, bm: (score.get(i) ?? 0) / top, cov: this.search.coverage(question, i), cos: dot(q, this.vectors[i]), re: re[j] }));
      if (await rest() === false) return null;
    }
    out.sort((a, b) => rank({ ...b, qa: 0 }) - rank({ ...a, qa: 0 }));
    for (const c of out.slice(0, READ)) { const r = await this.models.read(question, shown(this.passages[c.i])); c.qa = r.score; c.words = r.words; if (await rest() === false) return null; }
    return out;
  }
}
