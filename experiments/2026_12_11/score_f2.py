"""Score frame F2 and the pooled S26+F2 set, once (PREREG V3; DEVIATIONS_05).

Verifies MANIFEST.sha256 first and refuses to run if any frozen file changed.
Writes RESULTS_F2.json next to this file.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from greenclause.data import outcome_blind  # noqa: E402
from greenclause.stats import wilson, mcnemar_exact  # noqa: E402
from baselines import mask, B, C, U  # noqa: E402
from run_offline import panel  # noqa: E402

S26_DIVERGENCE = 2 / 24  # headline wrong on 2 of 24 determinable S26 rows (8.3%)


def verify_manifest() -> str:
    man = HERE / "f2" / "MANIFEST.sha256"
    for line in man.read_text().splitlines():
        h, p = line.split(None, 1)
        got = hashlib.sha256((HERE / p.strip()).read_bytes()).hexdigest()
        if got != h:
            raise SystemExit(f"manifest mismatch: {p}")
    return hashlib.sha256(man.read_bytes()).hexdigest()


def f2_specs() -> list:
    gold = {g["id"]: g for g in json.loads((HERE / "f2" / "F2_GOLD.json").read_text())["gold"]}
    out = []
    for p in sorted((HERE / "f2" / "specs").glob("F2*.json")):
        s = json.loads(p.read_text())
        s = copy.deepcopy(s)
        s["gold"] = {"verdict": gold[s["id"]]["verdict"], "tier": gold[s["id"]]["tier"]}
        out.append(s)
    return out


def divergence(p: dict, reader: str = "B2_headline_rule") -> dict:
    rows = [r for r in p["rows"] if r[reader] in (B, C) and r["gold"] in (B, C)]
    k = sum(r[reader] != r["gold"] for r in rows)
    lo, hi = wilson(k, len(rows))
    return {"wrong": k, "decidable": len(rows), "rate": round(k / len(rows), 4) if rows else None,
            "wilson95": [lo, hi], "contains_S26_rate_8.3pct": lo <= S26_DIVERGENCE <= hi}


def paired(p: dict, a: str = "B5_checker", b: str = "B2_headline_rule") -> dict:
    rows = [r for r in p["rows"] if r["gold"] in (B, C)]
    n = len(rows)
    ka = sum(r[a] == r["gold"] for r in rows)
    kb = sum(r[b] == r["gold"] for r in rows)
    bb = sum(r[a] == r["gold"] and r[b] != r["gold"] for r in rows)
    cc = sum(r[b] == r["gold"] and r[a] != r["gold"] for r in rows)
    return {"n_determinable": n, a: {"correct": ka, "wilson95": wilson(ka, n)},
            b: {"correct": kb, "wilson95": wilson(kb, n)},
            "accuracy_difference_pct_points": round(100 * (ka - kb) / n, 1),
            "discordant_checker_only_right": bb, "discordant_headline_only_right": cc,
            "mcnemar_exact_two_sided_p": round(mcnemar_exact(bb, cc), 4)}


def main():
    manifest_sha = verify_manifest()
    s26, f2 = outcome_blind(), f2_specs()
    pool = s26 + f2
    p_f2, p_pool = panel(f2), panel(pool)
    res = {
        "experiment": "EXP-2026-12-11-VALUE-SUITE V3 (frame F2 + pool)",
        "manifest_sha256": manifest_sha,
        "n_f2": len(f2), "n_pool": len(pool),
        "V3_primary_pooled_checker_vs_headline": p_pool["summary"]["B2_headline_rule"]["mcnemar_vs_checker"],
        "V3_secondary_F2_headline_divergence": divergence(p_f2),
        "exploratory_effect_size_pool": paired(p_pool),
        "exploratory_effect_size_F2": paired(p_f2),
        "V2_baselines_F2": p_f2,
        "V2_baselines_pool": {"summary": p_pool["summary"]},
        "V1_masked_F2": panel([mask(s) for s in f2])["summary"],
        "V1_masked_pool": panel([mask(s) for s in pool])["summary"],
    }
    (HERE / "RESULTS_F2.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    show = {k: v for k, v in res.items() if not k.startswith(("V2", "V1"))}
    print(json.dumps(show, indent=1))
    for name, s in p_f2["summary"].items():
        print("F2  ", name, s["correct"], "/", s["n"], "wrong", s["wrong_ids"], "U", s["undeterminable_ids"])
    for name, s in p_pool["summary"].items():
        print("POOL", name, s["correct"], "/", s["n"], s.get("mcnemar_vs_checker"))
    for name in ("B5_checker", "B2_headline_rule"):
        m = res["V1_masked_F2"][name]
        print("F2 masked", name, m["correct"], "wrong", m["wrong_ids"], "U", m["undeterminable_ids"])


if __name__ == "__main__":
    main()
