// node test.js   engine checks, and certificates for the Python checker to confirm
const E = require('./engine.js'), D = require('./data.json'), fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process'), crypto = require('crypto');
let bad = 0; const ok = (name, c, note = '') => { if (!c) bad++; console.log((c ? 'ok   ' : 'FAIL ') + name + ' ' + note); };
for (const s of ['', 'abc', 'x'.repeat(55), 'x'.repeat(56), 'x'.repeat(64), 'é✓'.repeat(5000)]) if (E.sha256(s) !== crypto.createHash('sha256').update(s).digest('hex')) ok('sha256', false, s.length); ok('sha256 agrees with node', true);
const india = { title: 'India', unit: 't', kind: 'cut', ceil: .05, err: 0, items: D.plants.map(([name, , base, rep]) => ({ name, base, rep })) };
const job = { title: 'AI', unit: 's', kind: 'replace', ceil: 0, err: 0, items: D.lm.rows.map(([k, , n], i) => ({ name: 'r' + i, base: D.lm.guess[k][0], sd: D.lm.guess[k][1], rep: n })) };
const truthI = { honest: india.items.map(x => x.rep), 'one in five lied': india.items.map((x, i) => i % 5 ? x.rep : x.base), 'nobody cut': india.items.map(x => x.base), 'some rose 4%': india.items.map((x, i) => i % 10 ? x.rep : x.base * 1.04) }, truthJ = { measured: D.lm.rows.map(r => r[1]) };
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'promise-')); let files = 0;
for (const [d, T, goal] of [[india, truthI, .5], [india, truthI, .8], [{ ...india, err: .002 }, truthI, .5], [job, truthJ, .5], [job, truthJ, .7]]) {
  const P = E.plan(d, goal); console.log(`\n${d.title} goal ${goal}: ${P.visits.toFixed(1)} checks of ${d.items.length} (equal chances: ${E.flat(d, goal).toFixed(0)}), claimed ${E.claim(d).toPrecision(4)}`);
  for (const [name, t] of Object.entries(T)) {
    const scale = d.kind === 'cut' ? 1 + d.err : 1 - d.err, real = d.kind === 'cut' ? E.total(d) - E.sum(t) * scale : E.sum(t) * scale - E.sum(d.items.map(x => x.rep)), text = E.write(d, P); let over = 0, got = [];
    for (let r = 0; r < 1000; r++) { const f = E.floor(d, P, P.p.map(q => Math.random() < q), t); over += f > real + 1e-6 * Math.abs(real); got.push(f); }
    got.sort((a, b) => a - b); ok('floor above truth at most 6.5%', over <= 65, `${name}: ${over}/1000, truth ${(real / E.claim(d) * 100).toFixed(0)}% of claim, median floor ${(got[500] / E.claim(d) * 100).toFixed(1)}%`);
    const c = E.certificate(d, P, 'draw 77', t), v = E.check(JSON.stringify(c)); ok('page accepts its own certificate', v.ok, v.bad.join());
    const f = path.join(dir, files++ + '.json'); fs.writeFileSync(f, JSON.stringify(c)); console.log('     python: ' + execFileSync('python3', [path.join(__dirname, '../../evenkeel/promise.py'), f]).toString().trim(), '| page', c.floor.toPrecision(6));
    const cheat = (name, g) => { const z = JSON.parse(JSON.stringify(c)); g(z); ok('refuses: ' + name, !E.check(JSON.stringify(z)).ok); };
    if (files < 3) { const first = Object.keys(c.found)[0]; cheat('higher floor', z => z.floor *= 1.01); cheat('changed result', z => z.found[first] *= .5); cheat('dropped result', z => delete z.found[first]); cheat('other number', z => z.seed = 'draw 78'); cheat('edited plan', z => z.plan = z.plan.replace(/^k .*/m, 'k 1')); cheat('extra result', z => z.found[E.draw(z.fingerprint, z.seed, P.p).indexOf(false)] = 1); }
  }
}
ok('a steady 2% error can never prove a 0.9% cut', E.plan({ ...india, err: .02 }, .1) === null);
{ const P = E.plan(india, .5), at = india.items.map((x, i) => i ? x.rep : x.base * 1.05), hit = P.p.map((q, i) => i === 0 || i % 8 === 1), f = E.floor(india, P, hit, at), g = E.floor(india, P, hit, india.items.map(x => x.rep));
  ok('one item at the ceiling lowers the proof but does not erase it', f < g && f > g - 5 * E.claim(india), `${(f / 1e6).toFixed(2)} against ${(g / 1e6).toFixed(2)} Mt`); }
console.log(bad ? `\n${bad} FAILED` : '\nall passed'); process.exit(bad ? 1 : 0);
