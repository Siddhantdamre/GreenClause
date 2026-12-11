"""Score the enriched sample and the pool S26 + F2 + enriched, once.

Verifies MANIFEST.sha256 first. Writes RESULTS_ENRICHED.json.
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
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(VS))

from greenclause.data import outcome_blind  # noqa: E402
from greenclause.stats import wilson  # noqa: E402
from baselines import mask, B, C  # noqa: E402
from run_offline import panel  # noqa: E402
from score_f2 import f2_specs, paired  # noqa: E402


def verify() -> str:
    man = HERE / "MANIFEST.sha256"
    for line in man.read_text().splitlines():
        h, p = line.split(None, 1)
        if hashlib.sha256((HERE / p.strip()).read_bytes()).hexdigest() != h:
            raise SystemExit(f"manifest mismatch: {p}")
    return hashlib.sha256(man.read_bytes()).hexdigest()


def enriched_specs() -> list:
    gold = {g["id"]: g for g in json.loads((HERE / "ENRICHED_GOLD.json").read_text())["gold"]}
    out = []
    for p in sorted((HERE / "specs").glob("E*.json")):
        s = copy.deepcopy(json.loads(p.read_text()))
        s["gold"] = {"verdict": gold[s["id"]]["verdict"], "tier": gold[s["id"]]["tier"]}
        out.append(s)
    return out


def main():
    sha = verify()
    en = enriched_specs()
    pool = outcome_blind() + f2_specs() + en
    p_en, p_pool = panel(en), panel(pool)
    rows = [r for r in p_en["rows"] if r["gold"] in (B, C)]
    k = sum(r["B2_headline_rule"] != r["gold"] for r in rows)
    res = {
        "experiment": "EXP-2026-12-11-ENRICHED", "manifest_sha256": sha,
        "n_enriched": len(en), "n_pool": len(pool),
        "H5_mcnemar_enriched": p_en["summary"]["B2_headline_rule"]["mcnemar_vs_checker"],
        "H6_headline_error_enriched": {"wrong": k, "n": len(rows), "wilson95": wilson(k, len(rows))},
        "H7_headline_right_checker_wrong": sum(r["B2_headline_rule"] == r["gold"] != r["B5_checker"] for r in rows),
        "effect_size_enriched": paired(p_en), "effect_size_pool": paired(p_pool),
        "panel_enriched": p_en, "panel_pool_summary": p_pool["summary"],
        "masked_enriched": panel([mask(s) for s in en])["summary"],
        "by_feature": {s["id"]: s.get("features") for s in en},
    }
    (HERE / "RESULTS_ENRICHED.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in res.items() if not k.startswith(("panel", "masked"))}, indent=1))
    for n, s in p_en["summary"].items():
        print("EN  ", n, s["correct"], "/", s["n"], "wrong", s["wrong_ids"], "U", s["undeterminable_ids"])
    for n, s in p_pool["summary"].items():
        print("POOL", n, s["correct"], "/", s["n"], s.get("mcnemar_vs_checker"))


if __name__ == "__main__":
    main()
