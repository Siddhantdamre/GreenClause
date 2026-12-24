// The promise engine: plan which items to check, draw them from a public number, and give the most that can honestly be claimed.
// Same rule as evenkeel/exact.py (the list is fixed before the draw). Four fifths of the evidence bets the most allowed, k, and one
// fifth bets half of it, so that a single item found at the ceiling cannot wipe out the whole proof (experiments/RESULTS_10.md). evenkeel/promise.py checks its certificates.
const Promise1 = (() => {
  const enc = s => new TextEncoder().encode(s);
  const K = [], H0 = []; for (let n = 2; K.length < 64; n++) { let ok = 1; for (let d = 2; d * d <= n; d++) if (n % d === 0) { ok = 0; break; } if (ok) { const f = x => (x - Math.floor(x)) * 4294967296 >>> 0; if (H0.length < 8) H0.push(f(Math.sqrt(n))); K.push(f(Math.cbrt(n))); } }
  function sha256(text) {
    const a = enc(text), L = a.length, b = new Uint8Array(((L + 72) >> 6) << 6), v = new DataView(b.buffer), h = H0.slice(), w = new Uint32Array(64);
    b.set(a); b[L] = 128; v.setUint32(b.length - 8, Math.floor(L / 536870912)); v.setUint32(b.length - 4, (L << 3) >>> 0);
    const r = (x, n) => (x >>> n) | (x << (32 - n));
    for (let o = 0; o < b.length; o += 64) {
      for (let i = 0; i < 16; i++) w[i] = v.getUint32(o + 4 * i);
      for (let i = 16; i < 64; i++) w[i] = w[i - 16] + w[i - 7] + (r(w[i - 15], 7) ^ r(w[i - 15], 18) ^ (w[i - 15] >>> 3)) + (r(w[i - 2], 17) ^ r(w[i - 2], 19) ^ (w[i - 2] >>> 10));
      let [A, B, C, D, E, F, G, H] = h;
      for (let i = 0; i < 64; i++) { const t = (H + (r(E, 6) ^ r(E, 11) ^ r(E, 25)) + ((E & F) ^ (~E & G)) + K[i] + w[i]) >>> 0, u = ((r(A, 2) ^ r(A, 13) ^ r(A, 22)) + ((A & B) ^ (A & C) ^ (B & C))) >>> 0; H = G; G = F; F = E; E = (D + t) >>> 0; D = C; C = B; B = A; A = (t + u) >>> 0; }
      [A, B, C, D, E, F, G, H].forEach((x, i) => h[i] = (h[i] + x) >>> 0);
    }
    return h.map(x => x.toString(16).padStart(8, '0')).join('');
  }
  const ALPHA = 0.05, NEED = Math.log(1 / ALPHA), BETS = [[0.8, 1], [0.2, 0.5]], PLAN = NEED - Math.log(BETS[0][0]), sum = a => a.reduce((x, y) => x + y, 0);

  // An item becomes a hidden cost c >= 0 with a guess m. "cut": c = ceiling - true value. "replace": c = what the old way would have cost.
  const guess = (d, x) => d.kind === 'cut' ? Math.max(0, x.base * (1 + d.ceil) - x.rep) : x.base;
  const cost = (d, x, seen) => d.kind === 'cut' ? Math.max(0, x.base * (1 + d.ceil) - seen) : seen;
  const less = d => d.kind === 'cut' ? sum(d.items.map(x => x.base)) * d.ceil : sum(d.items.map(x => x.rep));
  const total = d => sum(d.items.map(x => x.base)), claim = d => total(d) - sum(d.items.map(x => x.rep));
  // a steady error e of the checker: every true value may be (1+e) times the measured one
  const after = (d, f) => d.kind === 'cut' ? (1 + d.err) * f - d.err * total(d) : f - d.err * (f + sum(d.items.map(x => x.rep)));
  const before = (d, f) => d.kind === 'cut' ? (f + d.err * total(d)) / (1 + d.err) : (f + d.err * sum(d.items.map(x => x.rep))) / (1 - d.err);

  function step(p, k, m, c) {                                               // log of the factor; c === null when not checked
    if (p >= 1) return c === null ? NaN : k * c;
    const km = Math.min(k * m, -Math.log1p(-p)); if (c === null) return km;
    const left = -Math.expm1(Math.log1p(-p) + km - k * c); return left > 0 ? k * c + Math.log(left / p) : -Infinity;
  }
  function drag(p, k, m, sd) {                                              // average widening of the gap by one item
    if (p >= 1) return 0; let a = 0; for (const c of [Math.max(0, m - sd), m + sd]) { const s = step(p, k, m, c); if (s === -Infinity) return Infinity; a += (k * c - p * s) / 2; }
    return Math.max(0, a - (1 - p) * step(p, k, m, null)) / k;
  }
  // Fewest (or cheapest) checks whose expected floor reaches the goal, a share of the claimed saving. null: no amount of checking can.
  function plan(d, goal) {
    const C = claim(d), want = before(d, goal * C), gap = C - want, m = d.items.map(x => guess(d, x)), w = d.items.map(x => d.kind === 'cut' ? 1 : x.base), sd = d.items.map(x => x.sd || 0), noisy = sd.some(s => s > 0);
    if (!(C > 0) || !(gap > 1e-9 * C)) return null;
    let best = null;
    for (const j of noisy ? [1, 1.25, 1.6, 2, 2.6, 3.4, 4.5, 6, 8] : [1])
      for (let i = 0; i < 260; i++) {
        const k = PLAN / gap * Math.pow(1.03, i), p = m.map(x => { const q = -Math.expm1(-k * x * j); return q > .995 ? 1 : Math.max(q, 1e-6); });
        if (PLAN / k + (noisy ? sum(p.map((q, t) => drag(q, k, m[t], sd[t]))) : 0) <= gap * (1 + 1e-12)) { const pay = sum(p.map((q, t) => q * w[t])); if (!best || pay < best.pay) best = { k, p, pay, visits: sum(p) }; break; }
      }
    return best;
  }
  // Same proof rule, every item equally likely to be checked: what picking at random costs.
  function flat(d, goal) {
    const C = claim(d), gap = C - before(d, goal * C), m = d.items.map(x => guess(d, x)), sd = d.items.map(x => x.sd || 0); let lo = 0, hi = 1;
    const ok = p => { for (let i = 0; i < 120; i++) { const k = PLAN / gap * Math.pow(1.06, i); if (PLAN / k + sum(m.map((x, t) => drag(p, k, x, sd[t]))) <= gap) return true; } return false; };
    for (let i = 0; i < 12; i++) { const q = (lo + hi) / 2; ok(q) ? hi = q : lo = q; } return hi * m.length;
  }
  const clean = s => String(s).replace(/[\t\r\n]+/g, ' ').trim();
  function write(d, P) {                                                    // the plan as text: this is what gets fingerprinted
    return ['promise-check 2', clean(d.title), clean(d.unit), 'kind ' + d.kind, 'ceiling ' + d.ceil, 'steady error ' + d.err, 'k ' + P.k, 'items ' + d.items.length]
      .concat(d.items.map((x, i) => [clean(x.name), x.base, x.rep, P.p[i]].join('\t'))).join('\n');
  }
  function read(text) {
    const L = text.split('\n'), num = (i, w) => { if (!L[i] || !L[i].startsWith(w + ' ')) throw Error('The plan is damaged.'); return +L[i].slice(w.length + 1); };
    if (L[0] === 'promise-check 1') throw Error('This certificate was made by an earlier version of this page. Make a new one.');
    if (L[0] !== 'promise-check 2') throw Error('This is not a promise certificate.');
    const kind = (L[3] || '').slice(5), n = num(7, 'items'), items = [], p = [], d = { title: L[1], unit: L[2], kind, ceil: num(4, 'ceiling'), err: num(5, 'steady error'), items }, k = num(6, 'k');
    if (!['cut', 'replace'].includes(kind) || L.length !== n + 8) throw Error('The plan is damaged.');
    for (const l of L.slice(8)) { const a = l.split('\t'); items.push({ name: a[0], base: +a[1], rep: +a[2] }); p.push(+a[3]); }
    if (!(k > 0) || !(d.ceil >= 0) || !(d.err >= 0 && d.err < 1) || items.some((x, i) => !(x.base >= 0 && x.rep >= 0 && p[i] > 0 && p[i] <= 1))) throw Error('The plan holds an impossible number.');
    return { d, P: { k, p } };
  }
  const draw = (print, seed, p) => p.map((q, i) => parseInt(sha256(print + '|' + clean(seed) + '|' + i).slice(0, 13), 16) / 4503599627370496 < q);
  function floor(d, P, hit, seen) {                                         // seen[i]: what the check found, for every item drawn
    const m = d.items.map(x => guess(d, x)), live = BETS.map(([w, b]) => { const k = b * P.k; return [Math.log(w) + sum(d.items.map((x, i) => step(P.p[i], k, m[i], hit[i] ? cost(d, x, seen[i]) : null))), k]; }).filter(a => a[0] > -Infinity);
    if (!live.length) return after(d, -less(d));
    let lo = Math.max(...live.map(([s, k]) => (s - NEED) / k)), hi = lo + Math.log(live.length) / Math.min(...live.map(a => a[1]));
    for (let i = 0; i < 80; i++) { const x = (lo + hi) / 2, z = live.map(([s, k]) => s - k * x), t = Math.max(...z); t + Math.log(sum(z.map(v => Math.exp(v - t)))) > NEED ? lo = x : hi = x; }
    return after(d, Math.max(0, lo) - less(d));
  }
  const over = (d, hit, seen) => d.kind === 'cut' ? d.items.filter((x, i) => hit[i] && seen[i] > x.base * (1 + d.ceil) * (1 + 1e-12)).length : 0;
  function check(text) {                                                    // re-do a certificate from nothing but its own text
    let c; try { c = JSON.parse(text); } catch { throw Error('This is not a complete certificate. Copy all of it, from the first bracket to the last.'); }
    if (!c || typeof c.plan !== 'string' || typeof c.found !== 'object' || !c.found) throw Error('This is not a promise certificate.');
    const { d, P } = read(c.plan), print = sha256(c.plan), hit = draw(print, c.seed, P.p), seen = {}, bad = [];
    if (print !== c.fingerprint) bad.push('The plan was changed after it was fingerprinted.');
    hit.forEach((h, i) => { const v = c.found[i]; if (h && !(typeof v === 'number' && v >= 0 && isFinite(v))) bad.push(`"${d.items[i].name}" was drawn, but its result is missing.`); else if (!h && v !== undefined) bad.push(`"${d.items[i].name}" was not drawn, but a result was added.`); else if (h) seen[i] = v; });
    if (over(d, hit, seen)) bad.push('A checked item was above the ceiling, so the guarantee does not hold.');
    let f = null; if (!bad.length) { f = floor(d, P, hit, seen); if (!(Math.abs(f - c.floor) <= 1e-6 * (1 + Math.abs(f)))) bad.push(`The stated result (${c.floor}) does not follow from the checks (${f}).`); }
    return { ok: !bad.length, bad, floor: f, d, checked: hit.filter(Boolean).length };
  }
  const certificate = (d, P, seed, seen) => { const plan = write(d, P), print = sha256(plan), hit = draw(print, seed, P.p), found = {}; hit.forEach((h, i) => { if (h) found[i] = seen[i]; }); return { plan, seed: clean(seed), fingerprint: print, found, floor: floor(d, P, hit, seen) }; };
  return { sha256, plan, flat, write, read, draw, floor, check, certificate, claim, total, over, guess, sum };
})();
if (typeof module !== 'undefined') module.exports = Promise1;
