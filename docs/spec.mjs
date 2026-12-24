// Turns the text of a specification PDF into clauses that can be cited.
//
// Three things in real specifications look like answers and are not:
//   contents pages, notes written to the designer, and options nobody has chosen yet: "[75][65][_____] dB".
// Contents pages are dropped. Notes and open options are kept and labelled, so the page can warn about them.

/** Lines of one page from pdf.js text items: [{ text, x, y, w, h }], top to bottom. */
export function pageLines(items) {
  const rows = [];
  for (const i of items) {
    if (!i.str.trim()) continue;
    const [x, y] = [i.transform[4], i.transform[5]], h = i.height || Math.abs(i.transform[3]) || 10;
    let row = rows.findLast((r) => Math.abs(r.y - y) < Math.max(2, h * 0.35));
    if (!row) rows.push(row = { y, h, parts: [] });
    row.parts.push({ x, end: x + i.width, s: i.str }); row.h = Math.max(row.h, h);
  }
  return rows.sort((a, b) => b.y - a.y).map(({ y, h, parts }) => {
    parts.sort((a, b) => a.x - b.x);
    let text = "", end = null;
    for (const p of parts) {
      if (end !== null && p.x - end > h * 0.15 && !/\s$/.test(text) && !/^\s/.test(p.s)) text += p.x - end > h * 2.5 ? "   " : " ";
      text += p.s; end = p.end;
    }
    const lead = text.length - text.trimStart().length;
    return { text: text.trim(), x: parts[0].x + (lead ? lead * h * 0.55 : 0), y, w: end - parts[0].x, h };
  });
}

const shape = (t) => t.replace(/\d+/g, "#").replace(/\s+/g, " ");

/** Headers and footers: the same words (numbers aside) at the top or bottom of most pages. */
function furniture(pages) {
  if (pages.length < 3) return () => false;
  const seen = new Map();
  pages.forEach((lines) => {
    const edge = new Set([...lines.slice(0, 3), ...lines.slice(-3)].map((l) => shape(l.text)));
    for (const s of edge) seen.set(s, (seen.get(s) ?? 0) + 1);
  });
  return (l, i, n) => (i < 3 || i >= n - 3) && seen.get(shape(l.text)) >= Math.max(3, pages.length * 0.4) && !/^\**$/.test(l.text);
}

const HEAD = /^[[\]\s]*(?:(?:clause|section|article)\s+)?(\d{1,3}(?:\.\d{1,3}){1,5})\.?\s+(\S.*)$/i;
const TOP = /^[[\]\s]*(?:PART|SECTION|CHAPTER|ARTICLE)\s+(\d{1,2}|[IVX]{1,5})\b[\s:.-]*(.*)$/;
const ITEM = /^[[\]\s]*(\(?(?:[a-z]{1,2}|[A-Z]|\d{1,2}|[ivx]{1,4})(?:\)|\.(?=\s))|[\u2022\u25cf\u25aa\u25e6\uf0b7\uf0a7\u2713\u27a2])\s*(\S.*)$/;
/** An unnumbered heading: a short line in capitals, standing on its own. */
const shouts = (t) => t.length >= 8 && t.length <= 80 && /[A-Z]{4}/.test(t) && !/[a-z]{2}/.test(t) && !/[.;,|_=]$/.test(t) && !/\s{3}/.test(t) && (t.match(/\d/g) ?? []).length < t.length / 4 && t.trim().split(/\s+/).length >= 2;
const LONG = 900;
const STARS = /^\*{10,}$/;
const UNIT = /^(?:kVA|kW|KVA|KW|V|W|A|C|F|K|N|Hz|MPa|MM|CM)\b(?!-)/;   // "1.5 KW", not "2.10.1 X-Ray Tube"

/** Could `next` follow `prev` in an outline? 2.4.9 -> 2.4.10, 2.4.9.1, 2.5, 3.1. Stops "1.5 meters" being a heading. */
export function follows(prev, next) {
  if (!prev) return next.slice(1).every((n) => n <= 2) && next[0] <= 3;
  let i = 0;
  while (i < prev.length && i < next.length && prev[i] === next[i]) i++;
  if (i === next.length) return false;                       // same number again, or an ancestor
  const rest = next.slice(i + 1).every((n) => n <= 2);
  return i === prev.length ? next[i] <= 2 && rest : next[i] > prev[i] && next[i] - prev[i] <= 3 && rest;
}

const numbers = (s) => s.split(".").map(Number);
const join = (a, b) => (/[a-z]-$/.test(a) && /^[a-z]/.test(b) ? a.slice(0, -1) + b : `${a} ${b}`);

/** pages: [lines] -> { name, clauses: [{ number, title, path }], passages: [{ clause, label, text, note, page, boxes }] } */
export function readSpec(pages, name = "Specification") {
  const isFurniture = furniture(pages), clauses = [], passages = [];
  const flat = pages.flatMap((lines, p) => lines.filter((l, i) => !isFurniture(l, i, lines.length)).map((l, i, all) =>
    ({ ...l, page: p + 1, gap: i ? all[i - 1].y - l.y : NaN })));
  const usual = median(flat.map((l) => l.gap).filter((g) => g > 0 && g < 60)) || 12;

  // A contents page lists headings with nothing under them. Its numbers come back later, with text.
  const heads = flat.map((l, i) => { const m = l.text.match(HEAD); return m && !UNIT.test(m[2]) && !/^[a-z]/.test(m[2]) ? { i, key: m[1] } : null; }).filter(Boolean);
  const last = new Map(heads.map((h) => [h.key, h.i]));
  const contents = new Set(heads.filter((h, k) => last.get(h.key) !== h.i && ((heads[k + 1]?.i ?? Infinity) - h.i <= 2 || /\.{4,}|\s{3,}\d+$/.test(flat[h.i].text))).map((h) => h.i));
  let endOfContents = 0, run = [];
  for (const i of contents) {                                 // one unbroken list, near the front
    if (flat[i].page > Math.max(10, pages.length * 0.15) || (run.length && i - run.at(-1) > 15)) break;
    run.push(i);
  }
  if (run.length >= 4) endOfContents = run.at(-1) + 1;

  // Tenders paste several documents together, so numbering jumps. "10.3 REFRIGERANT CONTROLS" in capitals is still a heading.
  const jumps = (title, l) => /^[A-Z][A-Z &/,()'-]{5,70}:?$/.test(title.trim()) && !(l.gap < usual * 0.9);
  let clause = { number: "", title: name, path: [] }, starX = 0, prev = null, cur = null, star = false, noteOpen = false;
  const trail = [];
  const flush = () => { if (cur && /[a-z0-9]/i.test(cur.text)) passages.push(cur); cur = null; };
  const start = (l, text, label, note) => { flush(); cur = { clause, label, text, note, page: l.page, boxes: [] }; add(l); };
  const add = (l) => cur.boxes.push([l.page, round(l.x), round(l.y), round(l.w), round(l.h)]);

  for (let i = endOfContents; i < flat.length; i++) {
    const l = flat[i];
    // Rows of asterisks fence off notes, but real files drop one now and then, so look at what follows instead of counting.
    if (STARS.test(l.text)) {
      const after = flat.slice(i + 1, i + 4).find((n) => !STARS.test(n.text));
      flush(); noteOpen = false; starX = l.x; star = !!after && (/^NOTES?\b/i.test(after.text) || after.x > l.x + 40);
      continue;
    }
    const heading = l.text.match(HEAD);
    if (star && heading && l.x <= starX + 2 && follows(prev, numbers(heading[1])) && !UNIT.test(heading[2])) { flush(); star = false; }
    if (star) {
      const opens = /^(NOTE|Note)\b/.test(l.text);
      if (cur && !opens && l.gap < usual * 1.6 && l.page === cur.page) { cur.text = join(cur.text, l.text); add(l); }
      else if (/[a-z0-9]/i.test(l.text)) start(l, l.text, noteOpen && !opens ? "note, continued" : "note", true);
      noteOpen = true; continue;
    }
    const top = l.text.match(TOP), m = l.text.match(HEAD);
    if (top && l.text.length < 90 && !/[.;,]$/.test(l.text)) {
      flush(); prev = /^\d+$/.test(top[1]) ? [Number(top[1]), 0] : prev;
      continue;
    }
    if (m && !UNIT.test(m[2]) && !/^[a-z]/.test(m[2]) && (follows(prev, numbers(m[1])) || jumps(m[2], l) || (/^1\.0?1$/.test(m[1]) && !(l.gap < usual * 1.3)))) {
      if (/^1\.0?1$/.test(m[1])) trail.length = 0;      // a new section starts counting again
      flush(); prev = numbers(m[1]);
      let title = m[2].replace(/\s*\.{4,}\s*\d*$/, "").replace(/[\][]+$/g, "").trim(), body = "";
      const cut = title.match(/^(.{3,80}?)[.:]\s+([A-Z].{20,})$/);          // "3.2 Curing. Keep the slab wet..."
      if (cut) [title, body] = [cut[1], cut[2]];
      else if (title.length > 90 || (/[a-z]/.test(title) && /\b(shall|must|will)\b/i.test(title))) { body = title; title = ""; }
      while (trail.length && !(m[1] + ".").startsWith(trail.at(-1).number + ".")) trail.pop();
      clause = { number: m[1], title: title || trail.at(-1)?.title || `Clause ${m[1]}`, path: trail.map((t) => t.title), page: l.page };
      trail.push(clause); clauses.push(clause);
      if (body) start(l, body, "", false);
      continue;
    }
    const item = l.text.match(ITEM), turned = cur && l.page !== cur.boxes.at(-1)[0];
    const newPara = !cur || (turned ? /[.:;\]]$/.test(cur.text) : l.gap > usual * 1.45) || (cur.text.length > LONG && (/[.:;]$/.test(cur.text) || cur.text.length > LONG * 1.6));
    if (!item && (newPara || l.gap > usual * 1.2) && shouts(l.text)) {
      flush(); const parent = trail.at(-1);
      clause = { number: parent?.number ?? "", title: l.text.replace(/\s*:$/, ""), path: trail.map((t) => t.title), page: l.page }; continue;
    }
    if (item && (newPara || l.x <= (cur.boxes[0][1] + 1))) start(l, item[2], item[1], false);
    else if (newPara) start(l, l.text, "", false);
    else { cur.text = join(cur.text, l.text); add(l); }
  }
  flush();
  // An item in a list means little without the sentence that introduces it.
  let lead = null;
  for (const p of passages) {
    if (p.note) continue;
    if (lead && lead.clause === p.clause && p.label) p.lead = lead.text;
    else lead = !p.label && /:\s*[\][]*$/.test(p.text) ? p : null;
  }
  for (const p of passages) { p.text = tidy(p.text); p.open = openOptions(p.text); if (p.lead) p.lead = tidy(p.lead); }
  return { name, pages: pages.length, clauses, passages: passages.filter((p) => !/^end of section/i.test(p.text.replace(/[-\s]*/, ""))) };
}

/** One space between words, and no bracket whose partner sits in another paragraph. */
function tidy(text) {
  const t = text.replace(/\s+/g, " ").trim(), drop = new Set(), open = [];
  [...t].forEach((c, i) => { if (c === "[") open.push(i); else if (c === "]" && open.pop() === undefined) drop.add(i); });
  for (const i of open) drop.add(i);
  return drop.size ? [...t].filter((_, i) => !drop.has(i)).join("").replace(/\s+/g, " ").trim() : t;
}

const round = (n) => Math.round(n * 10) / 10;
function median(a) { const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; }

/**
 * Choices the specification has not made: "[75][65][_____] dB" -> [{ options: ["75","65"], blank: true }].
 * One bracket around ordinary words, "[system cabinet, ]", is optional text and is reported as optional.
 */
export function openOptions(text) {
  const out = [];
  for (const m of text.matchAll(/(?:\[[^[\]]*\]\s*)+/g)) {
    const parts = [...m[0].matchAll(/\[([^[\]]*)\]/g)].map((p) => p[1].trim());
    const blank = parts.some((p) => /^_+$/.test(p) || /_{3,}/.test(p)), options = parts.filter((p) => p && !/^_+$/.test(p));
    if (parts.length > 1 || blank) out.push({ kind: "choose", options, blank, at: m.index, end: m.index + m[0].trimEnd().length });
    else if (options.length) out.push({ kind: "optional", options, blank, at: m.index, end: m.index + m[0].trimEnd().length });
  }
  if (!out.some((o) => o.blank)) for (const m of text.matchAll(/_{4,}/g)) out.push({ kind: "choose", options: [], blank: true, at: m.index, end: m.index + m[0].length });
  return out;
}
