"""Helper: write one enriched spec + append gold/log rows. Usage: python mk.py <json-file-with-{spec,gold,log}>"""
import json, sys, datetime
from pathlib import Path
d = json.load(open(sys.argv[1]))
here = Path(__file__).parent
s = d["spec"]
(here / "specs" / f"{s['id']}.json").write_text(json.dumps(s, indent=1, ensure_ascii=False))
g = here / "gold_draft.jsonl"
with g.open("a") as f:
    f.write(json.dumps(dict(id=s["id"], **d["gold"]), ensure_ascii=False) + "\n")
with (here / "collection_log.jsonl").open("a") as f:
    f.write(json.dumps(dict(id=s["id"], utc_done=datetime.datetime.utcnow().isoformat(timespec="seconds"), **d.get("log", {})), ensure_ascii=False) + "\n")
print("ok", s["id"])
