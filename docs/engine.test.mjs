// node --test docs/engine.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { SpecIndex, parseClauses, stem } from "./engine.mjs";

const data = JSON.parse(readFileSync(new URL("./data.json", import.meta.url), "utf8"));
const index = new SpecIndex(data.documents);

test("the browser engine gives the Python result on every benchmark question", () => {
  assert.equal(data.questions.length, 50);
  for (const { q, engine } of data.questions) {
    const got = index.query(q);
    assert.equal(got.verdict, engine.verdict, q);
    assert.equal(got.doc?.id ?? null, engine.doc, q);
    assert.ok(Math.abs(got.score - engine.score) < 1e-9, q);
    assert.deepEqual(got.missing, engine.missing, q);
  }
});

test("pasted clauses: the first line is the title, single lines get a number", () => {
  const got = parseClauses("Pumps\nPumps shall run at 40 percent.\n\n\nFences shall be 2 m high.");
  assert.deepEqual(got.map((c) => [c.title, c.text]), [
    ["Pumps", "Pumps shall run at 40 percent."], ["Clause 2", "Fences shall be 2 m high."]]);
  const own = new SpecIndex(got);
  assert.equal(own.query("How high shall fences be?").doc.title, "Clause 2");
  assert.equal(own.query("What pressure must pumps reach?").verdict, "PARTIAL");
});

test("degenerate input stays silent", () => {
  assert.equal(index.query("").verdict, "SILENCE");
  assert.equal(index.query("what is the").verdict, "SILENCE");
  assert.equal(new SpecIndex([]).query("UPS runtime").verdict, "SILENCE");
  assert.equal(stem("batteries"), "battery");
});
