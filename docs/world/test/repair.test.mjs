import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { createRequire } from 'node:module'; import vm from 'node:vm';
import * as R from '../repair.js';
const D = JSON.parse(fs.readFileSync(new URL('../assets/data.json', import.meta.url)));
const E = vm.runInNewContext(fs.readFileSync(new URL('../prove.js', import.meta.url), 'utf8') + ';Promise1', { TextEncoder, module: undefined });
const plan = p => { const q = E.plan(R.asList(p), .5); return q && Math.ceil(q.visits); };
const provable = (p, i, err) => R.check(100 * (1 - p[i] / p[5]), err).provable;

test('India: the counts shown on the page', () => {
  const y = D.plants.filter(p => p[6]); assert.equal(D.plants.length, 488); assert.equal(y.length, 262);
  const n = (i, e) => y.filter(p => provable(p, i, e)).length;
  assert.deepEqual([n(6, 2), n(7, 2), n(7, 1)], [30, 240, 253]);
  assert.equal(D.plants.filter(p => !provable(p, 7, 2)).length, 36);
});
test('England: years until halving leakage at 1.8% a year shows in the figures', () => {
  assert.equal(R.yearsToProve(1.8, 8), 5); assert.equal(R.yearsToProve(1.8, 8, 8), 9); assert.equal(R.yearsToProve(1.8, 8, 8, 100), 1);
});
test('Paris: the money totals', () => {
  const s = a => a.reduce((x, y) => x + y[0], 0); assert.equal(D.money.length, 27); assert.equal(s(D.money), 14465); assert.equal(s(D.money.filter(m => !m[1])), 10565);
});
test('every starting promise fails all six gates, and each fix opens its own gate and keeps the earlier ones open', () => {
  for (const k in R.PRESETS) { let p = R.fresh(k); assert.deepEqual(R.status(p), Array(6).fill(false), k);
    R.GATES.forEach((g, i) => { p = g.fix(p, plan); const s = R.status(p); for (let j = 0; j <= i; j++) assert.ok(s[j], `${k}: ${R.GATES[j].id} after ${g.id}`); });
    assert.ok(p.visits > 0 && p.visits <= p.sites); assert.equal(R.words(p).length, 6); }
});
test('no fixed promise can be met by doing nothing, whatever the errors do', () => {
  let r = 0;
  for (let cut = .5; cut <= 12; cut += .5) for (const err of [.5, 1, 2, 5, 8, 12, 20]) {
    let p = { ...R.fresh('energy'), cut, err }; p = R.GATES[1].fix(R.GATES[0].fix(p)); assert.ok(R.total(p) < 100);
    for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) { r++;       // true figure stays at T; the start is read as S, the end as F
      const T = 100, S = T / (1 - a * p.err / 100), F = T / (1 + b * p.err / 100); assert.ok(F > S * (1 - R.total(p) / 100) , `${cut} ${err} ${a} ${b}`); }
  } assert.ok(r > 1000);
});
test('a proof is never above the truth more often than allowed', () => {
  let p = R.fresh('energy'); for (const g of R.GATES) p = g.fix(p, plan); const d = R.asList(p), P = E.plan(d, .5);
  for (const lie of [1, 2, 4]) { const seen = d.items.map((x, i) => i % lie ? x.rep : x.base), real = E.total(d) - E.sum(seen); let bad = 0;
    for (let k = 0; k < 600; k++) bad += E.floor(d, P, P.p.map(q => Math.random() < q), seen) > real + 1e-6 * E.total(d); assert.ok(bad <= 45, `${bad} of 600`); }
});
