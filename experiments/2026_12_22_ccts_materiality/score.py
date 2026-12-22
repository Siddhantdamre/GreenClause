"""Score EXP-2026-12-22-CCTS-MATERIALITY (rules: PREREG.md). Run: python3 score.py"""
import json, math, statistics as st
from pathlib import Path
D = Path(__file__).parent / "data"
M = 0.02
EPS = 1e-12

def wilson(k, n, z=1.959964):
    if not n: return None
    p, d = k/n, 1+z*z/n
    c, h = (p+z*z/(2*n))/d, z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [round(100*(c-h), 1), round(100*(c+h), 1)]

def summary(rows, key, m=M):
    """rows with a target `key`; inside = a plant at baseline can report the target within m of reported emissions"""
    r = [x for x in rows if x.get(key)]
    n = len(r)
    if not n: return {"n": 0}
    k = sum(x["base"]/x[key]-1 <= m+EPS for x in r)
    cut = [100*(1-x[key]/x["base"]) for x in r]
    # refinery intensity is per throughput x NRGF, so refineries are left out of the tonnage sums
    t = [x for x in r if not x["code"].startswith("REF")]
    em = sum(x["base"]*x["output"] for x in t)
    need = sum((x["base"]-x[key])*x["output"] for x in t)
    fp = st.mean(0.5*math.erfc((x["base"]/x[key]-1)/0.01/math.sqrt(2)) for x in r)
    return {"n": n, "inside": k, "share_pct": round(100*k/n, 1), "wilson95": wilson(k, n),
            "no_cut_required": sum(x[key] == x["base"] for x in r),
            "median_cut_pct": round(st.median(cut), 2),
            "required_cut_Mt": round(need/1e6, 3), "tolerance_Mt": round(m*em/1e6, 3),
            "tolerance_over_cut": round(m*em/need, 2) if need else None,
            "do_nothing_false_pass_pct_sd1": round(100*fp, 1)}

def load():
    seen = [dict(code=x["code"], output=x["output"], base=x["base"], t1=x["t1"], t2=x["t2"])
            for x in json.load(open(D/"first_schedule_oct2025.json"))["rows"]]
    held = []
    for l in open(D/"jan2026_second_schedule_raw.txt"):
        if l.startswith("#") or not l.strip(): continue
        p = l.strip().split("|")
        held.append(dict(code=p[0], output=float(p[1]), base=float(p[2]),
                         t1=None if p[3] == "-" else float(p[3]), t2=float(p[4]) if len(p) > 4 else None))
    p = D/"jan2026_t2_official.txt"      # written by check_gazette.py
    if p.exists():
        t2 = dict(l.strip().split("|") for l in open(p))
        for x in held: x["t2"] = float(t2[x["code"]])
    fix = dict(l.strip().split("|") for l in open(D/"sept2026_t2_corrections.txt") if not l.startswith("#"))
    for x in held:
        if x["code"] in fix: x["t2"] = float(fix[x["code"]])
    ref = [l.strip().split("|") for l in open(D/"refinery_2026_27_in_force.txt") if not l.startswith("#")]
    out = {x["code"]: x["output"] for x in held}
    ref = [dict(code=a, output=out[a], base=float(b), t2=float(c)) for a, b, c in ref]
    steel = [dict(code=x["code"], output=x["output"], base=x["base"], t2=x["t2"])
             for x in json.load(open(D/"steel_draft_jun2026.json"))["rows"]]
    return seen, held, ref, steel

def main():
    seen, held, ref, steel = load()
    # G.S.R. 794(E), Sept 2026, removed the 2025-26 target for refineries and textiles
    held_force = [x for x in held if x["code"][:3] not in ("REF", "TXT")]
    force = seen + held_force
    textile = [x for x in held if x["code"].startswith("TXT")]
    res = {
      "rows": {"first_schedule": len(seen), "jan2026": len(held), "expected_jan2026": 208},
      "anomalies_target_above_base": [x["code"] for s in (seen, held, ref, steel) for x in s
                                      if any(x.get(k) and x[k] > x["base"] for k in ("t1", "t2"))],
      "H1_heldout_in_force_rule": summary(held_force, "t1"),
      "H1_heldout_as_notified_jan2026": summary(held, "t1"),
      "exploratory_first_schedule_2025_26": summary(seen, "t1"),
      "ALL_in_force_2025_26": summary(force, "t1"),
      "sensitivity_m1": summary(force, "t1", .01), "sensitivity_m5": summary(force, "t1", .05),
      "H2_heldout_2026_27": summary(held_force+ref+textile, "t2"),
      "first_schedule_2026_27": summary(seen, "t2"),
      "ALL_final_2026_27": summary(force+ref+textile, "t2"),
      "textiles_2026_27": summary(textile, "t2"),
      "steel_draft_2026_27": summary(steel, "t2"),
      "by_sector_2025_26_in_force": {s: summary([x for x in force if x["code"].startswith(s)], "t1")
                                     for s in ("ALM", "CMT", "CGU", "CNA", "PNP", "PC")}}
    # worst case for 4-decimal rounding of the printed figures
    f1 = [r for r in force if r.get("t1")]
    res["inside_count_rounding_range"] = [sum((r["base"]+d)/(r["t1"]-d)-1 <= M+EPS for r in f1) for d in (5e-5, -5e-5)]
    x = sorted(r["base"]/r["t1"]-1 for r in force if r.get("t1"))
    res["max_m_for_95pct_outside_pct"] = round(100*x[int(0.05*len(x))], 3)
    y = sorted(r["base"]/r["t1"]-1 for r in force if r.get("t1") and r["t1"] < r["base"])
    res["max_m_for_95pct_outside_excluding_zero_cut_plants_pct"] = round(100*y[int(0.05*len(y))], 3)
    (Path(__file__).parent/"RESULTS.json").write_text(json.dumps(res, indent=1)+"\n")
    print(json.dumps(res, indent=1))

if __name__ == "__main__": main()
