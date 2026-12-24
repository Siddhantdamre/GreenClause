// The page: which stop is showing, what its controls do, and the promise the visitor carries.
import { World, ROUTE, RED, BLUE } from './world.js';
import * as R from './repair.js';
const E = Promise1, $ = i => document.getElementById(i), STOPS = ['start', ...ROUTE, 'end'], NAMES = ['Start', 'India', 'England', 'Tokyo', 'Paris', 'Miami', 'Inspections', 'Result'];
const fmt = (x, d = 1) => (+x).toLocaleString('en', { maximumFractionDigits: d }), esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), world = new World($('c'), $('labels'), $('veil'));
let D, stop = 'start', S = { p: R.fresh('energy'), start: null, iy: 6, ie: 2, wy: 1, ws: 0, met: [true, true, false, true], tk: 2, pp: 0, md: 365, vy: 6, vt: 'honest', seed: 1, buyer: 'fund', hold: 500, bill: 1000000 };
const seg = (id, v, f) => { const b = $(id); b.onclick = e => { const x = e.target.closest('button'); if (x) f(x.dataset.v); }; press(id, v); }, press = (id, v) => { for (const b of $(id).children) b.setAttribute('aria-pressed', b.dataset.v === String(v)); };
const big = (n, val, lab, text, ok) => { $(n).textContent = val; $(lab).textContent = text; $(n).parentNode.classList.toggle('ok', ok); };
const bars = (id, rows, max) => { $(id).innerHTML = rows.map(([t, v, s, c]) => `<div class="${c || ''}"><span>${t}</span><b>${s}</b><i style="width:${Math.max(0, Math.min(100, v / max * 100)).toFixed(1)}%"></i></div>`).join(''); };
const plan = p => { const q = E.plan(R.asList(p), .5); return q ? Math.ceil(q.visits) : p.sites; }, here = k => world.now?.name === k ? world.now : null;

// ---------- each stop: draw() puts the controls' state on the page and into the 3D place
const provable = (p, i, err) => R.check(100 * (1 - p[i] / p[5]), err).provable, YEAR = { 6: '2025-26', 7: '2026-27' };
const list = i => { const y = D.plants.filter(p => p[6] && p[8]); return { title: 'India', unit: 't', kind: 'cut', ceil: .05, err: 0, items: y.map(p => ({ name: p[0], base: p[8], rep: Math.round(p[8] * p[i] / p[5]) })) }; };
const memo = {}, planFor = i => memo[i] ||= (() => { const d = list(i); return { d, P: E.plan(d, .5) }; })();
const draw = {
  start() { const p = S.p; press('kinds', p.kind); for (const [i, k] of [['fcut', 'cut'], ['ferr', 'err'], ['fsites', 'sites']]) if (document.activeElement !== $(i)) $(i).value = p[k]; $('startwords').textContent = R.words(p)[0]; },
  india() { press('iy', S.iy); press('ie', S.ie); const y = D.plants.filter(p => p[6]), n = y.filter(p => provable(p, S.iy, S.ie)).length; big('in', n, 'inlab', `of 262 plants have a target big enough for a clean audit to prove a cut`, n > 131); here('india')?.paint(p => provable(p, S.iy, S.ie) ? BLUE : RED); },
  water() { const t = R.yearsToProve(1.8, 8, 8, S.ws), cut = 1.8 * S.wy, c = R.check(cut, 8, 8, S.ws); $('wy').value = S.wy; $('ws').value = S.ws; $('wyv').textContent = S.wy; $('wsv').textContent = S.ws + '%'; big('wn', fmt(cut) + '%', 'wlab', c.provable ? `cut after ${S.wy} years. Error alone can't explain it.` : `cut after ${S.wy === 1 ? 'one year' : S.wy + ' years'}. Error alone could show it, so wait until year ${t}.`, c.provable); here('water')?.gauge(100 - cut, 100 - c.need, c.provable); },
  tokyo() { press('tk', S.tk); const N = ['Dow Jones sustainability index', 'FTSE4Good index', 'MSCI Japan ESG leaders index', 'CDP climate score, A- or better'], m = S.met.filter(x => !x).length, due = m >= S.tk; $('targets').innerHTML = N.map((n, i) => `<button data-i="${i}" id="tg${i}" aria-pressed="${S.met[i]}"><span>${n}</span><b>${S.met[i] ? 'Met' : 'Missed'}</b></button>`).join(''); big('tn', due ? '¥60m' : '¥0', 'tlab', due ? 'owed as a donation under this rule' : m ? `owed. A headline would still say the promise was broken.` : 'owed. Every target was met.', !due); here('tokyo')?.misses(S.met, S.tk); },
  paris() { press('pp', S.pp); const t = D.money.reduce((a, m) => a + m[0], 0), u = D.money.filter(m => !m[1]).reduce((a, m) => a + m[0], 0); S.pp ? big('pn', '€0', 'plab', 'left in the dark, if all of it were published. This is a what-if.', true) : big('pn', Math.round(u / t * 100) + '%', 'plab', `of the money, €${fmt(u / 1000)}bn of €${fmt(t / 1000)}bn, where we could not find out if the promise was kept`, false); here('paris')?.publish(S.pp); },
  miami() { const t = D.tower; $('md').value = S.md; $('mdv').textContent = S.md; bars('mb', [['Before-and-after claimed', t.ba_claim, fmt(t.ba_claim) + '%', 'r'], ['It had really saved', t.ba_true, fmt(t.ba_true) + '%', 'g'], [`Random days claimed (range ${fmt(t.ek_low)} to ${fmt(t.ek_high)})`, t.ek_claim, fmt(t.ek_claim) + '%'], ['It had really saved, on fewer changes', t.ek_true, fmt(t.ek_true) + '%', 'g']], t.ba_claim); here('miami')?.day(S.md); },
  visits() {
    press('vy', S.vy); $('vt').value = S.vt; const { d, P } = planFor(S.vy), real = d.items.map((x, i) => S.vt === 'none' || S.vt === 'fifth' && i % 5 === 0 ? x.base : x.rep), hit = E.draw(E.sha256(E.write(d, P)), 'draw ' + S.seed, P.p), C = E.claim(d), f = Math.max(0, E.floor(d, P, hit, real)), T = E.total(d) - E.sum(real), n = hit.filter(Boolean).length;
    big('vn', n, 'vlab', `of 262 plants visited. Equal chances for all would need about ${Math.round(memo['f' + S.vy] ||= E.flat(d, .5))}.`, true); bars('vb', [['Cut that was claimed', C, fmt(C / 1e6) + ' Mt', 'g'], ['Cut that really happened (made up)', T, fmt(T / 1e6) + ' Mt', 'g'], ['Cut these visits prove', f, fmt(f / 1e6) + ' Mt']], C); here('visits')?.paint(() => 0xcfd9dd, (p, i) => hit[i]);
  },
  end() {
    $('endwords').innerHTML = R.words(S.p).map(w => `<p>${esc(w)}</p>`).join(''); press('buyer', S.buyer); const y = D.plants.filter(p => p[6]), n = (i, e) => y.filter(p => provable(p, i, e)).length, v = i => Math.round(planFor(i).P.visits);
    bars('eb', [['Provable after one year', n(6, 2), `${n(6, 2)} of 262`, 'r'], ['After two years', n(7, 2), `${n(7, 2)} of 262`], ['And with a 1% audit', n(7, 1), `${n(7, 1)} of 262`], ['Visits to prove half the one-year cut', v(6), v(6), 'g'], ['Visits to prove half the two-year cut', v(7), v(7)]], 262); worth();
  },
};
function worth() {
  const b = S.buyer, had = document.activeElement?.id, W = $('worth');
  if (b === 'fund') { W.innerHTML = `<label for="hold">Your sustainability-linked bonds, € million<input id="hold" type="number" min="1" max="100000" value="${S.hold}"></label><div class="bars" id="wb"></div><p class="note">If your bonds look like Euronext's list: 73% unchecked (range 52 to 93%), and a typical penalty of 0.25% a year. You only gain it if a target was missed and the clause pays bondholders; in 5 of 38 bonds it pays a third party. Pension funds alone hold <a href="https://www.thinkingaheadinstitute.org/research-papers/global-pension-assets-study-2026/">$68.3 trillion</a>, but new sales of these bonds <a href="https://thedocs.worldbank.org/en/doc/1a3c7d154791586710353c7243847215-0340012026/original/WBG-TRE-Labeled-Sustainable-Bonds-Market-Update-2026-Q2.pdf">fell 66% in a year</a>, so the first customers are people who already own them.</p>`; const h = S.hold; bars('wb', [['Money whose result you can\'t look up', h * .73, `€${fmt(h * .73, 0)}m`, 'r'], ['Extra interest at stake on it each year', h * .73 * .0025 * 100, `€${fmt(h * .73 * .0025, 2)}m`]], h); }
  if (b === 'owner') { W.innerHTML = `<label for="bill">Your yearly energy bill, any currency<input id="bill" type="number" min="1" value="${S.bill}"></label><div class="bars" id="wb"></div><p class="note">From simulated schools, offices and shops, middle result of 15 sites each. No real building has run it yet. You would pay only for the part that is proven.</p>`; bars('wb', [['Saved a year if heating and cooling timers are left on', 12.5, fmt(S.bill * .125, 0)], ['Saved a year if the building is well run', 2.7, fmt(S.bill * .027, 0)]], 12.5); }
  if (b === 'audit') { W.innerHTML = `<div class="bars" id="wb"></div><p class="note">Visits needed on India's list to prove half the claimed one-year cut, if the reports are true. Fewer visits, and a result anyone can recompute.</p>`; const n = Math.round(planFor(6).P.visits); bars('wb', [['Visit every plant', 262, 262, 'g'], ['Pick plants with equal chances', Math.round(memo.f6 ||= E.flat(planFor(6).d, .5)), Math.round(memo.f6), 'g'], ['Pick with this plan', n, n]], 262); }
  for (const [i, k] of [['hold', 'hold'], ['bill', 'bill']]) if ($(i)) { $(i).onchange = e => { const v = +e.target.value; if (v > 0 && isFinite(v)) S[k] = v; worth(); save(); }; if (had === i) $(i).focus(); }
}

// ---------- the carried promise
function carry() {
  const s = R.status(S.p), n = s.filter(Boolean).length; $('lamps').innerHTML = s.map(x => `<i class="${x ? 'ok' : ''}"></i>`).join(''); $('lamps').setAttribute('aria-label', R.GATES.map((g, i) => `${g.name}: ${s[i] ? 'fixed' : 'not fixed'}`).join(', '));
  const i = ROUTE.indexOf(stop), g = R.GATES[i]; $('mine').innerHTML = stop === 'start' ? `Your promise passes none of the six tests yet.` : g ? `<b>Your promise:</b> ${esc(ask(g))}` : ''; $('gate').hidden = stop === 'end';
  $('next').textContent = stop === 'start' ? 'Start in India' : stop === 'end' ? 'Back to the globe' : (s[i] ? 'Fly to ' : 'Fix it and fly to ') + ['England', 'Tokyo', 'Paris', 'Miami', 'the inspections', 'the result'][i];
}
function ask(g) {
  const p = S.p, q = g.ok(p) ? p : g.fix(p, plan), c = fmt(R.total(q)), done = g.ok(p), y = q.years === 1 ? 'one year' : q.years + ' years';
  const e = q.err !== p.err ? ` and cut the audit error to ${fmt(q.err, 2)}%` : '';
  return { size: `${done ? 'judged' : 'judge it'} after ${y}${e}, when the cut is ${c}% against an audit error of ${fmt(q.err, 2)}%.`, meter: `${done ? 'judged' : 'judge it'} after ${y}${e}, when a ${c}% cut beats the error in both readings.`, rule: 'say that one miss means the penalty is owed.', public: 'publish the four facts.', cause: `switch each ${p.site.slice(0, -1)} back on random days.`, visits: `visit about ${q.visits} of ${p.sites} ${p.site}, picked by a public number.` }[g.id];
}
let flying = 0;
async function go(k, fix = true) {
  const i = ROUTE.indexOf(stop); if (fix && i >= 0 && STOPS.indexOf(k) > STOPS.indexOf(stop)) S.p = R.GATES[i].fix(S.p, plan);
  if (k === 'end') for (const g of R.GATES) if (!g.ok(S.p)) S.p = g.fix(S.p, plan);
  stop = k; const me = ++flying; render(); $('panel').scrollTop = 0; save(); if (location.hash.slice(1) !== k) history.replaceState(null, '', '#' + k);
  const to = ROUTE.includes(k) ? k : 'globe'; if (world.dead) return; if (world.now?.name === to) return draw[k]();
  try { await world.fly(to); if (me === flying) { draw[k](); const n = ROUTE[ROUTE.indexOf(k) + 1]; if (n && !world.small) { world.keep = n; world.load(n).catch(() => {}); } } } catch (e) { if (me === flying) { $('wait').hidden = false; $('wait').textContent = `The 3D view of this place did not load. The figures below still work.`; } }
}
function render() { $('wait').hidden = true; for (const s of document.querySelectorAll('[data-s]')) s.hidden = s.dataset.s !== stop; [...$('nav').children].forEach((b, i) => STOPS[i] === stop ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current')); draw[stop](); carry(); }
const save = () => window.claude?.hot?.snapshot?.(() => ({ S, stop }));

// ---------- wiring
$('nav').innerHTML = NAMES.map((n, i) => `<button data-k="${STOPS[i]}">${n}</button>`).join(''); $('nav').onclick = e => { const b = e.target.closest('button'); if (b) go(b.dataset.k); };
const set = (k, f = x => x) => v => { S[k] = f(v); draw[stop](); save(); };
for (const [i, k] of [['fcut', 'cut'], ['ferr', 'err'], ['fsites', 'sites']]) $(i).oninput = e => { const v = k === 'sites' ? Math.round(+e.target.value) : +e.target.value; if (!(v >= +e.target.min && v <= +e.target.max)) return; S.p = { ...R.fresh(S.p.kind), cut: S.p.cut, err: S.p.err, sites: S.p.sites, [k]: v }; draw.start(); carry(); save(); };
const reset = k => { S.p = R.fresh(k); draw.start(); carry(); save(); };
function wire() {
  seg('kinds', S.p.kind, reset); seg('iy', S.iy, set('iy', Number)); seg('ie', S.ie, set('ie', Number)); seg('tk', S.tk, set('tk', Number)); seg('pp', S.pp, set('pp', Number)); seg('vy', S.vy, set('vy', Number)); seg('buyer', S.buyer, set('buyer'));
  for (const i of ['wy', 'ws', 'md']) $(i).oninput = e => set(i, Number)(e.target.value); $('vt').onchange = e => set('vt')(e.target.value); $('vd').onclick = () => set('seed')(S.seed + 1);
  const flip = i => { S.met[i] = !S.met[i]; draw.tokyo(); save(); }; $('targets').onclick = e => { const b = e.target.closest('button'); if (b) { flip(+b.dataset.i); $(b.id).focus(); } };
  world.onpick = (n, i) => { if (n.startsWith('target')) flip(+n.slice(6)); else if (n === 'plant') { const o = world.now, p = o.plants[i], c = 100 * (1 - p[S.iy] / p[5]); o.tag(i); const at = { town: `near ${p[10]}, ${p[2]}`, 'town only': `near ${p[10]}, ${p[2]}`, post: `postal area in ${p[2]}`, state: `somewhere in ${p[2]}` }[p[11]]; $('plant').textContent = `${p[9] || p[0]} (${p[1].toLowerCase()}, ${at}). Asked to cut ${fmt(c, 2)}% by ${YEAR[S.iy]}. ${provable(p, S.iy, S.ie) ? 'A clean audit could prove it.' : 'That is within the audit error.'} This says nothing about how the plant behaves.`; } else if (ROUTE.includes(n)) go(n); };
  $('next').onclick = () => go(stop === 'end' ? 'start' : STOPS[STOPS.indexOf(stop) + 1]); $('home').onclick = () => go('start', false); $('again').onclick = () => { reset(S.p.kind); go('start', false); };
  $('copy').onclick = async () => { const t = R.words(S.p).join('\n'); try { await navigator.clipboard.writeText(t); $('said').textContent = 'Copied.'; } catch { const r = document.createRange(); r.selectNodeContents($('endwords')); getSelection().removeAllRanges(); getSelection().addRange(r); $('said').textContent = 'Selected. Press Ctrl+C or Cmd+C to copy.'; } };
  addEventListener('hashchange', () => { const k = location.hash.slice(1); if (STOPS.includes(k) && k !== stop) go(k); });
}
const fit = () => { const r = $('panel').getBoundingClientRect(), side = innerWidth > 820 || innerHeight < 480; world.pad = side ? [r.right, 0] : [0, innerHeight * .56 - 30]; world.size?.(); };
async function boot(old) {
  if (old?.S) S = { ...S, ...old.S }; D = world.data = await (await fetch('./assets/data.json')).json(); wire(); fit(); addEventListener('resize', fit);
  world.still = /[?&]still/.test(location.search); const k = [location.hash.slice(1), old?.stop].find(x => STOPS.includes(x)) || 'start';
  if (k !== 'start') stop = k; render(); try { await world.start(); fit(); } catch (e) { world.dead = true; console.error(e); $('wait').hidden = false; $('wait').textContent = 'The 3D view could not start here. The controls and figures still work.'; return; }
  if (k !== 'start') { stop = 'start'; await go(k, false); } window.__w = world; window.__ready = true;
}
const h = window.claude?.hot; h?.ready ? h.ready(boot) : boot(h?.data);
