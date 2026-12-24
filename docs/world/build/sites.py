"""Name, address and position of every plant, from the official gazette and a postal-code list.
sites.py OUT.json GEONAMES_IN.txt LOCALITIES.json GAZETTE.pdf...    (needs pdfplumber; GeoNames postal codes, CC BY 4.0; Overture place names)
how = town: a town or village named in the address, near its postal code. how = post: middle of the postal area, much rougher.
how = town only: the address gives no usable postal code. These are positions of towns, not of factory gates."""
import json, math, re, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
CODE = re.compile(r"(?:ALM|REF|PC|TXT|CMT|CGU|CNA|PNP)OE\s?\d{3}\s?[A-Z]{2}"); FIX = {"Chattisgarh": "Chhattisgarh", "Pondicherry": "Puducherry"}
ST = dict(OD="Odisha", OR="Odisha", CG="Chhattisgarh", UK="Uttarakhand", TS="Telangana", TG="Telangana", KA="Karnataka", AP="Andhra Pradesh", TN="Tamil Nadu", ML="Meghalaya", RJ="Rajasthan", GJ="Gujarat", MP="Madhya Pradesh", HP="Himachal Pradesh", UP="Uttar Pradesh", MH="Maharashtra", KL="Kerala", AS="Assam", JH="Jharkhand", BR="Bihar", WB="West Bengal", PB="Punjab", HR="Haryana", PY="Puducherry", JK="Jammu & Kashmir")
STOP = {"westbengal", "madhyapradesh", "uttarpradesh", "andhrapradesh", "tamilnadu", "himachalpradesh", "formerlyknownas"} | set("india limited cement cements works district village paper mills state plant unit industries industrial area complex nagar post office gujarat rajasthan odisha punjab haryana kerala assam bihar karnataka maharashtra telangana chhattisgarh meghalaya puducherry limestone private company colony station stone main".split())
ISO = {"Odisha": "IN-OR", "Chhattisgarh": "IN-CT", "Uttarakhand": "IN-UT", "Telangana": "IN-TG", **{v: "IN-"+k for k, v in ST.items() if k not in ("OD", "OR", "CG", "UK", "TS", "TG")}}
def km(a, b): return math.hypot((a[0]-b[0])*111, (a[1]-b[1])*111*math.cos(math.radians(a[0])))
def page(a):
    import pdfplumber
    f, i = a; got = []
    with pdfplumber.open(f) as d:
        for t in d.pages[i].extract_tables():
            for r in t:
                c = [x for x in r if x]; k = next((CODE.search(x) for x in c if CODE.search(x)), None)
                if not k:
                    w = [x for x in c if re.search("[A-Za-z]{4}|[0-9]{6}", x) and not re.search("[\u0900-\u097f]", x) and not re.search("bligated|Name, Add|GAZETTE|ector|utput|eduction|ompliance|Emission|Tonne|tCO|Signed|NATH", x)]
                    if w and not got: got.append(("", re.sub(r"\s+", " ", w[0])))
                    continue
                own = [x for x in c if re.search("[A-Za-z]{3}", CODE.sub("", x)) and not re.search("[\u0900-\u097f]", x)]
                if own: got.append((re.sub(r"\s", "", k[0]), re.sub(r"\s+", " ", CODE.sub("", max(own, key=len))).strip()))
    return got
if __name__ == "__main__":
    import pdfplumber
    pins, S = {}, lambda s: re.sub(r"[^a-z]", "", s.lower())
    for l in open(sys.argv[2], encoding="utf8"):
        a = l.split("\t"); r = (float(a[9]), float(a[10]), S(a[2]), FIX.get(a[3], a[3]), a[5]); pins.setdefault(a[1], []).append(r)
    local = {}
    for n, e, iso, kind, la, lo in json.load(open(sys.argv[3])):
        for v in {S(n), S(e or "")}: local.setdefault((iso, v), []).append((la, lo, e or n))
    jobs = []
    for f in sys.argv[4:]:
        with pdfplumber.open(f) as d: jobs += [(f, i) for i in range(len(d.pages))]
    out = {}; last = None
    with ProcessPoolExecutor() as ex:
        for g in ex.map(page, jobs):
            for c, t in g:
                if not c:
                    if last and not re.search(r"\d{3}\s?\d{3}\b", out[last]["text"]) and t not in out[last]["text"]: out[last]["text"] += " "+t
                    continue
                last = c
                if len(t) > len(out.get(c, {}).get("text", "")): out[c] = dict(text=t)
    for c, x in out.items():
        state = ST.get(c[-2:]); near = ("Gujarat", "Dadra and Nagar Haveli") if c[-2:] == "DN" else ("Puducherry", "Tamil Nadu") if c[-2:] == "PY" else (state,)
        p = re.findall(r"(?<!\d)([1-8]\d{2})\s?(\d{3})(?!\d)", x["text"]); x["pin"] = "".join(p[-1]) if p else None
        ws, order = x["text"].split(",", 1)[-1], {}
        for q in re.split(r"[,.:;()\-–/]|\b(?:Village|Vill|Post|Distt?|District|Tehsil|Taluka|Office|Mandal|PO|Road)\b", ws):
            t = q.split()
            for n in (3, 2, 1):
                for i in range(len(t)-n+1): order.setdefault(S("".join(t[i:i+n])), len(order))
        words = [w for w in order if len(w) > 3 and w not in STOP]
        P = [r for r in pins.get(x["pin"] or "", []) if r[3] in near]; A = (st.median(r[0] for r in P), st.median(r[1] for r in P)) if P else None
        C = [(w, r) for w in words for r in local.get((ISO[state] if state in ISO else "IN-DH", w), [])]
        if A: C = [(w, r) for w, r in C if km(A, r) < 130]
        best = None
        for w, r in C:                                    # the spot where most of the address's names lie close together
            sup = len({v for v, q in C if km(q, r) < 30}); k = (sup, -km(A, r)/40-order[w]/6 if A else -order[w])
            if best is None or k > best[0]: best = (k, r, w)
        if best and (A or best[0][0] > 1): x["how"], x["lat"], x["lon"], x["town_name"] = ("town" if A else "town only"), best[1][0], best[1][1], best[1][2]
        elif A: x["how"], x["lat"], x["lon"] = "post", *A
        if "lat" in x: x["lat"], x["lon"] = round(x["lat"], 3), round(x["lon"], 3)
    json.dump(out, open(sys.argv[1], "w"), indent=0, ensure_ascii=False)
    from collections import Counter; print(len(out), "plants read,", Counter(x.get("how", "none") for x in out.values()))
