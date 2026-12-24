"""Collect the measured numbers the page shows into data.json.
data.py CCTS_DIR MONEY_CSV EVENKEEL_RESULTS_3 NATURAL_EARTH_ADMIN1 SITES.json OUT
CCTS_DIR is PR 5's experiment folder, MONEY_CSV is PR 4's f2_due_bonds_frame.csv, RESULTS_3 is PR 6's."""
import csv, json, math, random, re, sys
sys.path.insert(0, sys.argv[1]); from score import load, EPS
import shapefile
from shapely.geometry import shape, Point
S = dict(ALM="Aluminium", CMT="Cement", CGU="Coal", CNA="Chlor-alkali", PNP="Pulp and paper", PCO="Petrochemicals", REF="Refinery", TXT="Textiles")
CODE = {"OD": "OR", "CG": "CT", "UK": "UT", "TS": "TG", "DN": "DH"}
states = {}
for x in shapefile.Reader(sys.argv[4]).iterShapeRecords():
    if x.record["iso_a2"] == "IN": states[x.record["iso_3166_2"][3:]] = (x.record["name"], shape(x.shape.__geo_interface__))
seen, held, ref, _ = load()
force = seen+[x for x in held if x["code"][:3] not in ("REF", "TXT")]
rows = force+ref+[x for x in held if x["code"].startswith("TXT")]
rng = random.Random(7); used = {}; plants = []
sites = json.load(open(sys.argv[5]))
for x in rows:                       # no usable address: spread the plants inside their state, and say so
    st = CODE.get(x["code"][-2:], x["code"][-2:]); name, g = states[st]
    if st in ("DH", "PY"): g = g.buffer(.12)          # tiny territories
    a, b, c, d = g.bounds; best = None; hits = 0
    while hits < 30:
        p = (rng.uniform(a, c), rng.uniform(b, d))
        if not g.contains(Point(p)): continue
        hits += 1; near = min((math.dist(p, q) for q in used.get(st, [])), default=9)
        if best is None or near > best[0]: best = (near, p)
        if near > 1.2: break
    s = sites.get(x["code"], {}); how = s.get("how", "state")
    if "lat" in s and g.buffer(.4).contains(Point(s["lon"], s["lat"])): best = (0, (s["lon"], s["lat"]))
    else: how = "state"
    used.setdefault(st, []).append(best[1])
    t = lambda k: round(x["base"]*x["output"]) if k == "base" else (round(x[k]*x["output"]) if x.get(k) else None)
    y1 = x.get("t1") if x in force else None
    refinery = x["code"].startswith("REF")
    plants.append([x["code"], S[x["code"][:3]], name, round(best[1][0], 3), round(best[1][1], 3), x["base"], y1, x.get("t2"), None if refinery else round(x["base"]*x["output"]),
                   re.split(r",|\(|\bP\.?O\b| Dist", s.get("text", ""))[0].strip(" .-"), (s.get("town_name") or "").strip(), how])
money = [[float(r["nominal_mm"]), r["judgeable"] == "True"] for r in csv.DictReader(open(sys.argv[2])) if r["in_primary_money_EUR"] == "True"]
R = json.load(open(sys.argv[3])); m = next(r for r in R["rows"] if r["site"] == "08" and r["scenario"] == "change")
tower = {k: round(m[k], 2) for k in ("ek_claim", "ek_low", "ek_high", "ek_true", "ba_claim", "ba_true")}; tower["days"] = m["days"]
tower["all15"] = dict(coin=round(R["change"]["ek_mae"], 1), before_after=round(R["change"]["ba_mae"], 1), covered=R["change"]["cover"], n=R["change"]["n"])
json.dump(dict(plants=plants, money=money, tower=tower), open(sys.argv[6], "w"), ensure_ascii=False, separators=(",", ":"))
y = [p for p in plants if p[6]]; ok = lambda p, i, m: p[5]/p[i]-1 > m+EPS
print(len(plants), len(y), "provable after one year", sum(ok(p, 6, .02) for p in y), "two years", sum(ok(p, 7, .02) for p in y), "and 1% audit", sum(ok(p, 7, .01) for p in y), "| all", sum(ok(p, 7, .02) for p in plants))
print("money", len(money), sum(a for a, _ in money), sum(a for a, j in money if not j)); print(tower["all15"], len(tower["days"]), {c: tower["days"].count(c) for c in "tno"})
