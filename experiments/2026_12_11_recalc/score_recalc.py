"""H11: closeness (computed here, after R codes were frozen) vs recalculation. Run once.

Verifies R_CODES.sha256 and PREREG.sha256 first. Writes RESULTS_RECALC.json.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT), str(HERE.parent / "2026_12_11"), str(HERE.parent / "2026_12_11_enriched")]
from greenclause.checker import _baseline_for  # noqa: E402
from greenclause.data import outcome_blind  # noqa: E402
from greenclause.stats import wilson  # noqa: E402
from score_f2 import f2_specs  # noqa: E402
from score_enriched import enriched_specs  # noqa: E402


def verify(name):
    for line in (HERE / name).read_text().splitlines():
        h, p = line.split(None, 1)
        if hashlib.sha256((HERE / p.strip()).read_bytes()).hexdigest() != h:
            raise SystemExit(f"hash mismatch: {p}")


def margins(spec):
    out = []
    for sp in spec["spts"]:
        t, o = sp.get("type"), sp.get("observed")
        if t == "threshold" and isinstance(o, (int, float)) and isinstance(sp.get("threshold"), (int, float)) and sp["threshold"]:
            th = sp["threshold"]
            m = (th - o) / abs(th) if sp.get("comparator", "<=").startswith("<") else (o - th) / abs(th)
            out.append((sp["id"], m))
        elif t == "reduction" and isinstance(sp.get("required_reduction_pct"), (int, float)) and sp["required_reduction_pct"]:
            red = sp.get("observed_reduction_pct")
            base, _ = _baseline_for(sp, None)
            if isinstance(o, (int, float)) and isinstance(base, (int, float)) and base:
                red = (base - o) / base * 100.0
            if isinstance(red, (int, float)):
                out.append((sp["id"], (red - sp["required_reduction_pct"]) / sp["required_reduction_pct"]))
    return out


def fisher(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c
    N = n1 + n2
    p = lambda x: comb(n1, x) * comb(n2, k - x) / comb(N, k)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 * (1 + 1e-9)))


def newcombe(a, n1, c, n2):
    l1, u1 = (v / 100 for v in wilson(a, n1))
    l2, u2 = (v / 100 for v in wilson(c, n2))
    p1, p2 = a / n1, c / n2
    d = p1 - p2
    return round(100 * (d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)), 1), round(100 * (d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)), 1)


def strat_perm(rows, key, seed=11, R=20000):
    rng = random.Random(seed)
    strata = {}
    for r in rows:
        strata.setdefault(r["kpi_class"], []).append(r)
    obs = sum(r["near"] and r[key] for r in rows)
    exp = sum(sum(r["near"] for r in g) * sum(r[key] for r in g) / len(g) for g in strata.values())
    hits = 0
    for _ in range(R):
        s = 0
        for g in strata.values():
            lab = [r["near"] for r in g]
            rng.shuffle(lab)
            s += sum(n and r[key] for n, r in zip(lab, g))
        hits += abs(s - exp) >= abs(obs - exp) - 1e-9
    return {"obs_near_yes": obs, "expected": round(exp, 2), "p_two_sided": round(hits / R, 4)}


def table(rows, key, band):
    near = [r for r in rows if r["closeness"] <= band]
    far = [r for r in rows if r["closeness"] > band]
    a, c = sum(r[key] for r in near), sum(r[key] for r in far)
    n1, n2 = len(near), len(far)
    res = {"band": band, "near": {"yes": a, "n": n1, "pct": round(100 * a / n1, 1) if n1 else None, "wilson95": wilson(a, n1) if n1 else None,
                                  "ids": [r["id"] for r in near]},
           "far": {"yes": c, "n": n2, "pct": round(100 * c / n2, 1) if n2 else None, "wilson95": wilson(c, n2) if n2 else None}}
    if n1 and n2:
        res["fisher_p_two_sided"] = round(fisher(a, n1 - a, c, n2 - c), 4)
        res["risk_difference_pct_points"] = round(100 * (a / n1 - c / n2), 1)
        res["newcombe95"] = newcombe(a, n1, c, n2)
        aa, bb, cc, dd = (x + 0.5 for x in (a, n1 - a, c, n2 - c))
        res["odds_ratio_haldane"] = round(aa * dd / (bb * cc), 2)
    return res


def main():
    verify("PREREG.sha256")
    verify("R_CODES.sha256")
    codes = {r["id"]: r for r in map(json.loads, (HERE / "R_codes.jsonl").read_text().splitlines())}
    frame = [json.loads(x) for x in (HERE / "frame.jsonl").read_text().splitlines()]
    specs = {s["id"]: s for s in outcome_blind() + f2_specs() + enriched_specs()}
    rows = []
    for f in frame:
        s = specs[f["id"]]
        ms = margins(s)
        mech = any(len(sp.get("baseline_versions") or {}) > 1 for sp in s["spts"])
        c = codes[f["id"]]
        rows.append({"id": f["id"], "issuer": f["issuer"], "kpi_class": f["kpi_class"],
                     "margins": [(i, round(m, 4)) for i, m in ms],
                     "closeness": round(min(abs(m) for _, m in ms), 4) if ms else None,
                     "R": c["R"] == "YES" or mech, "R_strict": c["strict"] == "YES" or mech,
                     "R_hq_yes": c["R"] == "YES" or mech or f["id"] == "HO02", "mechanical_yes": mech})
    excluded = [r["id"] for r in rows if r["closeness"] is None]
    rows = [r for r in rows if r["closeness"] is not None]
    for r in rows:
        r["near"] = r["closeness"] <= 0.10
    res = {"experiment": "EXP-2026-12-11-RECALC (H11)", "n": len(rows), "excluded_no_margin": excluded,
           "primary": table(rows, "R", 0.10),
           "secondary_stratified_perm_by_kpi_class": strat_perm(rows, "R"),
           "sensitivity": {"band_0.05": table(rows, "R", 0.05), "band_0.20": table(rows, "R", 0.20),
                           "strict_R_band_0.10": table(rows, "R_strict", 0.10),
                           "strict_R_stratified": strat_perm(rows, "R_strict"),
                           "HO02_recoded_yes_band_0.10": table(rows, "R_hq_yes", 0.10)},
           "rows": rows}
    (HERE / "RESULTS_RECALC.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))
    for r in sorted(rows, key=lambda r: r["closeness"]):
        print(f'{r["id"]:5} {r["closeness"]:8.4f} R={int(r["R"])} strict={int(r["R_strict"])} {r["kpi_class"]:5} {r["issuer"][:28]}')


if __name__ == "__main__":
    main()
