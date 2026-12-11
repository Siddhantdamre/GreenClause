"""Score the near-threshold experiment and the pool S26 + F2 + enriched + near, once.

Verifies MANIFEST.sha256 first. Writes RESULTS_NEAR.json.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
VS = HERE.parent / "2026_12_11"
EN = HERE.parent / "2026_12_11_enriched"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(VS))
sys.path.insert(0, str(EN))

from greenclause.data import outcome_blind  # noqa: E402
from greenclause.stats import wilson  # noqa: E402
from baselines import mask, B, C  # noqa: E402
from run_offline import panel  # noqa: E402
from score_f2 import f2_specs, paired  # noqa: E402
from score_enriched import enriched_specs  # noqa: E402


def verify() -> str:
    man = HERE / "MANIFEST.sha256"
    for line in man.read_text().splitlines():
        h, p = line.split(None, 1)
        if hashlib.sha256((HERE / p.strip()).read_bytes()).hexdigest() != h:
            raise SystemExit(f"manifest mismatch: {p}")
    return hashlib.sha256(man.read_bytes()).hexdigest()


def near_specs() -> list:
    gold = {g["id"]: g for g in json.loads((HERE / "NEAR_GOLD.json").read_text())["gold"]}
    out = []
    for p in sorted((HERE / "specs").glob("N*.json")):
        s = copy.deepcopy(json.loads(p.read_text()))
        s["gold"] = {"verdict": gold[s["id"]]["verdict"], "tier": gold[s["id"]]["tier"]}
        out.append(s)
    return out


def main():
    sha = verify()
    log = [json.loads(x) for x in (HERE / "collection_log.jsonl").read_text().splitlines() if x.strip()]
    near_ids = [r["id"] for r in log if r["step"] == "A" and r["result"] == "NEAR"]
    determined = [r["id"] for r in log if r["step"] == "B" and r["result"] == "DETERMINED"]
    ns = near_specs()
    pool = outcome_blind() + f2_specs() + enriched_specs() + ns
    p_n, p_pool = panel(ns), panel(pool)
    rows = [r for r in p_n["rows"] if r["gold"] in (B, C)]
    k = sum(r["B2_headline_rule"] != r["gold"] for r in rows)
    res = {
        "experiment": "EXP-2026-12-11-NEAR", "manifest_sha256": sha,
        "step_A": {"pool": 10, "near": len(near_ids), "near_ids": near_ids},
        "H10_notice_first_yield": {"determined": len(determined), "n": len(near_ids),
                                   "wilson95": wilson(len(determined), len(near_ids)),
                                   "met": len(determined) * 2 >= len(near_ids)},
        "H8_mcnemar_near": p_n["summary"]["B2_headline_rule"]["mcnemar_vs_checker"],
        "H9_headline_error_near": {"wrong": k, "n": len(rows), "wilson95": wilson(k, len(rows))},
        "H7_headline_right_checker_wrong": sum(r["B2_headline_rule"] == r["gold"] != r["B5_checker"] for r in rows),
        "effect_size_near": paired(p_n), "effect_size_pool": paired(p_pool),
        "n_pool": len(pool),
        "panel_near": p_n, "panel_pool_summary": p_pool["summary"],
        "masked_near": panel([mask(s) for s in ns])["summary"],
    }
    (HERE / "RESULTS_NEAR.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in res.items() if not k.startswith(("panel", "masked"))}, indent=1))
    for n, s in p_pool["summary"].items():
        print("POOL", n, s["correct"], "/", s["n"], s.get("mcnemar_vs_checker"))


if __name__ == "__main__":
    main()
