"""Fill demo/template.html from a scored results file. usage: build.py RESULTS.json OUT.html"""
import json, os, re, sys
TYPES = {"PrimarySchool": "Primary school", "SecondarySchool": "Secondary school", "LargeOffice": "Large office", "MediumOffice": "Medium office", "Stand-aloneRetail": "Shop"}
KEEP = ("site", "scenario", "days", "change", "ek_claim", "ek_low", "ek_high", "ek_true", "ek_bill", "ek_comfort", "ba_claim", "ba_true")
def name(r):
    m = re.search(r"RefBldg(.+?)New", r["model"])[1]; w = r["weather"].split("_"); city = w[1] if w[0] != "USA" else w[2]
    city = re.sub(r"[.-](Hyakuri|Arlanda|Intl|McCarran|Will|Washington).*", "", re.sub(r"^NSW\.", "", re.sub(r"\.\d+$", "", city)))
    return f"{TYPES.get(m, m)}, {city.replace('.', ' ').replace('Lisboa', 'Lisbon').replace('Sterling', 'Washington DC area')}"
here = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(sys.argv[1])); text = json.load(open(os.path.join(here, "copy.json")))
rows = [{**{k: round(r[k], 2) if isinstance(r[k], float) else r[k] for k in KEEP}, "days": r["days"][:364], "name": name(r)} for r in d["rows"]]
data = dict(rows=rows, start=text["START"], year={s: d[s]["year_median"] for s in ("change", "neglected")}, bill={s: d[s]["bill_median"] for s in ("change", "neglected")})
page = open(os.path.join(here, "template.html")).read()
for k in ("H1", "H2", "LIMITS"): page = page.replace(f"__{k}__", text[k])
open(sys.argv[2], "w").write(page.replace("__DATA__", json.dumps(data, separators=(",", ":"))))
print(sorted({r["name"] for r in rows}))
