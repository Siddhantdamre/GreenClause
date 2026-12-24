// The reading models run here, on this computer. Only the models are downloaded; questions and documents stay in the page.
import * as transformers from "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1";
import { loadModels, Reader } from "./answer.mjs";
transformers.env.allowLocalModels = false;
const sizes = new Map();
const progress_callback = (e) => {
  if (e.status !== "progress" || !e.total) return;
  sizes.set(`${e.name}/${e.file}`, [e.loaded, e.total]);
  let a = 0, b = 0; for (const [x, y] of sizes.values()) { a += x; b += y; }
  postMessage({ type: "loading", part: Math.min(1, a / Math.max(b, 130e6)) });      // about 130 MB in all
};
const failed = (e) => postMessage({ type: "failed", why: String(e?.message ?? e) });
let models = null, reader = null, latest = 0, busy = Promise.resolve();
const ready = loadModels(transformers, { progress_callback }).then((m) => { models = m; postMessage({ type: "ready" }); }).catch(failed);
const breathe = () => new Promise((r) => setTimeout(r));

onmessage = async ({ data }) => {
  await ready; if (!models) return;
  if (data.type === "open") {
    const mine = reader = new Reader(models, data.passages);
    // Learn the document in the gaps between questions. A question waits for one small batch at most.
    mine.index(async (part) => { postMessage({ type: "learnt", part: Math.min(1, part) }); await breathe(); await busy; return mine === reader; }).catch(failed);
    return;
  }
  const { id, question } = data; latest = Math.max(latest, id);
  busy = busy.then(async () => {
    if (id < latest || !reader) return;
    const ranked = await reader.ask(question, { rest: async () => { await breathe(); return id === latest; } });
    if (ranked) postMessage({ type: "read", id, ranked });
  }).catch(failed);
};
