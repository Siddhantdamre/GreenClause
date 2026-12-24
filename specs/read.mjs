// node specs/read.mjs [file.pdf ...]   Parse specification PDFs. With no names, reads everything in specs/pdf.
import { readFileSync, readdirSync } from "node:fs";
import { basename } from "node:path";
import { getDocument } from "pdfjs-dist/legacy/build/pdf.mjs";
import { pageLines, readSpec } from "../docs/spec.mjs";

export async function readPdf(file) {
  const doc = await getDocument({ data: new Uint8Array(readFileSync(file)), verbosity: 0 }).promise, pages = [];
  for (let p = 1; p <= doc.numPages; p++) pages.push(pageLines((await (await doc.getPage(p)).getTextContent()).items));
  return { pages, spec: readSpec(pages, basename(file, ".pdf")) };
}
export const all = () => readdirSync("specs/pdf").filter((f) => f.endsWith(".pdf")).map((f) => `specs/pdf/${f}`);

if (process.argv[1]?.endsWith("read.mjs")) {
  for (const f of process.argv.length > 2 ? process.argv.slice(2) : all()) {
    const { pages, spec } = await readPdf(f);
    // Completeness: headings printed on the contents pages, against clauses found in the body.
    const toc = new Set(), body = new Set(spec.clauses.map((c) => c.number));
    let ended = false;
    for (const l of pages.flat()) { if (/End of Section Table/i.test(l.text)) ended = true; const m = !ended && l.text.match(/^[[\]\s]*(\d+(?:\.\d+)+)\s+\S/); if (m) toc.add(m[1]); }
    const lost = ended ? [...toc].filter((n) => !body.has(n)) : [];
    const p = spec.passages;
    console.log(`${spec.name}: ${spec.pages} pages, ${spec.clauses.length} clauses${ended ? ` (${toc.size - lost.length}/${toc.size} of the contents list${lost.length ? ", missing " + lost.slice(0, 8).join(" ") : ""}; extra ${[...body].filter((n) => !toc.has(n)).slice(0, 6).join(" ")})` : ""}, ${p.length} passages, ${p.filter((x) => x.note).length} notes, ${p.filter((x) => !x.note && x.open.some((o) => o.kind === "choose")).length} with open choices`);
  }
}
