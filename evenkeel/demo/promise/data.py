"""data.py CCTS_FOLDER LM_PAIRS.json BONDS.json > data.json   the three real data sets shown on the page"""
import json, statistics as st, sys
sys.path.insert(0, sys.argv[1]); from score import load
seen, held, _, _ = load(); S = dict(CMT="Cement", ALM="Aluminium", CNA="Chlor-alkali", PNP="Pulp and paper", PCO="Petrochemicals", TXT="Textiles", CGU="Coal")
rows = [x for x in seen + [x for x in held if x["code"][:3] not in ("REF", "TXT")] if x.get("t1") and not x["code"].startswith("REF")]
plants = [[x["code"], S[x["code"][:3]], round(x["base"] * x["output"]), round(x["t1"] * x["output"])] for x in rows]
d = json.load(open(sys.argv[2])); warm = {}; job = []
for k, old, new in d:
    if len(warm.setdefault(k, [])) < 20: warm[k].append(old)
    else: job.append([k, round(old, 4), round(new, 4)])
bonds = [[b["issuer"], t["spt"], t["margin"]] for b in json.load(open(sys.argv[3]))["bonds"] for t in b["targets"]]
json.dump(dict(plants=plants, lm=dict(guess={k: [round(st.mean(v), 4), round(st.stdev(v), 4)] for k, v in warm.items()}, rows=job), bonds=bonds), sys.stdout, separators=(",", ":"))
