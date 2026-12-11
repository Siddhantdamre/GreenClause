"""Check AI training-compute disclosures against their own definitions.

Same design as the GreenClause covenant checker: deterministic arithmetic,
every input quoted from a primary source, and CANNOT_VERIFY instead of a
guess when an input is missing. Python standard library only.

Definitions (fixed in PREREG.md before any model was entered):
  D1 reported FLOP figure, if stated
  D2 6 x active parameters x tokens
  D3 6 x total parameters x tokens (differs from D2 only for MoE)
  D4 GPU-hours x peak dense FLOP/s at training precision x utilisation
"""
import json
import sys
from pathlib import Path

THRESHOLD = 1e25            # EU AI Act Art. 51(2) presumption of systemic risk
U_POINT, U_LOW, U_HIGH = 0.40, 0.30, 0.50
PEAK = {                    # dense, no sparsity, FLOP/s per GPU (vendor spec sheets)
    ("A100", "BF16"): 312e12,
    ("H100", "BF16"): 989e12, ("H100", "FP8"): 1979e12,
    ("H800", "BF16"): 989e12, ("H800", "FP8"): 1979e12,
}
CANNOT = "CANNOT_VERIFY"


def estimates(m, u=U_POINT, precision=None):
    """Return {definition: FLOP or CANNOT_VERIFY} for one model."""
    out = {}
    out["D1_reported"] = m.get("reported_flop") or CANNOT
    n_tok = m.get("tokens")
    out["D2_6ND_active"] = 6 * m["active_params"] * n_tok if m.get("active_params") and n_tok else CANNOT
    out["D3_6ND_total"] = 6 * m["total_params"] * n_tok if m.get("total_params") and n_tok else CANNOT
    prec = precision or m.get("precision")
    peak = PEAK.get((m.get("chip"), prec))
    out["D4_hardware"] = m["gpu_hours"] * 3600 * peak * u if m.get("gpu_hours") and peak else CANNOT
    return out


def summarise(est, keys=None):
    vals = [v for k, v in est.items() if v != CANNOT and (keys is None or k in keys)]
    if len(vals) < 2:
        return {"spread": CANNOT, "flip": CANNOT, "n": len(vals)}
    return {"spread": max(vals) / min(vals),
            "flip": max(vals) > THRESHOLD >= min(vals), "n": len(vals)}


GUIDANCE_KEYS = ("D1_reported", "D2_6ND_active", "D4_hardware")  # consultation-draft reading (active params); superseded, see PREREG_STUDY2.md


def hardware_band(m):
    """D4 across the utilisation range and, if precision is unstated, both precisions."""
    precs = [m.get("precision")]
    if not m.get("precision_stated") and m.get("chip") in ("H100", "H800"):
        precs = ["BF16", "FP8"]
    vals = [estimates(m, u, p)["D4_hardware"] for u in (U_LOW, U_HIGH) for p in precs]
    vals = [v for v in vals if v != CANNOT]
    return (min(vals), max(vals)) if vals else (CANNOT, CANNOT)


def distillation_breakeven(m):
    """Fraction of student tokens that would need teacher forward passes
    (2 x teacher active params per token) for cumulative compute to cross 1e25."""
    t = m.get("teacher")
    if not t:
        return None
    own = 6 * m["active_params"] * m["tokens"]
    per_full_pass = 2 * t["active_params"] * m["tokens"]
    return {"own": own, "teacher_all_tokens": per_full_pass,
            "breakeven_fraction": (THRESHOLD - own) / per_full_pass}


def implied_grid_intensity(m):
    """Exploratory: emissions / (GPU-hours x TDP) in gCO2/kWh. A real grid is
    roughly 10-900 g/kWh; far outside that means the numbers disagree."""
    if not (m.get("gpu_hours") and m.get("tdp_w") and m.get("emissions_t")):
        return CANNOT
    kwh = m["gpu_hours"] * m["tdp_w"] / 1000
    return m["emissions_t"] * 1e6 / kwh


def run(path):
    models = json.loads(Path(path).read_text())["models"]
    rows = []
    for m in models:
        est = estimates(m)
        rows.append({
            "id": m["id"], "name": m["name"], "moe": m["moe"],
            "estimates": est,
            "all_definitions": summarise(est),
            "guidance_admissible": summarise(est, GUIDANCE_KEYS),
            "hardware_band": hardware_band(m),
            "distillation": distillation_breakeven(m),
            "grid_g_per_kwh": implied_grid_intensity(m),
            "control": m.get("control", False),
        })
    return rows


def fmt(x):
    return x if isinstance(x, str) else f"{x:.2e}"


def main(path="disclosures.json"):
    rows = run(path)
    for r in rows:
        e = r["estimates"]
        print(f"{r['name']:<34}" + " ".join(f"{fmt(e[k]):>14}" for k in e)
              + f"  spread={fmt(r['all_definitions']['spread']) if isinstance(r['all_definitions']['spread'], str) else round(r['all_definitions']['spread'], 2)}"
              + f" flip={r['all_definitions']['flip']}")
    return rows


if __name__ == "__main__":
    main(*sys.argv[1:])
