"""Run V1, V2, V4 and V5 of EXP-2026-12-11-VALUE-SUITE on the 26 frozen instruments.

Usage: python -m experiments.2026_12_11.run_offline  (or python run_offline.py from repo root)
Writes RESULTS_offline.json next to this file.
"""
from __future__ import annotations

import copy
import json
import random
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from greenclause.checker import check, evaluate_spt  # noqa: E402
from greenclause.data import outcome_blind, case_series  # noqa: E402
from greenclause.stats import wilson, mcnemar_exact  # noqa: E402
from baselines import READERS, mask, b2_headline, b3_any_miss, B, C, U  # noqa: E402

SEED = 20261211


# ---------------------------------------------------------------- panel (V1/V2)
def panel(specs: list, gold_of=lambda s: s["gold"]["verdict"], extra: dict | None = None) -> dict:
    """Score every reader on specs. extra: {name: {id: direction}} for recorded arms."""
    readers = dict(READERS)
    rows = []
    for s in specs:
        g = gold_of(s)
        row = {"id": s["id"], "gold": g}
        for name, fn in readers.items():
            row[name] = fn(s)
        for name, m in (extra or {}).items():
            row[name] = m.get(s["id"], U)
        rows.append(row)
    names = list(readers) + list(extra or {})
    n = len(rows)
    nb = sum(r["gold"] == B for r in rows)
    summary = {}
    for name in names:
        ok = [r[name] == r["gold"] for r in rows]
        k = sum(ok)
        dec = sum(r[name] in (B, C) for r in rows)
        summary[name] = {
            "correct": k, "n": n, "acc_pct": round(100 * k / n, 1), "wilson": wilson(k, n),
            "decidable": dec, "wrong_decided": dec - k,
            "breach_recall": f"{sum(r[name] == B and r['gold'] == B for r in rows)}/{nb}",
            "false_breach": sum(r[name] == B and r["gold"] == C for r in rows),
            "wrong_ids": [r["id"] for r in rows if r[name] in (B, C) and r[name] != r["gold"]],
            "undeterminable_ids": [r["id"] for r in rows if r[name] == U],
        }
        if name != "B5_checker":
            b = sum(r["B5_checker"] == r["gold"] and r[name] != r["gold"] for r in rows)
            c = sum(r[name] == r["gold"] and r["B5_checker"] != r["gold"] for r in rows)
            summary[name]["mcnemar_vs_checker"] = {"checker_only_right": b, "baseline_only_right": c,
                                                   "p": round(mcnemar_exact(b, c), 4)}
    return {"n": n, "breaches": nb, "rows": rows, "summary": summary}


def issuer_claim_audit(specs: list) -> list:
    out = []
    for s in specs:
        cat = (s.get("headline") or {}).get("categorical")
        if not cat:
            continue
        claim = {"achieved": C, "not_achieved": B}[cat]
        masked = check(mask(s)).direction
        out.append({"id": s["id"], "issuer": s["issuer"], "issuer_claim": claim, "checker_on_figures_only": masked,
                    "agree": masked == claim if masked != U else None, "gold": s["gold"]["verdict"]})
    return out


def recorded_llm_arms() -> dict:
    d = json.loads((ROOT / "data/frozen/exp_2026_12_09_heldout_newframe_RESULTS.json").read_text())
    return {"LLM_plain_A_recorded": {r["id"]: r["A"] for r in d["rows"]},
            "LLM_fivefield_B_recorded": {r["id"]: r["B"] for r in d["rows"]}}


# ---------------------------------------------------------------- V5 variants
def _x(spt: dict):
    """Latent measure and its target, in the passing direction."""
    t = spt["type"]
    if t == "threshold" and spt.get("observed") is not None and spt.get("threshold") is not None:
        return spt["observed"], spt["threshold"], spt["comparator"]
    if t == "reduction":
        r = evaluate_spt(spt)
        if r.status == "UNDETERMINABLE":
            return None
        base = spt.get("baseline")
        if spt.get("observed") is not None and base:
            x = (base - spt["observed"]) / base * 100
        else:
            x = spt.get("observed_reduction_pct")
        return x, spt["required_reduction_pct"], ">="
    return None


def align(spec: dict) -> dict:
    """Map SPT index -> headline reading index (DEVIATIONS 01)."""
    h = (spec.get("headline") or {}).get("readings") or []
    used, amap = set(), {}
    for i, spt in enumerate(spec["spts"]):
        lx = _x(spt)
        if lx is None:
            continue
        for j, r in enumerate(h):
            if j not in used and abs(r["observed"] - lx[0]) <= 0.5:
                amap[i], _ = j, used.add(j)
                break
    if len(h) == len(spec["spts"]):
        for i, spt in enumerate(spec["spts"]):
            if i not in amap and i not in used and spt["type"] in ("boolean", "rating") and i not in amap.values():
                amap[i] = i
                used.add(i)
    return amap


def mechanisms(spec: dict) -> list:
    tags = []
    rule = spec["consequence"].get("trigger", {}).get("rule", "any")
    if rule != "any":
        tags.append("k_of_n_trigger")
    if any(not s.get("binding", True) for s in spec["spts"]):
        tags.append("non_binding_spt")
    h = (spec.get("headline") or {}).get("readings") or []
    amap = align(spec)
    for i, j in amap.items():
        lx = _x(spec["spts"][i])
        if lx and abs(h[j]["target"] - lx[1]) > 1e-9:
            tags.append("internal_target")
    if len(set(range(len(h))) - set(amap.values())) > 0:
        tags.append("different_figure")
    return sorted(set(tags)) or ["plain"]


def perturb(spec: dict, rng: random.Random) -> tuple[dict, float]:
    s = copy.deepcopy(spec)
    s["headline"] = copy.deepcopy(spec.get("headline") or {"readings": []})
    s["headline"]["categorical"] = None
    amap = align(spec)
    h = s["headline"].get("readings") or []
    min_margin = 1.0
    for i, spt in enumerate(s["spts"]):
        t = spt["type"]
        lx = _x(spec["spts"][i])
        if lx is not None:
            _, target, comp = lx
            d = rng.uniform(-0.3, 0.3)
            min_margin = min(min_margin, abs(d))
            x = target * (1 + d) if comp in (">=", ">") else target * (1 - d)
            if t == "threshold":
                spt["observed"] = x
            else:
                spt.pop("observed", None)
                spt.pop("baseline", None)
                spt.pop("baseline_versions", None)
                spt["observed_reduction_pct"] = x
            if i in amap:
                h[amap[i]]["observed"] = x
        elif t == "boolean" and spt.get("observed") is not None:
            spt["observed"] = rng.random() < 0.8
            if i in amap:
                h[amap[i]]["observed"] = 1 if spt["observed"] else 0
        elif t == "rating" and spt.get("observed") is not None:
            sc, mi = spt["scale"], spt["scale"].index(spt["minimum"])
            k = rng.randint(max(0, mi - 2), min(len(sc) - 1, mi + 2))
            spt["observed"] = sc[k]
            if i in amap:
                h[amap[i]]["observed"] = h[amap[i]]["target"] + (k - mi)
    return s, min_margin


def metamorphic(spec: dict, v: dict, rng: random.Random) -> list:
    """Return the list of violated properties for one variant (P2-P4; P1 checked separately)."""
    bad = []
    base = check(v)
    # P2 aggregation consistency
    rule = v["consequence"].get("trigger", {"rule": "any"})
    n = base.missed + base.unknown + sum(r["status"] == "MET" and r["binding"] for r in base.spts)
    k = {"any": 1, "all": n}.get(rule.get("rule"), rule.get("k"))
    exp = "CONSEQUENCE_TRIGGERED" if base.missed >= k else ("UNDETERMINABLE" if base.missed + base.unknown >= k
                                                            else ("MISSED_NO_CONSEQUENCE" if base.missed else "MET"))
    if base.verdict != exp:
        bad.append("P2")
    # P3 permutation
    p = copy.deepcopy(v)
    rng.shuffle(p["spts"])
    if check(p).verdict != base.verdict:
        bad.append("P3")
    # P4 non-binding SPT
    q = copy.deepcopy(v)
    q["spts"].append({"id": "NB", "kpi": "decoy", "type": "boolean", "binding": False, "observed": rng.random() < 0.5})
    if check(q).verdict != base.verdict:
        bad.append("P4")
    return bad


def p1_monotone(specs: list) -> dict:
    checked = viol = 0
    for s in specs:
        for i, spt in enumerate(s["spts"]):
            lx = _x(spt)
            if lx is None:
                continue
            _, target, comp = lx
            prev = None
            for step in range(-30, 31):
                d = step / 100
                x = target * (1 + d) if comp in (">=", ">") else target * (1 - d)
                t = copy.deepcopy(spt)
                if t["type"] == "threshold":
                    t["observed"] = x
                else:
                    t.pop("observed", None); t.pop("baseline", None); t.pop("baseline_versions", None)
                    t["observed_reduction_pct"] = x
                st = evaluate_spt(t).status
                checked += 1
                if prev == "MET" and st != "MET":
                    viol += 1
                prev = st
    return {"grid_points": checked, "violations": viol}


def p5_baseline_whatif() -> list:
    out = []
    for s in case_series():
        vers = {n for spt in s["spts"] for n in (spt.get("baseline_versions") or {})}
        for name in sorted(vers):
            out.append({"id": s["id"], "baseline_version": name, "verdict": check(s, name).verdict})
    return out


def v5(specs: list, draws_per_spec: int = 2000) -> dict:
    rng = random.Random(SEED)
    use = [s for s in specs if s["id"] not in ("HO06", "HO08")]
    per_mech, per_id, near = {}, {}, {"near": [0, 0, 0], "far": [0, 0, 0]}
    viol = {"P2": 0, "P3": 0, "P4": 0}
    total = 0
    for s in use:
        tags = mechanisms(s)
        cnt = [0, 0, 0]  # n, B2 wrong, B3 wrong
        for _ in range(draws_per_spec):
            v, mm = perturb(s, rng)
            truth = check(v).direction
            if truth == U:
                continue
            w2 = b2_headline(v) != truth
            w3 = b3_any_miss(v) != truth
            cnt[0] += 1; cnt[1] += w2; cnt[2] += w3
            bucket = "near" if mm < 0.05 else "far"
            near[bucket][0] += 1; near[bucket][1] += w2; near[bucket][2] += w3
            for p in metamorphic(s, v, rng):
                viol[p] += 1
            total += 1
        per_id[s["id"]] = {"mechanisms": tags, "variants": cnt[0],
                           "B2_headline_wrong_pct": round(100 * cnt[1] / cnt[0], 1),
                           "B3_any_miss_wrong_pct": round(100 * cnt[2] / cnt[0], 1)}
        for t in tags:
            m = per_mech.setdefault(t, [0, 0, 0, 0])
            m[0] += 1; m[1] += cnt[0]; m[2] += cnt[1]; m[3] += cnt[2]
    mech = {t: {"instruments": m[0], "variants": m[1], "B2_headline_wrong_pct": round(100 * m[2] / m[1], 1),
                "B3_any_miss_wrong_pct": round(100 * m[3] / m[1], 1)} for t, m in per_mech.items()}
    nr = {k: {"variants": v[0], "B2_wrong_pct": round(100 * v[1] / max(1, v[0]), 1),
              "B3_wrong_pct": round(100 * v[2] / max(1, v[0]), 1)} for k, v in near.items()}
    return {"variants_scored": total, "metamorphic_violations": viol, "P1_monotonicity": p1_monotone(use),
            "P5_baseline_whatif_CS07": p5_baseline_whatif(), "by_mechanism": mech,
            "near_threshold_split": nr, "by_instrument": per_id}


# ---------------------------------------------------------------- V4 throughput
def v4(specs: list, n: int = 100_000) -> dict:
    rng = random.Random(SEED + 1)
    use = [s for s in specs if s["id"] not in ("HO06", "HO08")]
    pool = [perturb(use[i % len(use)], rng)[0] for i in range(n)]
    times = []
    for _ in range(5):
        t0 = time.perf_counter()
        for v in pool:
            check(v)
        times.append(time.perf_counter() - t0)
    med = statistics.median(times)
    return {"instruments": n, "runs_seconds": [round(t, 3) for t in times], "median_seconds": round(med, 3),
            "microseconds_per_instrument": round(1e6 * med / n, 1), "instruments_per_second": int(n / med),
            "cpu": "one core of the cloud container used for this run"}


def main():
    specs = outcome_blind()
    llm = recorded_llm_arms()
    res = {
        "experiment": "EXP-2026-12-11-VALUE-SUITE (offline part: V1, V2, V4, V5)",
        "prereg_sha256": (HERE / "PREREG.sha256").read_text().split()[0],
        "V1_masking": {
            "checker_masked": panel([mask(s) for s in specs], gold_of=lambda s: s["gold"]["verdict"])["summary"]["B5_checker"],
            "headline_masked": panel([mask(s) for s in specs])["summary"]["B2_headline_rule"],
            "prediction": "21 correct, 5 UNDETERMINABLE (HO05, HO06, HO08, NF01, NF05), 0 wrong",
            "issuer_claim_audit": issuer_claim_audit(specs),
        },
        "V2_baselines_S26": panel(specs, extra=llm),
        "V5_metamorphic": v5(specs),
        "V4_throughput": v4(specs),
    }
    out = HERE / "RESULTS_offline.json"
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({k: res[k] for k in ("V1_masking",)}, indent=1)[:4000])
    print(json.dumps(res["V2_baselines_S26"]["summary"], indent=1))
    print(json.dumps({k: v for k, v in res["V5_metamorphic"].items() if k != "by_instrument"}, indent=1))
    print(json.dumps(res["V4_throughput"], indent=1))


if __name__ == "__main__":
    main()
