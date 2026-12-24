// JavaScript port of greenclause/checker.py and headline.py, used by the demo page.
// tests/test_js_parity.py runs this file under Node and checks it agrees with Python on every bundled spec.
const GC = (() => {
  const cmp = (o, c, t) => c === ">=" ? o >= t : c === "<=" ? o <= t : c === ">" ? o > t : c === "<" ? o < t : (() => { throw new Error("comparator " + c); })();
  const fmt = x => typeof x === "number" ? (Number.isInteger(x) ? x.toLocaleString("en-US") : String(+x.toFixed(4))) : String(x);

  function baselineFor(s, version) {
    if (s.baseline_versions) {
      const name = version || s.binding_baseline;
      if (!(name in s.baseline_versions)) throw new Error("baseline version " + name);
      return [s.baseline_versions[name].value, name];
    }
    return [s.baseline ?? null, null];
  }

  function evaluateSpt(s, version) {
    const binding = s.binding !== false, o = s.observed ?? null;
    const R = (status, computation, extra) => Object.assign({ id: s.id, kpi: s.kpi, status, binding, computation, note: s.note || null }, extra || {});
    if (s.type === "threshold") {
      if (s.threshold == null || o == null) return R("UNDETERMINABLE", (s.threshold == null ? "threshold" : "observed value") + " not available");
      const ok = cmp(o, s.comparator, s.threshold), u = s.unit ? " " + s.unit : "";
      return R(ok ? "MET" : "MISSED", `observed ${fmt(o)}${u} ${s.comparator} threshold ${fmt(s.threshold)}${u}: ${ok}`,
        { value: o, target: s.threshold, comparator: s.comparator, unit: s.unit || "" });
    }
    if (s.type === "reduction") {
      const [base, v] = baselineFor(s, version);
      let red = s.observed_reduction_pct ?? null, how;
      if (o != null && base != null) {
        red = (base - o) / base * 100;
        how = `reduction = (${fmt(base)} - ${fmt(o)}) / ${fmt(base)} = ${red.toFixed(1)}%` + (v ? ` [baseline version: ${v}]` : "");
      } else if (red != null) how = `reported reduction ${red.toFixed(2)}%`;
      else return R("UNDETERMINABLE", "observed value or baseline not available");
      const ok = red >= s.required_reduction_pct;
      return R(ok ? "MET" : "MISSED", `${how} >= required ${fmt(s.required_reduction_pct)}%: ${ok}`,
        { value: red, target: s.required_reduction_pct, comparator: ">=", unit: "% reduction" });
    }
    if (s.type === "boolean") {
      if (o == null) return R("UNDETERMINABLE", "status not available");
      return R(o ? "MET" : "MISSED", `target condition ${o ? "achieved" : "not achieved"}` + (s.observed_text ? ` (report: ${s.observed_text})` : ""));
    }
    if (s.type === "rating") {
      if (o == null) return R("UNDETERMINABLE", "rating not available");
      const ok = s.scale.indexOf(o) >= s.scale.indexOf(s.minimum);
      return R(ok ? "MET" : "MISSED", `rating ${o} ${ok ? "at or above" : "below"} minimum ${s.minimum}`);
    }
    throw new Error("SPT type " + s.type);
  }

  // Port of greenclause/basis.py: settle an unstated Scope 2 accounting basis before the check.
  function settleBasis(s, version) {
    const b = s.accounting_basis;
    if (!b) return [s, null];
    const names = Object.keys(b.readings);
    if (b.stated != null) {
      if (!(b.stated in b.readings)) throw new Error("accounting basis " + b.stated);
      return [Object.assign({}, s, { observed: b.readings[b.stated].observed }), null];
    }
    const rs = names.map(n => evaluateSpt(Object.assign({}, s, { observed: b.readings[n].observed }), version));
    const shown = names.map((n, i) => `${n} ${rs[i].status} (${rs[i].computation})`).join("; ");
    if (new Set(rs.map(r => r.status)).size === 1) return [Object.assign({}, s, { observed: b.readings[names[0]].observed }), null];
    return [Object.assign({}, s, { observed: null, observed_reduction_pct: null }),
      "the contract does not state the accounting basis, and the readings disagree: " + shown];
  }

  function trigger(rule, missed, unknown, n) {
    const k = rule.rule === "any" ? 1 : rule.rule === "at_least" ? +rule.k : n;
    if (missed >= k) return true;
    if (missed + unknown < k) return false;
    return null;
  }
  const ruleText = (r, n) => r.rule === "any" ? `any 1 of ${n} binding SPTs missed` : r.rule === "at_least" ? `${r.k} or more of ${n} binding SPTs missed` : `all ${n} binding SPTs missed`;
  const DIRECTION = { MET: "COMPLIANT", MISSED_NO_CONSEQUENCE: "COMPLIANT", CONSEQUENCE_TRIGGERED: "BREACH", UNDETERMINABLE: "UNDETERMINABLE" };

  function check(spec, version) {
    const spts = spec.spts.map(s => {
      const [settled, why] = settleBasis(s, version), r = evaluateSpt(settled, version);
      return why ? Object.assign(r, { computation: why }) : r;
    });
    const b = spts.filter(r => r.binding), n = b.length;
    const missed = b.filter(r => r.status === "MISSED").length, unknown = b.filter(r => r.status === "UNDETERMINABLE").length;
    const rule = spec.consequence.trigger || { rule: "any" };
    const fired = trigger(rule, missed, unknown, n);
    const verdict = fired === null ? "UNDETERMINABLE" : fired ? "CONSEQUENCE_TRIGGERED" : missed ? "MISSED_NO_CONSEQUENCE" : "MET";
    return { verdict, direction: DIRECTION[verdict], spts, missed, unknown, n, fired, k: rule.rule === "any" ? 1 : rule.rule === "at_least" ? +rule.k : n, trigger_rule: ruleText(rule, n) };
  }

  function headline(spec) {
    const h = spec.headline;
    if (!h || !h.readings || !h.readings.length) return { direction: "UNDETERMINABLE", detail: ["no headline figure or target recorded"] };
    let misses = 0;
    const detail = h.readings.map(r => { const ok = cmp(r.observed, r.comparator, r.target); misses += !ok; return `${r.label}: ${r.observed} ${r.comparator} ${r.target}: ${ok ? "met" : "missed"}`; });
    let direction;
    if (h.categorical === "achieved") { direction = "COMPLIANT"; detail.push("issuer says 'achieved'; that overrides the arithmetic"); }
    else if (h.categorical === "not_achieved") { direction = "BREACH"; detail.push("issuer says 'not achieved'; that overrides the arithmetic"); }
    else { direction = misses ? "BREACH" : "COMPLIANT"; detail.push(`any miss counts as a breach: ${misses} miss(es); the contract's trigger is ignored`); }
    return { direction, detail };
  }
  return { check, headline, evaluateSpt };
})();
if (typeof module !== "undefined") module.exports = GC;
