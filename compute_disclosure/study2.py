"""Study 2: does the public disclosure decide which side of 1e23 / 1e25 a model is on?

Admissible estimates follow the final Commission guidelines C(2025) 7719 as
pre-registered in PREREG_STUDY2.md. Standard library only.
"""
import json
import math
from pathlib import Path

from checker import PEAK, CANNOT

HERE = Path(__file__).parent
THRESHOLDS = (1e23, 1e25)
MARGIN = 0.30                 # guidelines: within 30% of the reported estimate
U_RANGE = (0.30, 0.50)


def gpu_hours(m):
    if m.get("gpu_hours"):
        return m["gpu_hours"]
    if m.get("gpus") and m.get("days"):
        return m["gpus"] * m["days"] * 24
    return None


def intervals(m):
    """Admissible (label, low, high) intervals for one model."""
    out = []
    if m.get("reported_flop"):
        f = m["reported_flop"]
        out.append(("reported", f * (1 - MARGIN), f * (1 + MARGIN)))
    if m.get("tokens") and m.get("total_params"):
        f = 6 * m["total_params"] * m["tokens"]
        out.append(("6PD_total", f * (1 - MARGIN), f * (1 + MARGIN)))
    if m.get("moe") and m.get("tokens") and m.get("active_params"):
        f = 6 * m["active_params"] * m["tokens"]
        out.append(("6PD_active", f * (1 - MARGIN), f * (1 + MARGIN)))
    h = gpu_hours(m)
    if h:
        precs = [m["precision"]] if m.get("precision_stated") else ["BF16", "FP8"]
        peaks = [PEAK[(m["chip"], p)] for p in precs if (m.get("chip"), p) in PEAK]
        if peaks:
            vals = [h * 3600 * pk * u for pk in peaks for u in U_RANGE]
            out.append(("hardware", min(vals), max(vals)))
    return out


def classify(ivs, t):
    if not ivs:
        return CANNOT
    lo = min(i[1] for i in ivs)
    hi = max(i[2] for i in ivs)
    if lo > t:
        return "ABOVE"
    if hi <= t:
        return "BELOW"
    return "INDETERMINATE"


def near(ivs, t):
    return bool(ivs) and min(i[1] for i in ivs) <= 10 * t and max(i[2] for i in ivs) >= t / 10


def driver(m, ivs, t):
    """Which unknown is necessary for a straddle: remove it and see if the call resolves."""
    def without(*labels):
        return classify([i for i in ivs if i[0] not in labels], t) != "INDETERMINATE"
    has_total = m.get("moe") and any(i[0] == "6PD_total" for i in ivs)
    has_hw = any(i[0] == "hardware" for i in ivs)
    reasons = []
    if has_total and without("6PD_total"):
        reasons.append("MoE parameter counting")
    if has_hw and without("hardware"):
        reasons.append("hardware method (utilisation/precision)")
    if not reasons and has_total and has_hw and without("6PD_total", "hardware"):
        reasons.append("MoE counting and hardware method together")
    if not reasons:
        reasons.append("30% margin on a single estimate")
    return reasons


def wilson(k, n, z=1.96):
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def load():
    ms = json.loads((HERE / "disclosures.json").read_text())["models"]
    ms += json.loads((HERE / "disclosures_study2.json").read_text())["models"]
    return ms


def run():
    rows = []
    for m in load():
        ivs = intervals(m)
        r = {"id": m["id"], "name": m["name"], "moe": m.get("moe", False), "intervals": ivs,
             "flop_stated": bool(m.get("reported_flop")),
             "time_stated": bool(gpu_hours(m)),
             "energy_stated": bool(m.get("energy_stated"))}
        for t in THRESHOLDS:
            c = classify(ivs, t)
            r[f"class_{t:.0e}"] = c
            r[f"near_{t:.0e}"] = near(ivs, t)
            if c == "INDETERMINATE":
                r[f"driver_{t:.0e}"] = driver(m, ivs, t)
        rows.append(r)
    return rows


def summary(rows):
    out = {"n_models": len(rows)}
    for t in THRESHOLDS:
        key = f"{t:.0e}"
        nearby = [r for r in rows if r[f"near_{key}"]]
        k = sum(r[f"class_{key}"] == "INDETERMINATE" for r in nearby)
        lo, hi = wilson(k, len(nearby))
        out[key] = {"near": len(nearby), "indeterminate": k,
                    "share": k / len(nearby) if nearby else math.nan, "wilson95": (lo, hi),
                    "classes": {c: sum(r[f"class_{key}"] == c for r in rows)
                                for c in ("ABOVE", "BELOW", "INDETERMINATE", CANNOT)}}
    # pooled over model-threshold pairs, as pre-registered ("for that T")
    pairs = [(r, f"{t:.0e}") for r in rows for t in THRESHOLDS if r[f"near_{t:.0e}"]]
    k = sum(r[f"class_{key}"] == "INDETERMINATE" for r, key in pairs)
    out["pooled"] = {"pairs": len(pairs), "indeterminate": k, "share": k / len(pairs),
                     "wilson95": wilson(k, len(pairs))}
    out["completeness"] = {f: sum(r[f] for r in rows) for f in ("flop_stated", "time_stated", "energy_stated")}
    return out


if __name__ == "__main__":
    rows = run()
    for r in rows:
        ivs = r["intervals"]
        span = f"{min(i[1] for i in ivs):.1e}–{max(i[2] for i in ivs):.1e}" if ivs else "–"
        print(f"{r['name']:<34} {span:>18}  1e23:{r['class_1e+23']:<14} 1e25:{r['class_1e+25']:<14}"
              f" {r.get('driver_1e+23', '')} {r.get('driver_1e+25', '')}")
    print(json.dumps(summary(rows), indent=1))


def sensitivity():
    """Re-run with each pre-registered assumption tightened, one at a time."""
    global MARGIN, U_RANGE
    base = (MARGIN, U_RANGE)
    out = {}
    for label, margin, urange, bf16_only in [
        ("as pre-registered", 0.30, (0.30, 0.50), False),
        ("no 30% margin", 0.0, (0.30, 0.50), False),
        ("utilisation fixed at 0.40", 0.30, (0.40, 0.40), False),
        ("BF16 peak only", 0.30, (0.30, 0.50), True),
        ("all three tightened", 0.0, (0.40, 0.40), True),
    ]:
        MARGIN, U_RANGE = margin, urange
        ms = load()
        if bf16_only:
            for m in ms:
                if m.get("chip") in ("H100", "H800") and not m.get("precision_stated"):
                    m["precision"], m["precision_stated"] = "BF16", True
        pairs = []
        for m in ms:
            ivs = intervals(m)
            for t in THRESHOLDS:
                if near(ivs, t):
                    pairs.append(classify(ivs, t) == "INDETERMINATE")
        out[label] = (sum(pairs), len(pairs))
    MARGIN, U_RANGE = base
    return out
