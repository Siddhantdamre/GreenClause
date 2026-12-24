import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import { follows, openOptions, pageLines, readSpec } from "./spec.mjs";
import { Reader } from "./answer.mjs";
import { LIMITS, SpecSearch, stem, verdict } from "./search.mjs";

/** Lines 12 points apart; "" leaves a gap; leading spaces indent. */
const page = (...rows) => rows.map((t, i) => ({ text: t.trim(), x: 72 + (t.length - t.trimStart().length) * 6, y: 720 - i * 12, w: t.length * 6, h: 10 })).filter((l) => l.text);
const read = (...pages) => readSpec(pages.map((p) => page(...p)), "test");
const STAR = "  " + "*".repeat(40), numbers = (s) => s.clauses.map((c) => c.number);

test("numbered headings become clauses, with their path and page", () => {
  const s = read(["1.1 GENERAL", "", "Read all of it.", "", "1.1.1 Meters", "", "Provide a meter."], ["1.2 X-Ray Tube", "", "Provide a tube."]);
  assert.deepEqual(numbers(s), ["1.1", "1.1.1", "1.2"]);
  assert.deepEqual(s.clauses[1].path, ["GENERAL"]);
  assert.equal(s.passages.at(-1).page, 2);
});

test("quantities and cross-references at the start of a line are not headings", () => {
  const s = read(["1.1 SPACING", "", "Keep supports no more than", "1.5 meters apart, and trench covers", "2.5 KW or more away from", "9.4 Pumps as listed."]);
  assert.deepEqual(numbers(s), ["1.1"]);
  assert.match(s.passages[0].text, /1\.5 meters apart/);
});

test("outline order", () => {
  for (const [a, b] of [[[2, 4, 9], [2, 4, 10]], [[2, 4, 9], [2, 4, 9, 1]], [[2, 4, 9], [2, 5]], [[2, 4, 9], [3, 1]]]) assert.ok(follows(a, b), `${a} -> ${b}`);
  for (const [a, b] of [[[2, 4], [2, 4]], [[2, 4, 1], [2, 4]], [[2, 4], [9, 1]]]) assert.ok(!follows(a, b), `${a} -> ${b}`);
});

test("a tender that restarts its numbering is cited by the right number", () => {
  const s = read(["2.1 SCHEDULE", "", "Bids close in May.", "", "10.3 REFRIGERANT FLOW CONTROLS", "", "Provide controls.", "", "10.3.1 Solenoid Valve", "", "Provide a valve."]);
  assert.deepEqual(numbers(s), ["2.1", "10.3", "10.3.1"]);
});

test("the contents pages are dropped, not searched", () => {
  const toc = ["1.1 SCOPE", "1.2 PIPES", "1.3 PUMPS", "1.4 VALVES", "1.5 TESTS"];
  const s = read(toc, toc.flatMap((t) => [t, "", `Text about ${t.slice(4)}.`, ""]));
  assert.equal(s.clauses.length, 5);
  assert.ok(s.clauses.every((c) => c.page === 2));
});

test("designer's notes are labelled, and a missing row of asterisks does not swallow the document", () => {
  const s = read(["1.1 NOISE", STAR, "          NOTE: Use 65 dB for small units.", STAR, "", "Sound must not exceed 70 dB."]);
  assert.deepEqual(s.passages.map((p) => p.note), [true, false]);
  const lost = read(["1.1 NOISE", STAR, "          NOTE: Use 65 dB for small units.", "", "1.2 HEAT", "", "Keep it below 40 degrees."]);
  assert.deepEqual(numbers(lost), ["1.1", "1.2"]);
  assert.equal(lost.passages.at(-1).note, false);
});

test("undecided values are found where they are", () => {
  const text = "Must not exceed [75][65][_____] dB in the [system cabinet, ]room.", [a, b] = openOptions(text);
  assert.deepEqual([a.kind, a.options, a.blank, text.slice(a.at, a.end)], ["choose", ["75", "65"], true, "[75][65][_____]"]);
  assert.equal(b.kind, "optional");
  assert.equal(openOptions("Provide 3 pumps.").length, 0);
  const p = read(["1.1 NOISE", "", "Must   not exceed [75][65] dB at full load. ]"]).passages[0];
  assert.equal(p.text, "Must not exceed [75][65] dB at full load.");
  assert.equal(p.text.slice(p.open[0].at, p.open[0].end), "[75][65]");
});

test("list items keep the sentence that introduces them", () => {
  const s = read(["1.1 BATTERY", "", "The battery must have:", "", "a. A life of 10 years.", "b. Sealed cells."]);
  assert.deepEqual(s.passages.map((p) => [p.label, p.lead]), [["", undefined], ["a.", "The battery must have:"], ["b.", "The battery must have:"]]);
});

test("pdf text pieces join into lines in reading order", () => {
  const item = (str, x, y, width) => ({ str, width, height: 10, transform: [10, 0, 0, 10, x, y] });
  assert.deepEqual(pageLines([item("below", 72, 600, 30), item("pump", 105, 700, 25), item("Fire", 72, 700.5, 25)]).map((l) => l.text), ["Fire pump", "below"]);
});

const spec = read(["1.1 NOISE", STAR, "          NOTE: Small units should be near 65 dB loud.", STAR, "", "Loud units: not over [75][65] dB.", "", "1.2 WARRANTY", "", "Provide a 2 year warranty on the pump."]);
test("search understands site words, and the verdict respects notes, open values and limits", () => {
  const s = new SpecSearch(spec.passages), limits = { ...LIMITS, note: 5 }, sure = [9, 15], no = [-11, -25];
  const say = (...r) => verdict(spec.passages, r.map(([i, [re, qa]]) => ({ i, re, qa: qa ?? 0, bm: re > 0 ? 1 : 0, cos: re > 0 ? 0.7 : 0, cov: re > 0 ? 1 : 0 })), limits);
  assert.equal(spec.passages[s.words("How long is the pump guarantee?")[0].i].clause.number, "1.2");
  assert.deepEqual(s.words("zebra"), []);
  assert.equal(say([2, sure]).kind, "answer");
  assert.equal(say([2, no]).kind, "none");
  assert.equal(say([2, [null]]).kind, "check");                 // the models could not load
  assert.equal(say([1, sure]).kind, "open");
  assert.equal(say([0, sure]).kind, "note");
  assert.equal(say([0, sure], [1, [8, 14]]).best.i, 1);          // the requirement, not the note beside it
  assert.equal(say([0, sure], [1, no]).best.i, 0);
  assert.equal(say([1, no], [2, sure]).best.i, 2);
  assert.equal(say().kind, "none");
});

test("spelling and endings do not hide a match", () => {
  for (const [a, b] of [["guaranteed", "guarantee"], ["colour", "color"], ["fibres", "fiber"], ["tripping", "trip"], ["installed", "installing"], ["manufactured", "manufacture"]]) assert.equal(stem(a), stem(b), `${a} / ${b}`);
  assert.notEqual(stem("four"), stem("for"));
});

// Stand-ins for the models: "meaning" knows one pair of words, relevance likes "warranty", reading returns the first number.
const fake = { vectors: async (t) => t.map((x) => (/warranty|promise/i.test(x) ? [1, 0] : [0, 1])), relevance: async (q, t) => t.map((x) => (/warranty/i.test(x) ? 5 : -5)), read: async (q, t) => ({ score: 5, words: t.match(/\d+ \w+/)?.[0] ?? "" }) };
test("a question in other words is found by meaning once the document is learnt", async () => {
  const r = new Reader(fake, spec.passages), q = "Maker's promise?";
  assert.deepEqual(await r.ask(q), []);                                    // no word in common, nothing learnt yet
  await r.index();
  const [best] = await r.ask(q);
  assert.equal(spec.passages[best.i].clause.number, "1.2"); assert.equal(best.words, "2 year");
  assert.ok((await r.ask(q, { skip: (p) => p.clause.number === "1.2" })).every((x) => spec.passages[x.i].clause.number !== "1.2"));
  assert.equal(await r.ask("pump", { rest: async () => false }), null);    // a newer question arrived
});

// Needs the PDFs, which are not in git: node specs/fetch.mjs
test("real specifications: known clauses read correctly", { skip: !existsSync("docs/samples/ups.pdf") }, async () => {
  const { readPdf } = await import("../specs/read.mjs"), { spec: ups } = await readPdf("docs/samples/ups.pdf");
  const sound = ups.passages.filter((p) => p.clause.number === "1.8.2");
  assert.ok(sound[0].note && !sound.at(-1).note && sound.at(-1).open.some((o) => o.options.includes("75") && o.blank));
  assert.ok(ups.clauses.length > 150);
});
