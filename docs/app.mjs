import * as pdfjs from "./vendor/pdf.min.mjs";
import { pageLines, readSpec } from "./spec.mjs";
import { SpecSearch, verdict } from "./search.mjs";
pdfjs.GlobalWorkerOptions.workerSrc = new URL("./vendor/pdf.worker.min.mjs", import.meta.url).href;

const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids.filter((k) => k !== null)); return n; };
const SAMPLES = [
  { file: "ups.pdf", name: "UPS power backup", pages: 66, ask: ["How loud can the UPS be?", "How old can the equipment be when it is delivered?", "How long must the battery last?", "What colour should the server racks be?"] },
  { file: "fire-alarm.pdf", name: "Fire alarm system", pages: 73, ask: ["How long must the backup batteries run the fire alarm?", "How far apart can smoke detectors be?", "Who is allowed to install the system?", "What is the budget for the alarm system?"] },
  { file: "roofing.pdf", name: "Bitumen roofing", pages: 56, ask: ["Can we lay the roof when it is raining?", "How long is the roof guaranteed?", "How should rolls be stored on site?", "What crane do we need?"] },
];
let docs = [], search = null, passages = [], asked = 0, pending = null, reader = "loading", tryList = [];

// ---------- the reading model ----------
const worker = new Worker(new URL("./reader.worker.mjs", import.meta.url), { type: "module" });
worker.onerror = (e) => { console.warn("Reading models:", e.message); reader = "failed"; finish(null); };
worker.onmessage = ({ data }) => {
  if (data.type === "loading") { if (pending) say(`Getting the reading models, first visit only: ${Math.round(data.part * 100)}%`); }
  else if (data.type === "ready") reader = "ready";
  else if (data.type === "learnt") { if (!pending) $("status").textContent = data.part < 1 ? `Studying the document: ${Math.round(data.part * 100)}%. You can ask already.` : ""; }
  else if (data.type === "failed") { console.warn("Reading models:", data.why); reader = "failed"; finish(null); }
  else if (data.type === "read" && pending?.id === data.id) finish(data.ranked);
};
const say = (t) => { $("status").textContent = t; };

// ---------- reading files ----------
async function open(list) {
  const note = (t) => { $("dropNote").textContent = t; say(t); };
  const failed = [];
  for (const { name, data } of list) {
    try {
      note(`Opening ${name}`);
      const pdf = await pdfjs.getDocument({ data: await data(), isEvalSupported: false }).promise, pages = [];
      for (let p = 1; p <= pdf.numPages; p++) {
        pages.push(pageLines((await (await pdf.getPage(p)).getTextContent()).items));
        if (p % 5 === 0) note(`Reading ${name}: page ${p} of ${pdf.numPages}`);
      }
      const chars = pages.flat().reduce((s, l) => s + l.text.length, 0);
      if (chars < pdf.numPages * 40) { failed.push(`"${name}" is a scan: a picture of the pages, with no text to search. Run it through text recognition (OCR) first.`); continue; }
      const spec = readSpec(pages, name);
      docs.push({ name, pdf, spec });
      for (const p of spec.passages) p.doc = docs.at(-1);
    } catch (e) {
      failed.push(e?.name === "PasswordException" ? `"${name}" is locked with a password. Save an unlocked copy and try again.` : `"${name}" could not be opened. Is it a PDF?`);
    }
  }
  note(failed.length ? failed.join(" ") : "Several at once is fine");
  if (!docs.length) return;
  for (const d of docs) for (const p of d.spec.passages) p.source = docs.length > 1 ? d.name : "";
  passages = docs.flatMap((d) => d.spec.passages); search = new SpecSearch(passages);
  worker.postMessage({ type: "open", passages: passages.map(({ doc, ...p }) => p) });
  $("start").hidden = true; $("work").hidden = $("another").hidden = $("over").hidden = false;
  $("files").replaceChildren(...docs.map((d) => el("span", { className: "file", textContent: `${d.name}: ${d.spec.pages} pages, ${d.spec.clauses.length.toLocaleString("en")} clauses` })));
  $("try").replaceChildren(...tryList.map((t) => el("button", { type: "button", textContent: t, onclick: () => { $("q").value = t; ask(); } })));
  $("try").hidden = !tryList.length; $("out").replaceChildren(); say(failed.join(" ")); unfinished(); show(docs[0], 1, []);
  if (innerWidth > 860) $("q").focus();
}
const fromFiles = (files) => open([...files].map((f) => ({ name: f.name.replace(/\.pdf$/i, ""), data: () => f.arrayBuffer() })));
$("drop").onclick = $("another").onclick = () => $("pick").click();
$("pick").onchange = () => { if ($("pick").files.length) { if (!docs.length) tryList = []; fromFiles($("pick").files); $("pick").value = ""; } };
$("over").onclick = () => { docs = []; pending = null; $("start").hidden = false; $("work").hidden = $("another").hidden = $("over").hidden = true; $("q").value = ""; };
addEventListener("dragover", (e) => { e.preventDefault(); document.body.classList.add("over"); });
addEventListener("dragleave", (e) => { if (!e.relatedTarget) document.body.classList.remove("over"); });
addEventListener("drop", (e) => { e.preventDefault(); document.body.classList.remove("over"); if (e.dataTransfer.files.length) fromFiles(e.dataTransfer.files); });
$("samples").replaceChildren(...SAMPLES.map((s) => el("button", { onclick: async () => { tryList = s.ask; await open([{ name: s.name, data: async () => (await fetch(`samples/${s.file}`)).arrayBuffer() }]); } }, s.name, el("small", { textContent: `${s.pages} pages` }))));

// ---------- asking ----------
$("ask").onsubmit = (e) => { e.preventDefault(); ask(); };
function ask() {
  const question = $("q").value.trim(); if (!question || !search) return;
  tab("Ask");
  const found = search.words(question, 5); pending = { id: ++asked, question, found };
  $("out").replaceChildren();
  if (reader === "failed") return finish(null);
  say("Reading the closest clauses"); worker.postMessage({ type: "ask", id: asked, question });
}
function finish(read) {
  if (!pending) return;
  const { question, found } = pending; pending = null;
  const ranked = read ?? found.map((f) => ({ i: f.i, re: null }));
  say(read || !found.length ? "" : "The reading models could not load, so this is a plain word search. Check the result yourself.");
  answer(question, ranked);
}
const TEXT = {
  answer: ["The specification says", ""],
  open: ["Not decided yet", "The clause is there, but its value was left open. Someone has to choose before you build to it."],
  note: ["Only a note to the designer", "This is advice for whoever edits the specification. It is not a requirement."],
  check: ["This may not answer it", "The closest clause is below. Read it before you rely on it."],
  none: ["The specification doesn't seem to say", "Nothing here answers that. You can send a formal question instead."],
};
function answer(question, found) {
  const v = verdict(passages, found), ranked = v.ranked, [title, sub] = TEXT[v.kind], box = el("div", { className: `res ${v.kind}` });
  box.append(el("div", { className: "head" }, title, sub ? el("small", { textContent: sub }) : null));
  const p = v.best && passages[v.best.i];
  const act = el("div", { className: "act" });
  if (p && v.kind !== "none") {
    const body = el("div", {}, where(p), says(v, p), quote(p, v.best.words), act);
    if (innerWidth <= 860) act.append(el("button", { className: "btn main", textContent: `See page ${p.page}`, onclick: () => { goTo(p); $("right").classList.add("show"); } }));
    act.append(copyButton("Copy with reference", () => `"${p.text}"\n${cite(p)}`)); box.append(body); goTo(p);
  } else { box.append(el("div", {}, act)); if (view) show(view.doc, view.page, []); }
  if (v.kind !== "answer") act.append(el("button", { className: "btn", textContent: "Draft an RFI", onclick: (e) => { e.target.hidden = true; const t = el("textarea", { id: "rfi", value: rfi(question, v.kind, p) }); t.setAttribute("aria-label", "Request for information"); act.after(t); act.append(copyButton("Copy RFI", () => t.value)); } }));
  $("try").hidden = true; $("out").replaceChildren(box);
  const rest = ranked.filter((r) => v.kind === "none" || r !== v.best).filter((r) => r.re === null || r.re > (v.kind === "none" ? -8 : Math.max(-6, v.best.re - 8))).slice(0, 4);
  if (rest.length) $("out").append(el("h2", { textContent: v.kind === "none" ? "Closest clauses" : "Also worth a look" }), ...rest.map((r) => row(passages[r.i])));
}
const cite = (p) => `${p.doc.name}, ${p.clause.number ? `clause ${p.clause.number} ${p.clause.title}` : p.clause.title}${p.label && !p.note ? `, item ${p.label.replace(/[().]/g, "")}` : ""}, page ${p.page}`;
function where(p) {
  return el("div", { className: "where" }, el("b", { textContent: `${p.clause.number} ${p.clause.title}`.trim() }), `${p.label && !p.note ? `, item ${p.label.replace(/[().]/g, "")}` : ""}, page ${p.page}${docs.length > 1 ? `, ${p.doc.name}` : ""}${p.note ? " (designer's note)" : ""}`);
}
/** The answer in a few words, when the reader found one that is really in the clause. */
function says(v, p) { return v.kind === "answer" && v.best.words && find(p.text, v.best.words) && v.best.words.length < p.text.length * 0.8 ? el("div", { className: "says", textContent: v.best.words }) : null; }
function find(text, words) { const at = words ? text.toLowerCase().indexOf(words.toLowerCase()) : -1; return at < 0 ? null : [at, at + words.length]; }
function quote(p, words) {
  const box = el("div", { className: "quote" }), hit = find(p.text, words); let at = 0;
  const plain = (to) => {        // text up to `to`, with the answering words marked
    const [a, b] = hit && hit[0] < to && hit[1] > at ? [Math.max(at, hit[0]), Math.min(to, hit[1])] : [to, to];
    box.append(p.text.slice(at, a)); if (b > a) box.append(el("mark", { textContent: p.text.slice(a, b) }), p.text.slice(b, to)); at = to;
  };
  if (p.lead) box.append(el("div", { className: "where", textContent: p.lead }));
  for (const o of p.open.filter((x) => x.kind === "choose")) { plain(o.at); box.append(el("span", { className: "pick", textContent: o.options.length ? `${o.options.join(" or ")}${o.blank ? " or other" : ""}` : "left blank" })); at = o.end; }
  plain(p.text.length); return box;
}
function row(p) { return el("button", { className: "row", onclick: (e) => { document.querySelectorAll(".row").forEach((r) => r.removeAttribute("aria-current")); e.currentTarget.setAttribute("aria-current", "true"); goTo(p); $("right").classList.add("show"); } }, where(p), el("div", { className: "t", textContent: p.text })); }
function copyButton(label, text) { return el("button", { className: "btn", textContent: label, onclick: async (e) => { const b = e.currentTarget; try { await navigator.clipboard.writeText(text()); b.textContent = "Copied"; } catch { b.textContent = "Could not copy"; } setTimeout(() => { b.textContent = label; }, 1500); } }); }
function rfi(question, kind, p) {
  const said = !p || kind === "none" ? "We could not find this in the specification."
    : kind === "open" ? `${cite(p)} covers this but leaves the value open:\n"${p.text}"\nPlease confirm the value to use.`
    : kind === "note" ? `The only mention is a designer's note, not a requirement (${cite(p)}):\n"${p.text}"\nPlease confirm the requirement.`
    : `The closest clause is ${cite(p)}:\n"${p.text}"\nPlease confirm whether it applies.`;
  return `REQUEST FOR INFORMATION\nDocument: ${docs.map((d) => d.name).join(", ")}\n\nQuestion: ${question}\n\n${said}\n\nNeeded by: \nEffect if unanswered: `;
}

// ---------- unfinished ----------
function unfinished() {
  const open = passages.filter((p) => !p.note && p.open.some((o) => o.kind === "choose")), blanks = open.reduce((s, p) => s + p.open.filter((o) => o.kind === "choose").length, 0), notes = passages.filter((p) => p.note).length;
  $("tOpen").textContent = `Unfinished (${blanks})`;
  const sum = el("div", { className: "sum" }, ...[[blanks, "values nobody has chosen"], [open.length, "passages affected"], [notes, "designer's notes still inside"]].map(([n, t]) => el("div", {}, el("strong", { textContent: n.toLocaleString("en") }), t)));
  if (!open.length) return $("pOpen").replaceChildren(sum, el("p", { textContent: "No blanks or bracketed choices found." }));
  const csv = () => ["Document,Clause,Title,Page,Choices,Text", ...open.map((p) => [p.doc.name, p.clause.number, p.clause.title, p.page, p.open.filter((o) => o.kind === "choose").map((o) => [...o.options, ...(o.blank ? ["blank"] : [])].join(" / ")).join("; "), p.text].map((c) => `"${String(c).replace(/"/g, '""').replace(/^([=+\-@])/, "'$1")}"`).join(","))].join("\r\n");
  const save = el("button", { className: "btn", textContent: "Save as a spreadsheet", onclick: () => { const a = el("a", { href: URL.createObjectURL(new Blob(["\ufeff" + csv()], { type: "text/csv" })), download: "unfinished-values.csv" }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); } });
  $("pOpen").replaceChildren(sum, save, el("h2", { textContent: "Fix these before the document goes out" }), ...open.map((p) => { const r = row(p); r.lastChild.replaceWith(quote(p)); r.lastChild.style.fontSize = "15px"; return r; }));
}
function tab(name) { for (const t of ["Ask", "Open"]) { $(`t${t}`).setAttribute("aria-selected", t === name); $(`p${t}`).hidden = t !== name; } }
$("tAsk").onclick = () => tab("Ask"); $("tOpen").onclick = () => tab("Open");

// ---------- the page ----------
let view = null, drawing = null;
const goTo = (p) => show(p.doc, p.page, p.boxes);
async function show(doc, page, boxes) {
  view = { doc, page, boxes }; const mine = view;
  $("pno").textContent = `Page ${page} of ${doc.pdf.numPages}`;
  const pg = await doc.pdf.getPage(page); if (view !== mine) return;
  const wide = $("right").clientWidth - (innerWidth <= 860 ? 16 : 36), base = pg.getViewport({ scale: 1 }), port = pg.getViewport({ scale: Math.min(1.7, Math.max(0.4, wide / base.width)) }), d = Math.min(2, devicePixelRatio || 1);
  drawing?.cancel(); const c = el("canvas", { id: "page", width: port.width * d, height: port.height * d }); c.style.width = `${port.width}px`;
  drawing = pg.render({ canvasContext: c.getContext("2d"), viewport: port, transform: [d, 0, 0, d, 0, 0] });
  try { await drawing.promise; } catch { return; } if (view !== mine) return;
  const marks = boxes.filter((b) => b[0] === page).map(([, x, y, w, h]) => { const [a, b, e, f] = port.convertToViewportRectangle([x - 2, y - h * 0.25, x + w + 2, y + h * 0.95]); const m = el("div", { className: "hl" }); Object.assign(m.style, { left: `${Math.min(a, e)}px`, top: `${Math.min(b, f)}px`, width: `${Math.abs(e - a)}px`, height: `${Math.abs(f - b)}px` }); return m; });
  $("sheet").replaceChildren(c, ...marks);
  $("right").scrollTo({ top: marks.length ? Math.max(0, marks[0].offsetTop - $("right").clientHeight / 3) : 0 });
}
const turn = (n) => { if (view && view.page + n >= 1 && view.page + n <= view.doc.pdf.numPages) show(view.doc, view.page + n, view.boxes); };
$("prev").onclick = () => turn(-1); $("next").onclick = () => turn(1); $("back").onclick = () => $("right").classList.remove("show");
let wait; addEventListener("resize", () => { clearTimeout(wait); wait = setTimeout(() => view && !$("work").hidden && show(view.doc, view.page, view.boxes), 200); });
