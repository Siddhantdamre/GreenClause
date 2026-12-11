"""Order the F2 frame per PREREG V3 + DEVIATIONS 02/03. Writes frame_order.json."""
import json, re
from datetime import datetime
from pathlib import Path
EXCL = ["A2A", "AEON", "ACCOR", "AHOLD", "AIR FRANCE", "AMPOL", "AXPO", "COCA-COLA FEMSA", "ENBRIDGE", "ENEL",
        "ENI S.P.A", "INDORAMA", "JOHNSON CONTROLS", "KLABIN", "MIZUHO", "NOKIAN", "PUBLIC POWER CORPORATION",
        "PILGRIM", "SNAM", "SUNNY OPTICAL", "SUZANO", "TOWNGAS", "LEGRAND", "ASTM", "TESCO", "L'OREAL", "HUHTAMAKI",
        "HAPAG", "BEWI", "GRAANUL", "B3 S.A"]
rows = []
for i, line in enumerate(l for l in Path(__file__).with_name("frame_raw.txt").read_text().splitlines() if l and not l.startswith("#")):
    iss, isin, d, nom, ccy, typ, venue = line.split("|")
    dt = datetime.strptime(d, "%d/%m/%Y").date().isoformat() if d else None
    ex = next((e for e in EXCL if e in iss.upper()), None)
    rows.append(dict(frame_pos=i + 1, issuer=iss, isin=isin, listing_date=dt, ccy=ccy, nominal_mm=nom, excluded=ex))
rows.sort(key=lambda r: (r["listing_date"] is None, r["listing_date"] or "", r["frame_pos"]))
seen, order = set(), []
for r in rows:
    key = re.sub(r"[^A-Z]", "", r["issuer"].upper())[:10]
    if r["excluded"]:
        r["status"] = "EXCLUDED: " + r["excluded"]
    elif key in seen:
        r["status"] = "SIBLING (issuer already in order)"
    else:
        seen.add(key); r["status"] = "TO_ATTEMPT"
    order.append(r)
Path(__file__).with_name("frame_order.json").write_text(json.dumps(order, indent=1, ensure_ascii=False))
todo = [r for r in order if r["status"] == "TO_ATTEMPT"]
print(len(order), "rows;", len(todo), "to attempt")
for r in todo: print(r["listing_date"], r["issuer"], r["isin"])
