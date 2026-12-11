"""Blinded AI recode: agreement (Cohen's kappa) and H11 rerun on the blind codes. Run once."""
import hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = HERE.parent
sys.path[:0] = [str(R.parent.parent), str(R)]
from score_recalc import table, strat_perm  # noqa: E402

for line in (HERE / "BLIND_FREEZE.sha256").read_text().splitlines():
    h, p = line.split(None, 1)
    assert hashlib.sha256((HERE / p.strip()).read_bytes()).hexdigest() == h, p

orig = {r["id"]: r for r in map(json.loads, (R / "R_codes.jsonl").read_text().splitlines())}
blind = {r["id"]: r for r in map(json.loads, (HERE / "R_codes_blind.jsonl").read_text().splitlines())}
assert set(orig) == set(blind) and len(blind) == 29


def kappa(key):
    a = [orig[i][key] == "YES" for i in sorted(orig)]
    b = [blind[i][key] == "YES" for i in sorted(orig)]
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return {"agree": sum(x == y for x, y in zip(a, b)), "n": n, "raw": round(po, 3),
            "kappa": round((po - pe) / (1 - pe), 3) if pe < 1 else None,
            "orig_yes": sum(a), "blind_yes": sum(b),
            "disagreements": [i for i, x, y in zip(sorted(orig), a, b) if x != y]}


rows = json.loads((R / "RESULTS_RECALC.json").read_text())["rows"]
for r in rows:
    r["R"] = blind[r["id"]]["R"] == "YES"
    r["R_strict"] = blind[r["id"]]["strict"] == "YES"
    r["near"] = r["closeness"] <= 0.10
rows_k = [dict(r, kpi_class="k1" if len(r["margins"]) == 1 else "k2+") for r in rows]
res = {"agreement_broad": kappa("R"), "agreement_strict": kappa("strict"),
       "H11_blind_primary": table(rows, "R", 0.10),
       "H11_blind_strict": table(rows, "R_strict", 0.10),
       "H11_blind_strat_kpi_class": strat_perm(rows, "R"),
       "H11_blind_strat_spt_count": strat_perm(rows_k, "R"),
       "H11_blind_strict_strat_spt_count": strat_perm(rows_k, "R_strict")}
(HERE / "RESULTS_BLIND.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps(res, indent=1))
