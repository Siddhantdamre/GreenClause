// The repair engine: take one promise, find which of six gates it fails, and change as little as possible to pass each one.
// `check` is the same sum as ccts_materiality/promise_check.py: could someone who changed nothing still report a figure that meets the target?
export function check(cut, err, startErr = 0, shared = 0) {      // all in percent; `shared` is the part of the error that repeats and so cancels
  const keep = 1 - shared / 100, m = err / 100 * keep, m0 = startErr / 100 * keep;
  const idle = (1 - m0) / (1 + m);                               // the best figure a do-nothing reporter could show, start = 1
  return { provable: 1 - cut / 100 < idle - 1e-12, need: 100 * (1 - idle) };
}
export function yearsToProve(cutPerYear, err, startErr = 0, shared = 0) {
  const n = Math.floor(check(1, err, startErr, shared).need / cutPerYear + 1e-9) + 1;
  return n * cutPerYear < 100 ? n : null;                        // null: the figure would have to fall below zero
}
export const PRESETS = {
  energy: { who: 'An office owner', thing: 'the energy used by', site: 'buildings', sites: 40, cut: 4, err: 5 },
  water: { who: 'A water company', thing: 'the water leaking from', site: 'districts', sites: 60, cut: 1.8, err: 8 },
  climate: { who: 'A cement maker', thing: 'the carbon emitted by', site: 'plants', sites: 25, cut: 1, err: 2 },
};
export const fresh = k => ({ kind: k, ...PRESETS[k], years: 1, bothErrors: false, misses: null, published: false, compare: 'before and after', visits: null });
export const total = p => p.cut * p.years;

export const GATES = [
  { id: 'size', place: 'india', name: 'Bigger than the audit error',
    ok: p => check(total(p), p.err).provable,
    fix(p) { return settle(p, 0); } },
  { id: 'meter', place: 'water', name: 'Bigger than the error in both readings',
    ok: p => p.bothErrors && check(total(p), p.err, p.err).provable,
    fix(p) { return { ...settle(p, 1), bothErrors: true }; } },
  { id: 'rule', place: 'tokyo', name: 'Says what a miss costs, and when', ok: p => p.misses !== null, fix: p => ({ ...p, misses: 1 }) },
  { id: 'public', place: 'paris', name: 'Anyone can look up the result', ok: p => p.published, fix: p => ({ ...p, published: true }) },
  { id: 'cause', place: 'miami', name: 'Would not have happened anyway', ok: p => p.compare === 'random days', fix: p => ({ ...p, compare: 'random days' }) },
  { id: 'visits', place: 'visits', name: 'Cheap enough to check', ok: p => p.visits !== null, fix: (p, plan) => ({ ...p, visits: plan ? plan(p) : p.sites }) },
];
// Wait long enough for the cut to outgrow the error. If that takes over ten years, the meter has to improve as well.
function settle(p, both) {
  let err = p.err, n = yearsToProve(p.cut, err, both ? err : 0);
  while (n === null || n > 10) { err = Math.round(err * 50) / 100; n = yearsToProve(p.cut, err, both ? err : 0); }
  return { ...p, err, years: Math.max(p.years, n) };
}
export const status = p => GATES.map(g => g.ok(p));

const pct = x => +x.toFixed(1) + '%', yr = n => n === 1 ? 'one year' : n + ' years';
export function words(p) {                                        // the promise as it stands, in plain sentences
  const s = [`${p.who} will cut ${p.thing} its ${p.sites} ${p.site} by ${pct(total(p))} within ${yr(p.years)}.`];
  if (p.bothErrors) s.push(`The starting figure and the final figure may each be wrong by up to ${pct(p.err)}, and the cut is larger than both errors together.`);
  if (p.misses) s.push(`If the target is missed on the final date, the penalty is owed in full.`);
  if (p.published) s.push(`The result, the test date, the starting figure and the checker's name are published where anyone can read them.`);
  if (p.compare === 'random days') s.push(`On random days each ${p.site.slice(0, -1)} goes back to its old way of working where that is safe, so the saving is measured against what would have happened anyway.`);
  if (p.visits) s.push(`After the reports are locked, a public number picks about ${p.visits} of the ${p.sites} ${p.site} for inspection, and payment follows only the part that is proven.`);
  return s;
}
// Made-up site sizes for the planner, the same every time for the same number of sites.
export function sites(p) {
  let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  return Array.from({ length: p.sites }, (_, i) => { const base = Math.round(1000 * Math.exp(1.1 * (r() + r() + r() - 1.5) * 2)); return { name: `${p.site.slice(0, -1)} ${i + 1}`, base, rep: base * (1 - total(p) / 100) }; });
}
export const asList = p => ({ title: 'Your promise', unit: '', kind: 'cut', ceil: .05, err: 0, items: sites(p) });
